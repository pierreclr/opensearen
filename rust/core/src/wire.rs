//! Messages échangés entre le flotteur et le serveur, encodés en CBOR (RFC 8949), sans allocation.
//! Chaque message est un tableau : version du format, type, puis les champs dans l'ordre.
//! La signature n'est pas encore là : elle viendra envelopper ces octets.
use crate::Mission;

pub const VERSION: u64 = 1;
const KIND_STATE: u64 = 0;
const KIND_DETECTION: u64 = 2;
const KIND_MISSION: u64 = 16;

pub struct Writer<'a> {
    buf: &'a mut [u8],
    len: usize,
    overflow: bool,
}

impl<'a> Writer<'a> {
    pub fn new(buf: &'a mut [u8]) -> Self {
        Writer { buf, len: 0, overflow: false }
    }

    /// Nombre d'octets écrits, ou rien si le tampon était trop petit.
    pub fn finish(self) -> Option<usize> {
        (!self.overflow).then_some(self.len)
    }

    fn push(&mut self, bytes: &[u8]) {
        match self.buf.get_mut(self.len..self.len + bytes.len()) {
            Some(slot) => {
                slot.copy_from_slice(bytes);
                self.len += bytes.len();
            }
            None => self.overflow = true,
        }
    }

    fn head(&mut self, major: u8, n: u64) {
        let m = major << 5;
        if n < 24 {
            self.push(&[m | n as u8]);
        } else if n <= 0xff {
            self.push(&[m | 24, n as u8]);
        } else if n <= 0xffff {
            self.push(&[m | 25]);
            self.push(&(n as u16).to_be_bytes());
        } else if n <= 0xffff_ffff {
            self.push(&[m | 26]);
            self.push(&(n as u32).to_be_bytes());
        } else {
            self.push(&[m | 27]);
            self.push(&n.to_be_bytes());
        }
    }

    pub fn uint(&mut self, n: u64) {
        self.head(0, n);
    }

    pub fn int(&mut self, n: i64) {
        if n >= 0 {
            self.head(0, n as u64);
        } else {
            self.head(1, !(n as u64));
        }
    }

    pub fn bytes(&mut self, b: &[u8]) {
        self.head(2, b.len() as u64);
        self.push(b);
    }

    pub fn array(&mut self, items: u64) {
        self.head(4, items);
    }

    pub fn bool(&mut self, b: bool) {
        self.push(&[if b { 0xf5 } else { 0xf4 }]);
    }
}

pub struct Reader<'a> {
    buf: &'a [u8],
    pos: usize,
}

impl<'a> Reader<'a> {
    pub fn new(buf: &'a [u8]) -> Self {
        Reader { buf, pos: 0 }
    }

    fn take(&mut self, n: usize) -> Option<&'a [u8]> {
        let s = self.buf.get(self.pos..self.pos.checked_add(n)?)?;
        self.pos += n;
        Some(s)
    }

    fn head(&mut self, major: u8) -> Option<u64> {
        let b = self.take(1)?[0];
        if b >> 5 != major {
            return None;
        }
        Some(match b & 31 {
            n @ 0..=23 => n as u64,
            24 => self.take(1)?[0] as u64,
            25 => u16::from_be_bytes(self.take(2)?.try_into().ok()?) as u64,
            26 => u32::from_be_bytes(self.take(4)?.try_into().ok()?) as u64,
            27 => u64::from_be_bytes(self.take(8)?.try_into().ok()?),
            _ => return None,
        })
    }

    pub fn uint(&mut self) -> Option<u64> {
        self.head(0)
    }

    pub fn array(&mut self) -> Option<u64> {
        self.head(4)
    }

    /// Entier avec signe : positif (type 0) ou négatif (type 1, qui code -1 - n).
    pub fn int(&mut self) -> Option<i64> {
        match self.buf.get(self.pos)? >> 5 {
            0 => i64::try_from(self.head(0)?).ok(),
            1 => Some(-1 - i64::try_from(self.head(1)?).ok()?),
            _ => None,
        }
    }

    pub fn bool(&mut self) -> Option<bool> {
        match self.take(1)?[0] {
            0xf5 => Some(true),
            0xf4 => Some(false),
            _ => None,
        }
    }

    pub fn done(&self) -> bool {
        self.pos == self.buf.len()
    }
}

/// « Je suis là » : le premier message de chaque remontée, celui qui doit toujours passer.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct State {
    pub float_id: u32,
    /// Compteur de messages du flotteur : il ne recule jamais, ce qui empêche de rejouer un vieux message.
    pub counter: u32,
    pub time_s: u64,
    /// Position en cent-millièmes de degré (environ un mètre).
    pub lat_e5: i32,
    pub lon_e5: i32,
    pub battery_mwh: u32,
    pub alarm: u8,
    pub missed: u8,
}

impl State {
    pub fn encode(&self, buf: &mut [u8]) -> Option<usize> {
        let mut w = Writer::new(buf);
        w.array(10);
        w.uint(VERSION);
        w.uint(KIND_STATE);
        w.uint(self.float_id as u64);
        w.uint(self.counter as u64);
        w.uint(self.time_s);
        w.int(self.lat_e5 as i64);
        w.int(self.lon_e5 as i64);
        w.uint(self.battery_mwh as u64);
        w.uint(self.alarm as u64);
        w.uint(self.missed as u64);
        w.finish()
    }
}

