//! Monde virtuel minimal autour de la vraie logique du flotteur : une colonne d'eau, des piles, un réseau, un serveur.
//! Sert à vérifier le comportement et l'autonomie sur des scénarios. Les courants et la dérive viendront ensuite.
mod drift;
mod fleet;
mod nc;
mod sea;

use float_core::{Alarm, Command, Controller, Energy, Limits, Mission, Phase, Sensors};

const DT_S: u64 = 10;
const SPEED_M_S: f32 = 0.1; // vitesse verticale supposée
const BATTERY_WH: f32 = 190.0; // énergie utile de 18 piles D (estimée)
const UPLINK_BPS: f32 = 100e3;
const SURFACE_OVERHEAD_S: f32 = 60.0; // point GPS et accroche du réseau
const BYTES_PER_HOUR_LISTENED: f32 = 10.6e6 / 4.0; // ce qu'une heure d'écoute donne à envoyer (20 extraits par jour à 10 min par heure)

struct Scenario {
    name: &'static str,
    order: Mission,
    network_until_day: f32,
    leak_day: f32,
}

struct Outcome {
    days: f32,
    dives: u32,
    sent_mb: f32,
    backlog_mb: f32,
    refused: u32,
    end: &'static str,
}

fn run(s: &Scenario) -> Outcome {
    let energy = Energy::ESTIMATE;
    let fallback = Mission { depth_m: 15.0, hold_s: 6 * 3600, listen_s_per_hour: 300, recover: false };
    let limits = Limits { max_depth_m: 30.0, max_hold_s: 24 * 3600, reserve_wh: 10.0 };
    let mut c = Controller::new(fallback, limits, energy);
    let (mut t, mut depth, mut battery) = (0u64, 0.0f32, BATTERY_WH);
    let (mut dives, mut sent, mut backlog, mut refused) = (0u32, 0.0f32, 0.0f32, 0u32);
    let day = |t: u64| t as f32 / 86400.0;
    loop {
        let leak = day(t) >= s.leak_day;
        let sensors = Sensors { time_s: t, depth_m: depth, battery_wh: battery, leak, actuator_stalled: false };
        if c.phase == Phase::Surface {
            // En surface : point GPS, envoi de ce qui attend si le réseau répond, réception de la mission, départ
            let network = day(t) < s.network_until_day;
            let mut airtime = 0.0;
            if network {
                airtime = backlog * 8.0 / UPLINK_BPS;
                sent += backlog;
                backlog = 0.0;
            }
            battery -= (airtime * energy.modem_w + SURFACE_OVERHEAD_S * energy.gps_w) / 3600.0;
            if c.exchange(network.then_some(s.order), battery).is_err() {
                refused += 1;
            }
            c.dive(&sensors);
            if c.phase == Phase::Descending {
                dives += 1;
                battery -= energy.dive_wh;
            }
        }
        let command = c.step(&sensors);
        depth = match command {
            Command::Sink => depth + SPEED_M_S * DT_S as f32,
            Command::Rise => (depth - SPEED_M_S * DT_S as f32).max(0.0),
            Command::Hold => depth,
        };
        let listening = c.listening(t);
        battery -= (energy.sleep_w + if listening { energy.listen_w } else { 0.0 }) * DT_S as f32 / 3600.0;
        if listening {
            backlog += BYTES_PER_HOUR_LISTENED * DT_S as f32 / 3600.0;
        }
        t += DT_S;
        if c.phase == Phase::Recovery && depth <= 0.0 {
            let end = match c.alarm {
                Some(Alarm::Leak) => "fuite : remonté, attend un bateau",
                Some(Alarm::ActuatorStalled) => "vérin bloqué : remonté",
                Some(Alarm::LowBattery) => "piles basses : en surface, attend un bateau",
                None => "ordre de repêchage",
            };
            return Outcome { days: day(t), dives, sent_mb: sent / 1e6, backlog_mb: backlog / 1e6, refused, end };
        }
        if day(t) > 400.0 {
            return Outcome { days: day(t), dives, sent_mb: sent / 1e6, backlog_mb: backlog / 1e6, refused, end: "toujours en mission après 400 jours" };
        }
    }
}

