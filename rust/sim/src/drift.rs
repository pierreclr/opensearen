//! Dérive d'un flotteur sur les courants réels, et la question du retour vers un point de collecte.
use crate::sea::{km, Sea, EARTH_M_PER_DEG};

pub const PORTS: [(&str, f32, f32); 16] = [
    ("Gênes", 8.93, 44.40), ("Savone", 8.48, 44.30), ("Imperia", 8.03, 43.88), ("Menton", 7.50, 43.77), ("Nice", 7.27, 43.69), ("Cannes", 7.02, 43.55),
    ("Saint-Tropez", 6.64, 43.27), ("Toulon", 5.93, 43.12), ("Marseille", 5.37, 43.30), ("Sète", 3.70, 43.40), ("Perpignan", 3.04, 42.70), ("cap de Creus", 3.32, 42.32),
    ("Calvi", 8.76, 42.57), ("Ajaccio", 8.74, 41.92), ("Bastia", 9.45, 42.70), ("Bonifacio", 9.16, 41.39),
];
pub const LAUNCHES: [(&str, f32, f32); 7] = [("Menton", 7.52, 43.73), ("Nice", 7.30, 43.64), ("Toulon", 5.95, 43.03), ("Marseille", 5.28, 43.20), ("Sète", 3.75, 43.33), ("Gênes", 8.90, 44.33), ("Calvi", 8.70, 42.63)];

#[derive(Clone, Copy, PartialEq)]
pub enum Policy {
    /// Toujours la même couche.
    Fixed(usize),
    /// Reste dans la bande côtière, sans chercher à rentrer.
    Coastal,
    /// Bande côtière, puis cap sur le point de collecte le plus proche à mi-piles.
    Home,
}

#[derive(Clone, Copy, PartialEq, Debug)]
pub enum End {
    Collected,
    Flat,
    Beached,
    Left,
}

pub struct Run {
    pub end: End,
    /// Durée en mer, en jours.
    #[allow(dead_code)]
    pub days: f32,
    pub final_km: f32,
    pub covered: f32,
}

pub struct Setup<'a> {
    pub sea: &'a Sea,
    pub points: &'a [(&'static str, f32, f32)],
    pub policy: Policy,
    pub mission_days: f32,
    pub pickup_km: f32,
    pub coverage_km: f32,
    pub dive_hours: f32,
    pub knowledge: Knowledge,
}

/// Ce que le serveur sait des courants au moment de choisir.
#[derive(Clone, Copy, PartialEq)]
pub enum Knowledge {
    /// Les courants exacts : un plafond, impossible en vrai.
    Perfect,
    /// Une carte vieille de quelques jours, supposée figée.
    Stale { lag_days: f32 },
    /// La même carte, corrigée à chaque remontée par la dérive que le flotteur vient de mesurer.
    Adapted { lag_days: f32 },
    /// Aucune carte : seulement la dernière dérive mesurée dans chaque couche.
    OwnDrift,
}

const DT_S: f32 = 900.0;

fn advance(lon: &mut f32, lat: &mut f32, u: f32, v: f32) {
    *lon += u * DT_S / (EARTH_M_PER_DEG * lat.to_radians().cos());
    *lat += v * DT_S / EARTH_M_PER_DEG;
}

/// Courant que le serveur croit trouver. Rien sur la terre ou hors de la carte (la côte, elle, est connue).
fn believed(s: &Setup, bias: &[(f32, f32); 2], layer: usize, now: f32, t_days: f32, lon: f32, lat: f32) -> Option<(f32, f32)> {
    let truth = s.sea.current(layer, now + t_days, lon, lat)?;
    let frozen = |lag: f32| s.sea.current(layer, (now - lag).max(0.0), lon, lat).unwrap_or((0.0, 0.0));
    Some(match s.knowledge {
        Knowledge::Perfect => truth,
        Knowledge::Stale { lag_days } => frozen(lag_days),
        Knowledge::Adapted { lag_days } => { let m = frozen(lag_days); (m.0 + bias[layer].0, m.1 + bias[layer].1) }
        Knowledge::OwnDrift => bias[layer],
    })
}

