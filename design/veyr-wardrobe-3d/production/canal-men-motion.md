# Knytling canal workers in motion

[Four action fixtures at frame 32](poses/canal-fixtures.png) · [Measurements over 65 action frames](poses/canal-actions.json)

Each worker has a ten-link prehensile tail fitted to his own winding plane, a grip at the tip, separate hands and grounded feet. The close exports have two materials each. The four editable studies are unchanged.

| Rig | Triangles | Joints | Pairs per frame | Review |
| --- | ---: | ---: | ---: | --- |
| [212](../rigged/212.glb) | 13,940 | 49 | 17 | [Poses](poses/212.png) · [Contacts](poses/212.json) |
| [222](../rigged/222.glb) | 15,948 | 50 | 16 | [Poses](poses/222.png) · [Contacts](poses/222.json) |
| [232](../rigged/232.glb) | 15,627 | 50 | 13 | [Poses](poses/232.png) · [Contacts](poses/232.json) |
| [242](../rigged/242.glb) | 15,271 | 51 | 17 | [Poses](poses/242.png) · [Contacts](poses/242.json) |

## 212 · Ladder reach

The first overhead pose pinched the shoulder and drew the arm through the waistcoat. The revised cut opens the armhole and fills out the shoulder beneath it. The arm and chest surfaces kept contact on both sides. Over the action the front braces kept contact with the hardware belt. Their vertical span varied by less than 2 mm. The lower edges of the waistcoat rose about 30 mm relative to the belt. The closest sampled hand vertices approached the 32 mm diameter rung to 3.06 mm and 2.28 mm. This is the reach before a grip.

## 222 · Winter watch

The rear drawing omits the curl seen in profile. The split centre-back seam takes precedence. The two sides of the rear piping move with the vent. The curl kept contact at the seat and stayed at least 17.57 mm from the piping in the vertex sample. The knee flexed to 107.19°. A low block 108 mm wide and 102 mm high cleared the selected coat, legs, seat and tail surfaces. The block tests clearance only. Weight transfer onto real furniture is untested.

## 232 · Carrying produce

The initial 173 mm high box crossed the cuffs and sleeves. Use a shallow 314 × 198 × 78 mm produce crate with this hold. The side knot and apron cleared it throughout the action. At frame 32 the front of the apron was 2.08 mm from the crate and the sampled hand clearances were 2.76 mm and 3.42 mm. The fringe and knot stayed at least 14.68 mm from the trouser legs. The box is stationary for this check. Pickup, release and carried-object parenting need separate tests.

## 242 · Under the jetty

The front linen lifts over the bent knees. The cropped oilskin has its own shoulder joints. In the crouch the hips drop 143 mm and one hand reaches toward the underside of a short projecting beam at 860 mm. The closest sampled hand point came within 4.06 mm. The hood stayed folded behind the head. The sampled coil-to-rope distance stayed above 217 mm.

## Reproduce

Run these scripts with Blender in background mode from this directory. The rig builder uses the shared harbour skeleton with distinct body dimensions and accessory controls. The review imports the actual exports.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_canal.py -- 212 222 232 242
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_canal.py -- --every-frame 212 222 232 242
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/check_canal_actions.py
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/show_canal.py
```

All four files passed the Python validator and Godot 4.8 headless motion checks. Blender evaluated 227 integer frames per figure and found no crossings in 14,301 selected pair checks. The action script also tests triangle intersections against the stool, beam and crate. Reported gaps use sampled vertices and can overestimate continuous surface clearance. The rung uses a radial distance test. I inspected the 28 pose panels and four fixture views. The props are temporary review geometry. The cloth and tail motion is baked. Subframes, game physics and transitions between clips remain outside this review.
