//! Every wild species of docs/BESTIARY.md that needs no server body: nine
//! sculpted GLBs from design/veyr-kit and the ones built in `species`.
//! `critters` decides where they live. This file only knows what they are.
use crate::bygg::{B, Nat};
use crate::kit;

mod form;
mod species;

/// Mesh keys for `Varldsvy::grupp`: two levels of detail per species.
pub const KEY: u32 = 50_000;

macro_rules! roster {
    ($($name:ident $leg:literal $model:expr;)*) => {
        #[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
        #[repr(u8)]
        pub enum Wild { $($name),* }
        impl Wild {
            pub const ALL: &'static [Wild] = &[$(Wild::$name),*];
            /// Hip height in metres. It sets how far one full stride carries.
            pub fn leg(self) -> f32 { match self { $(Wild::$name => $leg),* } }
            fn model(self, fine: bool) -> Nat {
                match self { $(Wild::$name => {
                    let f: &dyn Fn(bool) -> Nat = &$model;
                    f(fine)
                }),* }
            }
        }
    };
}
macro_rules! glb {
    ($file:literal) => {
        |_| kit::wild(include_bytes!(concat!("../../design/veyr-kit/fauna/", $file, ".glb")))
    };
}
fn own(f: fn(&mut B, bool)) -> impl Fn(bool) -> Nat {
    move |fine| {
        let mut b = B::ny();
        f(&mut b, fine);
        b.nat
    }
}

roster! {
    Whifflet 0.2 glb!("Whifflet");
    Vaskyr 0.6 glb!("Vaskyr");
    CradleRay 1.0 glb!("CradleRay");
    Wickmoth 0.1 glb!("Wickmoth");
    Mosswick 0.25 glb!("Mosswick");
    Ferryback 0.6 glb!("Ferryback");
    Drellak 0.8 glb!("Drellak");
    Snowmantle 1.1 glb!("Snowmantle");
    Duneskip 0.6 glb!("Duneskip");
    Kitewife 0.3 own(species::kitewife);
    Thimblejay 0.12 own(species::thimblejay);
    Hailspinner 0.6 own(species::hailspinner);
    Potherpot 0.42 own(species::potherpot);
    Snuffleback 0.6 own(species::snuffleback);
    KilnHare 0.2 own(species::kiln_hare);
    CressetEel 0.5 own(species::cresset_eel);
    Tatterwing 0.42 own(species::tatterwing);
    GallowsBeetle 0.3 own(species::gallows_beetle);
    Glimmergill 0.1 own(species::glimmergill);
    Mournscale 2.0 own(species::mournscale);
    Grumple 0.33 own(species::grumple);
    Hushling 0.38 own(species::hushling);
    Lacefin 0.1 own(species::lacefin);
    CragElk 1.37 own(species::crag_elk);
    Rimehart 1.53 own(species::rimehart);
    Spindlefox 0.4 own(species::spindlefox);
    ChimeOx 1.12 own(species::chime_ox);
    Sleepglass 0.1 own(species::sleepglass);
    Petticoat 0.26 own(species::petticoat);
    Gallopenny 0.89 own(species::gallopenny);
    Giltjack 0.4 own(species::giltjack);
    Thrummaw 1.3 own(species::thrummaw);
    Pilgrim 26.0 own(species::pilgrim);
    BlacktideCourser 2.5 own(species::blacktide_courser);
    VeilCricket 0.11 own(species::veil_cricket);
    Knellworm 0.5 own(species::knellworm);
    UmbrellaCrab 0.44 own(species::umbrella_crab);
    Latchwing 0.3 own(species::latchwing);
    PaleSurveyor 0.8 own(species::pale_surveyor);
}

impl Wild {
    pub fn key(self, fine: bool) -> u32 {
        KEY + self as u32 * 2 + u32::from(!fine)
    }
}
pub fn nat(key: u32) -> Option<Nat> {
    let k = key.checked_sub(KEY)?;
    Wild::ALL.get(k as usize / 2).map(|w| w.model(k % 2 == 0))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn every_species_stands_on_the_ground_with_finite_parts() {
        for &w in Wild::ALL {
            for fine in [true, false] {
                let n = w.model(fine);
                assert!(!n.p.is_empty(), "{w:?}");
                assert!(n.p.iter().chain(&n.n).all(|p| p.is_finite()), "{w:?}");
                assert!(n.uv.iter().all(|u| (40. ..=51.).contains(&u[0])), "{w:?}");
                let low = n.p.iter().fold(f32::MAX, |a, p| a.min(p.y));
                use Wild::*;
                if !matches!(w, CressetEel | GallowsBeetle | Glimmergill | Mournscale | Lacefin | Latchwing) {
                    assert!((-0.07 * w.leg() - 0.03..0.35).contains(&low), "{w:?} {low}");
                }
            }
        }
    }

    #[test]
    fn a_distant_animal_costs_less_than_the_one_beside_you() {
        for &w in Wild::ALL {
            let near = w.model(true).p.len() / 3;
            let far = w.model(false).p.len() / 3;
            assert!(far <= near, "{w:?} {far} {near}");
            assert!(near < 7000, "{w:?} {near}");
        }
    }
}
