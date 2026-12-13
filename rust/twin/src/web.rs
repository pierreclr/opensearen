//! Porte d'entrée pour le navigateur (WebAssembly), sans aucune bibliothèque : des fonctions C toutes simples.
use crate::{Stage, Twin};
use float_core::pilot::Motor;
use float_core::{Mission, Phase};
use std::cell::RefCell;

thread_local! { static TWIN: RefCell<Twin> = RefCell::new(Twin::new(1)); }

#[no_mangle]
pub extern "C" fn twin_reset(seed: u32) { TWIN.with(|t| *t.borrow_mut() = Twin::new(seed)); }
#[no_mangle]
pub extern "C" fn twin_step(seconds: f32) { TWIN.with(|t| t.borrow_mut().step(seconds)); }
#[no_mangle]
pub extern "C" fn twin_order(depth_m: f32, hold_s: u32, listen_s_per_hour: u32, recover: u32) {
    TWIN.with(|t| t.borrow_mut().order = Mission { depth_m, hold_s, listen_s_per_hour: listen_s_per_hour.min(3600) as u16, recover: recover != 0 });
}
#[no_mangle]
pub extern "C" fn twin_set(what: u32, on: u32) { TWIN.with(|t| { let mut t = t.borrow_mut(); match what { 0 => t.network = on != 0, 1 => t.leak = on != 0, _ => {} } }); }
/// Une grandeur par numéro ; la page en tient la liste.
#[no_mangle]
pub extern "C" fn twin_get(what: u32) -> f32 {
    TWIN.with(|t| { let t = t.borrow(); match what {
        0 => t.time_s as f32, 1 => t.depth_m, 2 => t.speed_m_s, 3 => t.out_mm, 4 => t.battery_wh,
        5 => match t.ctl.phase { Phase::Surface => 0.0, Phase::Descending => 1.0, Phase::Holding { .. } => 2.0, Phase::Ascending => 3.0, Phase::Recovery => 4.0 },
        6 => match t.motor { Motor::In => -1.0, Motor::Stop => 0.0, Motor::Out => 1.0 }, 7 => t.x_m, 8 => t.y_m, 9 => t.motor_a,
        10 => if t.ctl.listening(t.time_s as u64) { 1.0 } else { 0.0 }, 11 => t.pilot.out_mm, 12 => t.ctl.mission.depth_m,
        13 => match t.stage { Stage::Diving => 0.0, Stage::RaisingMast => 1.0, Stage::Gps { .. } => 2.0, Stage::Modem { .. } => 3.0, Stage::Sending { .. } => 4.0 },
        14 => t.dives as f32, 15 => t.sent_bytes as f32, 16 => if t.ctl.alarm.is_some() { 1.0 } else { 0.0 }, 17 => t.motor_wh, 18 => t.pilot.speed_m_s, _ => f32::NAN } })
}
/// Le journal, en UTF-8 : adresse et longueur dans la mémoire du module ; `twin_log_clear` une fois lu.
#[no_mangle]
pub extern "C" fn twin_log_ptr() -> *const u8 { TWIN.with(|t| t.borrow().log.as_ptr()) }
#[no_mangle]
pub extern "C" fn twin_log_len() -> u32 { TWIN.with(|t| t.borrow().log.len() as u32) }
#[no_mangle]
pub extern "C" fn twin_log_clear() { TWIN.with(|t| t.borrow_mut().log.clear()); }
