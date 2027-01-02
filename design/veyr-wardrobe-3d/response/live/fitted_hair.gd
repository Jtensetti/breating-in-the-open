extends RefCounted
## Opt-in 4-link Elf hair fit. One instance per actor, same phase contract as
## WardrobeLiveLayer. Do not register another driver on the same bones.
const Layer = preload("wardrobe_live_layer.gd")
const Runner = preload("pass_runner_guard.gd")
const HAIR = ["hair0","hair1","hair2","hair3"]
var layer: Layer
var _runner: Runner
var _rig: Skeleton3D
var _probes: Array = []
var _bias := false
var _saved := false
var _base: Quaternion
var _root: int
var _head: int
var _ready := false

func install(rig: Skeleton3D, plate: String, sha256: String, library: RefCounted) -> bool:
	if not is_instance_valid(rig) or not is_instance_valid(library) or layer!=null: return false
	var profile: Dictionary = library.response_profile("hair")
	if profile.is_empty() or library.roster(plate, "close").get("sha256") != sha256: return false
	_rig=rig
	layer=Layer.new(rig)
	if plate=="111":
		_runner=Runner.new()
		_ready=_runner.install(layer,rig,sha256,profile)
		return _ready
	var path: String = get_script().resource_path.get_base_dir().path_join("hair_probes.json")
	var records: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not records is Dictionary: return false
	var entry: Dictionary = records.get(plate,{})
	if entry.get("sha")!=sha256: return false
	for row in entry.probes:
		var a:=_point(row[4])
		var b:=_point(row[5])
		var distance:=float(row[3])
		if a.is_empty() or b.is_empty() or not is_finite(distance) or distance<=0: return false
		_probes.append([a,b,distance*distance])
	_root=rig.find_bone("hair0")
	_head=rig.find_bone("head")
	_bias=plate=="112"
	_ready=not _probes.is_empty() and layer.add_chain("head",HAIR,Vector3.DOWN,3.0,2.0,_check,false,profile)
	return _ready

func _point(parts: Array) -> Array:
	var result := []
	var total := 0.0
	for term in parts:
		var i:=_rig.find_bone(term[0])
		var local:=Vector3(term[2],term[3],term[4])
		var w:=float(term[1])
		if i<0 or not local.is_finite() or not is_finite(w) or w<=0.0: return []
		result.append([i,w,local])
		total+=w
	return result if absf(total-1.0)<0.001 else []

func _skin(parts: Array) -> Vector3:
	var p:=Vector3.ZERO
	for term in parts:
		p+=(_rig.get_bone_global_pose(term[0])*term[2])*term[1]
	return p

func _check() -> bool:
	if not is_instance_valid(_rig): return false
	_rig.force_update_all_bone_transforms()
	for row in _probes:
		var gap2:=_skin(row[0]).distance_squared_to(_skin(row[1]))
		if not is_finite(gap2) or gap2<row[2]: return false
	return true

func _restore_fit() -> void:
	if _saved and is_instance_valid(_rig):
		_rig.set_bone_pose_rotation(_root,_base)
	_saved=false

func begin_pose() -> bool:
	if not _ready or not layer.begin_pose(): return false
	_restore_fit()
	return true

func end_pose(delta: float, wind: Vector3, velocity: Vector3, flags: int, strength:=1.0) -> bool:
	if not _ready or not is_instance_valid(_rig) or not layer._open: return false
	if _bias:
		# 112 loose hair otherwise intersects the woven harness even with no wind.
		# Fit in the head parent frame, then let the live layer own its additive bend.
		_base=_rig.get_bone_pose_rotation(_root)
		_saved=true
		var axis:=_rig.get_bone_global_rest(_head).basis.inverse()*Vector3.RIGHT
		_rig.set_bone_pose_rotation(_root,(Quaternion(axis.normalized(),deg_to_rad(2.0))*_base).normalized())
	var ok:=layer.end_pose(delta,wind,velocity,flags,strength)
	if not ok: _restore_fit()
	return ok

func reset() -> void:
	if _ready: layer.reset()
	_restore_fit()
