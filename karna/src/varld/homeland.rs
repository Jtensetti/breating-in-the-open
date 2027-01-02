//! Large landforms between the original passes. Coordinates are east and south
//! in metres. The same surface is sampled on the two-metre collision lattice.
use super::*;

fn spine(p: Vec2, a: Vec2, b: Vec2, inner: f32, outer: f32) -> f32 {
    mjuk(outer, inner, segavst(p, a, b))
}

pub(super) fn relief(p: Vec2, h: f32, r: f32, road: f32) -> f32 {
    if !(312. ..1350.).contains(&r) || road <= 12. {
        return h;
    }
    let i = if p.x.abs() > p.y.abs() {
        if p.x > 0. { 3 } else { 1 }
    } else if p.y > 0. {
        0
    } else {
        2
    };
    let q = p - REGION[i].mitt;
    let d = q.length();
    // Every route into the outer districts starts at one of the four gates.
    let apron = mjuk(12., 78., road.min(ytter::stig(p)))
        * mjuk(312., 418., r)
        * mjuk(1350., 1240., r)
        * mjuk(128., 198., p.distance(by(i)))
        * mjuk(95., 154., p.distance(LA))
        * mjuk(55., 102., p.distance(dungeon(i)));
    if apron <= 0. {
        return h;
    }
    // Fold the spaces between the four watersheds too. The ridges cross
    // sector lines without a step and leave a continuous swale between them.
    let grain = (p.x * 0.017 + p.y * 0.009).sin();
    let fold = (p.y * 0.026 - p.x * 0.013 + 0.9 * grain).sin();
    let folds = 0.7 * swell::at(p) * mjuk(330., 480., r) * mjuk(3., 12., h);
    let rolling = h + (4. + 6. * fold + 2. * grain) * mjuk(435., 615., r) + folds;
    let district = mjuk(580., 410., d);
    if district <= 0. {
        return lerp(h, rolling, apron);
    }
    let (x, z) = (q.x, q.y);
    let shaped = match i {
        2 => {
            // Two horns face the cirque. A saddle separates the long western
            // arete from the summit. The eastern spur is split by a melt cut.
            let west = spine(q, vec2(-268., 125.), vec2(-130., -192.), 2., 111.);
            let east = spine(q, vec2(130., -150.), vec2(315., 60.), 6., 88.);
            let notch = mjuk(53., 6., (z + 43. + 0.22 * x).abs());
            let cut = mjuk(34., 6., (x - 224. - 19. * grain - z * 0.16).abs());
            let rim = spine(q, vec2(-140., -220.), vec2(109., -222.), 6., 78.);
            let bowl = mjuk(152., 39., (q - vec2(-8., -138.)).length());
            let mass = west * (67. - 51. * notch) + east * (77. - 66. * cut) + 32. * rim;
            (h + (mass - 23. * bowl + 4. * fold) * mjuk(55., 108., d)).clamp(3., 123.)
        }
        1 => {
            // Parallel, ice-scoured skerries with a sound between them.
            let a = spine(q, vec2(-290., -145.), vec2(-45., -81.), 4., 49.);
            let b = spine(q, vec2(-185., 10.), vec2(-105., 30.), 1., 32.);
            let c = spine(q, vec2(-110., 254.), vec2(146., 135.), 7., 58.);
            let gut = spine(q, vec2(-322., -78.), vec2(-80., -37.), 9., 53.);
            h + (a * (22. + 6. * grain) + b * 15. + c * (19. + 6. * fold) - 7. * gut)
                * mjuk(46., 95., d)
        }
        0 => {
            // Break the far crater lip into a low outlet and two diverging
            // lava shoulders. Preserve the existing hot floor and haul cut.
            let outlet =
                mjuk(70., 14., (x + 71. - 0.33 * z + 12. * grain).abs()) * mjuk(70., 180., z);
            let fan = spine(q, vec2(135., 162.), vec2(299., 268.), 7., 67.) * 35.
                + spine(q, vec2(-156., 143.), vec2(-329., 210.), 6., 54.) * 23.;
            let clean = mjuk(
                4.,
                63.,
                (p.x.max(0.) + (p.y - 802.).max(0.) + (-300. - p.x).max(0.)).abs(),
            );
            lerp(
                h,
                lerp(h, h.min(8. + 1.8 * grain), outlet) + fan,
                clean * mjuk(118., 160., d),
            )
        }
        _ => {
            // A broad flat pan, then two scarps. The wash winds through
            // both benches instead of terminating against a vertical step.
            let edge = -z + 0.19 * x + 14. * grain + 6. * fold;
            let wash = mjuk(61., 15., (x - 91. - 27. * (z * 0.026).sin()).abs());
            let benches = 21. * mjuk(76., 98., edge) + 26. * mjuk(168., 185., edge)
                - 17. * mjuk(267., 329., edge);
            let flat = 8.6 + 0.002 * x + 0.48 * grain + 0.26 * fold;
            lerp(
                h,
                flat + (1. - wash) * benches + (h - 9.) * 0.055,
                mjuk(50., 110., d) * mjuk(442., 345., d),
            )
        }
    };
    lerp(h, lerp(rolling, shaped, district), apron)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn original_approaches_and_landings_keep_their_level() {
        let check = |p: Vec2| {
            // A planned village, and since the harbour was dug also Leth, has
            // terraces in place of the level disc. Its own test holds the grade
            // of every street.
            if (0..4).any(|i| p.distance(by(i)) < 84.) || p.distance(LA) < 100. {
                return;
            }
            let previous = surface(p.x, p.y, false);
            assert_eq!(hojd(p.x, p.y), previous, "protected grade {p:?}");
        };
        for (start, end) in vagar() {
            for j in 0..=160 {
                check(start.lerp(end, j as f32 / 160.));
            }
        }
        for i in 0..4 {
            let rot = REGION[i].mitt.normalize();
            for pair in INLAND_TRAIL.windows(2) {
                for j in 0..=100 {
                    check(rot.rotate(pair[0].lerp(pair[1], j as f32 / 100.)));
                }
            }
            for d in [by(i), REGION[i].mitt, dungeon(i)] {
                for j in 0..16 {
                    check(d + Vec2::from_angle(j as f32 * 0.3926991) * 16.);
                }
            }
        }
    }

    #[test]
    fn four_distinct_cross_sections() {
        let h = |i: usize, x: f32, z: f32| {
            let q = REGION[i].mitt + vec2(x, z);
            surface_floor(q.x, q.y)
        };
        // A low exit in the caldera, a dry skerry beyond a navigable
        // channel, a split mountain, and a flat pan below a high bench.
        assert!(h(0, 0., 200.) + 20. < h(0, 116., 165.));
        assert!(h(1, -146., -107.) > 4. && h(1, -146., -50.) < -3.);
        let saddle = h(2, -195., 0.);
        assert!(h(2, -143., -168.) > saddle + 30.);
        assert!(h(2, -265., 128.) > saddle + 15.);
        let pan = (-110..=110)
            .step_by(2)
            .map(|x| h(3, x as f32, 160.))
            .collect::<Vec<_>>();
        let range = pan.iter().copied().fold(f32::NEG_INFINITY, f32::max)
            - pan.iter().copied().fold(f32::INFINITY, f32::min);
        assert!(range < 4. && h(3, -120., -240.) > 40., "pan {range}");
    }
}
