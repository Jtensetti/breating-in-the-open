extends RefCounted
## Per-chain, skeleton-space capsule/probe guard for wardrobe_live_layer.
## Author a capsule about the body/equipment and small probes on the free
## garment. Registrations use metres and explicit bone-local offsets.
## Capsule and probe radii must be measured from the actual mesh.
var _rig: Skeleton3D
var _capsules: Dictionary = {}
var _probes: Array[Dictionary] = []
var min_gap_m := INF

func _init(rig: Skeleton3D) -> void:
	_rig = rig

func add_capsule(id: StringName, a_bone: StringName, a: Vector3,
		b_bone: StringName, b: Vector3, radius: float) -> bool:
	if not is_instance_valid(_rig) or id.is_empty() or _capsules.has(id):
		return false
	var ia := _rig.find_bone(a_bone)
	var ib := _rig.find_bone(b_bone)
	if ia < 0 or ib < 0 or not a.is_finite() or not b.is_finite() or not is_finite(radius) or radius <= 0.0:
		return false
	_capsules[id] = {"ia": ia, "ib": ib, "a": a, "b": b, "r": radius}
	return true

func add_probe(bone: StringName, center: Vector3, radius: float,
	against: PackedStringArray, margin_m := 0.0) -> bool:
	if not is_instance_valid(_rig):
		return false
	var i := _rig.find_bone(bone)
	if i < 0 or not center.is_finite() or not is_finite(radius) or radius <= 0.0 or against.is_empty():
		return false
	if not is_finite(margin_m) or margin_m < 0.0:
		return false
	for id in against:
		if not _capsules.has(id):
			return false
	_probes.append({"i": i, "center": center, "r": radius,
		"against": against.duplicate(), "margin": margin_m})
	return true

func check() -> bool:
	min_gap_m = INF
	if not is_instance_valid(_rig) or _probes.is_empty():
		return false
	# Poses were written this frame, before the next deferred skeleton update.
	_rig.force_update_all_bone_transforms()
	for p in _probes:
		var point: Vector3 = _rig.get_bone_global_pose(p.i) * p.center
		for id in p.against:
			var c: Dictionary = _capsules[id]
			var a: Vector3 = _rig.get_bone_global_pose(c.ia) * c.a
			var b: Vector3 = _rig.get_bone_global_pose(c.ib) * c.b
			var ab := b - a
			var t := 0.0
			if ab.length_squared() > 0.0000000001:
				t = clampf((point - a).dot(ab) / ab.length_squared(), 0.0, 1.0)
			var gap := point.distance_to(a + ab * t) - float(p.r) - float(c.r) - float(p.margin)
			if not is_finite(gap):
				return false
			min_gap_m = minf(min_gap_m, gap)
	return min_gap_m >= 0.0
