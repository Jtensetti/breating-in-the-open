//! W-09, clockwise from Hullfast. A work party's dress follows its trade.
//! Nobody acquires allegiance by walking across a district boundary.
use super::*;
use crate::data::Sort::{self, *};

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Flock {
    Moth,
    Darter,
    Swift,
    Snow,
    Copper,
}
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Screen {
    Sled,
    Creel,
    Spool,
    Canopy,
    Stone,
    Kiln,
    Cask,
    Log,
}

pub struct District {
    pub people: u8,
    pub mount: Sort,
    pub flock: Flock,
    pub screen: Screen,
    pub yard: &'static str,
    pub saying: &'static str,
    pub offset: Vec2,
}

pub fn district(i: usize) -> &'static District {
    use Flock::*;
    use Screen::*;
    const fn row(
        people: u8,
        mount: Sort,
        flock: Flock,
        screen: Screen,
        yard: &'static str,
        saying: &'static str,
        x: f32,
        z: f32,
    ) -> District {
        District {
            people,
            mount,
            flock,
            screen,
            yard,
            saying,
            offset: vec2(x, z),
        }
    }
    static ROWS: [District; 12] = [
        row(
            2,
            Vindlopare,
            Snow,
            Sled,
            "The Sail Runners",
            "yard_runner",
            -29.,
            59.,
        ),
        row(
            1,
            Flotare,
            Darter,
            Creel,
            "Peat Landing",
            "yard_peat",
            39.,
            60.,
        ),
        row(
            3,
            Vindlopare,
            Swift,
            Spool,
            "The Slack Turn",
            "yard_slack",
            -36.,
            63.,
        ),
        row(
            3,
            Ragbock,
            Copper,
            Canopy,
            "Last Shade",
            "yard_shade",
            27.,
            78.,
        ),
        row(
            0,
            Stenbagge,
            Moth,
            Stone,
            "Widows' Rest",
            "yard_widows",
            -38.,
            58.,
        ),
        row(
            0,
            Stenbagge,
            Copper,
            Kiln,
            "The Blue Seconds",
            "yard_seconds",
            34.,
            65.,
        ),
        row(0, Stenbagge, Moth, Cask, "Ink Yard", "yard_ink", 41., 69.),
        row(
            1,
            Flotare,
            Darter,
            Canopy,
            "The Leaking Measure",
            "yard_measure",
            -26.,
            57.,
        ),
        row(
            3,
            Ragbock,
            Moth,
            Log,
            "Graft Hollow",
            "yard_graft",
            -35.,
            67.,
        ),
        row(
            1,
            Flotare,
            Darter,
            Creel,
            "The Jury Pens",
            "yard_jury",
            25.,
            58.,
        ),
        row(
            3,
            Vindlopare,
            Swift,
            Spool,
            "The Blind Return",
            "yard_blind",
            -41.,
            69.,
        ),
        row(
            2,
            Ragbock,
            Snow,
            Sled,
            "Blue Sledge",
            "yard_sledge",
            36.,
            60.,
        ),
    ];
    &ROWS[i]
}

impl Ward {
    pub fn yard(&self) -> Vec3 {
        let q = district(self.index).offset;
        let mut p = self.point(q.x, q.y);
        p.y = self.grade(q.y);
        p
    }

    /// The screen separates the drover's lane and grazing lane. Approach
    /// either end on foot. Keep the centre line free all the way to town.
    pub fn screen(&self) -> Hinder {
        let p = self.yard();
        let height = match district(self.index).screen {
            Screen::Sled | Screen::Log => 1.05,
            Screen::Canopy => 1.88,
            Screen::Stone | Screen::Creel => 1.32,
            _ => 1.55,
        };
        Hinder::lada(
            p.x,
            p.z,
            3.8,
            0.82,
            self.right.y.atan2(self.right.x),
            p.y - 0.42,
            p.y + height,
        )
    }

    pub(super) fn edge(&self, q: Vec2) -> f32 {
        let d = (q - district(self.index).offset).abs();
        (d - vec2(12., 8.)).max(Vec2::ZERO).length()
    }
}
