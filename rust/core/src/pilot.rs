//! Pilotage du tube plongeur : amène le flotteur à une profondeur et l'y tient, ou le ramène en surface.
//! Le flotteur n'a qu'un capteur pour se guider : la pression, donc la profondeur. Sa vitesse verticale s'en déduit.
//! Règle : calculer où le tube devrait être (d'après l'écart de profondeur et la vitesse), et ne faire tourner le vérin
//! que si le tube en est loin. Moins le vérin tourne, plus les piles durent.
//! À appeler plusieurs fois par seconde pendant les manœuvres : le vérin avance de 6 mm par seconde, et l'équilibre
//! se joue au millimètre. Avec un pas d'une seconde, le flotteur corrige trop fort et gaspille dix fois plus d'énergie.

#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Motor {
    /// Rentrer le tube : moins de volume, le flotteur coule.
    In,
    Stop,
    /// Sortir le tube : plus de volume, le flotteur monte.
    Out,
}

/// Course du vérin, en millimètres.
pub const STROKE_MM: f32 = 200.0;
/// Vitesse du vérin supposée pour estimer la position du tube entre deux butées (à mesurer pièce en main).
pub const RATE_MM_S: f32 = 6.0;
/// Écart toléré entre la position voulue du tube et sa position estimée, avant de toucher au vérin.
const BAND_MM: f32 = 2.5;
/// Durée de lissage de la vitesse mesurée, en secondes.
const SMOOTH_S: f32 = 4.0;
/// Millimètres de tube par mètre d'écart de profondeur, plafonnés : loin du but, le flotteur avance à vitesse régulière.
const PER_M: f32 = 15.0;
const MAX_MM: f32 = 60.0;
/// Millimètres de tube par mètre par seconde de vitesse : c'est ce qui freine à l'approche.
const PER_M_S: f32 = 600.0;
/// Rattrapage lent de l'équilibre (la coque rétrécit avec la pression, l'eau change de densité).
const TRIM_MM_PER_M_S: f32 = 0.2;
/// Sous cette profondeur le flotteur est considéré en surface.
const SURFACE_M: f32 = 0.5;

fn clamp(x: f32, low: f32, high: f32) -> f32 {
    if x < low { low } else if x > high { high } else { x }
}

pub struct Pilot {
    /// Position estimée du tube, en millimètres sortis. Recalée à chaque butée.
    pub out_mm: f32,
    /// Position du tube où le flotteur ne monte ni ne descend. Valeur de départ tirée des plans, puis apprise.
    pub neutral_mm: f32,
    /// Vitesse verticale estimée, positive vers le bas.
    pub speed_m_s: f32,
    last_depth_m: Option<f32>,
    last: Motor,
}

impl Pilot {
    pub fn new() -> Self {
        Pilot { out_mm: STROKE_MM, neutral_mm: 75.0, speed_m_s: 0.0, last_depth_m: None, last: Motor::Stop }
    }

    /// Un pas de pilotage. `target_m` : la profondeur à tenir, ou `None` pour remonter et rester en surface.
    /// `at_out` et `at_in` : les fins de course du vérin.
    pub fn step(&mut self, target_m: Option<f32>, depth_m: f32, dt_s: f32, at_out: bool, at_in: bool) -> Motor {
        // où en est le tube : on compte le temps de marche, et les butées remettent le compte d'aplomb
        match self.last {
            Motor::Out => self.out_mm += RATE_MM_S * dt_s,
            Motor::In => self.out_mm -= RATE_MM_S * dt_s,
            Motor::Stop => {}
        }
        self.out_mm = clamp(self.out_mm, 0.0, STROKE_MM);
        if at_out { self.out_mm = STROKE_MM; }
        if at_in { self.out_mm = 0.0; }
        // vitesse verticale, lissée : le capteur de pression a du bruit
        if let Some(last) = self.last_depth_m {
            let k = dt_s / (SMOOTH_S + dt_s);
            self.speed_m_s += k * ((depth_m - last) / dt_s - self.speed_m_s);
        }
        self.last_depth_m = Some(depth_m);

        let wanted_mm = match target_m {
            // remonter : tube sorti à fond, et il y reste pour dégager le mât
            None => {
                // on ne se fie pas à l'estimation : on pousse jusqu'à la butée
                self.last = if at_out { Motor::Stop } else { Motor::Out };
                return self.last;
            }
            Some(target) => {
                let error_m = target - depth_m; // positif : il faut descendre, donc rentrer le tube
                let slow = if self.speed_m_s < 0.0 { -self.speed_m_s } else { self.speed_m_s } < 0.03;
                if error_m > -2.0 && error_m < 2.0 && slow && depth_m > SURFACE_M {
                    self.neutral_mm = clamp(self.neutral_mm - TRIM_MM_PER_M_S * error_m * dt_s, 0.0, STROKE_MM);
                }
                clamp(self.neutral_mm - clamp(PER_M * error_m, -MAX_MM, MAX_MM) + PER_M_S * self.speed_m_s, 0.0, STROKE_MM)
            }
        };
        let gap = wanted_mm - self.out_mm;
        self.last = if gap > BAND_MM && !at_out {
            Motor::Out
        } else if gap < -BAND_MM && !at_in {
            Motor::In
        } else {
            Motor::Stop
        };
        self.last
    }
}

impl Default for Pilot {
    fn default() -> Self {
        Self::new()
    }
}
