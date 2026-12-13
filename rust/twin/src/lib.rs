//! Jumeau simulé du flotteur. Le code embarqué (float-core : logique, pilotage du tube, messages) tourne ici tel quel ;
//! tout ce qui l'entoure est simulé : l'eau, la coque, le vérin, le capteur de pression, les piles, le GPS, le modem, le serveur.
//! Toutes les constantes physiques ci-dessous sont des estimations tirées des plans : rien n'a été mesuré.
use float_core::pilot::{Motor, Pilot, RATE_MM_S, STROKE_MM};
use float_core::wire::{Detection, State};
use float_core::{Alarm, Controller, Energy, Limits, Mission, Phase, Sensors};
use std::fmt::Write;

pub mod web;

const RHO: f32 = 1028.0; // eau de mer, kg/m³
const G: f32 = 9.81;
const MASS_KG: f32 = 12.29 + 1.2; // flotteur, plus l'eau qu'il entraîne
const ML_PER_MM: f32 = 0.804; // volume gagné par millimètre de tube sorti (tube de 32)
const NEUTRAL_ML: f32 = 60.0; // tube sorti à l'équilibre, en surface
const SQUEEZE_ML_PER_M: f32 = 0.25; // la coque rétrécit un peu avec la pression (estimé)
const DRAG_AREA_M2: f32 = 0.0121; // section du flotteur
const DRAG_CD: f32 = 1.0;
const MAST_ML_PER_M: f32 = 490.0; // volume perdu par mètre de mât sorti de l'eau
const MAST_M: f32 = 0.265;
const BODY_ML_PER_M: f32 = 9500.0;
const PLUNGER_AREA_M2: f32 = 8.04e-4;
const BATTERY_V: f32 = 9.0;
const BATTERY_WH: f32 = 190.0;
const UPLINK_BPS: f32 = 100e3;
const CLIP_BYTES: u32 = 528_000;
const PHYSICS_DT: f32 = 0.1;
const PILOT_DT: f32 = 0.2; // le pilotage du tube tourne cinq fois par seconde
const FLOAT_ID: u32 = 1;

/// Où en est la remontée : chaque étape prend du temps et de l'énergie.
#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Stage {
    Diving,
    RaisingMast,
    Gps { until: f64 },
    Modem { until: f64 },
    Sending { until: f64 },
}

struct Heard {
    time_s: u64,
    duration_ms: u32,
    depth_dm: u16,
    levels: [u8; 8],
    contour: [u8; 16],
}

pub struct Twin {
    // le monde
    pub time_s: f64,
    /// Profondeur du sommet du mât ; négative quand il sort de l'eau.
    pub depth_m: f32,
    pub speed_m_s: f32,
    pub x_m: f32,
    pub y_m: f32,
    // le matériel
    pub out_mm: f32,
    pub motor: Motor,
    pub motor_a: f32,
    pub battery_wh: f32,
    pub leak: bool,
    // le logiciel embarqué
    pub ctl: Controller,
    pub pilot: Pilot,
    pub stage: Stage,
    /// Remonté pour de bon, il dort entre deux envois de position.
    quiet_until: f64,
    counter: u32,
    heard: Vec<Heard>,
    clips: u32,
    // le réseau et le serveur
    pub network: bool,
    pub order: Mission,
    pub dives: u32,
    pub sent_bytes: u64,
    pub motor_wh: f32,
    /// Énergie dépensée par poste, en Wh : veille, écoute, GPS, modem.
    pub used_wh: [f32; 4],
    pub log: String,
    seed: u32,
    tick: f32,
    pilot_tick: f32,
}

impl Twin {
    pub fn new(seed: u32) -> Self {
        let fallback = Mission { depth_m: 10.0, hold_s: 1800, listen_s_per_hour: 600, recover: false };
        let limits = Limits { max_depth_m: 30.0, max_hold_s: 24 * 3600, reserve_wh: 10.0 };
        let mut t = Twin {
            time_s: 0.0, depth_m: -0.2, speed_m_s: 0.0, x_m: 0.0, y_m: 0.0, out_mm: STROKE_MM, motor: Motor::Stop, motor_a: 0.0, battery_wh: BATTERY_WH, leak: false,
            ctl: Controller::new(fallback, limits, Energy::ESTIMATE), pilot: Pilot::new(), stage: Stage::RaisingMast, quiet_until: 0.0, counter: 0, heard: Vec::new(), clips: 0,
            network: true, order: Mission { depth_m: 20.0, hold_s: 1200, listen_s_per_hour: 3600, recover: false }, dives: 0, sent_bytes: 0, motor_wh: 0.0, used_wh: [0.0; 4], log: String::new(), seed: seed | 1, tick: 0.0, pilot_tick: 0.0,
        };
        t.say("mise à l'eau : le flotteur est en surface, tube sorti");
        t
    }

