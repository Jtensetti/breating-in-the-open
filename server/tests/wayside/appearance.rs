//! One viewer starts with the original v7 capabilities, then opts in while
//! both travellers stay within sight. Neither pledges to a people.
use super::*;
use karna::proto::Silhouette;

fn sees(viewer: &Session, player: &Session, look: Silhouette) -> bool {
    viewer.andra.get(&player.id).is_some_and(|g| g.look == look && g.ser.namn == player.namn)
}

#[test]
fn callings_follow_the_traveller_across_reconnect_and_legacy_viewers() {
    let mut world = Fixture::new();
    {
        let server = world.start(None);
        let mut c = [
            server.traveller(PLAYER, "wayside-source", 1),
            server.traveller("Lena", "wayside-observer", 1),
        ];
        let id = c[0].id;
        let before = c[0].mer.clone();
        c[0].show_calling(2);
        until(&mut c, "both visible", |c| {
            sees(&c[0], &c[1], Silhouette::Traveller) && sees(&c[1], &c[0], Silhouette::Traveller)
        });
        for _ in 0..12 {
            tick(&mut c, Indata::default());
        }
        assert!(sees(&c[1], &c[0], Silhouette::Traveller));
        let mut public = c[1].andra[&id].ser.clone();
        c[1].show_calling(0);
        until(&mut c, "refresh both cached descriptions", |c| {
            sees(&c[0], &c[1], Silhouette::Ramfolk) && sees(&c[1], &c[0], Silhouette::Owlkin)
        });
        for (choice, expected) in [(1, Silhouette::Finfolk), (99, Silhouette::Traveller)] {
            c[0].show_calling(choice);
            until(&mut c, "new silhouette", |c| sees(&c[1], &c[0], expected));
            let current = &c[1].andra[&id].ser;
            public.pos = current.pos;
            assert_eq!(current, &public);
        }
        // Change while offline. The new connection has to send its own
        // announcement, even though no further menu event is delivered.
        c[0].daligt_nat(0, 1.);
        until(&mut c, "automatic reconnect", |c| c[0].omlogg > 0 && c[0].fas == Fas::Loggar);
        c[0].show_calling(3);
        c[0].dalig_in = None;
        c[0].dalig_ut = None;
        until(&mut c, "profiles restored", |c| {
            c[0].fas == Fas::Inne && sees(&c[0], &c[1], Silhouette::Ramfolk)
                && sees(&c[1], &c[0], Silhouette::Jackalfolk)
        });
        assert_eq!(c[0].id, id);
        assert!(!c[0].mer.valt);
        assert_eq!(c[0].mer.folk, before.folk);
        assert_eq!(c[0].mer.saker, before.saker);
        assert_eq!(c[0].mer.styrka(), before.styrka());
    }
    world.audit();
}
