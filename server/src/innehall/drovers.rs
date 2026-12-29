//! The two lamp keepers recognise passing travellers independently of jobs.
use super::{Bo, Cell, Sort, Vec3, green_lid, islands};
use std::sync::OnceLock;

// Keep the feeding pens out of the legacy ordinal space and the sky rounds.
const PEN: u64 = (1 << 63) | (1 << 54);

pub(super) fn speaker(id: u64) -> Option<(&'static str, &'static str)> {
    if islands::night_keeper(id) {
        Some(("Nell", "downs_lamp"))
    } else if islands::fleece_keeper(id) {
        Some(("Mara Selvedge", "white_fleece"))
    } else if id == PEN {
        Some(("Hobb Flint", "lid_salt"))
    } else {
        None
    }
}

pub(super) fn below(cell: Cell, homes: &mut Vec<Bo>) {
    static PLOTS: OnceLock<[Vec3; 3]> = OnceLock::new();
    let plots = PLOTS.get_or_init(|| {
        let [a, b] = green_lid::HERD;
        [green_lid::LAMP_KEEPER, a, b].map(green_lid::pen_floor)
    });
    for (n, &pos) in plots.iter().enumerate() {
        if cell == Cell::vid(0, pos) {
            homes.push(Bo {
                id: PEN | n as u64,
                sort: if n == 0 { Sort::Folk } else { Sort::Stenbagge },
                pos: pos + Vec3::Y * 0.2,
                folk: None,
                nr: 0,
            });
        }
    }
}
