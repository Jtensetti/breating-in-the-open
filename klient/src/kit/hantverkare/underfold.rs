//! The rack, the kiln, the dry rim and the mill banks. The load, work tool and stance
//! should tell the trades apart even when the small markings disappear.
use super::*;

impl F {
    pub(super) fn rack_keeper(&mut self) {
        self.kropp(&Kropp {
            hud: 0xb5714d,
            har: 0x392531,
            rock: 0x779078,
            arm: LINNE,
            byxa: 0x3c4548,
            fall: 0.79,
            vid: 0.2,
            ..BAS
        });
        self.sjalett(0xad4837);
        // A high, flat pocket keeps the pegs in reach while kneeling.
        self.axelremmar(LADER);
        self.lada(LADER, RAK, vec3(0., 1.12, 0.151), vec3(0.167, 0.109, 0.04));
        self.lada(
            0x9e5437,
            RAK,
            vec3(0., 1.19, 0.19),
            vec3(0.17, 0.047, 0.012),
        );
        if self.fin {
            for x in [-0.104, 0.104] {
                self.lada(TRA, RAK, vec3(x, 1.14, 0.21), vec3(0.02, 0.073, 0.009));
                self.klot(MASSING, BRONS, vec3(x, 1.099, 0.219), Vec3::splat(0.012));
            }
        }
        // Three slats hinge on the same pin. One came from the crib.
        self.hand(1., |f| {
            let grip = f.b.m;
            for (i, angle) in [-0.06, -0.3, -0.54].into_iter().enumerate() {
                let z = (i as f32 - 1.) * 0.026;
                f.b.m = grip.mul(&M4::rz(angle));
                let c = [TRA, LINNE, LJUST][i];
                f.lada(c, RAK, vec3(0., 0.37, z), vec3(0.033, 0.5, 0.012));
                if f.fin && i == 2 {
                    for j in 0..28 {
                        let y = 0.15 + j as f32 * 0.0254;
                        let w = if j % 4 == 0 { 0.025 } else { 0.012 };
                        f.lada(
                            LADER,
                            RAK,
                            vec3(w - 0.033, y, z + 0.013),
                            vec3(w, 0.003, 0.002),
                        );
                    }
                }
            }
            f.b.m = grip;
            f.ror(
                MASSING,
                BRONS,
                -Vec3::Z * 0.048,
                Vec3::Z * 0.048,
                0.014,
                0.014,
            );
        });
        self.hand(-1., |f| {
            f.hammare(LJUST, RAK, vec3(0.104, 0.058, 0.054));
            if f.fin {
                for x in [-0.067, 0.067] {
                    f.lada(JARN, BRONS, vec3(x, -0.34, 0.12), vec3(0.01, 0.061, 0.057));
                }
            }
        });
    }

    pub(super) fn kiln_tender(&mut self) {
        let k = Kropp {
            hud: 0x8c4a34,
            har: 0x696563,
            frisyr: Kal,
            skagg: true,
            rock: 0x9d542c,
            arm: 0x514342,
            byxa: 0x2e3337,
            bredd: 0.228,
            fall: 0.49,
            vid: 0.266,
            ..BAS
        };
        self.kropp(&k);
        self.forklade(0x3d2927, &k);
        self.huva(0x5c5144, 0xb48852, VAV);
        self.axelremmar(LADER);
        // A diagonal sling of kiln splits, tied twice across the back.
        for s in [-1., 1.] {
            self.ror(
                LADER,
                RAK,
                vec3(s * 0.12, 1.405, -0.09),
                vec3(s * 0.11, 1.07, -0.18),
                0.024,
                0.025,
            );
        }
        self.b.m = M4::flytt(vec3(0., 1.21, -0.23)).mul(&M4::rz(-0.88));
        for (x, h, c) in [(-0.093, 0.48, TRA), (0., 0.56, LJUST), (0.093, 0.42, TRA)] {
            self.lada(c, RAK, vec3(x, 0., 0.), vec3(0.045, h, 0.058));
            if self.fin {
                self.lada(REP, RAK, vec3(x, h, 0.), vec3(0.043, 0.006, 0.056));
            }
        }
        for y in [-0.17, 0.17] {
            self.lada(LADER, RAK, vec3(0., y, 0.), vec3(0.144, 0.033, 0.065));
            if self.fin {
                self.lada(
                    MASSING,
                    BRONS,
                    vec3(0., y, -0.068),
                    vec3(0.028, 0.022, 0.007),
                );
            }
        }
        self.b.m = M4::ETT;
        // A long ash rake and a lipped scoop. Keep the iron dark.
        self.hand(-1., |f| {
            f.ror(TRA, RAK, Vec3::Y * -0.71, Vec3::Y * 0.9, 0.022, 0.019);
            f.lada(JARN, BRONS, Vec3::Y * 0.9, vec3(0.18, 0.025, 0.023));
            for i in -2..=2 {
                let x = i as f32 * 0.077;
                f.lada(JARN, BRONS, vec3(x, 0.955, 0.), vec3(0.014, 0.054, 0.018));
            }
        });
        self.hand(1., |f| {
            f.ror(TRA, RAK, Vec3::Y * -0.4, Vec3::Y * 0.26, 0.021, 0.017);
            f.lada(JARN, BRONS, vec3(0., -0.508, 0.), vec3(0.122, 0.133, 0.013));
            for x in [-0.11, 0.11] {
                f.lada(
                    JARN,
                    BRONS,
                    vec3(x, -0.483, 0.038),
                    vec3(0.012, 0.103, 0.03),
                );
            }
        });
    }

