extends RefCounted
## V103: bounded additive response for the four independently rigged membrane
## wings. All head, hair, collars, sockets, runway tail, limbs and body bones
## remain animator-owned.
const Layer = preload("wardrobe_live_layer.gd")
const Triangle = preload("courier_fit_342.gd")
const BRANCHES = ["fore", "hind"]
const SIDES = [".L", ".R"]
const LIMIT_DEG = 2.0
const FREQUENCY_HZ = 2.2
var layer: Layer
var _rig: Skeleton3D
var _probes: Array = []
var _patches: Array = []
var _ready := false
var _open := false
var patch_rejections := 0
var patch_candidate_checks := 0
var patch_baseline_hits := 0
var point_rejections := 0
var _test_only_no_guard := false

func register_chains(l: Layer, rig: Skeleton3D, library: RefCounted, guard: Callable, calibration: bool, limit_degrees := LIMIT_DEG) -> bool:
	var chest_i := rig.find_bone("chest")
	if chest_i < 0: return false
	var chest := rig.get_bone_global_rest(chest_i)
	for branch in BRANCHES:
		for side in SIDES:
			var names := PackedStringArray([branch + "_root" + side, branch + "_mid" + side, branch + "_tip" + side])
			var root_i := rig.find_bone(names[0])
			var tip_i := rig.find_bone(names[2])
			if root_i < 0 or tip_i < 0: return false
			var tip := chest.basis.inverse() * (rig.get_bone_global_rest(tip_i).origin - rig.get_bone_global_rest(root_i).origin)
			if not l.add_chain("chest", names, tip, float(limit_degrees), FREQUENCY_HZ, guard, calibration, library.response_profile("membrane")): return false
	return true

func install(rig: Skeleton3D, sha: String, library: RefCounted) -> bool:
	if layer != null or not is_instance_valid(rig) or not is_instance_valid(library): return false
	if library.roster("V103", "close").get("sha256") != sha: return false
	var path: String = get_script().resource_path.get_base_dir().path_join("weather_probes_V103_wings.json")
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not d is Dictionary or d.get("sha") != sha: return false
	_rig = rig
	for row in d.get("probes", []):
		var a := point(row[5])
		var b := point(row[6])
		var dist := float(row[4])
		if a.is_empty() or b.is_empty() or not is_finite(dist) or dist <= 0.0: return false
		_probes.append([a, b, dist * dist])
	for patch in d.get("patches", []):
		var fitted := {"a": [], "b": [], "baseline": []}
		for row in patch.triangles_a:
			var tri := terms_triangle(row.vertices)
			if tri.size() != 3: return false
			fitted.a.append(tri)
		for row in patch.triangles_b:
			var tri := terms_triangle(row.vertices)
			if tri.size() != 3: return false
			fitted.b.append(tri)
		if fitted.a.is_empty() or fitted.b.is_empty(): return false
		_patches.append(fitted)
	layer = Layer.new(rig)
	_ready = not _probes.is_empty() and not _patches.is_empty() and register_chains(layer, rig, library, clearance, false)
	return _ready

func point(terms: Array) -> Array:
	var arr := []
	var total := 0.0
	for term in terms:
		var i := _rig.find_bone(term[0])
		var p := Vector3(term[2], term[3], term[4])
		var w := float(term[1])
		if i < 0 or not p.is_finite() or not is_finite(w) or w <= 0.0: return []
		arr.append([i, w, p])
		total += w
	return arr if absf(total - 1.0) < 0.001 else []

func skin(terms: Array) -> Vector3:
	var p := Vector3.ZERO
	for term in terms: p += (_rig.get_bone_global_pose(term[0]) * term[2]) * term[1]
	return p

func terms_triangle(rows: Array) -> Array:
	var tri := []
	for row in rows:
		var terms := point(row)
		if terms.is_empty(): return []
		tri.append(terms)
	return tri

func positions(terms: Array) -> Array[PackedVector3Array]:
	var arr: Array[PackedVector3Array] = []
	for tri in terms:
		var t := PackedVector3Array()
		for v in tri: t.append(skin(v))
		arr.append(t)
	return arr

func snapshot_patch() -> void:
	_rig.force_update_all_bone_transforms()
	for p in _patches:
		p.baseline.clear()
		var a := positions(p.a)
		var b := positions(p.b)
		for x in a:
			for y in b:
				var hit := Triangle.overlaps(x, y)
				p.baseline.append(hit)
				if hit: patch_baseline_hits += 1

func patch_clear() -> bool:
	for p in _patches:
		if p.baseline.is_empty(): continue
		var a := positions(p.a)
		var b := positions(p.b)
		var idx := 0
		for x in a:
			for y in b:
				if not p.baseline[idx]:
					patch_candidate_checks += 1
					if Triangle.overlaps(x, y):
						patch_rejections += 1
						return false
				idx += 1
	return true

func point_clear() -> bool:
	for row in _probes:
		var gap2 := skin(row[0]).distance_squared_to(skin(row[1]))
		if not is_finite(gap2) or gap2 < row[2]:
			point_rejections += 1
			return false
	return true

func clearance() -> bool:
	_rig.force_update_all_bone_transforms()
	if _test_only_no_guard: return true
	return point_clear() and patch_clear()

func begin_pose() -> bool:
	if not _ready or _open or not layer.begin_pose(): return false
	_open = true
	for p in _patches: p.baseline.clear()
	return true

func end_pose(delta: float, wind: Vector3, velocity: Vector3, flags: int) -> bool:
	if not _ready or not _open: return false
	_open = false
	snapshot_patch()
	return layer.end_pose(delta, wind, velocity, flags)

func reset() -> void:
	if _ready: layer.reset()
	_open = false
	for p in _patches: p.baseline.clear()