/// Dérive sur les courants réels : `float-sim drift surface.nc fond.nc`
fn drift_report(paths: &[String]) -> Result<(), String> {
    use drift::{run, End, Knowledge, Policy, Setup, LAUNCHES, PORTS};
    let sea = sea::Sea::load(&paths.iter().map(String::as_str).collect::<Vec<_>>())?;
    println!("Grille : {} x {} mailles, {} jours, de {:.2} à {:.2} °E et de {:.2} à {:.2} °N\n", sea.lon.len(), sea.lat.len(), sea.days, sea.lon[0], sea.lon[sea.lon.len() - 1], sea.lat[0], sea.lat[sea.lat.len() - 1]);

    // Ce que les deux couches ont de différent : c'est toute la prise du flotteur sur sa route
    let (mut n, mut s0, mut s1, mut diff, mut opposed) = (0u32, 0.0f32, 0.0f32, 0.0f32, 0u32);
    for day in (0..sea.days).step_by(5) {
        for j in (0..sea.lat.len() - 1).step_by(3) {
            for i in (0..sea.lon.len() - 1).step_by(3) {
                let (lon, lat) = (sea.lon[i], sea.lat[j]);
                if let (Some(a), Some(b)) = (sea.current(0, day as f32, lon, lat), sea.current(1, day as f32, lon, lat)) {
                    n += 1;
                    s0 += a.0.hypot(a.1);
                    s1 += b.0.hypot(b.1);
                    diff += (a.0 - b.0).hypot(a.1 - b.1);
                    opposed += (a.0 * b.0 + a.1 * b.1 < 0.0) as u32;
                }
            }
        }
    }
    let n = n as f32;
    println!("Vitesse moyenne du courant : {:.1} cm/s à 1 m, {:.1} cm/s à 30 m", 100.0 * s0 / n, 100.0 * s1 / n);
    println!("Écart moyen entre les deux couches : {:.1} cm/s, soit {:.1} km par jour de marge de manœuvre", 100.0 * diff / n, diff / n * 86.4);
    println!("Les deux couches vont en sens contraires dans {:.0} % des cas\n", 100.0 * opposed as f32 / n);

    let mission = 82.0;
    let starts: Vec<f32> = (0..).map(|k| k as f32 * 15.0).take_while(|d| d + mission < sea.days as f32 - 1.0).collect();
    let five: Vec<_> = PORTS.iter().copied().filter(|p| ["Gênes", "Nice", "Toulon", "Marseille", "Sète"].contains(&p.0)).collect();
    let perfect = Knowledge::Perfect;
    let cases: [(&str, Policy, &[(&str, f32, f32)], f32, Knowledge); 12] = [
        ("toujours à 1 m", Policy::Fixed(0), &PORTS, 10.0, perfect),
        ("toujours à 30 m", Policy::Fixed(1), &PORTS, 10.0, perfect),
        ("bande côtière, 5 points, bateau à 10 km", Policy::Coastal, &five, 10.0, perfect),
        ("retour au port, 5 points, bateau à 10 km", Policy::Home, &five, 10.0, perfect),
        ("bande côtière, 16 ports, bateau à 10 km", Policy::Coastal, &PORTS, 10.0, perfect),
        ("retour au port, 16 ports, bateau à 10 km", Policy::Home, &PORTS, 10.0, perfect),
        ("bande côtière, 16 ports, bateau à 30 km", Policy::Coastal, &PORTS, 30.0, perfect),
        ("retour au port, 16 ports, bateau à 30 km", Policy::Home, &PORTS, 30.0, perfect),
        ("  … carte vieille de 3 jours", Policy::Home, &PORTS, 30.0, Knowledge::Stale { lag_days: 3.0 }),
        ("  … carte de 3 jours, corrigée par la dérive", Policy::Home, &PORTS, 30.0, Knowledge::Adapted { lag_days: 3.0 }),
        ("  … carte vieille de 10 jours, corrigée", Policy::Home, &PORTS, 30.0, Knowledge::Adapted { lag_days: 10.0 }),
        ("  … aucune carte, dérive mesurée seule", Policy::Home, &PORTS, 30.0, Knowledge::OwnDrift),
    ];
    println!("{} mises à l'eau par cas ({} ports de départ, une date tous les 15 jours), missions de {mission:.0} jours\n", LAUNCHES.len() * starts.len(), LAUNCHES.len());
    println!("{:46}{:>10}{:>9}{:>9}{:>9}{:>13}{:>12}", "cas", "au port", "en mer", "échoués", "sortis", "sous réseau", "fin à");
    for (name, policy, points, pickup_km, knowledge) in cases {
        let setup = Setup { sea: &sea, points, policy, mission_days: mission, pickup_km, coverage_km: 15.0, dive_hours: 6.0, knowledge };
        let runs: Vec<_> = LAUNCHES.iter().flat_map(|l| starts.iter().map(|&d| run(&setup, (l.1, l.2), d)).collect::<Vec<_>>()).collect();
        let count = |e: End| runs.iter().filter(|r| r.end == e).count();
        // « au port » : pour les cas sans retour, un flotteur en fin de piles qui se trouve par hasard à portée d'un point de collecte
        let lucky = runs.iter().filter(|r| r.end == End::Flat && r.final_km <= pickup_km).count();
        let mut km: Vec<f32> = runs.iter().map(|r| r.final_km).collect();
        km.sort_by(f32::total_cmp);
        let covered = runs.iter().map(|r| r.covered).sum::<f32>() / runs.len() as f32;
        let pct = |c: usize| format!("{:.0} %", 100.0 * c as f32 / runs.len() as f32);
        println!("{:46}{:>10}{:>9}{:>9}{:>9}{:>13}{:>9.0} km", name, pct(count(End::Collected) + lucky), pct(count(End::Flat) - lucky), pct(count(End::Beached)), pct(count(End::Left)), format!("{:.0} %", 100.0 * covered), km[km.len() / 2]);
    }
    Ok(())
}

