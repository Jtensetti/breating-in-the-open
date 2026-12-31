//! Workers exchange absolute expiry times with the world book. Players
//! receive only changes near their current view on the reliable channel.
use super::*;
use karna::varld::ecology::location;

fn nearby(centre: Vec3, id: u64) -> bool {
    let p = location(id);
    (p.x - centre.x).abs() <= 4096. && (p.z - centre.z).abs() <= 4096.
}

pub(super) fn refresh(k: &mut Klient, p: Vec3, cuts: &HashMap<u64, f64>) {
    k.wood_centre = p;
    let v: Vec<_> = cuts
        .keys()
        .filter(|&&key| nearby(p, key))
        .map(|&id| (id, true))
        .collect();
    if v.is_empty() {
        k.ut.push(TillKlient::Coppice {
            reset: true,
            changes: vec![],
        });
    } else {
        for (n, batch) in v.chunks(64).enumerate() {
            k.ut.push(TillKlient::Coppice {
                reset: n == 0,
                changes: batch.to_vec(),
            });
        }
    }
}

impl Nod {
    /// An outage can separate an earned reward from the corresponding cut.
    /// Replay before pending inventory operations. The book keeps the latest
    /// absolute expiry, so this cannot lengthen a timer on reconnect.
    pub(super) fn replay_cuts(&self) {
        let mut batch = Vec::new();
        for (&key, &until) in &self.sim.cut_until {
            if until > self.sim.tid {
                batch.push((key, until));
                if batch.len() == 512 {
                    self.till_h(TillHjarta::Coppice(std::mem::take(&mut batch)));
                }
            }
        }
        if !batch.is_empty() {
            self.till_h(TillHjarta::Coppice(batch));
        }
    }

    fn cut_delta(&mut self, changes: &[(u64, bool)]) {
        for k in self.klienter.values_mut() {
            let local: Vec<_> = changes
                .iter()
                .copied()
                .filter(|&(id, _)| nearby(k.wood_centre, id))
                .collect();
            for batch in local.chunks(64) {
                k.ut.push(TillKlient::Coppice {
                    reset: false,
                    changes: batch.to_vec(),
                });
            }
        }
    }

    pub(super) fn receive_cuts(&mut self, batch: Vec<(u64, f64)>) {
        let mut changes = vec![];
        for (id, end) in batch {
            if !end.is_finite()
                || end <= self.sim.tid
                || self.sim.cut_until.get(&id).is_some_and(|&old| old >= end)
            {
                continue;
            }
            if self.sim.cut_until.insert(id, end).is_none() {
                self.sim.varld.cut(id, true);
                changes.push((id, true));
            }
        }
        if !changes.is_empty() {
            self.cut_delta(&changes);
        }
    }

    pub(super) fn send_cuts(&mut self) {
        if self.sim.cut_news.is_empty() {
            return;
        }
        let mut expiry = vec![];
        let mut changes = vec![];
        for (id, duration) in self.sim.cut_news.drain(..) {
            changes.push((id, duration > 0.));
            if duration > 0.
                && let Some(&time) = self.sim.cut_until.get(&id)
            {
                expiry.push((id, time));
            }
        }
        if !expiry.is_empty() {
            self.till_h(TillHjarta::Coppice(expiry));
        }
        self.cut_delta(&changes);
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use karna::varld::ecology::{Kind, Plant};
    #[test]
    fn reconnect_resends_unexpired_cuts_in_bounded_frames() {
        let hub = std::net::TcpListener::bind("127.0.0.1:0").unwrap();
        let mut node = Nod::ny(&hub.local_addr().unwrap().to_string(), 0, "", "127.0.0.1");
        let end = node.sim.tid + 250.;
        for id in 1..=513 {
            node.sim.cut_until.insert(id, end);
            node.sim.cut_news.push((id, 250.));
        }
        node.send_cuts();
        assert!(node.sim.cut_news.is_empty());
        node.sim.cut_until.insert(0, node.sim.tid);
        node.anslut_hjarta();
        let (s, _) = hub.accept().unwrap();
        let (tx, rx) = std::sync::mpsc::channel::<Option<TillHjarta>>();
        let _link = koppla(s, tx, |msg| msg);
        let next = || rx.recv_timeout(Duration::from_secs(3)).unwrap().unwrap();
        assert!(matches!(next(), TillHjarta::Nod { .. }));
        let mut seen = HashSet::new();
        for n in [512, 1] {
            let TillHjarta::Coppice(batch) = next() else {
                panic!("Missing replay");
            };
            assert_eq!(batch.len(), n);
            for (id, t) in batch {
                assert!(id != 0 && t == end && seen.insert(id));
            }
        }
    }

    #[test]
    fn a_peer_restores_local_cuts_and_a_late_viewer_gets_the_current_stand() {
        let p = vec3(-246113., 24., -66000.);
        let key = Plant {
            kind: Kind::Oak,
            pos: p,
            scale: 1.,
            yaw: 0.,
        }
        .key();
        let distant = Plant {
            kind: Kind::Oak,
            pos: -p,
            scale: 1.,
            yaw: 0.,
        }
        .key();
        let mut node = Nod::ny("127.0.0.1:0", 0, "", "127.0.0.1");
        let mut e = Varelse::ny(7, Sort::Spelare, 0, p);
        e.sp = Some(Box::new(Sp::ny(JagMer::default(), 1, 1, 11)));
        e.nystat(node.sim.tid);
        node.ny_spelare(e);
        let end = node.sim.tid + 200.;
        node.fran_hjarta(FranHjarta::Coppice(vec![(key, end), (distant, end)]));
        node.fran_hjarta(FranHjarta::Coppice(vec![(key, end - 50.)]));
        assert_eq!(node.sim.cut_until[&key], end);
        assert!(node.sim.varld.cut_down(key));
        let k = node.klienter.get_mut(&11).unwrap();
        refresh(k, p, &node.sim.cut_until);
        assert!(
            matches!(k.ut.last(),Some(TillKlient::Coppice{reset:true,changes}) if changes==&[(key,true)])
        );
        node.sim.cut_news.push((key, 0.));
        node.send_cuts();
        assert!(
            matches!(node.klienter[&11].ut.last(),Some(TillKlient::Coppice{reset:false,changes}) if changes==&[(key,false)])
        );
    }
}