impl State {
    /// Côté serveur. Tout message mal formé, d'une autre version ou avec des octets en trop est refusé.
    pub fn decode(buf: &[u8]) -> Option<State> {
        let mut r = Reader::new(buf);
        if r.array()? != 10 || r.uint()? != VERSION || r.uint()? != KIND_STATE {
            return None;
        }
        let s = State {
            float_id: u32::try_from(r.uint()?).ok()?,
            counter: u32::try_from(r.uint()?).ok()?,
            time_s: r.uint()?,
            lat_e5: i32::try_from(r.int()?).ok()?,
            lon_e5: i32::try_from(r.int()?).ok()?,
            battery_mwh: u32::try_from(r.uint()?).ok()?,
            alarm: u8::try_from(r.uint()?).ok()?,
            missed: u8::try_from(r.uint()?).ok()?,
        };
        r.done().then_some(s)
    }
}

/// Un son repéré : quand, à quelle profondeur, son niveau par bande, et son empreinte.
#[derive(Clone, Copy, Debug)]
pub struct Detection<'a> {
    pub time_s: u64,
    pub duration_ms: u32,
    pub depth_dm: u16,
    /// Niveau par bande de fréquences, en décibels au-dessus du bruit de fond.
    pub levels: &'a [u8; 8],
    /// Empreinte : la note dominante au fil du temps, un octet par pas (unité à fixer avec la carte audio).
    pub contour: &'a [u8],
}

impl Detection<'_> {
    pub fn encode(&self, buf: &mut [u8]) -> Option<usize> {
        let mut w = Writer::new(buf);
        w.array(7);
        w.uint(VERSION);
        w.uint(KIND_DETECTION);
        w.uint(self.time_s);
        w.uint(self.duration_ms as u64);
        w.uint(self.depth_dm as u64);
        w.bytes(self.levels);
        w.bytes(self.contour);
        w.finish()
    }
}

impl Mission {
    pub fn encode(&self, buf: &mut [u8]) -> Option<usize> {
        let mut w = Writer::new(buf);
        w.array(6);
        w.uint(VERSION);
        w.uint(KIND_MISSION);
        w.uint((self.depth_m * 10.0) as u64);
        w.uint(self.hold_s as u64);
        w.uint(self.listen_s_per_hour as u64);
        w.bool(self.recover);
        w.finish()
    }

    /// Tout message mal formé, d'une autre version ou avec des octets en trop est refusé.
    pub fn decode(buf: &[u8]) -> Option<Mission> {
        let mut r = Reader::new(buf);
        if r.array()? != 6 || r.uint()? != VERSION || r.uint()? != KIND_MISSION {
            return None;
        }
        let depth_dm = r.uint()?;
        let hold_s = u32::try_from(r.uint()?).ok()?;
        let listen_s_per_hour = u16::try_from(r.uint()?).ok()?;
        let recover = r.bool()?;
        if !r.done() || depth_dm > 100_000 {
            return None;
        }
        Some(Mission { depth_m: depth_dm as f32 / 10.0, hold_s, listen_s_per_hour, recover })
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_state_fits_in_a_few_dozen_bytes() {
        let s = State { float_id: 4012, counter: 70_000, time_s: 1_797_000_000, lat_e5: 4_373_000, lon_e5: -752_000, battery_mwh: 151_300, alarm: 0, missed: 2 };
        let mut buf = [0u8; 64];
        let n = s.encode(&mut buf).unwrap();
        assert!(n <= 40, "{n} octets");
        assert_eq!(&buf[..3], &[0x8a, 0x01, 0x00]);
    }

    #[test]
    fn a_detection_with_its_contour_stays_small() {
        let d = Detection { time_s: 1_797_000_000, duration_ms: 1_800, depth_dm: 287, levels: &[3, 9, 22, 31, 12, 4, 0, 0], contour: &[120; 96] };
        let mut buf = [0u8; 160];
        assert!(d.encode(&mut buf).unwrap() <= 125);
    }

    #[test]
    fn a_mission_survives_the_trip() {
        let m = Mission { depth_m: 27.5, hold_s: 21_600, listen_s_per_hour: 600, recover: false };
        let mut buf = [0u8; 32];
        let n = m.encode(&mut buf).unwrap();
        assert!(n <= 16);
        assert_eq!(Mission::decode(&buf[..n]), Some(m));
    }

    #[test]
    fn garbage_is_refused() {
        let m = Mission { depth_m: 20.0, hold_s: 3_600, listen_s_per_hour: 300, recover: true };
        let mut buf = [0u8; 32];
        let n = m.encode(&mut buf).unwrap();
        assert_eq!(Mission::decode(&buf[..n - 1]), None);
        assert_eq!(Mission::decode(&buf[..n + 1]), None);
        buf[1] = 2;
        assert_eq!(Mission::decode(&buf[..n]), None);
        assert_eq!(Mission::decode(&[0xff; 12]), None);
    }

    #[test]
    fn a_small_buffer_is_reported() {
        let s = State { float_id: 1, counter: 1, time_s: 1, lat_e5: 1, lon_e5: 1, battery_mwh: 1, alarm: 0, missed: 0 };
        assert_eq!(s.encode(&mut [0u8; 4]), None);
    }
    #[test]
    fn a_state_survives_the_round_trip_even_south_and_west() {
        let s = State { float_id: 7, counter: 300, time_s: 1_800_000_000, lat_e5: -3_385_000, lon_e5: -7_012_345, battery_mwh: 123_456, alarm: 1, missed: 2 };
        let mut buf = [0u8; 64];
        let n = s.encode(&mut buf).unwrap();
        assert_eq!(State::decode(&buf[..n]), Some(s));
        assert_eq!(State::decode(&buf[..n - 1]), None);
        buf[n] = 0;
        assert_eq!(State::decode(&buf[..n + 1]), None);
    }

}