/// Une flotte sur les courants réels, avec le vrai serveur : `float-sim fleet surface.nc fond.nc [flotteurs...]`
fn fleet_report(args: &[String]) -> Result<(), String> {
    use fleet::{run, Knows};
    if args.len() < 2 { return Err("usage : float-sim fleet surface.nc 30m.nc [nombre de flotteurs...]".into()); }
    let sea = sea::Sea::load(&[args[0].as_str(), args[1].as_str()])?;
    let sizes: Vec<u32> = if args.len() > 2 { args[2..].iter().filter_map(|a| a.parse().ok()).collect() } else { vec![10, 100, 400] };
    println!("Flotte sur les courants réels, pilotée par le serveur. Bateaux de collecte prêts à sortir à 30 km de 16 ports ; piles : 190 Wh.");
    println!("Le flotteur rentre à mi-piles. « en mer » : piles vides sans avoir été repêché.\n");
    println!("{:>9}  {:44} {:>8} {:>8} {:>8} {:>8} {:>7} {:>8} {:>10}", "flotteurs", "ce que le serveur sait", "repêchés", "échoués", "sortis", "en mer", "jours", "réseau", "octets/j");
    for &n in &sizes {
        for (name, knows, shared) in [("rien, chaque flotteur apprend seul", Knows::Nothing, false), ("rien, les dérives sont partagées", Knows::Nothing, true),
                                      ("carte vieille de 3 jours, chacun seul", Knows::Stale { lag_days: 3.0 }, false), ("carte vieille de 3 jours, dérives partagées", Knows::Stale { lag_days: 3.0 }, true),
                                      ("les courants exacts (plafond impossible)", Knows::Truth, false)] {
            let o = run(&sea, n, knows, shared, 30.0, 40.0);
            let pct = |x: u32| format!("{:.0} %", 100.0 * x as f32 / o.floats as f32);
            println!("{:>9}  {:44} {:>8} {:>8} {:>8} {:>8} {:>7.0} {:>8} {:>10.0}", n, name, pct(o.collected), pct(o.beached), pct(o.left), pct(o.flat), o.days, format!("{:.0} %", o.contact * 100.0), o.bytes as f32 / (o.days * o.floats as f32).max(1.0));
        }
        println!();
    }
    // jusqu'où la dérive d'un flotteur renseigne-t-elle ses voisins ?
    let n = *sizes.last().unwrap_or(&400);
    println!("Portée du partage, pour {n} flotteurs sans carte :");
    for reach in [5.0, 10.0, 20.0, 40.0, 80.0] {
        let o = run(&sea, n, Knows::Nothing, true, 30.0, reach);
        println!("  dérives partagées jusqu'à {:>2.0} km : {:.0} % repêchés, {:.0} % échoués", reach, 100.0 * o.collected as f32 / n as f32, 100.0 * o.beached as f32 / n as f32);
    }
    Ok(())
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    if args.get(1).map(String::as_str) == Some("fleet") {
        if let Err(e) = fleet_report(&args[2..]) {
            eprintln!("{e}");
            std::process::exit(1);
        }
        return;
    }
    if args.get(1).map(String::as_str) == Some("drift") {
        if let Err(e) = drift_report(&args[2..]) {
            eprintln!("Erreur : {e}");
            std::process::exit(1);
        }
        return;
    }
    let never = f32::INFINITY;
    let tranche = Mission { depth_m: 30.0, hold_s: 6 * 3600, listen_s_per_hour: 600, recover: false };
    let scenarios = [
        Scenario { name: "écoute 10 min par heure", order: tranche, network_until_day: never, leak_day: never },
        Scenario { name: "écoute en continu", order: Mission { listen_s_per_hour: 3600, ..tranche }, network_until_day: never, leak_day: never },
        Scenario { name: "plus de réseau après le jour 10", order: tranche, network_until_day: 10.0, leak_day: never },
        Scenario { name: "fuite au jour 3", order: tranche, network_until_day: never, leak_day: 3.0 },
        Scenario { name: "le serveur ordonne 80 m", order: Mission { depth_m: 80.0, ..tranche }, network_until_day: never, leak_day: never },
    ];
    println!("{:34}{:>8}{:>10}{:>12}{:>14}{:>9}  fin", "scénario", "jours", "plongées", "envoyé", "resté à bord", "refus");
    for s in &scenarios {
        let o = run(s);
        println!("{:34}{:>8.1}{:>10}{:>9.0} Mo{:>11.0} Mo{:>9}  {}", s.name, o.days, o.dives, o.sent_mb, o.backlog_mb, o.refused, o.end);
    }
}
