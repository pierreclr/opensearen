//! Le serveur de la flotte. À chaque remontée, un flotteur envoie son état ; le serveur en tire la dérive qu'il vient de subir,
//! corrige ce qu'il croit savoir des courants, et répond par la prochaine mission : à quelle profondeur dériver, ou « reste là, on vient te chercher ».
//! Le flotteur ne choisit que sa profondeur ; toute la navigation tient dans ce choix, répété plusieurs fois par jour.
//! Pas encore de signature des messages : à ne pas exposer tel quel.
use float_core::wire::State;
use float_core::Mission;
use std::collections::HashMap;

pub const M_PER_DEG: f32 = 111_195.0;

/// Ce que le serveur sait de la mer avant toute mesure : une carte de courants (ou rien), et le trait de côte.
pub trait Chart {
    /// Courant prévu (est, nord) en m/s dans une couche, `ahead_days` après `now_day`. `None` : la terre.
    fn current(&self, layer: usize, now_day: f32, ahead_days: f32, lon: f32, lat: f32) -> Option<(f32, f32)>;
    fn coast_km(&self, lon: f32, lat: f32) -> f32;
    /// Vrai si la carte ne dit rien des courants : il faut alors goûter chaque couche avant de comparer.
    fn blind(&self) -> bool { false }
}

#[derive(Clone, Debug)]
pub struct Config {
    /// Points de collecte : là où quelqu'un peut sortir en mer.
    pub ports: Vec<(f32, f32)>,
    /// Jusqu'où un bateau accepte d'aller chercher un flotteur.
    pub pickup_km: f32,
    /// Portée du réseau mobile depuis la côte.
    pub coverage_km: f32,
    /// Les profondeurs entre lesquelles le serveur choisit, de la moins profonde à la plus profonde.
    pub depths_m: [f32; 2],
    pub hold_s: u32,
    pub listen_s_per_hour: u16,
    /// Sous cette énergie, le flotteur ne mesure plus : il rentre.
    pub home_below_mwh: u32,
    /// Vrai : la dérive mesurée par un flotteur corrige aussi la carte de ses voisins.
    pub shared: bool,
    /// Portée d'une correction, en distance et en temps.
    pub reach_km: f32,
    pub memory_days: f32,
}

#[derive(Clone, Copy)]
struct Seen { day: f32, lon: f32, lat: f32, layer: usize, du: f32, dv: f32, float_id: u32 }

#[derive(Clone, Copy)]
struct Track { counter: u32, day: f32, lon: f32, lat: f32, layer: Option<usize>, tried: [bool; 2] }

#[derive(Default, Clone, Copy, Debug)]
pub struct Stats { pub reports: u32, pub replays: u32, pub malformed: u32, pub recalls: u32, pub bytes_in: u64, pub bytes_out: u64 }

pub struct Server<C: Chart> {
    pub chart: C,
    pub config: Config,
    pub stats: Stats,
    tracks: HashMap<u32, Track>,
    seen: Vec<Seen>,
}

pub fn km(lon1: f32, lat1: f32, lon2: f32, lat2: f32) -> f32 {
    let k = ((lat1 + lat2) / 2.0).to_radians().cos();
    (((lon2 - lon1) * k).powi(2) + (lat2 - lat1).powi(2)).sqrt() * M_PER_DEG / 1000.0
}

const STEP_S: f32 = 900.0;

impl<C: Chart> Server<C> {
    pub fn new(chart: C, config: Config) -> Self {
        Server { chart, config, stats: Stats::default(), tracks: HashMap::new(), seen: Vec::new() }
    }

    pub fn nearest_port_km(&self, lon: f32, lat: f32) -> f32 {
        self.config.ports.iter().map(|p| km(lon, lat, p.0, p.1)).fold(f32::INFINITY, f32::min)
    }