    pub(super) fn rim_surveyor(&mut self) {
        const INK: u32 = 0x243450;
        const OCHRE: u32 = 0xdaa54e;
        self.kropp(&Kropp {
            hud: 0xc98a65,
            har: 0xc8b69d,
            frisyr: Knut,
            rock: INK,
            arm: INK,
            krage: LINNE,
            fall: 0.29,
            vid: 0.265,
            ..BAS
        });
        self.krage(0x395476, 1.22, 0.301);
        self.svarv(OCHRE, VAV, Vec3::ZERO, &[(1.215, 0.306), (1.24, 0.3)], 0.72);
        self.fall();
        self.svarv(
            OCHRE,
            VAV,
            Vec3::ZERO,
            &[(0.286, 0.27), (0.317, 0.266)],
            0.75,
        );
        // The forked collar carries a sliding sight, offset from the rod
        // so the tower is visible through the ring.
        self.hand(1., |f| {
            f.stav(LINNE, 1.27);
            f.lada(
                MASSING,
                BRONS,
                vec3(0., 0.73, 0.),
                vec3(0.035, 0.063, 0.034),
            );
            f.ring(MASSING, BRONS, vec3(0.142, 0.73, 0.), 0.124, 0.021, 0.027);
            if f.fin {
                for i in -4..=6 {
                    let y = i as f32 * 0.2;
                    if i == 0 {
                        continue;
                    }
                    f.ror(INK, RAK, Vec3::Y * y, Vec3::Y * (y + 0.066), 0.022, 0.022);
                }
                f.lada(LADER, RAK, vec3(0.142, 0.73, 0.), vec3(0.112, 0.004, 0.004));
                f.lada(LADER, RAK, vec3(0.142, 0.73, 0.), vec3(0.004, 0.112, 0.004));
            }
        });
        self.hand(-1., |f| {
            f.lada(TRA, RAK, Vec3::ZERO, vec3(0.11, 0.019, 0.021));
            f.ror(
                REP,
                VAV,
                vec3(-0.086, 0., 0.),
                vec3(-0.086, -0.43, 0.),
                0.008,
                0.008,
            );
            f.svarv(
                MASSING,
                BRONS,
                vec3(-0.086, -0.43, 0.),
                &[(-0.21, 0.006), (-0.075, 0.069), (-0.01, 0.038), (0., 0.022)],
                1.,
            );
        });
    }

