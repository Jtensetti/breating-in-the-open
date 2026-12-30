# Four Hornfolk men in motion

[Cut and references](horn-men.md) · [Rig builder](../src/finish_horn_men.py) · [Review script](../src/review_horn_men.py)

All rigs have a head with rigid horns, upper arm and forearm twist bones, foot targets and two hand sockets. The chest, hands, shoulder roots and elbows use landmarks from each pattern. The rig builder adjusts hidden cloth and skin in memory. The static Blender files stay intact. The four moving studies use the shared two-link leg solver and connected metal island binding. Each plate has a separate work action.

The seven figures on each sheet show idle, walk, run, turn and three views of the work pose. The last three figures use the same frame from the front, profile and rear. All locomotion is in place. The controller supplies travel. The GLBs contain baked deformations. Hardware, plaits, hair, cloth, feathers and beard tips use no live wind, cloth solver or sound playback.

## V113 · Rail lift

[Sheet](poses/V113.png) · [Measurements](poses/V113.json) · [GLB](../rigged/V113.glb)

Frame 50 shows the upper lift. The two gauntlet bearings start at the hand pivots. The measured difference between their joint origins rounded to zero at micrometre resolution on all 65 lift frames. Both cuffs clear their battery pockets. The smallest measured cuff vertex distance to a pocket was 53 mm. The pocket bottoms partly follow the thigh so the knee guards pass beneath them. The long beard and its side plaits lag the lift.

After the reach, the two grip points stay 542 mm apart. Their mean height rises from 746 mm at frame 24 to 1,359 mm at frame 56. This represents a transverse rail. No physical rail, finger constraints on a prop or load response were tested.

## V213 · Bareback gait

[Sheet](poses/V213.png) · [Measurements](poses/V213.json) · [GLB](../rigged/V213.glb)

Frame 27 shows one beat of the rider's gait. The seat attachment carries two beats without extra saddle height. The ankles and knees straddle a virtual mount. The pocket birds share the reinforced seat's hip weights. The front brace chord varied from 445 to 456 mm. This straight-line measure indicates changing extension across the two ends of the curved leather. Pocket displacement relative to the seat position rounded to zero at micrometre resolution. In the first render both thighs were nearly horizontal. Lowering the ankles and bringing the knees in gave the rider a more relaxed straddle with a 642 to 676 mm ankle span. The reviewed clips include no horse, stirrups, reins or mount contacts. The rider's feet remain off the ground in the work action.

## V313 · Wide grapple

[Sheet](poses/V313.png) · [Measurements](poses/V313.json) · [GLB](../rigged/V313.glb)

Frame 35 shows both hands on the sash loops, with the elbows out. The gathers start to open before the hands pull the two rope loops. The two apron tips ride ahead of the knees. The rigged copy tucks the upper breeches under the gathers and the waist under the sash. The loops are moved by separate pivots. The hands approach the grips under a two-link arm solve. The fingers do not articulate separately. The gathers widened from 731 to 981 mm by frame 16, before the hands closed on the grips. The hip descended by 290 mm and the ankles opened from 350 to 787 mm. Both hand surfaces were within 0.3 mm of sampled grip vertices on frame 32. The pose review exposed a section of the torso through the top of the sash. I tucked the waist into the sash and rendered again.

## V413 · Unpinning

[Sheet](poses/V413.png) · [Measurements](poses/V413.json) · [GLB](../rigged/V413.glb)

Frame 49 shows the catch in profile. The left arm crosses to the gold clasp while the right forearm comes forward under the fan. Five fabric anchors draw the fan away from the heavy horn and over the shoulder. At frame 32 the fan anchor was at 1.636 m. It fell to 1.312 m by frame 48. A point on the fan came within 0.1 mm of the receiving hand at frame 48. The ivory shoulder anchor was at 1.475 m on that frame and continued to descend to 1.418 m by frame 64. The rigged copy moves the clasp laterally for beard clearance and narrows the waist layers inside the wrap. The early render exposed skin through the ivory drape. I adjusted the underlayer separately and retained volume at the left shoulder during the reach. The final review checks both upper arms remain connected to the torso and measures the drape, front fall and edging against that torso.

## Review results

I inspected all four final seven-view sheets rendered from re-imported GLBs. Blender 5.3.1 evaluated every integer frame of every clip, including both endpoints. Across all four rigs, 15,209 selected pair checks returned zero triangle crossings. The Python validator measured five clips per rig without errors or warnings. The isolated Godot 4.8 headless smoke test loaded and played all twenty clips with zero failures. The visual review covers the shown frames. The numerical review covers all 227 frames per rig at 30 frames per second.

## Reproduction and scope

Run in the 3D wardrobe directory with Blender on the path.

```sh
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_horn_men.py -- V113 V213 V313 V413
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_horn_men.py -- V113 V213 V313 V413 --every-frame
python3 src/validate_rig.py rigged/V113.glb rigged/V213.glb rigged/V313.glb rigged/V413.glb
```

For the Godot smoke test, place just these four GLBs in a temporary directory. Pass its absolute path after `--` to `godot --headless --script "$PWD/rig_smoke.gd"`. The per-clip JSON records named triangle pairs, sampled sole minima and work measurements. Grip, clasp and catch distances use nearest triangle surfaces from one set of vertices. Intentional hand contacts with their own grips, pin or fan are measured separately from the clearance list. These measurements do not certify every surface or blends between clips.
