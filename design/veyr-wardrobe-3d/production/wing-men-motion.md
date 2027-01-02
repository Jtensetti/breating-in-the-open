# Four flights over the Cloud Orchard

[The standing studies](loft-men.md) remain available for costume detail. The [motion build](../src/finish_wing_men.py) makes each cut in memory. The portrait uses simplified planes, the embroidery uses fewer leaves, and the wings share one two-sided amber map. The original patterns for these motion copies live in the four `work_v*11.py` modules. The torso and sleeves use continuous rings around the underarm, the breeches have a shared inseam and rigid hardware is weighted by connected piece.

| Export | Triangles | Work check at 30 Hz |
| --- | ---: | --- |
| [Surveyor](poses/V111.png) · [measurements](poses/V111.json) | 14,862 | The dark sleeve and chart case follow the wearer's left arm as in the front and back views. The case moves 91 mm farther forward. The nearest sampled wing vertex stayed at least 254 mm from it. |
| [Racer](poses/V211.png) · [measurements](poses/V211.json) | 16,380 | The sprint runs three strides through the finish with a forward lean. The left sole rises 93 mm. The curved replacement seat has its own mesh. Sampled wing vertices stayed at least 225 mm from the vest bindings. |
| [Hop harvester](poses/V311.png) · [measurements](poses/V311.json) | 16,474 | Both profiles show a purse. The motion copy follows the front drawing with one bag on his right. He looks down and moves the cuffs forward as the wings open. Even the inside edge of the bag stays 146 mm to the right of his centre. |
| [Air Post owner](poses/V411.png) · [measurements](poses/V411.json) | 16,124 | The single reluctant wingbeat reaches peak span at frame 28. The chain reaches its largest deflection at frame 33, five frames later. The wrap stays at least 192 mm below the links. The longer fall is on the wearer's left as in the front drawing. |

The clearance reports cover the pairs named by [the garment checks](../src/check_wing_men.py) on 227 integer frames per character. The work ranges sample vertices against triangles over 65 action frames. No separation test for arbitrary blends, on-screen alpha sorting or a physical rider and saddle is implied. The antennae, chain hinges, wing membranes and hems follow baked bone tracks. The exported chain has no sound emitter.

Rebuild in the 3D wardrobe directory with Blender 5.3. The second command reimports the GLBs, records the measurements and creates seven views per sheet. Resolution and samples can vary with the preview pass.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_wing_men.py -- V111 V211 V311 V411
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_wing_men.py -- --every-frame --fast V111 V211 V311 V411
```
