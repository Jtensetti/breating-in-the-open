//! Den delade bäcken är ett enda litet simuleringsområde. Det körs bredvid
//! världsboken även när de vanliga cellerna är avlastade. Endast noden som
//! äger en kropp skickar dess närkontakt och omprövade grepp.
use crate::ipc::Beroring;
use karna::back::Strand;
use karna::{DT, Vec3, vec2};
use std::collections::HashMap;

pub struct Backplats {
    pub strand: Strand,
    pub tid: f64,
    pub utskick: f64,
    nara: HashMap<u64, (Vec3, f32, f64)>,
}

impl Backplats {
    pub fn ny(mut strand: Strand, tid: f64) -> Self {
        strand.bild.hander(|_| None);
        Self { strand, tid, utskick: tid, nara: HashMap::new() }
    }

    pub fn beror(&mut self, b: Beroring) -> bool {
        match b {
            Beroring::Hand(id, p, yaw, grepp) => {
                if !p.is_finite() || !yaw.is_finite() { return false; }
                self.nara.insert(id, (p, yaw, self.tid));
                grepp.is_some_and(|g| self.strand.bild.anvand(id, p, yaw, g))
            }
            Beroring::Luft(fran, till, kraft) => self.strand.vindstot(fran, till, kraft),
        }
    }

    pub fn steg(&mut self, nu: f64) -> bool {
        let fore = self.strand.bild.slag;
        // Begränsa ett varv under en tillfällig fördröjning. Resten av
        // simuleringstiden finns kvar att ta igen i nästa varv.
        for _ in 0..30 {
            if self.tid + DT as f64 > nu { break; }
            self.tid += DT as f64;
            self.nara.retain(|_, (_, _, t)| self.tid - *t < 0.6);
            self.strand.bild.hander(|id| self.nara.get(&id).map(|&(p, yaw, _)| (p, yaw)));
            self.strand.steg(self.tid, |q| self.nara.values().any(|&(p, _, _)| {
                (p.y..=p.y + 1.7).contains(&q.y) && vec2(p.x - q.x, p.z - q.z).length_squared() < 0.53 * 0.53
            }));
        }
        self.strand.bild.slag != fore
    }
}
