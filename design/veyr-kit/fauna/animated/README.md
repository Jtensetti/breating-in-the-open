# Veyr • animated field studies

These 21 standalone GLBs contain 48 clips. Open a file in Blender or load it with Godot 4.8. The [kit gallery](../README.md) still uses the original rigid assets. The game client, hit rules, server IDs and spawning logic are unchanged.

![The 21 reimported models, each fitted to its own frame](studies.jpg)

## Play the clips

Launch the [standalone viewer](viewer.gd) from the repository root with Godot 4.8. The first menu selects a model. The second selects a clip. Drag the slider to pause and inspect a pose. Drag the model to orbit, scroll to zoom and press R to reset. For the Stifling, move to 0.45 s in Claw and look down the attack lane.

```sh
godot --path design/veyr-kit res://fauna/animated/viewer.tscn
godot --headless --path design/veyr-kit res://fauna/animated/viewer.tscn -- --check
```

The second command checks model switching, seeking, bone movement and playback state. It does not evaluate display quality. The existing gallery scene remains the default. See [asset tools](../../asset-tools.md) for the authoring and review workflow.

## What moves

All 21 have an Idle clip. The four newly modelled creatures are [Gallopenny](Gallopenny.glb), [Knellworm](Knellworm.glb), [Stifling](Stifling.glb) and [Orrek](Orrek.glb). The other seventeen use the gallery geometry or the [original Pibble](../../../veyr-study/Pibble.glb). Each kit model is now a single skinned mesh with a skeleton, vertex colours and the original attachment positions. Hard sections follow one bone. Selected flexible surfaces blend into their anchors. Pibble also has new folded fur, fingers and ear insets.

| Asset | Other clips | What to check in motion |
| --- | --- | --- |
| [Pibble](Pibble.glb) | SetDown | The nose dips before both hands lower the stone. The stone stops before the paws separate. |
| [Whifflet](Whifflet.glb) | CatchUpdraft | The two ears bank as the body lifts. |
| [Mosswick](Mosswick.glb) | BrushSeed | The leaves whip back after the head lowers. |
| [Gallopenny](Gallopenny.glb) | Listen, Walk | The mane falls to one side. Ear, tail and hoof timing differ. Seat1 is bareback. |
| [Brindlehorn](Brindlehorn.glb) | StormWarning, Walk | The antler tips vibrate after the neck rises. |
| [Bellowram](Bellowram.glb) | Rumble, Walk | The throat swells below the jaw. Two grips follow the horns. |
| [Copperjaw](Copperjaw.glb) | BiteOre | The mandibles open then snap toward the ore. |
| [Gullump](Gullump.glb) | FillPouch | The pouch expands ahead of the load point. |
| [Drellak](Drellak.glb) | TestGrip | Three pairs of climbing feet curl at staggered times. |
| [Snowmantle](Snowmantle.glb) | Scent | The muzzle rises and turns above the heavy shoulders. |
| [Orrumbel](Orrumbel.glb) | ShiftLoad | The back and all five perches move across the planted feet. |
| [Skerrick](Skerrick.glb) | Spread | The tail counters the extension of both wings. |
| [Ferryback](Ferryback.glb) | Paddle | The rear paddles lag the front pair. |
| [Duneskip](Duneskip.glb) | SandSweep | The front flippers lift clear of the sand. |
| [Siltwhale](Siltwhale.glb) | Dive | The dorsal tow point follows the pitch of the body. |
| [Wickmoth](Wickmoth.glb) | SeekAir | Wing beats, antennae and pollen carrier move together. |
| [Cradle Ray](CradleRay.glb) | Bank | The streamers lag the turn. |
| [Vaskyr](Vaskyr.glb) | RaiseQuills | Quills lift as the wrists fold. |
| [Stifling](Stifling.glb) | Rush, Claw | Kind 5. The forearms open and close on the 0.45 s cue. ClawTipL and ClawTipR are visual references. |
| [Knellworm](Knellworm.glb) | Crawl, Bore | Three toothed rings articulate independently on a curved spine. |
| [Orrek](Orrek.glb) | Draw, Pour | Kind 17. The six-metre colossus pulls both chains inward over three seconds. LockL and LockR follow the bronze yokes. |

These models cover 19 of the 48 species in [B-02](../../../../docs/BESTIARY.md) plus two combat actors. The count excludes variant skins. The next missing rideable and raid forms in [M-01](../../../../docs/MOUNTS.md) are Grudgeback and The First Breath. The latter is a temporary climbing encounter. See [D-07 and D-11](../../../../docs/DUNGEONS.md), [Orrek's boards](../../../../docs/plates/L1.webp) and [A-05](../../../../docs/ART_DIRECTION.md).

## Animation contract

- Metres, +Y up, +Z forward, +X left. The older Pibble preserves its original mirrored paw and ear labels. The actor owns world travel. Set the loop mode explicitly in the importer. Play SetDown and Claw once. The rest can repeat for inspection. Trigger attacks from the simulation.
- Walk advances 1.14 m per cycle on Gallopenny, 0.89 m on Brindlehorn and 1.05 m on Bellowram. Sample by distance travelled over the supporting surface. All three have four offset contacts and a 60% stance. Rush covers 1.6 m in 0.32 s.
- In the Pibble study the pebble is part of the skin. Hand off to a separate world object at release before the actor travels. A reset would return the preview pebble to the hands. Likewise, a named grip or seat is only a transform. Validate rider reach, load, headroom and collision before enabling it.
- The animal studies show authored cues. Chains, hair, cloth, seeds, heat, pressure, damage and sound still need the corresponding live responses. Only the three mounts have four-beat walk clips. There are no distance meshes in this directory.

## Rebuild and verify

Use Python 3.12 with NumPy, SciPy and OpenCV, Blender 4.3.2 and Godot 4.8. Run here in a disposable checkout. The builders replace their own GLBs. Blender loads the exports from disk for the camera pass.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python3 field.py
python3 gallopenny.py
python3 stifling.py
python3 orrek.py
blender -b --factory-startup --python-exit-code 1 -P knellworm.py
godot --headless --script "$PWD/smoke.gd" -- "$PWD"
frames="$(mktemp -d)"
SIZE=420 SPP=5 blender -b --factory-startup --python-exit-code 1 -P render.py -- "$frames"
python3 audit.py "$frames"
bash sheet.sh "$frames"
```

The optional sheet uses ImageMagick 6 and Cormorant Garamond Bold. For individual sequences, set `ACTION=Walk FRAMES=48` on the render command and put `Gallopenny` after the output directory.

[Godot](smoke.gd) checks actual skin bindings and 17 playback positions per clip. The [independent audit](audit.py) reads the GLB bytes, validates skinning and indices, resamples the skeleton near 120 Hz and evaluates 25 skinned poses per clip. It checks loop seams, the pebble handoff position, claw timing and the original socket positions. On level ground, the largest measured fore-aft stance drift across the three Walk clips was 0.0191 mm. This measures authored motion with matching forward speed, without slopes, riders or world interpolation.

OpenCV checks five alpha masks per model for empty renders, clipping and visible movement. The peak mask value in [audit.json](audit.json) is the largest changed pixel count relative to the first mask area. It is not a similarity score. Negative local heights are expected in flight, swimming and the Siltwhale dive. The ground-contact check for the other actors tolerates 0.5 mm. No full mesh collision audit, frame-time claim or gameplay approval is implied.
