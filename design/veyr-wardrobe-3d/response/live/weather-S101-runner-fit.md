# S101 · Current Runner live-response trial

This isolated trial adds bounded secondary response to the existing verified
S101 rig without changing its GLB, authored animations, source model,
materials, portrait, LODs, production status, or client.

## Ownership

The live layer owns exactly four single-bone response chains:

- `cuff.L` under `forearm.L`
- `cuff.R` under `forearm.R`
- `thread` under `head`
- `chain` under `ear.R`

Those bones affect six named moving sections: both gathered cuffs, both yellow
tab assemblies, the nape drop, and the ear drops. The tab meshes are included
because they have real cuff weights; excluding them would make an incomplete
moving-mesh audit.

All split-sole, leg, and prosthetic mechanics remain authored. In particular,
the layer does not own `Inner.L/R`, `Outer.L/R`, `Sole.L/R`, foot, shin, thigh,
`shell`, or any mechanical upper-arm, forearm, or hand bone. It therefore
cannot invent foot planting or alter the prosthetic arm's authored motion.

## Guard and material response

Fifty topology-derived, skin-weighted point-pair guards were fitted from all
authored poses. They include direct left gathered-cuff guards against the
forearm casing, hinge, mechanical root, shoulder cup, upper casing, sleeve,
and yellow tabs. No exact local triangle patch was needed.

The two cuffs use the shared silk response. The nape drop uses the hair
response. The ear-drop joint uses the cordage response as an articulation
proxy for its flexible suspension, not as a claim that the metal or jade
components deform.

Wet state attenuates the additive motion, frozen state holds it, and thaw
resumes it. The authored local pose is restored before every animation
evaluation.

## Full sampled audit

Godot 4.8 captured 809 paired authored/live poses at 60 Hz: all five authored
clips (`action_S101_line_change`, idle, walk, run, turn) plus a 360-frame
crossfade sequence. Blender compared every moving named section with every
other named section: 261 pairs and 211,149 pair-poses per scenario.

| Scenario | Introduced sampled triangle contacts | Unsafe authored bases | Proxy backoffs | Peak motion |
|---|---:|---:|---:|---:|
| Gust | 0 | 0 | 4 | 4.957 mm |
| Reverse gust | 0 | 0 | 2 | 4.953 mm |
| Still air | 0 | 0 | 0 | 0.000239 mm numerical maximum |
| Unguarded calibration | 0 | 0 | 0 | 4.957 mm |

The Godot lifecycle test completed 23,544 checks with zero failures. It
included stale-hash rejection, exact pose restoration, explicit sole and
prosthetic non-ownership, wet attenuation, freeze/thaw, 102/432 forced angular
guard rejections, and 36/36 weighted coincident-probe rejections.

## Action-specific measurements

Each sole has two distinct named contact-area meshes. Inner and outer pad
centroids remain separated by approximately 69.087 mm on each foot. Their
lowest vertices stay coplanar to within 0.0012 mm throughout the action, which
is consistent with two simultaneous geometric contact areas per sole.

The lowest split-pad proxy transfers between feet: left-minus-right height
ranges from -120.410 mm at frame 108 to +120.410 mm at frame 20, crosses sign
17 times, and has the left foot lower for 65 frames and the right lower for 64.
This is a geometric weight-transfer proxy only; no mass, pressure, friction,
balance, line, or contact solver is present.

Across all 129 action frames, the smallest live nearest-vertex gap from the
left gathered cuff to the four named metal-arm sections is 9.767 mm, against
the forearm casing. The full BVH audit found no introduced cuff/metal triangle
intersection in any final scenario.

## Evidence boundary

- Audits are discrete 60 Hz Blender BVH checks, not continuous collision.
- Split-pad heights and sleeve gaps are geometric proxies, not physical
  contacts or weight distribution.
- The matched montage is a Blender CPU-skinned comparison using approximated
  source albedo/metallic/roughness. It is not a Godot GPU capture.
- No GPU, hardware-performance, or global model result is claimed.

Commands and acceptance evidence are in
`weather-S101-runner-evidence/verification.md`.
