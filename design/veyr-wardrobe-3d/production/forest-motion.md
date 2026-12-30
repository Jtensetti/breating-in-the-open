# Four forest guardians in motion

[Drawings and choices](forest-guardians.md) · [Rig builder](../src/finish_guardians.py) · [Pose checks](../src/review_guardians.py) · [Action measurements](poses/forest-actions.json)

Each GLB is an independent close model with two materials. The high-density studies remain editable. I reduced the mesh on the animation copy, kept the antler branches rigid on the head and gave the leaf sprays separate pivots. The skirt and mantle movement is baked into the five clips.

| Plate and poses | Triangles | Joints | Action | Selected pairs |
| --- | ---: | ---: | --- | ---: |
| [911](poses/911.png) | 15,800 | 49 | [Look uphill](poses/911.json) | 9 |
| [921](poses/921.png) | 17,191 | 45 | [Look behind](poses/921.json) | 9 |
| [931](poses/931.png) | 16,779 | 48 | [Bend to sow](poses/931.json) | 15 |
| [941](poses/941.png) | 16,696 | 45 | [Wade](poses/941.json) | 18 |

**911** looks up 31.5°. The berry stems flex up to 19.5° from their mounting and the lowest antler point stays at least 322 mm above the pack. In the first render the knee pads cut through the cloak. I widened the pleats and removed the redundant inner grid where it broke through the russet wool. The cloth now uses a single double-sided surface.

**921** turns the head, spine and hips to look 116° back from the starting direction. The lowest end of the knot remains 109 mm above a saddle reference plane at 1.010 m. The passing plaits remain separate from the antlers and the jacket. The check uses a height datum without a mounted rider or a saddle mesh.

**931** bends 43.4° as the three sections of the saffron apron tip in succession. The pockets peak at 28.8°, 34.7° and 40.6°. The seed groups remain over 42 mm apart at the sampled vertices. Their centres shift less than 0.002 mm in their respective pocket coordinates. The seeds stay inside the bags. After the first visual review showed charcoal wool breaking through the apron, I changed the apron pattern and matched the weight gradient of its top edge to the underlying tier. I added three cloth checks and repeated the renders.

**941** lifts the knee to 724 mm and the sandal to 197 mm. The rope fall moves 94 mm relative to the chest, with at least 32 mm of sampled clearance to the mantle. The leaf spray turns less than 1.9° relative to the antler. The action demonstrates the stride without reed geometry.

The additional ground check caught the rear hem up to 72.6 mm below the floor during the run. I shortened and flared the hem. During the next review the continuous gold thread moved as a single piece and met the returning sandal. The braid now deforms with the fabric while the pin remains rigid. The follow-up adds the sandals against all three front panels.

The re-import checks covered 227 integer frames per model at 30 Hz, with no intersections in 11,577 selected pair tests. The action probes measured all 65 frames per model. The JSON arrays give start, middle, minimum and maximum. Distances sample vertices against triangles. They do not measure all possible contacts between frames or during clip transitions. I reviewed the corrected pose sheets from the five clips. The Python validator and Godot headless playback passed on the exported files.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_guardians.py -- 911 921 931 941
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_guardians.py -- --every-frame --fast 911 921 931 941
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/check_forest_actions.py
```
