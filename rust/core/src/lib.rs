//! Logique de décision du flotteur. Ce code ne dépend de rien : il tourne tel quel sur la carte et dans le simulateur.
#![cfg_attr(not(test), no_std)]

pub mod pilot;
pub mod wire;

/// Modèle d'énergie partagé par le flotteur, le planificateur et le simulateur. Estimations, à remplacer par des mesures.
#[derive(Clone, Copy, Debug)]
pub struct Energy {
    pub sleep_w: f32,
    pub listen_w: f32,
    pub modem_w: f32,
    pub gps_w: f32,
    pub dive_wh: f32,
}

impl Energy {
    pub const ESTIMATE: Energy = Energy { sleep_w: 0.002, listen_w: 0.30, modem_w: 0.8, gps_w: 0.15, dive_wh: 0.2 };

    /// Énergie d'une mission complète, en Wh.
    pub fn mission_wh(&self, m: &Mission) -> f32 {
        let listen = m.listen_s_per_hour.min(3600) as f32 / 3600.0;
        self.dive_wh + m.hold_s as f32 / 3600.0 * (self.sleep_w + self.listen_w * listen)
    }
}

/// Ce que le réseau demande pour la prochaine plongée.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Mission {
    pub depth_m: f32,
    pub hold_s: u32,
    pub listen_s_per_hour: u16,
    /// Rester en surface et attendre un bateau.
    pub recover: bool,
}

/// Bornes que le flotteur applique lui-même, quel que soit l'ordre reçu.
#[derive(Clone, Copy, Debug)]
pub struct Limits {
    pub max_depth_m: f32,
    pub max_hold_s: u32,
    /// Énergie gardée pour rester joignable en surface jusqu'au repêchage.
    pub reserve_wh: f32,
}

#[derive(Clone, Copy, Debug)]
pub struct Sensors {
    pub time_s: u64,
    pub depth_m: f32,
    pub battery_wh: f32,
    pub leak: bool,
    pub actuator_stalled: bool,
}

#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Phase {
    Surface,
    Descending,
    Holding { until_s: u64 },
    Ascending,
    /// En surface pour de bon : alerte, piles basses ou ordre de repêchage.
    Recovery,
}

/// Ordre donné au vérin.
#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Command {
    Sink,
    Hold,
    Rise,
}

#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Reject {
    TooDeep,
    TooLong,
    NotEnoughEnergy,
}

#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Alarm {
    Leak,
    ActuatorStalled,
    LowBattery,
}

pub struct Controller {
    pub phase: Phase,
    pub mission: Mission,
    pub fallback: Mission,
    pub limits: Limits,
    pub energy: Energy,
    pub alarm: Option<Alarm>,
    /// Remontées consécutives sans réponse du serveur.
    pub missed: u32,
}

const BAND_M: f32 = 1.0;

impl Controller {
    pub fn new(fallback: Mission, limits: Limits, energy: Energy) -> Self {
        Controller { phase: Phase::Surface, mission: fallback, fallback, limits, energy, alarm: None, missed: 0 }
    }

    /// Un ordre n'est accepté que s'il respecte les bornes du flotteur et ce que ses piles permettent.
    pub fn check(&self, m: &Mission, battery_wh: f32) -> Result<(), Reject> {
        if m.recover {
            return Ok(());
        }
        if m.depth_m > self.limits.max_depth_m {
            return Err(Reject::TooDeep);
        }
        if m.hold_s > self.limits.max_hold_s {
            return Err(Reject::TooLong);
        }
        if self.energy.mission_wh(m) > battery_wh - self.limits.reserve_wh {
            return Err(Reject::NotEnoughEnergy);
        }
        Ok(())
    }

    /// Échange en surface : `order` est la réponse du serveur, ou rien s'il n'y a pas de réseau.
    /// Sans réponse, ou si l'ordre est refusé, le flotteur applique son programme par défaut.
    pub fn exchange(&mut self, order: Option<Mission>, battery_wh: f32) -> Result<(), Reject> {
        let verdict = match order {
            Some(m) => {
                self.missed = 0;
                self.check(&m, battery_wh).map(|_| m)
            }
            None => {
                self.missed += 1;
                Ok(self.fallback)
            }
        };
        self.mission = match verdict {
            Ok(m) => m,
            Err(_) => self.fallback,
        };
        verdict.map(|_| ())
    }

    /// Départ en plongée, depuis la surface. Refusé si le programme par défaut lui-même ne passe plus.
    pub fn dive(&mut self, s: &Sensors) {
        if self.phase != Phase::Surface {
            return;
        }
        if self.mission.recover {
            self.phase = Phase::Recovery;
        } else if self.check(&self.mission, s.battery_wh).is_err() {
            self.alarm = Some(Alarm::LowBattery);
            self.phase = Phase::Recovery;
        } else {
            self.phase = Phase::Descending;
        }
    }

