# V412 · Guest at the Memorial

[Atlas reference](../../veyr-wardrobe/plates/V412.md) · [Editable base](../blend/V412.blend) · [Motion model](../rigged/V412.glb) · [Pose sheet](poses/V412.png)

Preserve the pale layered lapels, long ivory mask, black sash, indigo central panel and the contrasting silver lilies. The original form's sweeping outer panels are retained. The inside boot volume was reduced and the floor-level hems raised; the front stole has additional wrist clearance. The pose deliberately exposes blue lining instead of making the robe permanently blue.

The memorial action brings the hands close in a measured 33-degree bow. A separate left and right sequence opens each outer fall and its lily lining with different timing, then closes both as the figure rises. Spring deflection is integrated at 120 Hz and sampled at 30 Hz. The hands approach without interpenetration; no two-handed grip constraint is claimed.

Surface-pair checks on the actual re-imported mesh passed at every keyed frame. At the sampled mid-bow, the nearest hand vertices were 11.680 mm apart (11.679 mm in Godot 4.8). From a frontal orthographic ray probe, the sampled visible fraction of the left lily vertices rises from 16.7% to 41.17% by frame 32, and the right from 24.61% to 65.23% by frame 36. They return to the initial fractions at the end. Bone travel peaks at frame 31 and 40, a nine-frame stagger. These fractions describe vertex visibility, not screen pixel area. See [Blender contacts](poses/V412.json), [measurements](poses/V412-action.json), [Godot skin checks](poses/V412-godot.json) and [registration](rigs/V412.json).

The close model has 17,071 triangles and 50 bones. Godot plays all five clips and the released lining chain responds to bounded wind, wetness and freezing. The authored channels are baked and own their joints when played. Live garment collisions, the actual memorial setting and separate distance representations remain outside this pass.

~~~sh
blender -t 2 -b --python-exit-code 1 -P src/finish_v412.py -- V412
python3 src/finish_uv.py V412
blender -t 2 -b --python-exit-code 1 -P src/review_v412.py -- --every-frame --fast
blender -t 1 -b --python-exit-code 1 -P src/measure_v412.py
godot --headless --script src/test_v412.gd -- "$(pwd)/rigged/V412.glb"
godot --headless --script response/test_exports.gd -- "$(pwd)/rigged" V412
godot --script src/preview_v412.gd -- "$(pwd)/rigged/V412.glb"
python3 production/register_rig.py V412
~~~


The left hand contained one zero-area triangle whose coincident corners had identical joint indices and weights. The final pass removes that triangle and insets the untextured torso UVs. No visible faces or poses change.
