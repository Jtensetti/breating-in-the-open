# Finishing pass · 213 rigged characters

[Figure studies](README.md) · [Build notes](BUILD.md) · [Catalogue](../veyr-wardrobe/catalog.json)

Finishing proceeds by people and faction as each set of bases passes review. See the [production register](production/index.md) for individual states and the [handoff](production/HANDOFF.md) for ownership.

## Tools

| File | Purpose |
| --- | --- |
| [src/validate_rig.py](src/validate_rig.py) | Checks a GLB for armature, weights, joint indices and moving clips. Python 3 only. |
| [src/test_validate_rig.py](src/test_validate_rig.py) | A valid figure, one test per fault, and the static studies as negative controls. |
| [src/rig_fixture.py](src/rig_fixture.py) | Exports a crudely rigged copy of a study from Blender. For testing tools, never for delivery. |
| [rig_smoke.gd](rig_smoke.gd) | Confirms in Godot that each mesh is bound and each clip moves the skeleton. |

```sh
python3 -m unittest discover -s src -p 'test_validate_rig.py'
python3 src/validate_rig.py rigged --catalog ../veyr-wardrobe/catalog.json --json /tmp/rig-report.json
godot --headless --script "$PWD/rig_smoke.gd" -- "$PWD/rigged"
```

Put finished files in `rigged/<plate>.glb`, apart from the studies. `check.gd` rejects any animated file by design, and `src/build.py` overwrites `blend/` and `glb/` and exports without animation.

A pass means the file is technically sound. It does not judge anatomy, weight quality, foot sliding, clipping or whether the action suits the plate. Those need the pose sheet described below.

## Export contract

- **Clips.** `idle-loop`, `walk-loop`, `run-loop`, `turn`, `action_<plate>_<verb>`. Godot sets looping from the `-loop` ending. The verb comes from the plate's `motion_check` in the catalogue.
- **Core bones.** `root`, `hips`, `spine`, `chest`, `neck`, `head`, then `shoulder`, `upper_arm`, `forearm`, `hand`, `thigh`, `shin`, `foot`, `toe` with `.L` and `.R`. Species chains are added to this core, so clips can be shared within a people.
- **Weights.** Every vertex weighted, four influences at most, total 1. Blender hides forgotten vertices under a `neutral_bone` at export. The validator reports them.
- **Space.** Metres, scale applied, feet at zero, facing +Z in the GLB. Movement clips stay in place and the controller moves the body. `turn` carries its yaw on `hips`.

## Shared steps for each figure

1. **Settle the drawing.** Several plates contradict themselves about hoods, tails, pouches or wing count. Their `motion_check` names the conflict. Record one choice per plate before rigging.
2. **Correct anatomy** on a copy, using one approved base body per people and body type. Adult and child bodies are separate bases. Never scale an adult down.
3. **Rebuild moving surfaces.** The eight studies consist of 397 to 1,989 loose shells each and have no UVs. Skin, trousers, sleeves and coats need continuous meshes with three edge loops at each elbow and knee and two at each wrist and ankle. Seams, stitches, scales and embroidery go into baked normal and colour maps.
4. **Reduce.** The studies have 72,526 to 156,972 triangles and 55 to 188 surfaces. [Art direction](../../docs/ART_DIRECTION.md) gives a starting budget of 18,000, 5,000 and 900 triangles at 10, 40 and 120 m, equipment included. Aim for one opaque material and at most one transparent one. Delete body faces that clothing always covers.
5. **Skin by material behaviour.** Transfer weights from the base body to close clothing with Data Transfer. Bind buckles, cases, horns, masks and metal wholly to one bone. A test with simple distance weights dragged V108's belt cases with the thighs and stretched V214's flight feathers into spikes.
6. **Animate.** Make one set of idle, walk, run and turn per people and body type, then adjust stride and arm clearance per outfit. The action is made for the plate.
7. **Cloth.** A GLB carries bones and baked keys. It cannot carry live cloth physics. Give hems, capes and sashes bone chains. Simulate in Blender on a low mesh as reference, then bake the result to those bones for the action clip. For live movement, configure `SpringBoneSimulator3D` with capsule colliders in the Godot scene. Each chain is either baked or live during a clip, never both.
8. **Check collisions.** At every second frame, test named part pairs with Blender's `BVHTree.overlap` and compare with the rest pose, because the studies already overlap there. Target: no new crossing deeper than 5 mm on adults, 3 mm on children and knytlings. Save a pose sheet with front, side and back at the worst frame.
9. **Accept.** Run the validator and the Godot check, then look at the pose sheet at 10 m scale.

## By people

Notes on anatomy and geometry come from the one finished study of each people. Recheck them against the other bases. Plate numbers in the action column refer to catalogue motion checks.

### Elves · 31 plates · study 142

- **Anatomy.** Give the shoulder and hip visible width under the coat. The arm breaks through the mantle on 142's right side, so lift the mantle or rebuild its shoulder.
- **Geometry.** Hair is the largest section at 12,152 triangles. Make it a closed cap with a few locks. Bake coat leaves and piping.
- **Skin.** Two bones per long ear. Four to six for a plait, starting at the skull. The coat splits into left, right and back hem chains.
- **Movement.** Long, even stride with a quiet upper body. The ears react late and by a few degrees.
- **Cloth and collision.** Mantle against upper arm and plait, coat front against knee, hood opening against ear. Actions: bow (142), uphill step (111).

### Knytlings · 27 plates · study V110

