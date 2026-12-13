//! Serveur d'essai, sans aucune bibliothèque : `cargo run -p float-server [port]`.
//! Un flotteur fait `POST /v1/report` avec son message d'état dans le corps ; la réponse est sa prochaine mission, dans le même format compact.
//! Pour le développement seulement : ni chiffrement, ni signature, et aucune carte des courants (il apprend tout des dérives mesurées).
use float_server::{Chart, Config, Server};
use std::io::{Read, Write};
use std::net::TcpListener;
use std::time::{SystemTime, UNIX_EPOCH};

/// Aucune carte : ni courants, ni trait de côte.
struct Nothing;
impl Chart for Nothing {
    fn current(&self, _: usize, _: f32, _: f32, _: f32, _: f32) -> Option<(f32, f32)> { Some((0.0, 0.0)) }
    fn coast_km(&self, _: f32, _: f32) -> f32 { 0.0 }
    fn blind(&self) -> bool { true }
}

fn main() -> std::io::Result<()> {
    let port = std::env::args().nth(1).unwrap_or_else(|| "8787".into());
    let config = Config { ports: vec![], pickup_km: 10.0, coverage_km: 30.0, depths_m: [3.0, 30.0], hold_s: 6 * 3600, listen_s_per_hour: 600, home_below_mwh: 60_000, shared: true, reach_km: 40.0, memory_days: 3.0 };
    let mut server = Server::new(Nothing, config);
    let listener = TcpListener::bind(format!("127.0.0.1:{port}"))?;
    println!("float-server écoute sur http://127.0.0.1:{port}/v1/report (développement seulement)");
    for stream in listener.incoming() {
        let mut stream = stream?;
        stream.set_read_timeout(Some(std::time::Duration::from_secs(5)))?;
        let mut buf = Vec::new();
        let mut chunk = [0u8; 1024];
        // en-têtes, puis le corps annoncé par Content-Length (256 octets au plus : un état en fait moins de 40)
        let (head_end, length) = loop {
            let n = stream.read(&mut chunk).unwrap_or(0);
            if n == 0 { break (0, 0); }
            buf.extend_from_slice(&chunk[..n]);
            if let Some(i) = buf.windows(4).position(|w| w == b"\r\n\r\n") {
                let head = String::from_utf8_lossy(&buf[..i]).to_ascii_lowercase();
                let length = head.lines().find_map(|l| l.strip_prefix("content-length:")).and_then(|v| v.trim().parse::<usize>().ok()).unwrap_or(0);
                break (i + 4, length);
            }
            if buf.len() > 8192 { break (0, 0); }
        };
        let ok = head_end > 0 && length <= 256 && buf.starts_with(b"POST /v1/report ");
        while ok && buf.len() < head_end + length { let n = stream.read(&mut chunk).unwrap_or(0); if n == 0 { break; } buf.extend_from_slice(&chunk[..n]); }
        let day = SystemTime::now().duration_since(UNIX_EPOCH).map_or(0.0, |d| (d.as_secs() % (86400 * 4000)) as f32 / 86400.0);
        let reply = if ok && buf.len() >= head_end + length { server.handle(day, &buf[head_end..head_end + length]) } else { None };
        match reply {
            Some(body) => { write!(stream, "HTTP/1.1 200 OK\r\nContent-Type: application/cbor\r\nContent-Length: {}\r\nConnection: close\r\n\r\n", body.len())?; stream.write_all(&body)?; }
            None => write!(stream, "HTTP/1.1 400 Bad Request\r\nContent-Length: 0\r\nConnection: close\r\n\r\n")?,
        }
        println!("{} rapports reçus, {} refusés", server.stats.reports, server.stats.replays + server.stats.malformed);
    }
    Ok(())
}