    /// Un pas de décision. Les alertes du flotteur passent avant tout ordre.
    pub fn step(&mut self, s: &Sensors) -> Command {
        if self.phase == Phase::Recovery {
            return Command::Rise;
        }
        let alarm = if s.leak {
            Some(Alarm::Leak)
        } else if s.actuator_stalled {
            Some(Alarm::ActuatorStalled)
        } else if s.battery_wh <= self.limits.reserve_wh {
            Some(Alarm::LowBattery)
        } else {
            None
        };
        if alarm.is_some() {
            self.alarm = alarm;
            self.phase = Phase::Recovery;
            return Command::Rise;
        }
        match self.phase {
            Phase::Surface => Command::Rise,
            Phase::Descending => {
                if s.depth_m >= self.mission.depth_m - BAND_M {
                    self.phase = Phase::Holding { until_s: s.time_s + self.mission.hold_s as u64 };
                    Command::Hold
                } else {
                    Command::Sink
                }
            }
            Phase::Holding { until_s } => {
                if s.time_s >= until_s {
                    self.phase = Phase::Ascending;
                    Command::Rise
                } else if s.depth_m > self.mission.depth_m + BAND_M {
                    Command::Rise
                } else if s.depth_m < self.mission.depth_m - BAND_M {
                    Command::Sink
                } else {
                    Command::Hold
                }
            }
            Phase::Ascending => {
                if s.depth_m <= 0.3 {
                    self.phase = Phase::Surface;
                }
                Command::Rise
            }
            Phase::Recovery => Command::Rise,
        }
    }

    /// Écoute par tranches : les premières secondes de chaque heure, en palier seulement (vérin à l'arrêt).
    pub fn listening(&self, time_s: u64) -> bool {
        matches!(self.phase, Phase::Holding { .. }) && (time_s % 3600) < self.mission.listen_s_per_hour as u64
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    const FALLBACK: Mission = Mission { depth_m: 15.0, hold_s: 3 * 3600, listen_s_per_hour: 300, recover: false };
    const LIMITS: Limits = Limits { max_depth_m: 30.0, max_hold_s: 24 * 3600, reserve_wh: 10.0 };

    fn sensors(time_s: u64, depth_m: f32) -> Sensors {
        Sensors { time_s, depth_m, battery_wh: 150.0, leak: false, actuator_stalled: false }
    }

    #[test]
    fn refuses_an_order_beyond_its_depth_limit() {
        let mut c = Controller::new(FALLBACK, LIMITS, Energy::ESTIMATE);
        let order = Mission { depth_m: 80.0, ..FALLBACK };
        assert_eq!(c.exchange(Some(order), 150.0), Err(Reject::TooDeep));
        assert_eq!(c.mission, FALLBACK);
    }

    #[test]
    fn refuses_a_mission_its_cells_cannot_pay() {
        let mut c = Controller::new(FALLBACK, LIMITS, Energy::ESTIMATE);
        let order = Mission { depth_m: 20.0, hold_s: 20 * 3600, listen_s_per_hour: 3600, recover: false };
        assert_eq!(c.exchange(Some(order), 12.0), Err(Reject::NotEnoughEnergy));
    }

    #[test]
    fn falls_back_without_network() {
        let mut c = Controller::new(FALLBACK, LIMITS, Energy::ESTIMATE);
        c.exchange(Some(Mission { depth_m: 25.0, ..FALLBACK }), 150.0).unwrap();
        c.exchange(None, 150.0).unwrap();
        assert_eq!((c.mission, c.missed), (FALLBACK, 1));
    }

    #[test]
    fn a_leak_overrides_the_mission() {
        let mut c = Controller::new(FALLBACK, LIMITS, Energy::ESTIMATE);
        c.dive(&sensors(0, 0.0));
        assert_eq!(c.step(&sensors(10, 3.0)), Command::Sink);
        let wet = Sensors { leak: true, ..sensors(20, 5.0) };
        assert_eq!(c.step(&wet), Command::Rise);
        assert_eq!((c.phase, c.alarm), (Phase::Recovery, Some(Alarm::Leak)));
        assert_eq!(c.step(&sensors(30, 4.0)), Command::Rise);
    }

    #[test]
    fn runs_a_full_cycle() {
        let mut c = Controller::new(FALLBACK, LIMITS, Energy::ESTIMATE);
        c.dive(&sensors(0, 0.0));
        assert_eq!(c.step(&sensors(100, 14.5)), Command::Hold);
        assert!(c.listening(3600 + 10) && !c.listening(3600 + 400));
        assert_eq!(c.step(&sensors(100 + 3 * 3600, 15.0)), Command::Rise);
        c.step(&sensors(100 + 3 * 3600 + 200, 0.1));
        assert_eq!(c.phase, Phase::Surface);
    }

    #[test]
    fn keeps_a_reserve_to_stay_reachable() {
        let mut c = Controller::new(FALLBACK, LIMITS, Energy::ESTIMATE);
        c.dive(&Sensors { battery_wh: 10.1, ..sensors(0, 0.0) });
        assert_eq!((c.phase, c.alarm), (Phase::Recovery, Some(Alarm::LowBattery)));
    }
}
