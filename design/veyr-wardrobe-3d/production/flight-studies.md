# Three wing fittings from the Cloud Orchard

[Production register](index.md) · [Wing construction](../src/orchard_flight.py) · [Fitting script](../src/check_flight.py) · [Fitting results](flight-checks.json) · [Membrane separation](flight-film-checks.json) · [Godot materials](flight-godot.json)

![Inspector, scout and silk customer in faction order](flight-studies.jpg)

These adult studies each have four separately editable wings. A shared socket on each side supports two offset pivots. The inspector has a compact sweep below her collar, the scout has a shorter hind pair and wider span, and the silk customer has narrower membranes set farther back to clear her lace. Each membrane has 432 translucent faces, with opaque branching veins and a reinforced rim.

## Checks and limits

Run `python3 production/run.py verify V103 V203 V403` in the 3D wardrobe directory with Blender 5.3.1 and Godot 4.8 available. The fitting script reopens the masters and tests fastenings and clearances. In each wing sweep row the values are degrees outward, wing-to-wing triangle overlaps and wing-to-body triangle overlaps excluding sockets. All six symmetric poses per figure cleared both tests. The bun rows record yaw, pitch and hits against the upper, middle and lower tiers. The streamer rows record side, axis, degrees and hits against wings and sockets.

Godot imported alpha values of 0.19 and 0.38 on each wing and retained the opaque detailing. These tests cover static fit, rigid excursions and material import. Wind, cloth deformation, transparency sorting in play and the actions below still require the animated pass.

## V103 · The Crane Runway Inspector · Skeld Watch

[Atlas](../../veyr-wardrobe/plates/V103.md) · [Blender](../blend/V103.blend) · [GLB](../glb/V103.glb) · [Source](../src/v103.py)

![The Crane Runway Inspector from the front, both sides and back](../renders/V103.png)

The broad shoulders of the orange jacket taper to a metal slider. One dark-edged panel continues past the right knee, opposite the pale chart pouch on the left thigh. The three overlapping collar tiers shelter the neck on the crane runway. The antennae clear the smoky glasses. A high red coil keeps the back of the head distinct from the opening below it.

The first bun struck the upper tier at 15° of straight upward pitch. I raised the coil and brought it forward while keeping the three flares. The revised bun clears all three edges at 35 sampled orientations, with yaw from −45° to 45° and upward pitch from 0° to 20°. The broad side flares, solid lenses, simplified folds and regular boot lacing differ from the painting.

**Motion work remaining** — Track an overhead beam with a weighted neck and torso, allowing the collar tiers to shift. Cycle the two pairs independently through their openings.

## V203 · The Scout in a Crosswind · Stormkin

[Atlas](../../veyr-wardrobe/plates/V203.md) · [Blender](../blend/V203.blend) · [GLB](../glb/V203.glb) · [Source](../src/v203.py)

![The Scout in a Crosswind from the front, both sides and back](../renders/V203.png)

A long central plait falls between the sockets. The red cap has two rear points at different heights and slender forward feelers. Teal boot tops repeat the embroidered cropped vest. Distinct green knots run over the fitted saffron riding suit so the side closures remain visible with the wings folded.

The streamers sit farther apart than in the study, the flowers have fewer petals and the leather shows less wear. The streamers cleared both wing pairs and their sockets in 44 independent rigid samples, two axes per streamer from −25° to 25° in steps of 5°.

**Motion work remaining** — Apply lateral gusts to the cap points and braid. Measure the lowest tip relative to the moving wing roots while the forward feelers flex independently.

## V403 · The Silk Weavers’ Best Customer · Merefolk

[Atlas](../../veyr-wardrobe/plates/V403.md) · [Blender](../blend/V403.blend) · [GLB](../glb/V403.glb) · [Source](../src/v403.py)

![The Silk Weavers’ Best Customer from the front, both sides and back](../renders/V403.png)

Short lilac curls expose the feelers and pendant. A citrine pin gathers a violet wrap and diagonal train over short apricot pleats. The dark bows anchor open-edged tiers of ivory lace outside each elbow. Narrow amber membranes occupy the corridor between the falls. The gold ankle cuffs repeat the neck jewellery.

The first right lace panel cut into the train. Both sleeves now stand farther out and the forearms angle forward, leaving the hands clear. Raised folds and open picot edges replace the fine textile pattern. The bows are stiffer and more angular than in the painting.

**Motion work remaining** — Support one sleeve while she pours tea. Check the fingertips, pot and support hand against the soft lace and keep the taut wings independent.