    fn random(&mut self) -> f32 {
        self.seed ^= self.seed << 13; self.seed ^= self.seed >> 17; self.seed ^= self.seed << 5;
        (self.seed >> 8) as f32 / 16_777_216.0
    }
    fn say(&mut self, text: &str) {
        let t = self.time_s as u64;
        let _ = writeln!(self.log, "{:02}:{:02}:{:02}  {}", t / 3600, t / 60 % 60, t % 60, text);
    }
    fn hex(bytes: &[u8]) -> String {
        bytes.iter().map(|b| format!("{b:02x}")).collect::<Vec<_>>().join(" ")
    }

    /// Ce que lit le capteur de pression : la profondeur, avec quelques millimètres de bruit (fiche du MS5837 : 2 mm).
    fn steer(&mut self, dt: f32) {
        let depth = self.sensed_depth();
        let target = matches!(self.ctl.phase, Phase::Descending | Phase::Holding { .. }).then_some(self.ctl.mission.depth_m);
        self.motor = self.pilot.step(target, depth, dt, self.out_mm >= STROKE_MM, self.out_mm <= 0.0);
    }

    fn sensed_depth(&mut self) -> f32 {
        self.depth_m.max(0.0) + (self.random() - 0.5) * 0.006
    }
    pub fn tube_ml(&self) -> f32 {
        self.out_mm * ML_PER_MM
    }
    pub fn lat_lon(&self) -> (f64, f64) {
        (43.0 + self.y_m as f64 / 111_195.0, 6.0 + self.x_m as f64 / (111_195.0 * 0.7314))
    }

    /// Avance le monde de `seconds`.
    pub fn step(&mut self, seconds: f32) {
        let mut left = seconds;
        while left > 0.0 {
            self.physics(PHYSICS_DT);
            self.tick += PHYSICS_DT;
            self.pilot_tick += PHYSICS_DT;
            if self.pilot_tick >= PILOT_DT - 1e-4 { self.pilot_tick = 0.0; self.steer(PILOT_DT); }
            if self.tick >= 1.0 { self.tick -= 1.0; self.firmware(1.0); }
            left -= PHYSICS_DT;
        }
    }

    fn physics(&mut self, dt: f32) {
        // le vérin
        let load_n = RHO * G * self.depth_m.max(0.0) * PLUNGER_AREA_M2 + 30.0; // l'eau repousse le tube ; 30 N de frottement des joints
        self.motor_a = match self.motor { Motor::Stop => 0.0, Motor::Out => 0.5 + load_n / 1500.0 * 3.0, Motor::In => 0.5 };
        match self.motor { Motor::Out => self.out_mm += RATE_MM_S * dt, Motor::In => self.out_mm -= RATE_MM_S * dt, Motor::Stop => {} }
        self.out_mm = self.out_mm.clamp(0.0, STROKE_MM);
        let wh = BATTERY_V * self.motor_a * dt / 3600.0;
        self.motor_wh += wh; self.battery_wh -= wh;
        // Archimède : ce qui dépasse de l'eau ne porte plus
        let above = (-self.depth_m).max(0.0);
        let lost_ml = MAST_ML_PER_M * above.min(MAST_M) + BODY_ML_PER_M * (above - MAST_M).max(0.0);
        let neutral_ml = NEUTRAL_ML + SQUEEZE_ML_PER_M * self.depth_m.max(0.0) + if self.leak { 40.0 } else { 0.0 };
        let down_n = RHO * G * (neutral_ml - self.tube_ml() + lost_ml) * 1e-6;
        let drag_n = 0.5 * RHO * DRAG_CD * DRAG_AREA_M2 * self.speed_m_s * self.speed_m_s.abs() + 6.0 * self.speed_m_s * if above > 0.0 { 1.0 } else { 0.0 };
        self.speed_m_s += (down_n - drag_n) / MASS_KG * dt;
        self.depth_m += self.speed_m_s * dt;
        // les courants : pas les mêmes en surface et à 30 m (valeurs d'illustration)
        let deep = (self.depth_m / 30.0).clamp(0.0, 1.0);
        self.x_m += (0.12 * (1.0 - deep) - 0.05 * deep) * dt;
        self.y_m += (0.05 * (1.0 - deep) + 0.08 * deep) * dt;
        self.time_s += dt as f64;
    }

