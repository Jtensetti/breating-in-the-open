---
name: veyr-character-design
description: >-
  Use for Veyr character silhouettes, wardrobe identity, body proportions, posing, stiff arms, stance and weight transfer from an approved character plate to a rigged 3D model.
---

# Direct the whole character

**Current cast.** For face and body work follow [Character acting 02](../../../design/veyr-wardrobe-3d/portrait/acting/README.md) first. Use `portrait/acting/ensemble.py` for current exports and the full acting checks for sign-off. The Living examples below are the comparison baseline. Keep the approved source rigs intact.

Start with the project router. Follow the setup in `design/veyr-wardrobe-3d/portrait/living/README.md`. Commands below run from `design/veyr-wardrobe-3d` with a fresh `$target`.

1. Read the matching ID in `../veyr-wardrobe/catalog.json` and its turnaround. Record the people, faction, age, silhouette, identifying equipment, stance and motion constraints. Keep these tied to the ID. An absent plate or a digest mismatch calls for finding the right source.
2. Use the [driver study](../../../design/veyr-wardrobe-3d/portrait/studies/v115/README.md) for the *level of finish*. Identify one point of focus, one load-bearing leg and one secondary action for this actor. A carried load, beak, wing or tail changes the balance. Retain the plate's build and proportions.
3. Edit `portrait/living/pose.py` for motion. Move the pelvis toward the supporting ankle, solve the two leg chains against their original contacts, counter the pelvis with the chest and release each shoulder, elbow and wrist independently. Check the hands against pockets, belts and weapons throughout the loop. Never change the bind pose to relax an idle.
4. Preserve the rig hierarchy and clip set. Use stable variation keyed to the actor so a group has different breath, glance and support timing. Protect authored wing, tail and garment controls. Send the gaze beat to `veyr-facial-animation`.

## Inspect the result

```sh
python3 portrait/living/actors.py build "$target" V115 111 411 711
python3 portrait/living/review.py body "$target/rigged" "$target/stance.png"
python3 portrait/living/review.py gallery "$target/rigged" "$target/group.png" V115 111 411 711
mkdir "$target/sources"
for id in V115 111 411 711; do cp "rigged/$id.glb" "$target/sources/"; done
python3 portrait/living/feet.py "$target/sources" "$target/rigged" --report "$target/feet.json"
```

Compare equal-scale front and rear views, then watch a full loop. Reject a broken wrist, sliding contact, pinched knee, identical timing across bodies or a face obscured by a collar. Report the actor ID, support side, largest measured contact deviation, a visible improvement and any remaining clipping. Use `veyr-character-audit` for the whole roster.
