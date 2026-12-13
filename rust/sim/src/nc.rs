//! Lecteur minimal des fichiers NetCDF-4 (HDF5) tels que Copernicus Marine les fournit pour un sous-ensemble :
//! en-têtes d'objets récents, liens directs, tableaux contigus de flottants, sans compression.
//! Tout autre cas est refusé avec un message, plutôt que lu de travers.
use std::collections::HashMap;

pub struct Dataset {
    pub dims: Vec<usize>,
    width: usize,
    addr: usize,
    size: usize,
}

pub struct File {
    bytes: Vec<u8>,
    pub sets: HashMap<String, Dataset>,
}

type Res<T> = Result<T, String>;

impl File {
    pub fn open(path: &str) -> Res<File> {
        let bytes = std::fs::read(path).map_err(|e| format!("{path} : {e}"))?;
        if bytes.get(..8) != Some(b"\x89HDF\r\n\x1a\n") || bytes[8] != 0 || bytes[13] != 8 || bytes[14] != 8 {
            return Err(format!("{path} : pas un fichier HDF5 du type attendu"));
        }
        let mut file = File { bytes, sets: HashMap::new() };
        let root = file.uint(64, 8)?;
        for (kind, at, _) in file.messages(root)? {
            if kind != 6 {
                continue;
            }
            let flags = file.byte(at + 1)?;
            let mut p = at + 2;
            if flags & 8 != 0 {
                if file.byte(p)? != 0 {
                    continue; // lien autre que direct
                }
                p += 1;
            }
            if flags & 4 != 0 {
                p += 8;
            }
            if flags & 16 != 0 {
                p += 1;
            }
            let w = 1usize << (flags & 3);
            let len = file.uint(p, w)?;
            let name = String::from_utf8_lossy(file.slice(p + w, len)?).into_owned();
            let target = file.uint(p + w + len, 8)?;
            let set = file.dataset(target).map_err(|e| format!("{name} : {e}"))?;
            file.sets.insert(name, set);
        }
        Ok(file)
    }

    fn slice(&self, at: usize, len: usize) -> Res<&[u8]> {
        at.checked_add(len).and_then(|end| self.bytes.get(at..end)).ok_or_else(|| "fichier tronqué".to_string())
    }

    fn byte(&self, at: usize) -> Res<u8> {
        Ok(self.slice(at, 1)?[0])
    }

    fn uint(&self, at: usize, width: usize) -> Res<usize> {
        Ok(self.slice(at, width)?.iter().rev().fold(0usize, |n, &b| (n << 8) | b as usize))
    }

    /// Messages d'un en-tête d'objet version 2 : (type, position des données, taille).
    fn messages(&self, at: usize) -> Res<Vec<(u8, usize, usize)>> {
        if self.slice(at, 4)? != b"OHDR" {
            return Err("en-tête d'objet d'un type non géré".into());
        }
        let flags = self.byte(at + 5)?;
        let mut p = at + 6;
        if flags & 0x20 != 0 {
            p += 16;
        }
        if flags & 0x10 != 0 {
            p += 4;
        }
        let w = 1usize << (flags & 3);
        let order = if flags & 4 != 0 { 2 } else { 0 };
        let mut blocks = vec![(p + w, self.uint(p, w)?)];
        let mut out = Vec::new();
        let mut i = 0;
        while i < blocks.len() {
            let (mut p, size) = blocks[i];
            let end = p + size;
            while p + 4 + order <= end {
                let (kind, len) = (self.byte(p)?, self.uint(p + 1, 2)?);
                let data = p + 4 + order;
                if data + len > end {
                    break;
                }
                out.push((kind, data, len));
                if kind == 0x10 {
                    blocks.push((self.uint(data, 8)? + 4, self.uint(data + 8, 8)?.saturating_sub(8)));
                }
                p = data + len;
            }
            i += 1;
        }
        Ok(out)
    }

    fn dataset(&self, at: usize) -> Res<Dataset> {
        let (mut dims, mut width, mut place) = (None, None, None);
        for (kind, d, _) in self.messages(at)? {
            match kind {
                1 => {
                    let rank = self.byte(d + 1)? as usize;
                    let first = if self.byte(d)? == 2 { d + 4 } else { d + 8 };
                    dims = Some((0..rank).map(|i| self.uint(first + 8 * i, 8)).collect::<Res<Vec<_>>>()?);
                }
                3 => {
                    if self.byte(d)? & 15 != 1 {
                        return Err("valeurs qui ne sont pas des flottants".into());
                    }
                    width = Some(self.uint(d + 4, 4)?);
                }
                8 => {
                    if self.byte(d)? != 3 || self.byte(d + 1)? != 1 {
                        return Err("tableau non contigu".into());
                    }
                    place = Some((self.uint(d + 2, 8)?, self.uint(d + 10, 8)?));
                }
                11 => return Err("tableau compressé".into()),
                _ => {}
            }
        }
        match (dims, width, place) {
            (Some(dims), Some(width), Some((addr, size))) if dims.iter().product::<usize>() * width == size => Ok(Dataset { dims, width, addr, size }),
            _ => Err("description incomplète ou incohérente".into()),
        }
    }

    /// Valeurs d'une variable, converties en f32.
    pub fn values(&self, name: &str) -> Res<Vec<f32>> {
        let set = self.sets.get(name).ok_or_else(|| format!("variable {name} absente"))?;
        let raw = self.slice(set.addr, set.size)?;
        Ok(match set.width {
            4 => raw.chunks_exact(4).map(|c| f32::from_le_bytes(c.try_into().unwrap())).collect(),
            8 => raw.chunks_exact(8).map(|c| f64::from_le_bytes(c.try_into().unwrap()) as f32).collect(),
            w => return Err(format!("{name} : flottants de {w} octets non gérés")),
        })
    }
}
