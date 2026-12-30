# Signal Light Operator — V121 finishing

[Reference plate](../../veyr-wardrobe/plates/V121.md) · [Standing study](../blend/V121.blend) · [Motion export](../rigged/V121.glb) · [Rendered poses](poses/V121.png)

The original four-view design identifies a Shadowfolk Skeld Watch railway worker from the Dry Nave below the Drowned Bells. A light slit in an ivory mask protects the gaze, a high folded cowl excludes dust, crossing seams reinforce the rib knit, and the orange culottes and cabled waist communicate utility. The silver left hand is a mechanical prosthesis, not a leather glove.

The finishing copy uses the individual base geometry, reduces opaque sections to the near-model budget, redistributes the inner culotte volume to clear the other leg, and flares the uppermost cowl slightly to protect mask travel. The mask and lenses share a rigid head joint. The metal elbow housing stays rigid on the upper arm, the forearm and digits rotate with their own rigid joint groups. The lead coil wraps the waist and its slack lower end responds to a 120 Hz damped spring integrated and baked into the 30 fps clips. The cowl and culotte hems have smaller spring responses. The upper left connector pocket is rebuilt as an open leather shell with dark lining and a wider aperture to admit a mechanical hand. Its lid hinges at the outside upper front, opening forward and down; this is a deliberate deviation from a conventional back-hinged flap and the closed study because the high waist cable occupies the normal rear swing area. The other three pockets remain unchanged.

## Motion acceptance

Five exported clips (idle, walk, run, turn and the plate-specific lead-switch reach) re-open in Blender. All 227 integer frames were tested on the actual triangulated and skinned surfaces for 25 named pair collisions, including mask and cowl, cable and elbow, the pocket opening and hand, lid and forearm, boots and both culottes. The first fitting caught culotte contact and lid/cable penetration. The final fitting and staged outboard-first approach have no selected triangle intersections. All body meshes remain above the floor within 0.232 mm of the studio datum.

The head follows a horizontal passing direction from −15° to +15° at eye height (0° elevation) while the hand moves in a staged approach, above the aperture before descending into the pocket. At peak action, 440 deformed digit vertices occupy the measured cavity volume and fingertip depth is 64.188 mm, with the grip 39.766 mm from the mouth centre. The elbow maintains at least 70.768 mm nearest-vertex-to-surface clearance from the cable. The hand does not magically pass into a solid box: the lid and pocket are independent surfaces and the finger vertices enter the actual cavity. The staged opening and closing is authored; the export does not pick up a separate connector or control a real train, and articulated finger closure is not simulated.

[Blender clearances and movement](poses/V121.json) · [Godot measurements](poses/V121-godot.json) · [Registration](rigs/V121.json)

In Godot 4.8, the exact GLB bytes also load and all five clips advance; an independent CPU skin calculation measures the left digit vertices, palm, lid and cowl on every 30 Hz frame. The engine reproduces the 440 occupied vertices and ±15° gaze. This is verified baked secondary motion, not full runtime cloth simulation, arbitrary blends or separate medium/distance LODs. Standalone preview and tests leave the game project untouched.

## Reproduce

```sh
blender -b --python-exit-code 1 -P src/finish_v121.py -- V121
blender -b --python-exit-code 1 -P src/review_v121.py -- V121 --every-frame
godot --headless --script src/test_v121.gd -- rigged/V121.glb
godot --headless --script src/preview_v121.gd -- rigged/V121.glb --check
python3 production/register_rig.py V121
```

[Finishing source](../src/finish_v121.py) · [Mesh and action review](../src/review_v121.py) · [Godot skin test](../src/test_v121.gd) · [Interactive motion preview](../src/preview_v121.gd). For the non-headless preview, press 1–5 to choose clips, arrow keys to orbit/zoom and space to pause.
