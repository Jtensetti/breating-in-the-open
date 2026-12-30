extends RefCounted
## Plate 111 only. Use with the authored hair chain and the exact GLB below.
## The two probes follow the actual weighted vertices in pack rest space.
const GLB_SHA256 := "d7bd39acd164f85bbda4b3b41831ae5981c176d2142a388aa7b48024f30022b6"
const LIMIT := 3.0
const UPPER := Vector3(-0.02135152, 1.46424174, -0.27385741) # braid 237
const LOWER := Vector3(-0.00951832, 1.42452788, -0.28712347) # braid 103
var _rig: Skeleton3D
var _pack: int
var _a: int
var _b: int
var _pack_rest: Transform3D
var _a_bind: Transform3D
var _b_bind: Transform3D
var gap_m := INF

func install(layer: RefCounted, rig: Skeleton3D, sha256: String, material_profile: Dictionary = {}) -> bool:
	if sha256 != GLB_SHA256 or not is_instance_valid(rig) or _rig != null:
		return false
	_rig = rig
	_pack = rig.find_bone("pack")
	_a = rig.find_bone("hair1")
	_b = rig.find_bone("hair2")
	if mini(_pack, mini(_a, _b)) < 0:
		return false
	_pack_rest = rig.get_bone_global_rest(_pack)
	_a_bind = rig.get_bone_global_rest(_a).affine_inverse()
	_b_bind = rig.get_bone_global_rest(_b).affine_inverse()
	return layer.add_chain("head", ["hair0","hair1","hair2","hair3"],
			Vector3.DOWN, LIMIT, 2.0, check, false, material_profile)

func check() -> bool:
	if not is_instance_valid(_rig):
		return false
	_rig.force_update_all_bone_transforms()
	var space := _pack_rest * _rig.get_bone_global_pose(_pack).affine_inverse()
	var a := space * _rig.get_bone_global_pose(_a) * _a_bind
	var b := space * _rig.get_bone_global_pose(_b) * _b_bind
	var p := (a * UPPER).lerp(b * UPPER, 0.50037038)
	var q := (a * LOWER).lerp(b * LOWER, 0.93045396)
	# The flap's curved top rises from y 1.4552, z -0.2749. Permit less
	# approach at or below this lip. Also protect its -0.28397 lower face.
	var limit := minf(-0.272, -0.2755 + 0.70 * (p.y - 1.4552))
	gap_m = minf(limit - p.z, -0.2842 - q.z)
	return p.is_finite() and q.is_finite() and gap_m >= 0.0

