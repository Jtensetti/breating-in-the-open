# Hornfolk women in motion · first collection

[Builder](../src/finish_forge_women.py) · [Export review](../src/review_forge_women.py)

Each rig starts from a separate evaluation of the corresponding study pattern. The source studies and static turnarounds remain intact. The moving versions use fewer rings, reduced embroidery, simplified horn growth bands and more loops around bending joints. Both materials use vertex colour. Small connected pieces of metal follow a single joint. All four armatures have two hand sockets, a seat, heel and toe joints and upper arm and forearm twist bones.

Each sheet shows an idle pose, a walk, a run, a quarter turn and three views of the work action. The last three figures use the same work frame seen from different directions. Plate 511 adds an eighth panel with a winch. Plate 531 is already turning in the selected frame, so the three work views follow her changing orientation.

## 511 · In the Anchor Workshop

[Sheet](poses/511.png) · [Measurements](poses/511.json) · [Rig](../rigged/511.glb)

The side drawing guides the placement of the stacked tool cases. The front cases and the keepers at the sides hinge separately. The lower pockets follow the thighs as the knees spread. The three tool handles move with the left case. The first test exposed intersections between the belt cases and the thigh pockets during the deep squat. The revised pattern separates the cases at their individual seams and adds two suspended straps. The knee shells keep their shape on the shins.

The winch is an unskinned clearance fixture added only by the review script. Its drum, end plates, spindle and stand occupy the right side of the workshop station. The script checks the right hand, arm, belt case, lower pocket and knee shell against that fixture in the squat. There is no moving machinery or load simulation in the GLB.

At work frame 32 the hip was 520 mm above the floor, just below the right knee at 543 mm. The lowest point of the left front case was 191 mm ahead of the thigh pocket centre. Across the action, the smallest sampled front-case gap was 17 mm to a thigh pocket and 98 mm to the torso.

## 521 · At the Night Camp

[Sheet](poses/521.png) · [Measurements](poses/521.json) · [Rig](../rigged/521.glb)

The drawing leaves the coat open below the buckle. The movement brief calls for an overlap. The idle stance keeps the opening and the work action brings the two fleece edges across one another with the right edge in front. Their signed horizontal overlap is measured on the facing strips between 0.54 and 0.80 m above the ground. The two forward plaits and the three sections of the rear plait swing separately. The initial render exposed the petticoat through the closing panel. The revised cut reduces the hidden petticoat volume, holds the back seam together and tests both panels against the underlayer.

Work frame 36 shows the front edges closed. The maximum projected overlap was 69 mm. The edges are separated in depth, so this measures coverage without implying a seal. The smallest sampled front plait gap to a clasp was 38 mm. The lowest part of the rear plait stayed at least 71 mm above the top ray of the sun.

A floor check on the whole character caught the right coat panel 16.289 mm below the floor in the run and 6.575 mm below in the turn. The revised pattern raises both lower panels and their trim by up to 28.4 mm. The review now checks all vertices against the floor on all 227 integer frames. Minimum coat clearance was 12.004 mm in the run and 21.738 mm in the turn. The lowest vertex across all clips was on a boot at −0.001 mm, within the 0.01 mm tolerance. The separate `check_ground.py` scan also found only boots at floor level.

## 531 · The Feast by the Hearth

[Sheet](poses/531.png) · [Measurements](poses/531.json) · [Rig](../rigged/531.glb)

The dancer raises both arms for a half turn. Four alternating steps carry the turn. The scarf crown follows the head between the horns. Two joints carry the kerchief and fringe above the waist bow. The first render showed the sleeve pulling away from the back at full extension. The upper arm now extends farther into the torso under the puff sleeve. The review counts the intentional shoulder contacts on both sides. The apron and gathered skirt use front and rear supports while the long bow follows separately.

The horn bearing turned 176°. At frame 32 the lower wrist was 171 mm above the head joint. The distance between the crown centre and the head joint varied by less than 0.01 mm. The fringe stayed at least 112 mm above the bow. At least 44 triangle contacts joined each arm to the torso on every tested frame.

## 541 · Pilot on the Shoal

[Sheet](poses/541.png) · [Measurements](poses/541.json) · [Rig](../rigged/541.glb)

The front and back views place the clasp on the pilot's right. The high step uses the opening above the right thigh and the chin turns towards the fastening. Two returns open independently to clear the knee and the sandal. The knot stays with the hips while the fringed ends can swing below it. The original loop grouped a torso detail with a sandal. The first motion review exposed it moving away from the upper body. Both sides of the chest now share continuous torso rings. The review records the maximum height of either sandal above the corresponding foot joint.

At frame 32 the raised sandal cleared the ground by 297 mm and the horn bearing was −35.8°. The nearest sampled horn point stayed at least 165 mm from the clasp. The distance from the knot centre to the hips varied by less than 0.01 mm through the action. All sandal vertices were within 38 mm above the corresponding foot joint across all clips.

## Checks on the exported files

| Plate | Triangles | Joints | Named pair checks |
| --- | ---: | ---: | ---: |
| 511 | 17,968 | 45 | 4,411 |
| 521 | 17,820 | 50 | 3,632 |
| 531 | 17,362 | 42 | 2,951 |
| 541 | 17,891 | 43 | 2,724 |

I inspected all 29 final panels rendered from the re-imported GLBs. The moving cases clear the torso in the squat. The revised coat closes across the petticoat, the raised sleeves stay connected and the pilot's upper body follows the torso through the high step. Blender evaluated all 227 integer frames per rig at 30 frames per second. The 13,718 named clearance checks include 325 against the winch and returned zero crossings. Exported UV coordinates were in range and no UV triangle had zero area. The Python validator passed all four files with five measured clips each. The isolated Godot 4.8 headless smoke test played all 20 clips with zero failures.

## Reproduction and limits

Run these commands from the 3D wardrobe directory with Blender on the path.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_forge_women.py -- 511 521 531 541
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_forge_women.py -- 511 521 531 541 --every-frame
python3 src/validate_rig.py rigged/511.glb rigged/521.glb rigged/531.glb rigged/541.glb
```

For the Godot smoke test, put the four rigged GLBs in a temporary directory. Pass its absolute path after `--` to `godot --headless --script "$PWD/rig_smoke.gd"`. The per-clip JSON uses metres and degrees except for the floor measurements marked in millimetres. Surface gaps are measured from sampled vertices to the closest triangle on the target. Named triangle intersections exclude intended seams and attachments. Locomotion is in place and the secondary motions are baked. The review does not cover every surface, blends, arbitrary equipment, live wind, cloth simulation, water effects or contact audio.
