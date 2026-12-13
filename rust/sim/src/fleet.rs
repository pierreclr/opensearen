//! Une flotte entière sur les courants réels, pilotée par le vrai serveur (float-server) avec les vrais messages.
//! Chaque flotteur est ici une version légère : il dérive dans la couche que sa mission lui donne et dépense l'énergie
//! que le flotteur simulé complet (float-twin) a mesurée par plongée. La logique de bord (float-core) contrôle chaque ordre reçu.
use crate::drift::{LAUNCHES, PORTS};
use crate::sea::{Sea, EARTH_M_PER_DEG};
use float_core::wire::State;
use float_core::{Controller, Energy, Limits, Mission};
use float_server::{Chart, Config, Server};

/// Ce que le serveur sait des courants avant toute mesure.
#[derive(Clone, Copy, PartialEq)]
pub enum Knows { Nothing, Stale { lag_days: f32 }, Truth }

pub struct SeaChart<'a> { pub sea: &'a Sea, pub knows: Knows }
impl Chart for SeaChart<'_> {
    fn current(&self, layer: usize, now_day: f32, ahead_days: f32, lon: f32, lat: f32) -> Option<(f32, f32)> {
        let truth = self.sea.current(layer, now_day + ahead_days, lon, lat)?; // la terre, elle, est connue
        Some(match self.knows {
            Knows::Truth => truth,
            Knows::Nothing => (0.0, 0.0),
            Knows::Stale { lag_days } => self.sea.current(layer, (now_day - lag_days).max(0.0), lon, lat).unwrap_or((0.0, 0.0)),
        })
    }
    fn coast_km(&self, lon: f32, lat: f32) -> f32 { self.sea.coast_km(lon, lat) }
    fn blind(&self) -> bool { self.knows == Knows::Nothing }
}

#[derive(Clone, Copy, PartialEq, Debug)]
pub enum End { AtSea, Collected, Flat, Beached, Left }

struct Boat { id: u32, lon: f32, lat: f32, battery_wh: f32, ctl: Controller, counter: u32, next_day: f32, end: End, surfacings: u32, contacts: u32, stuck_s: f32 }

#[derive(Default, Debug, Clone, Copy)]
pub struct Outcome { pub floats: u32, pub collected: u32, pub flat: u32, pub beached: u32, pub left: u32, pub days: f32, pub contact: f32, pub reports: u32, pub bytes: u64, pub refused: u32 }

const BATTERY_WH: f32 = 190.0;
const STEP_S: f32 = 900.0;

/// Énergie d'un cycle (plongée, tenue, remontée, échange), d'après le bilan du flotteur simulé complet.
fn cycle_wh(m: &Mission) -> f32 {
    let hours = m.hold_s as f32 / 3600.0;
    let actuator = (0.39 + 0.059 * (m.depth_m - 15.0)).max(0.2); // 0,39 Wh par cycle à 15 m, 0,98 à 25 m
    hours * (0.026 + 0.30 * m.listen_s_per_hour as f32 / 3600.0) + 0.10 + actuator
}

