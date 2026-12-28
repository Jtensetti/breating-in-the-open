# The road back from The Bellfoundry

28 December 2026 · [Veyr camera study](STAGE2_ROADS.md) · [Reference atlas at ab71ded](https://github.com/Jtensetti/breating-in-the-open/blob/ab71dedce13c3965f5c46f45e952b9989bc60f57/design/world-reference/README.md)

A traveller from Old Kettle gets a good look at the cart’s maker’s mark. Someone returning from The Bellfoundry sees the back of the cart. That difference matters more than adding another object to the verge.

## Which side faces the road?

In [W026](https://github.com/Jtensetti/breating-in-the-open/blob/ab71dedce13c3965f5c46f45e952b9989bc60f57/design/world-reference/notes/quel-thalas.md#w026), the gap in the canopy carries a line across several clearings. At ground level in Veyr, the cooled spill can do that work between the bell and the mould. It stops short of the broken cart.

The table describes the three original plates in archive 28, source `46b29a9`. Each approach starts **15 m along the road before the nearest point to the object**, six seconds away at a steady jog. An angle of 0° looks squarely at the mark. At 90° it is edge-on.

| Object | Road station from Old Kettle | Distance off road | From Old Kettle | From The Bellfoundry |
|---|---:|---:|---:|---:|
| Cart | 108.0 m | 6.9 m | 10.1° | 147.2° |
| Mould | 204.1 m | 10.2 m | 49.5° | 77.9° |
| Bell | 257.3 m | 7.5 m | 52.8° | 78.9° |

To reproduce, project each [object centre onto the cart road](../karna/src/varld/foundry.rs) and sample the centreline 15 m either side of that station. Transform the [middle diamond](../klient/src/modeller/spill.rs) at local (0, 0, 0.062) and its +Z normal through the plate, object tilt and [placement yaw](../klient/src/lib.rs). In the horizontal plane, measure the angle between the transformed normal and the vector from the diamond to each sample. These angles omit camera offset, terrain, grass and intervening bodies. They measure orientation alone.

**Next pass.** Walk back towards the village and keep the first frame before turning at each site. At the bell, follow the broken metal uphill with the stamp out of view. If the track looks like an ordinary path, expose the jagged lip of the pour at the mould. At the cart, look for a failed repair from behind. A torn binding trailing from a wheel would relate the wreck to the work without asking the traveller to read another badge. Repeat with a grazing animal in front of one clue.

## From the actual game camera

The [208 m follow-up](https://github.com/Jtensetti/breating-in-the-open/blob/c334cd73aa81018f206b012e38c05f8fb2e70327/design/world-reference/README.md#the-game-camera-at-208-metres) asked whether the casting bed would draw a turn. In archive 29 the crew left two broken pieces of the mould’s brass rim on the worn shoulder. The binding on the far wheel hangs loose. Neither object moves the path, the stamp or the edge of the firebreak. Iona, Bea, Ren and Joss can each be heard in passing with the ordinary talk action. Joss remembers whether the clapper made it home whole.

The [outbound](stage2/foundry-camera.jsonl) and [return](stage2/reverse-camera.jsonl) recordings came from two new characters walking the road in the signed Mac build at `03cec1e`. Both runs used four simulation steps per normal interval. Each pair preserves arrival before the deliberate inspection turn. The headless camera reported a square 1,280 × 1,280 viewport, 62° vertical field of view on arrival at the mould and no rendered pixels. The earlier [1280 × 720 images](STAGE2_ROADS.md) predate this change. A different aspect ratio changes the horizontal field of view.

| Measured camera pose | What the projection establishes |
|---|---|
| Outbound, 130 m | Both heads of the new sails are in the camera frustum. The centre of the gate may project there too. The ridge hides the gate in the separate terrain test. |
| Outbound, 170 m | The mould’s centre is ahead and right of the player in this camera. |
| Outbound, 208 m | The mould aim point is 0.117 m behind the camera plane before the turn. Increasing the field of view alone cannot bring it back. The turn places it near the centre. |
| Inbound, 256 and 235 m | The mould projects inside the first view and just beyond the left edge of the second. Inspect the verge earlier on the way back. |

The three deliberate inspection turns in each direction contain their intended aim point. No pose can show whether someone would turn of their own accord. Projection does not account for grass, animals, fog or other surfaces. Compare the shoulder from one station earlier when the renderer is next available. Preserve ordinary movement and the weather in each run.

### How much of the mould clears the ridge?

The [camera replay](../klient/src/sightlines/viewport.rs) projects the actual near-detail object triangles with back-face culling and near clipping. A depth buffer keeps the nearest surface at each sample centre. The pass then tests that surface against every relevant grid and diagonal crossing of the native terrain. The first count is the silhouette remaining over terrain. The second is the same object alone. Neither includes foliage, other objects, smoke, screen overlays or shading.

| Camera | Recorded square viewport, 1,638,400 samples | Same transform replayed at 16∶9, 921,600 samples |
|---|---:|---:|
| Outbound at 170 m, road | 2,872 / 3,192 | 901 / 1,022 |
| Outbound at 208 m, road | Outside | Outside |
| Outbound at 208 m, inspection | 14,471 / 16,483 | 4,593 / 5,233 |
| Inbound at 235 m, road | 1,657 / 1,896 | 1,385 / 1,576 |
| Inbound at 208 m, road | Outside | Outside |
| Inbound at 208 m, inspection | 15,106 / 17,166 | 4,790 / 5,443 |

The inbound 235 m pose shows why a centre test can mislead. The centre lies outside the square viewport, but part of the near rim still clears the terrain inside the frame. The outbound 170 m pose has a different problem. About 90% of the projected mould clears the ridge, yet it occupies only 0.18% of the recorded viewport. The 16∶9 column is a calculation with the same vertical field of view. Actual game frames are still needed.

Run `cargo test --frozen -p klient sightlines -- --nocapture` to reproduce the measurements. The calibration wall covers exactly half of a 100 × 100 grid even when the mesh is duplicated. A level ground plane passing through a row of sample centres hides that row and those below.

## Keep the roof, lose the door

[Z145](https://github.com/Jtensetti/breating-in-the-open/blob/ab71dedce13c3965f5c46f45e952b9989bc60f57/design/world-reference/notes/concept2.md#z145) separates the high silhouette from the arch under it. Check the foundry crown in still air and during both directions of the pressure wave. At 130 m the ridge should hide the gate while the gap between the sails survives against the sky. At 170 m the returning arch should show where to enter. If smoke closes the gap, adjust the yards before moving the ridge. Preserve the [gate survey](../klient/src/sightlines.rs) at 70, 130 and 170 m. Assess the crown separately in actual follow-camera frames.

## Leave room to meet at Sawtooth Quarry

[W035](https://github.com/Jtensetti/breating-in-the-open/blob/ab71dedce13c3965f5c46f45e952b9989bc60f57/design/world-reference/notes/quel-thalas.md#w035) shows a crossing pinched at its middle. [Z266](https://github.com/Jtensetti/breating-in-the-open/blob/ab71dedce13c3965f5c46f45e952b9989bc60f57/design/world-reference/notes/commercial.md#z266) opens into space to regroup. The [quarry deck](../karna/src/varld/skargard/springs.rs) is 2.10 m wide. Two [walking bodies](../karna/src/kropp.rs) occupy 1.60 m side by side, leaving 0.50 m total before any turn or sway.

Send two travellers from opposite banks while a third waits by the offcuts. Check both cameras for overlap, a forced step into the current and whether the forge trail is visible beyond the waiting traveller. Repeat after landing from above. If the waiting spot blocks a turn, move the offcuts back from the bridgehead. Keep the [wading and ice routes](STAGE2_ISLES.md) available.

The [crossing simulation](../karna/src/varld/skargard/springs.rs) now walks two travellers on paths 0.50 m either side of the centre. A third stands on the first marked offcut on the forge side. The eastbound traveller turns around that person and joins the trail. The same paths worked from ground starts and after a vertical drop of 2 m on each bank.

| Smallest horizontal gap after body radii | Ground start | After landing |
|---|---:|---:|
| Between walkers | 0.20 m | 0.20 m |
| To deck edge | 0.15 m | 0.15 m |
| To the waiting traveller | 0.78 m | 0.78 m |

Both walkers stayed dry. They step on the actual bridge and terrain. The paving is visual and travellers are not solid obstacles to each other. These are geometric clearances on two particular paths. Camera occlusion, a wing approach and a moving third person are still open. Reproduce with `cargo test --frozen -p karna --lib sawtooth_walkers -- --nocapture`. The four reference images remain on the study branch and outside the game.
