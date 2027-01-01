# V105 live crest response

Source head: `724c9772723189a466bb1cdb9726a0e726bea6d2`  
Source GLB SHA-256: `1aaa5232d473d72b401a83e8f4638d4516290b43849761acd280ffb0b2c4e83a`

## Scope and ownership

The actual imported V105 skeleton has one legitimate unkeyed secondary chain: `head -> crest`. The release layer owns only `crest`, at a 4 degree aggregate limit and 1.60 Hz hair response. `Short crest` is the only moving named section.

The animator continues to own the head, both horns, both hands, both rigid tool cases, trousers, thighs, shins, feet, heel coils, shoes, webbing, vest, collar and authored `action_V105_points` squat. The live layer does not turn the crest into an action controller.

## Captures and collision evidence

Each scenario captures the five actual GLB clips plus a 360-frame crossfade at 60 Hz: 129 action + 145 idle + 41 run + 73 turn + 61 walk + 360 crossfade = **809 paired authored/live poses**. Every paired pose contains every named V105 section; the moving crest is compared against all 35 other named sections, or **28,315 named-section pair/poses per scenario**.

| Scenario | Peak crest movement | Introduced BVH intersections | Backoffs | Unsafe authored baselines |
|---|---:|---:|---:|---:|
| gust | 7.5185 mm | 0 | 0 | 0 |
| reverse | 7.5233 mm | 0 | 0 | 0 |
| still | 0.000239 mm | 0 | 0 | 0 |
| unguarded release calibration | 7.5185 mm | 0 | 0 | 0 |
| unguarded 25-degree overdrive | 46.7236 mm | 0 sampled | n/a | n/a |

Blender BVHs audit the actual CPU-skinned imported triangle surfaces at the captured instants. This is discrete evidence, not continuous collision closure. The 23 fitted skin-weighted point probes are conservative runtime backoff guards; they are not described as triangle proof. No local triangle patch was needed for this isolated crest.

The overdrive trace is deliberately rejected despite zero sampled introduced intersections. It bypasses the production guard and uses 25 degrees instead of V105's fitted 4-degree budget. A calibration-only, guard-bypassing trace is not releasable, and its 809 discrete samples cannot establish continuous-time safety.

## Godot 4.8 lifecycle

The lifecycle test completed **21,153 checks with 0 failures**. It covers stale-hash rejection, exact begin/end/reset restoration, duplicate-call rejection, animator-owned bone invariance, dry/wet response, frozen hold, thaw, long-hitch rejection and fitted guard negative controls. The forced angular sweep rejected 12 of 108 out-of-budget poses; weighted coincident-point controls rejected 8 of 8. Dry peak was 3.4793 degrees, wet peak 3.4195 degrees, frozen reversal drift 0 degrees and thaw change 5.9496 degrees.

## Plate-specific action check

Independent 60 Hz measurements of 129 authored/live action pairs found:

- both knees: 21.3560–87.5985 degrees, 66.2424 degrees travel;
- captured hip descent: 126.2223 mm;
- both foot-to-coil joints: 95.8508–113.9971 mm, 18.1464 mm compression;
- both lowest shoe planes: 0.0795 mm total jitter across the squat;
- left metallic hand to left tan case: 11.3887 mm minimum sampled mesh-vertex gap, no triangle-overlap frame;
- maximum live drift on the explicitly action-owned bones and sections: exactly 0 matrix units / 0 mm.

The earlier pose report's 0.887 mm hand-to-case point metric is retained as provenance but not substituted for the independent mesh-to-mesh result. They are different methods. The action gate accepts the visible reach, not a physical grip claim.

## Visual review

The montage uses shared authored/live cameras at action frame 64 (the 60 Hz counterpart of pose-sheet frame 32). Front, quarter and rear views are accompanied by crest/horn/collar, metal-hand/case and heel-coil close-ups. The crest response is subtle; horns, face, collar, case reach, knees, shoes and coils remain pose-matched.

Against the concept, the orange cropped vest, broad webbing, dark balloon trousers, tan cases, metallic left arm, short white crest and heavy curled horns preserve the main read. The model remains visibly lower-poly than the painting: freckles, wear, seams and small fasteners are reduced; the vest opening and torso volume are less pronounced; hair and horn ridges are blockier. These are source-model limits, not live-layer regressions.

## Limits

- Captures are CPU-skinned pose samples, not continuous physics or cloth simulation.
- The montage approximates imported materials in Blender; it is not Godot GPU or hardware-performance evidence.
- Heel planting is a stable lowest-vertex plane, not a contact-force solve.
- This isolated package does not modify the source GLB, production status, material registry or game client.
