extends RefCounted
## V205: hash-bound additive response for the real striped feather fan.
## Horns, ferrule, hair, lariat and cast action remain animator-owned.
const Layer = preload("wardrobe_live_layer.gd")
const SHA := "432e63951b8042f702e05b141c74373dae1c0eb6512f9b3b7944c4b21a2aa424"
const FEATHERS := {"map":"striped_plume","flexibility":0.61,"absorbency":0.12,"damping":0.47}
const CHAINS = [
	["head", ["shaft", "barbs"], 25.0, 0.84, FEATHERS],
]
const BVH_FITTED_ADDITIVE_GUARD_DEGREES := 11.0
var layer:Layer
var _rig:Skeleton3D
var _probes:Array=[]
var _ready:=false
var _open:=false
var _owned:Array[int]=[]
var _base_rotations:Array[Quaternion]=[]
var _base_rotation_valid:=false

func register_chains(l:Layer,rig:Skeleton3D,guard:Callable,calibration:bool,limit_scale:=1.0)->bool:
	for row in CHAINS:
		var root:=rig.find_bone(row[0]);var first:=rig.find_bone(row[1][0])
		if root<0 or first<0:return false
		var anchor:=rig.get_bone_global_rest(root);var distal:=rig.get_bone_global_rest(first)
		var tip:=anchor.basis.inverse()*distal.basis.y
		if not l.add_chain(row[0],PackedStringArray(row[1]),tip,float(row[2])*limit_scale,float(row[3]),guard,calibration,row[4]):return false
	return true

func install(rig:Skeleton3D,sha:String,limit_scale:=1.0)->bool:
	if layer!=null or not is_instance_valid(rig) or sha!=SHA:return false
	var path:String=get_script().resource_path.get_base_dir().path_join("V205_weather_probes.json")
	var d:Variant=JSON.parse_string(FileAccess.get_file_as_string(path))
	if not d is Dictionary or d.get("sha")!=sha:return false
	_rig=rig
	for row in CHAINS:
		for name in row[1]:
			var bone:=rig.find_bone(name)
			if bone<0:return false
			_owned.append(bone)
	for row in d.get("probes",[]):
		var a:=point(row[5]);var b:=point(row[6]);var dist:=float(row[4])
		if a.is_empty() or b.is_empty() or not is_finite(dist) or dist<=0:return false
		_probes.append([a,b,dist*dist])
	layer=Layer.new(rig)
	_ready=not _probes.is_empty() and register_chains(layer,rig,clearance,false,limit_scale)
	return _ready

func point(terms:Array)->Array:
	var arr:=[];var total:=0.0
	for term in terms:
		var i:=_rig.find_bone(term[0]);var p:=Vector3(term[2],term[3],term[4]);var w:=float(term[1])
		if i<0 or not p.is_finite() or not is_finite(w) or w<=0:return []
		arr.append([i,w,p]);total+=w
	return arr if absf(total-1.0)<0.001 else []
func skin(terms:Array)->Vector3:
	var p:=Vector3.ZERO
	for term in terms:p+=(_rig.get_bone_global_pose(term[0])*term[2])*term[1]
	return p
func clearance()->bool:
	_rig.force_update_all_bone_transforms()
	if _base_rotation_valid:
		for j in _owned.size():
			var additive:=rad_to_deg(_base_rotations[j].angle_to(_rig.get_bone_pose_rotation(_owned[j])))
			if not is_finite(additive) or additive>BVH_FITTED_ADDITIVE_GUARD_DEGREES:return false
	for row in _probes:
		var gap2:=skin(row[0]).distance_squared_to(skin(row[1]))
		if not is_finite(gap2) or gap2<row[2]:return false
	return true
func begin_pose()->bool:
	if not _ready or _open or not layer.begin_pose():return false
	_open=true;return true
func end_pose(delta:float,wind:Vector3,velocity:Vector3,flags:int)->bool:
	if not _ready or not _open:return false
	_open=false;_base_rotations.clear()
	for bone in _owned:_base_rotations.append(_rig.get_bone_pose_rotation(bone))
	_base_rotation_valid=true
	var ok:=layer.end_pose(delta,wind,velocity,flags)
	_base_rotation_valid=false
	return ok
func reset()->void:
	if _ready:layer.reset()
	_open=false;_base_rotation_valid=false;_base_rotations.clear()
