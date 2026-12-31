---
name: veyr-facial-animation
description: >-
  Use for the Veyr face, stare, eye alignment, eyelids, blink, gaze leading a head turn, expression asymmetry and facial state getting stuck when Godot changes animations.
---

# Give the actor a point of attention

**Current cast.** For face and body work follow [Character acting 02](../../../design/veyr-wardrobe-3d/portrait/acting/README.md) first. Use `portrait/acting/ensemble.py` for current exports and the full acting checks for sign-off. The Living examples below are the comparison baseline. Keep the approved source rigs intact.

Start with the project router. Follow the setup in `design/veyr-wardrobe-3d/portrait/living/README.md`. Commands below run from `design/veyr-wardrobe-3d` with a fresh `$target`.

Start in `portrait/living/expression.py`. Use V115 as a timing and expression reference. A different face needs its own landmarks. Keep a masked actor as a control.

1. Locate lids, eye whites, iris, pupil and catchlight in bind space. Verify a bounded pair of eye regions and compatible primitives on both sides. Preserve existing morphs. If a visor, painted atlas or ambiguous surface prevents isolation, return `preserve` and mark the ID for a hand-authored pass.
2. Establish the neutral expression before animating. Let the upper lid cover part of the iris, keep the lower lid in contact and share one fixation between the eyes. Check the gaze from the front and at three quarters. The V115 lids have different rest heights and the mouth lifts gently on one side.
3. Synchronize `timing` with `pose.glance`. The current gaze leads the head by 0.048 of a loop. Blink quickly, open more gradually, damp the look while shut and match first and final samples. Preserve the pupil under the moving lid. Use small opposing glances to prevent a permanent sideways bias.
4. Keep target names, counts and order identical across primitives on each mesh. Key every added face weight to zero in each of the four other clips. Godot can retain the last weight when the incoming clip omits a track.

## Verify the handoff

```sh
python3 portrait/living/actors.py build "$target" V115 711 411
python3 portrait/living/review.py face "$target/rigged" "$target/eyes.png"
python3 portrait/living/review.py movie "$target/rigged" "$target/idle.mp4"
godot --headless --script "$PWD/portrait/living/check_godot.gd" -- "$target/rigged" "$target/godot.json"
```

Watch the blink at quarter speed and the loop at normal speed. Reject crossed gaze, white flashes, exposed iris on closure, frozen smile or a residual weight after leaving idle. Report `driver`, `paired` and `preserve` counts separately, plus transition failures. Keep action-specific acting and dialogue as separate work.