    pub(super) fn wheel_keeper(&mut self) {
        let k = Kropp {
            hud: 0xa96445,
            har: 0x645450,
            frisyr: Kort,
            skagg: true,
            rock: 0x415853,
            arm: 0xb7b9a2,
            byxa: 0x3e4143,
            bredd: 0.224,
            fall: 0.60,
            vid: 0.256,
            bara: true,
            ..BAS
        };
        self.kropp(&k);
        self.sjalett(0x87523b);
        self.forklade(0x715547, &k);
        self.bal();
        // A stone eye sewn to the bib, chalk caught in the pocket seam.
        self.ring(0xdac6a0, VAV, vec3(0., 1.181, 0.177), 0.064, 0.019, 0.01);
        self.lada(LADER, RAK, vec3(0., 1.005, 0.176), vec3(0.103, 0.044, 0.013));
        if self.fin {
            for x in [-0.071, -0.037] {
                self.lada(LINNE, RAK, vec3(x, 1.05, 0.176), vec3(0.01, 0.029, 0.01));
            }
        }
        // Transfer the wheel radius to the quarry with the dividers
        // locked open. The steel points clear both the boot and the floor.
        self.hand(1., |f| {
            let pin = vec3(0.072, 0.30, 0.);
            for s in [-1., 1.] {
                let foot = vec3(0.072 + s * 0.183, -0.465, 0.);
                f.ror(LJUST, RAK, pin, foot, 0.029, 0.021);
                f.ror(JARN, BRONS, foot, foot - Vec3::Y * 0.137, 0.023, 0.004);
            }
            f.lada(JARN, BRONS, vec3(0.072, -0.16, 0.), vec3(0.158, 0.013, 0.016));
            f.ror(MASSING, BRONS, pin - Vec3::Z * 0.044, pin + Vec3::Z * 0.044, 0.058, 0.058);
            if f.fin {
                f.klot(MASSING, BRONS, vec3(0.182, -0.16, 0.027), Vec3::splat(0.021));
                for j in -5..=5 {
                    let x = 0.072 + j as f32 * 0.026;
                    f.lada(LINNE, RAK, vec3(x, -0.153, 0.017), vec3(0.002, 0.006, 0.002));
                }
            }
        });
        // A round-headed mallet for sounding a stone before the lift.
        self.hand(-1., |f| {
            f.ror(TRA, RAK, Vec3::Y * 0.11, Vec3::Y * -0.393, 0.019, 0.017);
            f.klot(0x573928, RAK, Vec3::Y * -0.397, Vec3::splat(0.084));
        });
    }

    pub(super) fn night_keeper(&mut self) {
        const COPPER: u32 = 0xb56b47;
        self.kropp(&Kropp {
            hud: 0xc07d58,
            har: 0xd1b7a3,
            frisyr: Knutar,
            rock: 0x572f48,
            arm: 0x7d4651,
            krage: LINNE,
            fall: 0.37,
            vid: 0.271,
            ..BAS
        });
        self.krage(0x305859, 1.156, 0.298);
        self.halsduk(0xe4a451);
        // The rim lamp has gone pale. A copper backplate shields the
        // house side so the light can be directed across the hollow.
        self.hand(-1., |f| {
            let head = Vec3::Y * 1.032;
            let hook = head - Vec3::X * 0.292;
            f.ror(TRA, RAK, Vec3::Y * -0.638, head, 0.022, 0.017);
            f.ror(COPPER, BRONS, head, hook, 0.023, 0.016);
            f.ror(COPPER, BRONS, Vec3::Y * 0.87, head - Vec3::X * 0.149, 0.014, 0.012);
            let lamp = hook - Vec3::Y * 0.303;
            f.ring(MASSING, BRONS, hook - Vec3::Y * 0.06, 0.071, 0.013, 0.011);
            f.svarv(COPPER, BRONS, lamp, &[(0.098, 0.149), (0.17, 0.044), (0.19, 0.027)], 1.);
            f.svarv(0x97aaa1, RAK, lamp, &[(-0.109, 0.089), (0.1, 0.113)], 1.);
            f.svarv(COPPER, BRONS, lamp, &[(-0.153, 0.074), (-0.105, 0.125)], 1.);
            f.lada(0x643a36, BRONS, lamp - Vec3::Z * 0.094, vec3(0.097, 0.115, 0.014));
            if f.fin {
                for s in [-1., 1.] {
                    f.ror(MASSING, BRONS, lamp + vec3(0.072 * s, -0.114, 0.076),
                        lamp + vec3(0.084 * s, 0.104, 0.09), 0.009, 0.009);
                }
            }
        });
        // A spare wick wound around a wooden bobbin.
        self.hand(1., |f| {
            f.ror(TRA, RAK, Vec3::Y * 0.083, Vec3::Y * -0.347, 0.019, 0.019);
            f.svarv(LINNE, VAV, Vec3::ZERO, &[(-0.321, 0.064), (-0.126, 0.064)], 1.);
            for y in [-0.343, -0.129] {
                f.svarv(LJUST, RAK, Vec3::ZERO, &[(y, 0.082), (y + 0.023, 0.082)], 1.);
            }
            f.ror(LINNE, VAV, vec3(0.059, -0.2, 0.), vec3(0.119, -0.479, 0.), 0.01, 0.008);
        });
    }
}
