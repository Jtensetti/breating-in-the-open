//! Mono loops for spatial sources, and the rain around the listener. Synthesize once, never on a positional update.
use super::{Brus, Filter, HZ};

pub(super) fn ambience(kind: i32) -> Vec<f32> {
    // Continuous flow, spray/steam and irregular transient bursts.
    let (body_hz, air_hz, air_gain, burst_hz, burst_gain, rate, decay) = match kind {
        1 => (780., 2300., 0.19, 1100., 0.88, 17., 0.032), // stream
        2 => (195., 1450., 0.23, 370., 0.38, 5., 0.18),    // plunge pool
        3 => (470., 4250., 0.64, 280., 1.90, 6., 0.075),   // steam and bubbles
        4 => (88., 240., 0.25, 1730., 0.37, 3., 0.014),    // rumble and cracking crust
        5 => (1250., 4700., 0.55, 2900., 0.62, 150., 0.005), // rain, one tick a drop
        _ => return Vec::new(),
    };
    let mut noise = Brus(491 + kind as u32 * 319);
    let [mut body, mut air, mut burst, mut swell] = [(); 4].map(|_| Filter::default());
    let mut envelope = 0.0;
    let mut frequency = burst_hz;
    let fade = (-1.0 / (decay * HZ)).exp();
    let n = 6 * HZ as usize;
    let overlap = HZ as usize / 3;
    let mut samples = Vec::with_capacity(n + overlap);
    for _ in 0..n + overlap {
        if noise.n() < 2.0 * rate / HZ - 1.0 {
            frequency = burst_hz * (1.0 + 0.4 * noise.n());
            envelope = 0.75 + 0.25 * noise.n();
        }
        envelope *= fade;
        let surge = (swell.steg(noise.n(), 1.2, 0.85).0 * 24.).clamp(-0.45, 0.45);
        let flow = body.steg(noise.n(), body_hz * (1.0 + 0.45 * surge), 0.85).1;
        let spray = air.steg(noise.n(), air_hz, 0.91).1;
        let transient = burst
            .steg(noise.n(), frequency * (1.0 - 0.37 * envelope), 0.23)
            .1;
        samples.push((flow + air_gain * spray) * (1.0 + surge) + burst_gain * envelope * transient);
    }
    seal(samples, n)
}

/// Close a loop of `n` samples from a longer take, at one shared loudness.
pub(super) fn seal(mut samples: Vec<f32>, n: usize) -> Vec<f32> {
    let overlap = samples.len() - n;
    // Fade the tail over the start. The resulting seam is two adjacent samples.
    for i in 0..overlap {
        let t = i as f32 / overlap as f32;
        samples[i] = samples[n + i] * (1.0 - t).sqrt() + samples[i] * t.sqrt();
    }
    samples.truncate(n);
    let rms = (samples.iter().map(|x| x * x).sum::<f32>() / n as f32).sqrt();
    for x in &mut samples {
        *x = (*x * (0.13 / rms)).tanh() * 0.82;
    }
    samples
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn five_distinct_loops_with_a_continuous_seam() {
        assert!(ambience(0).is_empty());
        let [stream, falls, steam, lava, rain] = [1, 2, 3, 4, 5].map(|kind| {
            let v = ambience(kind);
            assert_eq!(v.len(), 6 * HZ as usize);
            assert!(v.iter().all(|x| x.abs() < 0.83));
            let energy = v.iter().map(|x| x * x).sum::<f32>();
            let rms = (energy / v.len() as f32).sqrt();
            assert!((0.095..0.112).contains(&rms), "{kind} RMS {rms}");
            assert!(v.iter().sum::<f32>().abs() / (v.len() as f32) < 0.001);
            let steps = v.windows(2).map(|p| (p[1] - p[0]).powi(2)).sum::<f32>();
            let seam = (v[0] - v[v.len() - 1]).abs();
            assert!(
                seam < 5.0 * (steps / v.len() as f32).sqrt(),
                "{kind} seam {seam}"
            );
            steps / energy
        });
        // Hiss is brighter than a brook, spray brighter than a low rumble.
        assert!(
            rain > stream && steam > stream && stream > falls && falls > lava,
            "stream {stream}, falls {falls}, steam {steam}, lava {lava}, rain {rain}"
        );
    }
}
