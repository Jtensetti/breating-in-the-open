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

## Keep the roof, lose the door

[Z145](https://github.com/Jtensetti/breating-in-the-open/blob/ab71dedce13c3965f5c46f45e952b9989bc60f57/design/world-reference/notes/concept2.md#z145) separates the high silhouette from the arch under it. Check the foundry crown in still air and during both directions of the pressure wave. At 130 m the ridge should hide the gate while the gap between the sails survives against the sky. At 170 m the returning arch should show where to enter. If smoke closes the gap, adjust the yards before moving the ridge. Preserve the [gate survey](../klient/src/sightlines.rs) at 70, 130 and 170 m. Assess the crown separately in actual follow-camera frames.

## Leave room to meet at Sawtooth Quarry

[W035](https://github.com/Jtensetti/breating-in-the-open/blob/ab71dedce13c3965f5c46f45e952b9989bc60f57/design/world-reference/notes/quel-thalas.md#w035) shows a crossing pinched at its middle. [Z266](https://github.com/Jtensetti/breating-in-the-open/blob/ab71dedce13c3965f5c46f45e952b9989bc60f57/design/world-reference/notes/commercial.md#z266) opens into space to regroup. The [quarry deck](../karna/src/varld/skargard/springs.rs) is 2.10 m wide. Two [walking bodies](../karna/src/kropp.rs) occupy 1.60 m side by side, leaving 0.50 m total before any turn or sway.

Send two travellers from opposite banks while a third waits by the offcuts. Check both cameras for overlap, a forced step into the current and whether the forge trail is visible beyond the waiting traveller. Repeat after landing from above. If the waiting spot blocks a turn, move the offcuts back from the bridgehead. Keep the [wading and ice routes](STAGE2_ISLES.md) available.

These are proposed in-game checks. The four reference images remain on the study branch and outside the game.
