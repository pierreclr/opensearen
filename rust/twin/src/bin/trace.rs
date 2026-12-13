//! Trace d'une plongée du jumeau simulé : `cargo run -p float-twin --bin trace [secondes] [pas]`.
use float_twin::Twin;

fn main() {
    let args: Vec<f32> = std::env::args().skip(1).filter_map(|a| a.parse().ok()).collect();
    let (total, every) = (args.first().copied().unwrap_or(3600.0), args.get(1).copied().unwrap_or(30.0));
    let mut t = Twin::new(7);
    println!("  temps  profondeur  vitesse  tube sorti  moteur  piles");
    let mut at = 0.0;
    while at < total {
        t.step(every);
        at += every;
        println!("{:6.0} s  {:7.2} m  {:+.3} m/s  {:6.1} mm  {:>5}  {:.3} Wh", t.time_s, t.depth_m, t.speed_m_s, t.out_mm, format!("{:?}", t.motor), t.battery_wh);
    }
    println!("\n{}", t.log);
    println!("énergie du vérin : {:.3} Wh ; octets envoyés : {}", t.motor_wh, t.sent_bytes);
}
