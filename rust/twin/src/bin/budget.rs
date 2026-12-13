//! Bilan d'énergie sur plusieurs jours simulés, poste par poste : `cargo run --release -p float-twin --bin budget [jours]`.
//! Chaque ligne est une mission répétée ; le total dit combien de jours tiennent les piles.
use float_core::Mission;
use float_twin::Twin;

fn main() {
    let days: f32 = std::env::args().nth(1).and_then(|a| a.parse().ok()).unwrap_or(5.0);
    println!("Sur {days} jours simulés, en Wh par jour. Autonomie pour 18 piles D : hypothèse prudente (190 Wh) et fiche du fabricant (300 Wh).\n");
    println!("{:44} {:>7} {:>7} {:>7} {:>7} {:>7} {:>7} {:>9} {:>9} {:>7}", "mission répétée", "veille", "écoute", "GPS", "modem", "vérin", "total", "plongées", "prudent", "fiche");
    for (name, depth_m, hold_h, listen_min) in [("15 m, 6 h, écoute 10 min par heure", 15.0, 6.0, 10), ("15 m, 6 h, écoute continue", 15.0, 6.0, 60), ("25 m, 6 h, écoute 10 min par heure", 25.0, 6.0, 10),
                                               ("15 m, 1 h, écoute 10 min par heure", 15.0, 1.0, 10), ("15 m, 12 h, écoute 10 min par heure", 15.0, 12.0, 10), ("15 m, 6 h, sans écoute", 15.0, 6.0, 0)] {
        let mut t = Twin::new(11);
        t.order = Mission { depth_m, hold_s: (hold_h * 3600.0) as u32, listen_s_per_hour: listen_min * 60, recover: false };
        t.step(days * 86400.0);
        let d = |wh: f32| wh / days;
        let total = d(t.used_wh.iter().sum::<f32>() + t.motor_wh);
        println!("{:44} {:7.2} {:7.2} {:7.2} {:7.2} {:7.2} {:7.2} {:9.1} {:7.0} j {:5.0} j", name, d(t.used_wh[0]), d(t.used_wh[1]), d(t.used_wh[2]), d(t.used_wh[3]), d(t.motor_wh), total, t.dives as f32 / days, 180.0 / total, 290.0 / total);
    }
    println!("\nAutonomie : 10 Wh de réserve déduits. 300 Wh : 14,3 Ah par pile jusqu'à 1,0 V (fiche Varta 4020, sous 10 ohms) à 1,2 V en moyenne, moins 3 %.");
    println!("Veille : 1 mA du régulateur sous 21 V, plus la carte. Écoute, modem, GPS et courant du vérin : estimations, pas des mesures.");
}