/// Où le serveur pense que le flotteur sera après une plongée dans cette couche.
fn ahead(s: &Setup, bias: &[(f32, f32); 2], layer: usize, now: f32, mut lon: f32, mut lat: f32) -> Option<(f32, f32)> {
    let mut t = 0.0;
    while t < s.dive_hours * 3600.0 {
        let (u, v) = believed(s, bias, layer, now, t / 86400.0, lon, lat)?;
        advance(&mut lon, &mut lat, u, v);
        t += DT_S;
    }
    Some((lon, lat))
}

fn nearest(points: &[(&'static str, f32, f32)], lon: f32, lat: f32) -> f32 {
    points.iter().map(|p| km(lon, lat, p.1, p.2)).fold(f32::INFINITY, f32::min)
}

pub fn run(s: &Setup, start: (f32, f32), start_day: f32) -> Run {
    let (mut lon, mut lat) = start;
    let (mut day, mut stuck, mut surfacings, mut contacts) = (start_day, 0.0f32, 0u32, 0u32);
    let mut bias = [(0.0f32, 0.0f32); 2];
    let mut tried = [false; 2];
    let finish = |end, day: f32, lon, lat, contacts: u32, surfacings: u32| Run { end, days: day - start_day, final_km: nearest(s.points, lon, lat), covered: contacts as f32 / surfacings.max(1) as f32 };
    loop {
        // En surface : contact si la côte est à portée, puis choix de la couche de la prochaine plongée
        let coast = s.sea.coast_km(lon, lat);
        let age = day - start_day;
        let homing = s.policy == Policy::Home && age >= s.mission_days / 2.0;
        surfacings += 1;
        if coast <= s.coverage_km {
            contacts += 1;
            if homing && nearest(s.points, lon, lat) <= s.pickup_km {
                return finish(End::Collected, day, lon, lat, contacts, surfacings);
            }
        }
        if age >= s.mission_days {
            return finish(End::Flat, day, lon, lat, contacts, surfacings);
        }
        // Le serveur essaie les deux couches sur ce qu'il croit savoir, et garde la meilleure pour l'objectif du moment
        let score = |layer: usize| -> f32 {
            match ahead(s, &bias, layer, day, lon, lat) {
                None => f32::INFINITY,
                Some((lo, la)) if homing => nearest(s.points, lo, la),
                Some((lo, la)) => {
                    let c = s.sea.coast_km(lo, la);
                    if c < 3.0 { 1000.0 - c } else { (c - 0.5 * s.coverage_km).abs() }
                }
            }
        };
        let layer = match s.policy {
            Policy::Fixed(l) => l,
            // Sans carte, il faut avoir goûté chaque couche une fois avant de comparer
            _ if s.knowledge == Knowledge::OwnDrift && !tried[1] => if tried[0] { 1 } else { 0 },
            _ => if score(1) < score(0) { 1 } else { 0 },
        };
        tried[layer] = true;
        let (lon0, lat0) = (lon, lat);
        let expected = ahead(s, &[(0.0, 0.0); 2], layer, day, lon, lat);
        let mut t = 0.0;
        while t < s.dive_hours * 3600.0 {
            match s.sea.current(layer, day, lon, lat) {
                Some((u, v)) => {
                    advance(&mut lon, &mut lat, u, v);
                    stuck = 0.0;
                }
                None if !s.sea.inside(lon, lat) => return finish(End::Left, day, lon, lat, contacts, surfacings),
                None => stuck += DT_S,
            }
            if !s.sea.inside(lon, lat) {
                return finish(End::Left, day, lon, lat, contacts, surfacings);
            }
            if stuck > 86400.0 {
                return finish(End::Beached, day, lon, lat, contacts, surfacings);
            }
            t += DT_S;
            day += DT_S / 86400.0;
        }
        // À la remontée, deux points GPS donnent la dérive réelle : l'écart avec la prévision corrige la carte pour la suite
        let to_speed = |lo1: f32, la1: f32| ((lo1 - lon0) * EARTH_M_PER_DEG * lat0.to_radians().cos() / t, (la1 - lat0) * EARTH_M_PER_DEG / t);
        let seen = to_speed(lon, lat);
        let planned = match (s.knowledge, expected) {
            (Knowledge::OwnDrift, _) | (_, None) => (0.0, 0.0),
            (_, Some((lo, la))) => to_speed(lo, la),
        };
        bias[layer] = (seen.0 - planned.0, seen.1 - planned.1);
    }
}