    fn firmware(&mut self, dt: f32) {
        let e = self.ctl.energy;
        let now = self.time_s as u64;
        let depth = self.sensed_depth();
        let sensors = Sensors { time_s: now, depth_m: depth, battery_wh: self.battery_wh, leak: self.leak, actuator_stalled: false };
        let before = (self.ctl.phase, self.ctl.alarm);
        self.ctl.step(&sensors);
        let mut watts = e.sleep_w;
        self.used_wh[0] += e.sleep_w * dt / 3600.0;
        if self.ctl.alarm != before.1 {
            let text = match self.ctl.alarm { Some(Alarm::Leak) => "ALERTE : fuite détectée, remontée immédiate", Some(Alarm::LowBattery) => "ALERTE : piles basses, le flotteur reste en surface", Some(Alarm::ActuatorStalled) => "ALERTE : vérin bloqué", None => "" };
            self.say(text);
        }
        if self.ctl.phase != before.0 {
            let text = match self.ctl.phase { Phase::Descending => "il coule : le tube rentre".to_string(), Phase::Holding { .. } => format!("arrivé à {:.1} m : il tient sa profondeur et écoute", depth), Phase::Ascending => "fin de la mission : le tube sort, il remonte".to_string(), Phase::Surface => "en surface".to_string(), Phase::Recovery => "il remonte et attend d'être repêché".to_string() };
            self.say(&text);
        }
        // l'écoute : de temps en temps, un son passe
        if self.ctl.listening(now) {
            watts += e.listen_w;
            self.used_wh[1] += e.listen_w * dt / 3600.0;
            if self.random() < 1.0 / 90.0 && self.heard.len() < 64 {
                let mut h = Heard { time_s: now, duration_ms: 300 + (self.random() * 1500.0) as u32, depth_dm: (depth * 10.0) as u16, levels: [0; 8], contour: [0; 16] };
                let (mut note, peak) = (60.0 + self.random() * 120.0, (self.random() * 8.0) as usize);
                for (i, l) in h.levels.iter_mut().enumerate() { *l = (24.0 - 5.0 * (i as f32 - peak as f32).abs()).max(0.0) as u8; }
                for c in h.contour.iter_mut() { note = (note + (self.random() - 0.5) * 30.0).clamp(0.0, 255.0); *c = note as u8; }
                self.heard.push(h);
                if self.heard.len() % 4 == 1 { self.clips += 1; }
                self.say("un son détecté : découpé, daté, rangé sur la carte mémoire");
            }
        }
        // la remontée : mât dégagé, point GPS, modem, envoi, mission suivante
        let up = matches!(self.ctl.phase, Phase::Surface | Phase::Recovery) && depth < 0.3;
        self.stage = match self.stage {
            Stage::Diving if up && self.time_s >= self.quiet_until => Stage::RaisingMast,
            Stage::RaisingMast if up && self.out_mm >= STROKE_MM => { self.say("mât hors de l'eau : recherche des satellites GPS"); Stage::Gps { until: self.time_s + 30.0 } }
            Stage::Gps { until } if self.time_s >= until => {
                let (lat, lon) = self.lat_lon();
                self.say(&format!("point GPS : {lat:.5} N, {lon:.5} E ; horloge recalée"));
                if self.network { self.say("le modem cherche le réseau"); Stage::Modem { until: self.time_s + 20.0 } } else { self.say("pas de réseau : il garde ses données et repart sur son programme par défaut"); self.leave(None, &sensors); Stage::Diving }
            }
            Stage::Modem { until } if self.time_s >= until => { let bytes = self.upload(); Stage::Sending { until: self.time_s + (bytes as f32 * 8.0 / UPLINK_BPS) as f64 + 2.0 } }
            Stage::Sending { until } if self.time_s >= until => {
                // le serveur répond par la prochaine mission, encodée comme sur le vrai réseau
                let mut buf = [0u8; 32];
                let n = self.order.encode(&mut buf).unwrap_or(0);
                self.say("← accusé de réception : la carte mémoire est libérée");
                self.say(&format!("← mission, {n} octets : {}", Self::hex(&buf[..n])));
                let order = Mission::decode(&buf[..n]);
                self.leave(order, &sensors);
                Stage::Diving
            }
            s => s,
        };
        match self.stage { Stage::Gps { .. } => { watts += e.gps_w; self.used_wh[2] += e.gps_w * dt / 3600.0 } Stage::Modem { .. } | Stage::Sending { .. } => { watts += e.modem_w; self.used_wh[3] += e.modem_w * dt / 3600.0 } _ => {} }
        self.battery_wh -= watts * dt / 3600.0;
    }

