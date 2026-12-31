extends RefCounted
## Opt-in collision guard for a single close-rig calibration chain.
## Supply the digest of the GLB actually loaded. Each patch covers only the
## indexed skinned triangle pairs, not all surfaces or continuous motion.
## Call begin_pose before animation and end_pose after evaluation.
const Layer = preload("wardrobe_live_layer.gd")
const Triangle = preload("courier_fit_342.gd")
var layer: Layer
var blocked_steps := 0
var patch_rejections := 0
var patch_candidate_checks := 0
var patch_baseline_hits := 0
var input_failures := 0
var _rig: Skeleton3D
var _open := false
var _armed := false
var _baseline_ready := false
var _invalid := false
var _terms: Array = []
var _moving := PackedInt32Array()
var _all := PackedInt32Array()
var _points := PackedVector3Array()
var _pairs: Array[PackedInt32Array] = []
var _base_hits := PackedByteArray()
var _palette := PackedInt32Array()
var _poses: Array[Transform3D] = []

func _fail() -> bool:
	input_failures += 1
	return false

func install(rig: Skeleton3D, sha: String, document: Dictionary, limit_degrees := 10.0) -> bool:
	if not is_finite(limit_degrees) or limit_degrees < 0.1 or limit_degrees > 10.0:
		return _fail()
	if layer != null or not is_instance_valid(rig) or not rig.is_inside_tree():
		return _fail()
	if sha.length() != 64 or not sha.is_valid_hex_number() or document.get("sha256") != sha:
		return _fail()
	if not document.get("id") is String or document.id.is_empty():
		return _fail()
	for key in ["chain","points","pairs"]:
		if not document.get(key) is Array or document[key].is_empty():
			return _fail()
	var names := PackedStringArray()
	for name in document.chain:
		if not name is String or name.is_empty() or name in names or rig.find_bone(name) < 0:
			return _fail()
		names.append(name)
	var first := rig.find_bone(names[0])
	var parent := rig.get_bone_parent(first)
	if parent < 0:
		return _fail()
	_terms.clear()
	_palette.clear()
	_moving.clear()
	_all.clear()
	_pairs.clear()
	for rows in document.points:
		if not rows is Array or rows.is_empty():
			return _fail()
		var terms := []
		var total := 0.0
		var moves := false
		for row in rows:
			if not row is Array or row.size() != 5 or not row[0] is String:
				return _fail()
			for i in range(1,5):
				if not (row[i] is float or row[i] is int) or not is_finite(float(row[i])):
					return _fail()
			var bone := rig.find_bone(row[0])
			var w := float(row[1])
			var local := Vector3(row[2],row[3],row[4])
			if bone < 0 or w <= 0.0 or not local.is_finite():
				return _fail()
			var ancestor := bone
			while ancestor >= 0 and ancestor != first:
				ancestor = rig.get_bone_parent(ancestor)
			if ancestor == first:
				moves = true
			if not bone in _palette:
				_palette.append(bone)
			terms.append([_palette.find(bone), w, local])
			total += w
		if absf(total - 1.0) > 0.001:
			return _fail()
		if moves:
			_moving.append(_terms.size())
		_all.append(_terms.size())
		_terms.append(terms)
	if _moving.is_empty():
		return _fail()
	for row in document.pairs:
		if not row is Array or row.size() != 6:
			return _fail()
		var pair := PackedInt32Array()
		for value in row:
			if not (value is int or value is float) or not is_finite(float(value)) or value < 0 or value >= _terms.size() or float(value) != floorf(value):
				return _fail()
			pair.append(int(value))
		for i in [0,3]:
			if pair[i] == pair[i+1] or pair[i] == pair[i+2] or pair[i+1] == pair[i+2]:
				return _fail()
		_pairs.append(pair)
	_poses.resize(_palette.size())
	_points.resize(_terms.size())
	_base_hits.resize(_pairs.size())
	var l := Layer.new(rig)
	if not l.add_chain(rig.get_bone_name(parent),names,Vector3.DOWN,limit_degrees,2.0,clearance):
		return _fail()
	_rig = rig
	layer = l
	return true

func begin_pose() -> bool:
	if _open or layer == null or not layer.begin_pose():
		return _fail()
	_open = true
	_baseline_ready = false
	_invalid = false
	return true

func end_pose(dt: float, wind: Vector3, carrier: Vector3, flags: int) -> bool:
	if not _open:
		return _fail()
	_open = false
	_armed = true
	var ok := layer.end_pose(dt,wind,carrier,flags)
	_armed = false
	if not ok or _invalid or not _baseline_ready:
		layer.reset()
		return _fail()
	blocked_steps += layer.blocked_chains
	return true

func reset() -> void:
	if layer != null:
		layer.reset()
	_open = false
	_armed = false
	_baseline_ready = false
	_invalid = false
	blocked_steps = 0
	patch_rejections = 0
	patch_candidate_checks = 0
	patch_baseline_hits = 0
	input_failures = 0

func _skin(indices: PackedInt32Array) -> bool:
	_rig.force_update_all_bone_transforms()
	for i in _palette.size():
		var pose := _rig.get_bone_global_pose(_palette[i])
		if not pose.is_finite():
			return false
		_poses[i] = pose
	for i in indices:
		var pos := Vector3.ZERO
		for term in _terms[i]:
			pos += (_poses[term[0]] * term[2]) * term[1]
		if not pos.is_finite():
			return false
		_points[i] = pos
	return true

func _overlap(pair: PackedInt32Array) -> bool:
	var a := _points[pair[0]]
	var b := _points[pair[1]]
	var c := _points[pair[2]]
	var d := _points[pair[3]]
	var e := _points[pair[4]]
	var f := _points[pair[5]]
	# Reject disjoint bounding boxes before allocating triangles for SAT.
	var gap := (a.min(b).min(c) - d.max(e).max(f)).max(d.min(e).min(f) - a.max(b).max(c))
	if gap[gap.max_axis_index()] > 0.000002:
		return false
	return Triangle.overlaps(PackedVector3Array([a,b,c]), PackedVector3Array([d,e,f]))

func clearance() -> bool:
	if not _armed or _invalid or not is_instance_valid(_rig):
		return false
	# Layer._apply_guarded evaluates fraction zero before starting its sweep.
	# Snapshot that exact authored pose anew for every successful begin/end,
	# including when the animation time is unchanged. No historical exemptions.
	if not _skin(_moving if _baseline_ready else _all):
		_invalid = true
		return false
	if not _baseline_ready:
		for i in _pairs.size():
			_base_hits[i] = int(_overlap(_pairs[i]))
			patch_baseline_hits += _base_hits[i]
		_baseline_ready = true
		return true
	for i in _pairs.size():
		if _base_hits[i] != 0:
			continue
		patch_candidate_checks += 1
		if _overlap(_pairs[i]):
			patch_rejections += 1
			return false
	return true