pub fn run(sea: &Sea, floats: u32, knows: Knows, shared: bool, pickup_km: f32, reach_km: f32) -> Outcome {
    let config = Config { ports: PORTS.iter().map(|p| (p.1, p.2)).collect(), pickup_km, coverage_km: 30.0, depths_m: [3.0, 30.0], hold_s: 6 * 3600, listen_s_per_hour: 600,
        home_below_mwh: (BATTERY_WH * 500.0) as u32, shared, reach_km, memory_days: 3.0 };
    let mut server = Server::new(SeaChart { sea, knows }, config);
    let fallback = Mission { depth_m: 3.0, hold_s: 6 * 3600, listen_s_per_hour: 600, recover: false };
    let limits = Limits { max_depth_m: 30.0, max_hold_s: 24 * 3600, reserve_wh: 10.0 };
    // mises à l'eau étalées sur les 250 premiers jours de l'année, depuis sept ports
    let mut boats: Vec<Boat> = (0..floats).map(|i| { let p = LAUNCHES[i as usize % LAUNCHES.len()]; let k = (i as f32 * 0.618_034).fract();
        Boat { id: i + 1, lon: p.1 + (k - 0.5) * 0.06, lat: p.2 - k * 0.04, battery_wh: BATTERY_WH, ctl: Controller::new(fallback, limits, Energy::ESTIMATE), counter: 0, next_day: k * 250.0 + (i % 7) as f32 * 0.1, end: End::AtSea, surfacings: 0, contacts: 0, stuck_s: 0.0 } }).collect();
    let (mut out, mut first) = (Outcome { floats, ..Outcome::default() }, vec![0.0f32; floats as usize]);
    for b in &boats { first[b.id as usize - 1] = b.next_day; }
    loop {
        // la prochaine remontée, toutes machines confondues : l'ordre compte, puisque chacune instruit le serveur pour les autres
        let Some(i) = boats.iter().enumerate().filter(|(_, b)| b.end == End::AtSea).min_by(|a, b| a.1.next_day.total_cmp(&b.1.next_day)).map(|(i, _)| i) else { break };
        let b = &mut boats[i];
        let now = b.next_day;
        if now >= sea.days as f32 - 1.0 { b.end = End::Flat; continue; } // fin des données : compté comme non repêché
        b.surfacings += 1;
        let mut order = None;
        if sea.coast_km(b.lon, b.lat) <= server.config.coverage_km {
            b.contacts += 1;
            b.counter += 1;
            let state = State { float_id: b.id, counter: b.counter, time_s: (now * 86400.0) as u64, lat_e5: (b.lat * 1e5).round() as i32, lon_e5: (b.lon * 1e5).round() as i32, battery_mwh: (b.battery_wh.max(0.0) * 1000.0) as u32, alarm: 0, missed: b.ctl.missed.min(255) as u8 };
            let mut buf = [0u8; 64];
            let n = state.encode(&mut buf).expect("un état tient dans 64 octets");
            order = server.handle(now, &buf[..n]).and_then(|reply| Mission::decode(&reply));
        }
        // le flotteur contrôle l'ordre lui-même, et suit son programme par défaut s'il n'a rien reçu ou s'il refuse
        if b.ctl.exchange(order, b.battery_wh).is_err() { out.refused += 1; }
        let m = b.ctl.mission;
        if m.recover { b.end = End::Collected; continue; }
        if b.battery_wh - cycle_wh(&m) <= limits.reserve_wh { b.end = End::Flat; continue; }
        b.battery_wh -= cycle_wh(&m);
        let layer = if m.depth_m >= 15.0 { 1 } else { 0 };
        let mut t = 0.0;
        while t < m.hold_s as f32 {
            match sea.current(layer, now + t / 86400.0, b.lon, b.lat) {
                Some((u, v)) => { b.lon += u * STEP_S / (EARTH_M_PER_DEG * b.lat.to_radians().cos()); b.lat += v * STEP_S / EARTH_M_PER_DEG; b.stuck_s = 0.0; }
                None => b.stuck_s += STEP_S,
            }
            if !sea.inside(b.lon, b.lat) { b.end = End::Left; break; }
            if b.stuck_s > 86400.0 { b.end = End::Beached; break; }
            t += STEP_S;
        }
        b.next_day = now + t / 86400.0 + 0.004; // six minutes en surface
    }
    for b in &boats {
        match b.end { End::Collected => out.collected += 1, End::Flat | End::AtSea => out.flat += 1, End::Beached => out.beached += 1, End::Left => out.left += 1 }
        out.days += (b.next_day - first[b.id as usize - 1]) / floats as f32;
        out.contact += b.contacts as f32 / b.surfacings.max(1) as f32 / floats as f32;
    }
    out.reports = server.stats.reports;
    out.bytes = server.stats.bytes_in + server.stats.bytes_out;
    out
}
