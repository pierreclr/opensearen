//! La mer telle qu'elle était : courants journaliers réels (réanalyse Copernicus de la Méditerranée) à deux profondeurs.
use crate::nc;

pub const EARTH_M_PER_DEG: f32 = 111_195.0;

pub struct Layer {
    u: Vec<f32>,
    v: Vec<f32>,
}

pub struct Sea {
    pub lat: Vec<f32>,
    pub lon: Vec<f32>,
    pub days: usize,
    layers: Vec<Layer>,
    /// Distance à la terre la plus proche, en km, par maille.
    coast_km: Vec<f32>,
}

fn valid(x: f32) -> bool {
    x.is_finite() && x.abs() < 50.0
}

impl Sea {
    /// Un fichier par couche, tous sur la même grille et la même période.
    pub fn load(paths: &[&str]) -> Result<Sea, String> {
        let mut sea: Option<Sea> = None;
        for path in paths {
            let f = nc::File::open(path)?;
            let (lat, lon) = (f.values("latitude")?, f.values("longitude")?);
            let (u, v) = (f.values("uo")?, f.values("vo")?);
            let days = f.sets["time"].dims[0];
            if u.len() != days * lat.len() * lon.len() {
                return Err(format!("{path} : dimensions inattendues"));
            }
            match &mut sea {
                None => sea = Some(Sea { lat, lon, days, layers: vec![Layer { u, v }], coast_km: Vec::new() }),
                Some(s) if s.lat == lat && s.lon == lon && s.days == days => s.layers.push(Layer { u, v }),
                _ => return Err(format!("{path} : grille différente du premier fichier")),
            }
        }
        let mut sea = sea.ok_or("aucun fichier")?;
        sea.coast_km = sea.coast_distance();
        Ok(sea)
    }

    fn cell(&self, i: usize, j: usize) -> usize {
        j * self.lon.len() + i
    }

    fn water(&self, i: usize, j: usize) -> bool {
        valid(self.layers[0].u[self.cell(i, j)])
    }

    fn coast_distance(&self) -> Vec<f32> {
        let (nx, ny) = (self.lon.len(), self.lat.len());
        let land: Vec<(f32, f32)> = (0..ny).flat_map(|j| (0..nx).map(move |i| (i, j))).filter(|&(i, j)| !self.water(i, j)).map(|(i, j)| (self.lon[i], self.lat[j])).collect();
        let mut out = vec![0.0; nx * ny];
        for j in 0..ny {
            for i in 0..nx {
                if self.water(i, j) {
                    let k = self.lat[j].to_radians().cos();
                    let d2 = land.iter().map(|&(lo, la)| ((lo - self.lon[i]) * k).powi(2) + (la - self.lat[j]).powi(2)).fold(f32::INFINITY, f32::min);
                    out[self.cell(i, j)] = d2.sqrt() * EARTH_M_PER_DEG / 1000.0;
                }
            }
        }
        out
    }

    fn index(&self, lon: f32, lat: f32) -> Option<(usize, usize, f32, f32)> {
        let x = (lon - self.lon[0]) / (self.lon[1] - self.lon[0]);
        let y = (lat - self.lat[0]) / (self.lat[1] - self.lat[0]);
        if x < 0.0 || y < 0.0 || x >= (self.lon.len() - 1) as f32 || y >= (self.lat.len() - 1) as f32 {
            return None;
        }
        Some((x as usize, y as usize, x.fract(), y.fract()))
    }

    pub fn inside(&self, lon: f32, lat: f32) -> bool {
        self.index(lon, lat).is_some()
    }

    /// Distance à la côte en km ; zéro sur la terre ou hors de la carte.
    pub fn coast_km(&self, lon: f32, lat: f32) -> f32 {
        match self.index(lon, lat) {
            Some((i, j, fx, fy)) => {
                let c = |a, b| self.coast_km[self.cell(a, b)];
                (c(i, j) * (1.0 - fx) + c(i + 1, j) * fx) * (1.0 - fy) + (c(i, j + 1) * (1.0 - fx) + c(i + 1, j + 1) * fx) * fy
            }
            None => 0.0,
        }
    }

    /// Courant (est, nord) en m/s. Rien sur la terre ou hors de la carte.
    pub fn current(&self, layer: usize, day: f32, lon: f32, lat: f32) -> Option<(f32, f32)> {
        let (i, j, fx, fy) = self.index(lon, lat)?;
        let d0 = (day.floor() as usize).min(self.days - 1);
        let d1 = (d0 + 1).min(self.days - 1);
        let ft = day.fract();
        let size = self.lon.len() * self.lat.len();
        let (mut u, mut v, mut weight) = (0.0, 0.0, 0.0);
        for (a, b, w) in [(i, j, (1.0 - fx) * (1.0 - fy)), (i + 1, j, fx * (1.0 - fy)), (i, j + 1, (1.0 - fx) * fy), (i + 1, j + 1, fx * fy)] {
            let k = self.cell(a, b);
            let l = &self.layers[layer];
            if valid(l.u[k]) && valid(l.v[d1 * size + k]) {
                u += w * (l.u[d0 * size + k] * (1.0 - ft) + l.u[d1 * size + k] * ft);
                v += w * (l.v[d0 * size + k] * (1.0 - ft) + l.v[d1 * size + k] * ft);
                weight += w;
            }
        }
        (weight > 0.3).then(|| (u / weight, v / weight))
    }
}

/// Distance en km entre deux points proches.
pub fn km(lon1: f32, lat1: f32, lon2: f32, lat2: f32) -> f32 {
    let k = ((lat1 + lat2) / 2.0).to_radians().cos();
    (((lon2 - lon1) * k).powi(2) + (lat2 - lat1).powi(2)).sqrt() * EARTH_M_PER_DEG / 1000.0
}
