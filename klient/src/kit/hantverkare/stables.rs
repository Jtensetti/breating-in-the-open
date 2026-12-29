//! A second trade can be read from what each stable keeper carries.
use super::*;

impl F {
    pub(super) fn drover(&mut self, hand: usize) {
        let home = hand % 4;
        let coast = hand >= 4;
        let profile = [
            Some(1),
            Some(2),
            Some(3),
            Some(0),
            Some(3),
            Some(0),
            None,
            Some(1),
        ][hand];
        let lining = [0xe48848, 0x7bb995, 0xdcd1ae, 0xf2bc62][home];
        let coat = Kropp {
            rock: callings::CLOTH[home],
            arm: if coast { lining } else { LINNE },
            krage: lining,
            bredd: [0.20, 0.18, 0.218, 0.19][home],
            fall: [0.54, 0.73, 0.38, 0.68][home],
            vid: if coast { 0.261 } else { 0.235 },
            bara: home == 1 || home == 3,
            frisyr: Knut,
            ..BAS
        };
        self.resident(coat, profile);
        self.rem(LADER);
        if home == 2 {
            self.krage(0x99a9b5, 1.24, 0.294);
        }
        if self.fin {
            self.bal();
            self.ring(MASSING, BRONS, vec3(0., 1.17, 0.18), 0.042, 0.012, 0.008);
        }

        self.hand(1., |f| match hand {
            0 => {
                // Pella brings an open basket with a long split loaf.
                f.korg(Vec3::ZERO, 0.162, None);
                f.klot(
                    0xc67637,
                    RAK,
                    vec3(0.018, -0.146, 0.),
                    vec3(0.181, 0.079, 0.099),
                );
                if f.fin {
                    for x in [-0.08, 0., 0.08] {
                        f.lada(
                            0xf7cd83,
                            RAK,
                            vec3(x, -0.078, 0.),
                            vec3(0.014, 0.008, 0.032),
                        );
                    }
                }
            }
            1 => {
                // Cam has unbuckled the corroded rings and kept the old girth.
                for side in [-1., 1.] {
                    f.ror(
                        LADER,
                        RAK,
                        Vec3::ZERO,
                        vec3(side * 0.082, -0.284, 0.),
                        0.024,
                        0.024,
                    );
                    f.ring(
                        JARN,
                        BRONS,
                        vec3(side * 0.082, -0.349, 0.),
                        0.078,
                        0.016,
                        0.016,
                    );
                }
            }
            2 => {
                // A broken sledge runner with a turned-up shoe.
                f.lada(LJUST, RAK, vec3(0., 0.052, 0.), vec3(0.036, 0.523, 0.047));
                f.ror(
                    TRA,
                    RAK,
                    vec3(0., 0.54, 0.),
                    vec3(0., 0.71, 0.134),
                    0.052,
                    0.031,
                );
                f.lada(JARN, BRONS, vec3(0., 0.46, 0.), vec3(0.044, 0.057, 0.056));
            }
            3 => {
                // Moss's brass rain measure, open to the sky.
                f.stav(TRA, 0.35);
                f.svarv(
                    MASSING,
                    BRONS,
                    Vec3::ZERO,
                    &[(0.31, 0.04), (0.52, 0.111)],
                    1.,
                );
                f.ring(LADER, RAK, vec3(0., -0.09, 0.), 0.081, 0.012, 0.018);
            }
            4 => {
                f.hammare(JARN, BRONS, vec3(0.113, 0.054, 0.055));
                f.lada(
                    0x34263f,
                    RAK,
                    vec3(0., -0.275, 0.),
                    vec3(0.031, 0.046, 0.032),
                );
            }
            5 => {
                // A long, narrow creel under a gathered mouth.
                f.ror(REP, VAV, Vec3::ZERO, vec3(0., -0.144, 0.), 0.019, 0.049);
                f.svarv(
                    LJUST,
                    VAV,
                    Vec3::ZERO,
                    &[(-0.57, 0.086), (-0.266, 0.14), (-0.127, 0.048)],
                    0.82,
                );
                if f.fin {
                    for y in [-0.458, -0.382, -0.306] {
                        let r = 0.143 + (y + 0.266) * 0.18;
                        f.svarv(
                            LADER,
                            VAV,
                            Vec3::ZERO,
                            &[(y, r), (y + 0.016, r + 0.003)],
                            0.82,
                        );
                    }
                }
            }
            6 => {
                // Ona carries a rolled quilt tied with two contrasting straps.
                f.lada(LADER, RAK, vec3(0., -0.069, 0.), vec3(0.022, 0.079, 0.019));
                f.ror(
                    0xa74342,
                    VAV,
                    vec3(0., -0.231, -0.217),
                    vec3(0., -0.231, 0.217),
                    0.124,
                    0.124,
                );
                for z in [-0.156, 0.122] {
                    f.ror(
                        LINNE,
                        VAV,
                        vec3(0., -0.231, z),
                        vec3(0., -0.231, z + 0.034),
                        0.131,
                        0.131,
                    );
                }
            }
            7 => {
                // Jory's forked pole and its piece of old canvas.
                f.stav(TRA, 0.78);
                f.ror(
                    TRA,
                    RAK,
                    vec3(0., 0.56, 0.),
                    vec3(0.129, 0.78, 0.),
                    0.025,
                    0.015,
                );
                f.lada(
                    lining,
                    VAV,
                    vec3(0.126, 0.388, 0.),
                    vec3(0.132, 0.082, 0.013),
                );
                f.lada(
                    0xba5440,
                    VAV,
                    vec3(0.209, 0.21, 0.),
                    vec3(0.049, 0.11, 0.013),
                );
            }
            _ => unreachable!(),
        });
        if hand == 4 {
            self.hand(-1., |f| {
                f.ring(JARN, BRONS, vec3(0., -0.238, 0.), 0.245, 0.013, 0.032)
            });
        }
    }
}
