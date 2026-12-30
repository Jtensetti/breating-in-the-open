# V312 · the Dawn Bellows Treader

[Atlas and plate brief](../../veyr-wardrobe/plates/V312.md) · [Unchanged Blender study](../blend/V312.blend) · [Skinned close model](../rigged/V312.glb) · [Pose review](poses/V312.png) · [Contact sweep](poses/V312.json) · [Tread fixture sweep](poses/V312-action.json) · [Ground measurements](poses/V312-floor.json) · [Godot measurements](poses/V312-engine.json) · [Rig registration](rigs/V312.json).

The Hearthbound clothes remain a burgundy waistcoat, cream etched and embroidered balloon sleeves, green kneebands over navy leggings, soft scarlet shoes, a woven belt and tied-up checked shirttails. The fixed horn mask contains red flower markings and blue pin lights over mulberry skin. The hood is a shoulder funnel with two front edges, not a fully enclosed hood. The close fit moves its rim slightly outward/downward to keep the porcelain and eyes unobstructed. The original source and study are preserved. The close mesh retains separate checks and folded sections but simplifies fine embroidery and the small star speckles; checks are slightly angular after reduction. I increased the side and rear ease of the checked tails and separated their back edges under the woven belt. This makes the working garment a little wider than the concept illustration and prevents the moving halves from crossing.

The re-imported GLB includes 33 joints, separately weighted balloon sleeves, knees, soles, hood, and two independent gathered-tail chains. The tail angles have a bounded spring response integrated at 120 Hz and sampled at 30 Hz. The right pedal foot rises and falls; the left sole stays on the floor. The exact action is a treading gesture, not a reconstruction of a specific organ mechanism. An independently defined 0.55 m-long, 110 mm-wide and 19 mm-thick hinged pedal fixture is positioned below the front third of the right sole. As the foot rises and returns, the test fixture follows it; every evaluated cloth triangle is tested against that moving fixture. The character export contains no furniture. This fixture is a test of clearance in a declared envelope, rather than a live mechanical simulation.

The re-imported Blender contact check examines the hood against the mask seat, porcelain, cheeks and ears; both checked tails against each other, leggings, palms and shoes; pointed lapels against leggings; and the two legs and shoes against one another. Across all five clips, every listed pair records zero triangle crossings at every frame. The pedal fixture sweep has zero intersections and a minimum tail/fixture nearest-vertex gap of 620.2 mm. Total pedal sole excursion in Godot 4.8 is 216.89 mm; the opposite sole excursion is below 0.001 mm. The ground sampler reports a whole-mesh worst sample of −0.069 mm (right shoe). Fine skin and embroidered details are simplified; the close triangle budget is 17,064. Separate 40 m/120 m LODs are not included.

Run from the 3D directory:

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_v312.py -- V312
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/check_v312.py -- V312 --every-frame --fast
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/check_ground.py -- V312 --json /tmp/V312-floor.json
python3 production/register_rig.py V312
godot --headless --script response/test_v312.gd -- "$(pwd)/rigged"
```

The Godot test verifies the imported action at 65 samples, then exercises the same tail chain in unkeyed response under dry/wet conditions and freeze/reversal flags. Keyed motion remains authoritative. Dry deflection is 8.38° and wet deflection 5.03°. This exported asset uses baked skeletal garment motion, not Blender's cloth simulation transferred into GLB. The response adapter is a separately tested free-chain approximation, not a general garment collision solver. Tests cover measured pairs and frames, not all possible player-driven poses. No game client changes are included.
