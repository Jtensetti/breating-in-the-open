extends RefCounted
## V123 exact-hash, post-animation additive response for the distal grasping tail.
## The root coil, tank, suit, limbs, hands and sealing action remain animator-owned.
const Layer = preload("wardrobe_live_layer.gd")
const SHA := "6f6109d752cf3fb1f6ad486b520a77f4dc5bdcecb9e7533d4c749fa5c427dbca"
const FUR := {"map":"scaled_tail","flexibility":0.38,"absorbency":0.28,"damping":0.82}
const CHAINS = [["tail_13", ["tail_14","tail_15","tail_16","tail_17","tail_18","tail_19","tail_20"], 3.0, 0.72, FUR]]
const BODY_BONES := ["hips","tank","thigh.L","shin.L","foot.L","thigh.R","shin.R","foot.R"]
const PIPE_Y := 315.0 * 1.12 / 900.0
const PIPE_Z := 349.0 * 1.12 / 900.0
const PIPE_R := 14.0 * 1.12 / 900.0
var layer: Layer
var _rig: Skeleton3D
var _ready := false
var _open := false

func register_chains(l: Layer, rig: Skeleton3D, guard: Callable, calibration: bool) -> bool:
	for row in CHAINS:
		var root := rig.find_bone(row[0]); var first := rig.find_bone(row[1][0])
		if root < 0 or first < 0: return false
		var anchor := rig.get_bone_global_rest(root); var distal := rig.get_bone_global_rest(first)
		var tip := anchor.basis.inverse() * distal.basis.y
		if not l.add_chain(row[0], PackedStringArray(row[1]), tip, row[2], row[3], guard, calibration, row[4]): return false
	return true

func install(rig: Skeleton3D, sha: String) -> bool:
	if layer != null or not is_instance_valid(rig) or sha != SHA: return false
	_rig = rig
	for name in BODY_BONES + CHAINS[0][1]:
		if rig.find_bone(name) < 0: return false
	layer = Layer.new(rig)
	_ready = register_chains(layer, rig, clearance, false)
	return _ready

func clearance() -> bool:
	_rig.force_update_all_bone_transforms()
	for name in CHAINS[0][1]:
		var p := _rig.get_bone_global_pose(_rig.find_bone(name)).origin
		# Fitted skeleton-space centreline guards for suit/tank/hips/legs.
		for body in BODY_BONES:
			var q := _rig.get_bone_global_pose(_rig.find_bone(body)).origin
			if p.distance_squared_to(q) < 0.000025: return false
		# Review pipe is horizontal on X. Preserve a 2 mm centreline margin.
		if absf(p.x) <= 0.23:
			var radial := Vector2(p.y - PIPE_Y, p.z - PIPE_Z).length()
			if radial < PIPE_R + 0.002: return false
	return true

func begin_pose() -> bool:
	if not _ready or _open or not layer.begin_pose(): return false
	_open = true; return true
func end_pose(delta: float, wind: Vector3, velocity: Vector3, flags: int) -> bool:
	if not _ready or not _open: return false
	_open = false; return layer.end_pose(delta, wind, velocity, flags)
func reset() -> void:
	if _ready: layer.reset()
	_open = false