    /// Ce que les flotteurs ont appris sur l'erreur de la carte, près d'ici et récemment.
    fn correction(&self, float_id: u32, layer: usize, now_day: f32, lon: f32, lat: f32) -> (f32, f32) {
        let (mut u, mut v, mut weight) = (0.0f32, 0.0f32, 0.25f32); // 0.25 : sans mesure proche, on revient à la carte
        for s in self.seen.iter().rev() {
            let age = now_day - s.day;
            if age > 3.0 * self.config.memory_days { break; }
            if s.layer != layer || (!self.config.shared && s.float_id != float_id) { continue; }
            let d = km(lon, lat, s.lon, s.lat) / self.config.reach_km;
            let w = (-d * d).exp() * (-age.max(0.0) / self.config.memory_days).exp() * if s.float_id == float_id { 1.0 } else { 0.6 };
            u += w * s.du; v += w * s.dv; weight += w;
        }
        (u / weight, v / weight)
    }

    /// Où le serveur pense que le flotteur sera après une plongée dans cette couche. `None` : à terre.
    fn ahead(&self, float_id: u32, layer: usize, now_day: f32, mut lon: f32, mut lat: f32, corrected: bool) -> Option<(f32, f32)> {
        let fix = if corrected { self.correction(float_id, layer, now_day, lon, lat) } else { (0.0, 0.0) };
        let mut t = 0.0;
        while t < self.config.hold_s as f32 {
            let (u, v) = self.chart.current(layer, now_day, t / 86400.0, lon, lat)?;
            lon += (u + fix.0) * STEP_S / (M_PER_DEG * lat.to_radians().cos());
            lat += (v + fix.1) * STEP_S / M_PER_DEG;
            t += STEP_S;
        }
        Some((lon, lat))
    }

