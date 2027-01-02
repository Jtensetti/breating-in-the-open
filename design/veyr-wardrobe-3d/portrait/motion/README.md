# Veyr · Individual motion 03

[All 213 performers](CAST.md) • [Animation files](rigged/) • [Results](evidence.json)

![Eight performances from the exported character files](cast.jpg)

Open [The Copper Heiress](rigged/V405.glb) in Blender or Godot. Play `walk-loop` in profile, then watch the backs of her boots from behind. Each bank of flounces has its own motion. In `greeting`, the heiress notices the visitor, turns slightly and offers a hand. Compare her with [the ferry bailiff](rigged/241.glb), who has a shorter, faster step and raises a hand in salute, and [the elf in mourning](rigged/142.glb), who takes longer over each step and bows.

## What plays

Every GLB carries ten clips on its original skeleton. The in-place cycles travel along local +Z in glTF coordinates. For the design study, use the speeds in [build.json](build.json) under each ID’s `direction.walk_m_s` and `direction.run_m_s`. They match the animated distance and cycle length. If the character controller sets a different speed, match the clip rate to the travel distance or use stride warping. Gameplay speed and balance remain the controller’s responsibility.

| Clip | Playback |
| --- | --- |
| `idle-loop` | Loop. A revised performance with a personal breathing rhythm, a side of support, an attention cue and a hand pose. |
| `walk-loop` | Loop. Left contact at phase zero, right at half a cycle. Contact covers 58% of a stride per foot. |
| `run-loop` | Loop. Shorter contact and a flight phase. Contact covers 36% per foot. |
| `turn` | Play once. Preserves the underlying plate's turning steps, with a new lead, posture and follow-through. |
| `greeting` | Play once. Enter and leave with a short crossfade. The active hand accounts for its other job in the plate. |
| `action_…` | The character's existing occupation or plate action. |
| `source-idle`, `source-walk`, `source-run`, `source-turn` | Original Acting 02 clips retained for comparison, with explicit defaults on additional shape channels. |

The direction combines 12 gait families and ten responses with individual joint angles, lead side, timing, hip travel, posture, shoulder rotation, wrist lag and gaze. The body and clothing come from the plate. Matching styles can still produce different motions. These are procedurally authored performances. The deterministic per-ID timing can be rebuilt from the same sources.

[Direction](direction.py) assigns the cues. [Steps](steps.py) solves each pair of legs, including the additional tarsal joint in Birdfolk. It integrates the effective rolling radius at the actual sole. [Travel](travel.py) directs arms, trunk and secondary joints. [Gestures](gesture.py) layers attention and responses onto existing weight shifts. [Hands](hands.py) adds opening and soft grip shapes to 190 actors. Birdfolk use their wing rig. 911 and V108 retain their existing hand surfaces. These are grouped deformations, with no independent finger skeleton.

For unsynchronised crowds, start loops at different phases per instance. Play a gesture on a visitor cue instead of looping it. Keep additional head and face modifiers off when inspecting the authored takes.

## Rebuild

The 213 ready-to-use GLBs are in this folder. To rebuild from the design checkout, use the [Acting 02](../acting/README.md) inputs from commit `3cf0d7d3b7e9e6ae105922a90eb764626f9a315a`. The builder verifies each input against the Acting 02 SHA-256 manifest. The test run used Python 3.12, NumPy 2.3.5, SciPy 1.17.0 and Godot 4.8.

```sh
set -eu
cd design/veyr-wardrobe-3d
export OPENBLAS_NUM_THREADS=1
base="$(mktemp -d)"
out="$(mktemp -d)"
python3 portrait/acting/ensemble.py build "$base"
python3 portrait/motion/build.py "$base/rigged" "$out"
python3 portrait/motion/inspect_cast.py "$out/rigged" "$out/check.json"
godot --headless --script "$PWD/portrait/motion/probe.gd" -- "$out/rigged" "$out/godot.json"
python3 portrait/motion/verify.py "$base/rigged" "$out"
```

With a prebuilt Acting 02 archive, set `base` to the extracted folder and skip the first build. Use a fresh output directory. For a smaller build append IDs to the motion build command. Final verification requires all 213.

## Evidence and limits

[Godot](godot.json) loaded 213 models and sampled 2,130 clips, 1,278 crossfades and 639 loop boundaries. [Independent measurements](check.json) cover 122,901 skeletal keys and 121,836 midpoints across the five new motions. Both tests found 213 distinct rotation signatures for each motion after removing size and duration. Similar silhouettes and related beats can still look alike. The largest sampled floor penetration on the flat stage was 0.225 mm or less in the walk and 0.398 mm or less in the run.

This is a close-range design set. The studio tests do not certify every possible sleeve, prop, hair, wing or garment collision. The turn inherits the original foot placement. The contact numbers apply to idle, walking and running. Retest slopes, grip alignment, wind and wet fabric, distant meshes, crowds and transitions in the client before replacing any production asset. The game client, original assets and production register are unchanged.