    /// Envoie l'état puis ce qui attend. Rend le nombre d'octets partis.
    fn upload(&mut self) -> u32 {
        let mut buf = [0u8; 160];
        self.counter += 1;
        let (lat, lon) = self.lat_lon();
        let state = State { float_id: FLOAT_ID, counter: self.counter, time_s: self.time_s as u64, lat_e5: (lat * 1e5) as i32, lon_e5: (lon * 1e5) as i32, battery_mwh: (self.battery_wh.max(0.0) * 1000.0) as u32,
            alarm: match self.ctl.alarm { None => 0, Some(Alarm::Leak) => 1, Some(Alarm::ActuatorStalled) => 2, Some(Alarm::LowBattery) => 3 }, missed: self.ctl.missed.min(255) as u8 };
        let n = state.encode(&mut buf).unwrap_or(0);
        let mut total = n as u32;
        self.say(&format!("→ état, {n} octets : {}", Self::hex(&buf[..n])));
        let heard = std::mem::take(&mut self.heard);
        let mut detections = 0;
        for h in &heard {
            let d = Detection { time_s: h.time_s, duration_ms: h.duration_ms, depth_dm: h.depth_dm, levels: &h.levels, contour: &h.contour };
            let n = d.encode(&mut buf).unwrap_or(0);
            if detections == 0 { self.say(&format!("→ détection, {n} octets : {}", Self::hex(&buf[..n]))); }
            total += n as u32; detections += 1;
        }
        if detections > 1 { self.say(&format!("→ {} autres détections", detections - 1)); }
        if self.clips > 0 { self.say(&format!("→ {} extraits sonores bruts, {} ko", self.clips, self.clips * CLIP_BYTES / 1000)); total += self.clips * CLIP_BYTES; self.clips = 0; }
        self.sent_bytes += total as u64;
        total
    }

    /// Reçoit (ou non) une mission, la contrôle et repart.
    fn leave(&mut self, order: Option<Mission>, sensors: &Sensors) {
        if self.ctl.phase == Phase::Recovery { self.say("il ne replonge pas : il dort, et redonnera sa position dans une demi-heure"); self.quiet_until = self.time_s + 1800.0; return; }
        match self.ctl.exchange(order, self.battery_wh) {
            Err(why) => self.say(&format!("mission refusée par le flotteur ({why:?}) : il garde son programme par défaut")),
            Ok(()) if order.is_some() => { let m = self.ctl.mission; self.say(&format!("mission acceptée : {:.0} m, {} min, écoute {} s par heure", m.depth_m, m.hold_s / 60, m.listen_s_per_hour)); }
            Ok(()) => {}
        }
        self.ctl.dive(sensors);
        if self.ctl.phase == Phase::Descending { self.dives += 1; }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn dives_holds_its_depth_and_comes_back() {
        let mut t = Twin::new(7);
        let (mut deepest, mut held, mut n) = (0.0f32, 0.0f32, 0);
        while t.dives < 2 && t.time_s < 4.0 * 3600.0 {
            t.step(1.0);
            deepest = deepest.max(t.depth_m);
            if matches!(t.ctl.phase, Phase::Holding { .. }) { held += (t.depth_m - 20.0).abs(); n += 1; }
        }
        assert_eq!(t.dives, 2, "il doit avoir fini une plongée et entamé la suivante\n{}", t.log);
        assert!(deepest < 23.0, "il dépasse sa profondeur : {deepest}");
        assert!(n > 600 && held / (n as f32) < 1.5, "il ne tient pas sa profondeur : écart moyen {}", held / n as f32);
        assert!(t.sent_bytes > 30 && t.log.contains("← mission"));
    }

    #[test]
    fn a_leak_brings_it_back_for_good() {
        let mut t = Twin::new(3);
        while !matches!(t.ctl.phase, Phase::Holding { .. }) { t.step(1.0); }
        t.leak = true;
        t.step(1800.0);
        assert_eq!(t.ctl.phase, Phase::Recovery);
        assert!(t.depth_m < 0.3, "il doit être remonté malgré l'eau embarquée : {}", t.depth_m);
        assert_eq!(t.dives, 1);
    }

    #[test]
    fn without_network_it_follows_its_fallback() {
        let mut t = Twin::new(5);
        t.network = false;
        while !matches!(t.ctl.phase, Phase::Holding { .. }) && t.time_s < 3600.0 { t.step(1.0); }
        assert_eq!(t.ctl.mission.depth_m, 10.0);
        assert!((t.depth_m - 10.0).abs() < 2.5, "{}", t.depth_m);
    }
}