    /// Une remontée : les octets reçus du flotteur, les octets à lui renvoyer. `None` : message refusé, on ne répond pas.
    pub fn handle(&mut self, now_day: f32, message: &[u8]) -> Option<Vec<u8>> {
        self.stats.bytes_in += message.len() as u64;
        let Some(state) = State::decode(message) else { self.stats.malformed += 1; return None; };
        let (lon, lat) = (state.lon_e5 as f32 / 1e5, state.lat_e5 as f32 / 1e5);
        let before = self.tracks.get(&state.float_id).copied();
        if before.is_some_and(|b| state.counter <= b.counter) { self.stats.replays += 1; return None; } // un vieux message rejoué
        self.stats.reports += 1;
        let mut tried = before.map_or([false; 2], |b| b.tried);
        // deux points GPS et une couche connue : la dérive réelle, comparée à ce que la carte seule annonçait
        if let Some(Track { day, lon: lon0, lat: lat0, layer: Some(layer), .. }) = before {
            let dt = (now_day - day) * 86400.0;
            if dt > 600.0 && dt < 2.0 * 86400.0 {
                let speed = |lo: f32, la: f32| ((lo - lon0) * M_PER_DEG * lat0.to_radians().cos() / dt, (la - lat0) * M_PER_DEG / dt);
                let real = speed(lon, lat);
                let planned = self.ahead(state.float_id, layer, day, lon0, lat0, false).map_or((0.0, 0.0), |p| { let s = speed(p.0, p.1); let k = dt / self.config.hold_s as f32; (s.0 * k, s.1 * k) });
                self.seen.push(Seen { day: now_day, lon: (lon + lon0) / 2.0, lat: (lat + lat0) / 2.0, layer, du: real.0 - planned.0, dv: real.1 - planned.1, float_id: state.float_id });
                tried[layer] = true;
            }
        }
        let homing = state.battery_mwh < self.config.home_below_mwh || state.alarm != 0;
        let reachable = self.chart.coast_km(lon, lat) <= self.config.coverage_km && self.nearest_port_km(lon, lat) <= self.config.pickup_km;
        let recall = state.alarm != 0 || (homing && reachable);
        let score = |layer: usize| match self.ahead(state.float_id, layer, now_day, lon, lat, true) {
            None => f32::INFINITY,
            Some((lo, la)) if homing => self.nearest_port_km(lo, la),
            // en mission : rester dans la bande où le réseau porte, sans s'approcher du rivage
            Some((lo, la)) => { let c = self.chart.coast_km(lo, la); if c < 3.0 { 1000.0 - c } else { (c - 0.5 * self.config.coverage_km).abs() } }
        };
        // sans carte et sans voisin qui ait déjà goûté cette couche, il faut l'essayer une fois avant de comparer
        let known = |layer: usize| tried[layer] || (self.config.shared && self.seen.iter().rev().take(4000).any(|s| s.layer == layer && now_day - s.day < self.config.memory_days && km(lon, lat, s.lon, s.lat) < self.config.reach_km));
        let layer = if self.chart.blind() && !known(0) { 0 } else if self.chart.blind() && !known(1) { 1 } else if score(1) < score(0) { 1 } else { 0 };
        if recall { self.stats.recalls += 1; }
        self.tracks.insert(state.float_id, Track { counter: state.counter, day: now_day, lon, lat, layer: (!recall).then_some(layer), tried });
        if self.seen.len() > 200_000 { self.seen.drain(..100_000); }
        let mission = Mission { depth_m: self.config.depths_m[layer], hold_s: self.config.hold_s, listen_s_per_hour: self.config.listen_s_per_hour, recover: recall };
        let mut buf = [0u8; 32];
        let n = mission.encode(&mut buf)?;
        self.stats.bytes_out += n as u64;
        Some(buf[..n].to_vec())
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// Une mer d'essai : la carte annonce une eau immobile, la côte est au nord à 43,5°.
    struct Still;
    impl Chart for Still {
        fn current(&self, _: usize, _: f32, _: f32, _: f32, lat: f32) -> Option<(f32, f32)> { (lat < 43.5).then_some((0.0, 0.0)) }
        fn coast_km(&self, _: f32, lat: f32) -> f32 { (43.5 - lat).max(0.0) * 111.2 }
    }
    fn config() -> Config {
        Config { ports: vec![(6.0, 43.5)], pickup_km: 10.0, coverage_km: 30.0, depths_m: [3.0, 30.0], hold_s: 6 * 3600, listen_s_per_hour: 600, home_below_mwh: 90_000, shared: true, reach_km: 40.0, memory_days: 3.0 }
    }
    fn report(id: u32, counter: u32, lon: f32, lat: f32, battery_mwh: u32) -> Vec<u8> {
        let s = State { float_id: id, counter, time_s: 0, lat_e5: (lat * 1e5) as i32, lon_e5: (lon * 1e5) as i32, battery_mwh, alarm: 0, missed: 0 };
        let mut buf = [0u8; 64];
        let n = s.encode(&mut buf).unwrap();
        buf[..n].to_vec()
    }

    #[test]
    fn refuses_replays_and_garbage() {
        let mut s = Server::new(Still, config());
        assert!(s.handle(0.0, &report(1, 5, 6.0, 43.2, 180_000)).is_some());
        assert!(s.handle(0.1, &report(1, 5, 6.0, 43.2, 180_000)).is_none());
        assert!(s.handle(0.1, &[1, 2, 3]).is_none());
        assert_eq!((s.stats.reports, s.stats.replays, s.stats.malformed), (1, 1, 1));
    }

    #[test]
    fn recalls_a_tired_float_only_where_a_boat_can_reach_it() {
        let mut s = Server::new(Still, config());
        let far = Mission::decode(&s.handle(0.0, &report(1, 1, 6.0, 43.0, 50_000)).unwrap()).unwrap();
        assert!(!far.recover, "à 55 km du port, on ne le rappelle pas encore");
        let near = Mission::decode(&s.handle(0.3, &report(1, 2, 6.0, 43.45, 50_000)).unwrap()).unwrap();
        assert!(near.recover);
    }

    #[test]
    fn a_neighbour_s_drift_corrects_the_chart() {
        // le flotteur 1 dérive vers le sud à la surface alors que la carte annonçait une eau immobile
        let mut s = Server::new(Still, config());
        s.handle(0.0, &report(1, 1, 6.0, 43.30, 180_000));
        s.handle(0.25, &report(1, 2, 6.0, 43.26, 180_000));
        let layer0 = s.correction(2, 0, 0.3, 6.02, 43.28);
        assert!(layer0.1 < -0.1, "le voisin doit hériter d'un courant vers le sud : {layer0:?}");
        s.config.shared = false;
        assert_eq!(s.correction(2, 0, 0.3, 6.02, 43.28), (0.0, 0.0));
    }
}