- **Anatomy.** Short legs and a large head are intended. Free the knees and separate chin from collar enough for a full head turn. Settle where the tail leaves the clothing on 212 and 231.
- **Geometry.** Scales and crest take 12,748 triangles in 541 shells, the tail another 11,948. Bake the scales, model only the crest and tail silhouette.
- **Skin.** Eight to ten tail bones with a grip target at the tip. A metal arm is rigid per segment. Shock absorbers need two ends that aim at each other, with the coil scaled between.
- **Movement.** Quick, short steps with hip sway. The tail counters the turn and curls at rest. Do not reuse an adult human stride.
- **Cloth and collision.** Tail against satchel, coat edge and hoop. Actions: spring landing (V110), saddle grip (221).

### Wingfolk · 26 plates · study V303

- **Anatomy.** Two wing pairs need four separate roots behind the shoulder blades, clear of the arms. Resolve S103, where the profiles suggest three tips a side.
- **Geometry.** Curls take 17,916 triangles. Model the hair as masses. Each wing becomes a flat card with veins in the texture. Bake the bodice lacing.
- **Skin.** Root, middle and tip per wing. The woven skirt follows one ring of eight hem chains so its bands keep their crossings. Antennae get two bones each.
- **Movement.** Light heel lift. Fore wings lead hind wings by a few frames. Idle has an occasional flick rather than constant beating.
- **Cloth and collision.** Wings against sleeves, back opening and skirt. Inspect transparent sorting against dark ground in Godot. Actions: full turn (V303), launch from standing (342).

### Shadowfolk · 26 plates · study V304

- **Anatomy.** Build a real head behind the mask, with a gap at its rim. Choose raised or lowered hood per plate. Where both are needed, make two meshes and switch between them.
- **Geometry.** The fluted collar takes 20,288 triangles. Keep the ripple in the outline and bake the inner folds. The hood becomes one shell with thickness at the rim.
- **Skin.** The mask is rigid to `head`. The collar follows `neck` with a little `chest`. Hood sides get two short chains.
- **Movement.** Small, controlled steps. The head leads a turn as if listening, and the eyes stay still behind the mask.
- **Cloth and collision.** Mask against collar and cowl, apron against both knees. Actions: three stair steps (V404), slow bow (V412).

### Hornfolk · 40 plates, 12 of them forest guardians · study V405

- **Anatomy.** Seat horns in the skull and strengthen the neck. Leave a hand's width between horn and shoulder at full head turn. Guardians have branching antlers and need their own head base.
- **Geometry.** The two flounce banks take 48,000 triangles. Rebuild each as six strips with thickness only at the wired edge. Put small leaves on cards.
- **Skin.** Horns are rigid to `head`. Each bank of V405 gets its own chains, with a clear centre for the boots. Guardian foliage moves on small twig bones while the antlers stay rigid.
- **Movement.** Weight sits low and the head turns slowly. Lean the head under a low passage before the torso.
- **Cloth and collision.** Horn against collar and raised arm, train against heels and stairs. Actions: stair step in the train (V405), squat at a winch (511).

### Birdfolk · 21 plates · study V214

- **Anatomy.** Wings are the arms, so do not add human hands. Show the true ankle above the foot and give the neck length to turn the bill. Measure eye height without V214's pennants.
- **Geometry.** The woven brim takes 18,500 triangles and each foot 11,552. Bake the weave, simplify the feet, and use feather groups: solid coverts, separate cards for the long feathers.
- **Skin.** Add a `tarsus` between `shin` and `foot`, three front toes and one rear. Keep the arm bone names in the wing and add five feather-fan bones, each feather bound to one fan bone. The tail opens on three to five bones.
- **Movement.** Toes grip, the heel stays high, and the head holds still briefly in each step. Wings fold before the body turns.
- **Cloth and collision.** Wing against tunic and thigh, tail against vent, bill against collar. Actions: hold the brim gap in one wind (V214), landing flare (611).

### Foxfolk · 21 plates · study V207

- **Anatomy.** Thicken the tail root and set it at the base of the spine. Check muzzle length and head size against V207's drawing. Keep human legs with a heeled boot unless a plate shows paws.
- **Geometry.** The brush takes 9,260 triangles in 151 shells. Use one closed volume with a few outline tufts. Hat brim and ears stay separate.
- **Skin.** Six to eight tail bones, two per ear. Jacket points follow the hips with their own short chains outside the tail root.
- **Movement.** Narrow foot track and quick changes of direction. The brush swings against the lean and settles last. Ears turn on their own.
- **Cloth and collision.** Tail against jacket points, saddle and heels, ear against hat. Actions: tail swing in a trot (V207), high ledge step (712).

### Bearfolk · 21 plates · study V108

- **Anatomy.** Keep the broad mass but open the armpit and inner elbow. V108's knee shells float ahead of the trousers in profile and must sit on the knee.
- **Geometry.** The knitted cap takes 13,168 triangles. Bake the ribs. Replace fur shells with one ruff and outline tufts. Rebuild the ragged trouser legs as clean tubes.
- **Skin.** Two twist bones in each upper arm and forearm. The black bellows compress along the elbow while the padded shells stay rigid. The tail needs one bone.
- **Movement.** Wide stance, slow weight shift, heavy heel contact. The run gains stride length rather than step rate.
- **Cloth and collision.** Upper sleeve against bellows and torso, belt cases against thigh, seal against jaw. Actions: full elbow fold across the belt (V108), one knee down (V116).

## Order of work

1. One adult base rig and four movement clips per people, proved on the eight studies above.
2. Forest guardian head, bird foot and child bodies.
3. Outfits in batches of one faction and people, so cloth settings can be reused.
4. Full catalogue run. The validator then requires all 213 GLBs.
