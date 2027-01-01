extends RefCounted
## V125: hash-bound additive response for the visible saffron sleeve/veil only.
## The arm, torso, horns, vest panels, launch action and spring leg stay
## animator-owned. This is evaluated additively after the animator.
const Layer = preload("wardrobe_live_layer.gd")
const SHA := "911c5b79b2016d0c7ac14c3a8f80f870bf38cc6d1eba7e4201b39b591c938456"
const VOILE := {"map":"saffron_voile","flexibility":0.66,"absorbency":0.34,"damping":0.46}
const CHAINS = [
	["forearm.L", ["veil"], 12.50, 0.92, VOILE],
]
var layer:Layer
var _rig:Skeleton3D
var _probes:Array=[]
var _ready:=false
var _open:=false
var _veil_bone:=-1
var _base_rotation:=Quaternion.IDENTITY
var _base_rotation_valid:=false
const BVH_FITTED_ADDITIVE_GUARD_DEGREES:=10.0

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
	var path:String=get_script().resource_path.get_base_dir().path_join("V125_weather_probes.json")
	var d:Variant=JSON.parse_string(FileAccess.get_file_as_string(path))
	if not d is Dictionary or d.get("sha")!=sha:return false
	_rig=rig
	_veil_bone=rig.find_bone("veil")
	if _veil_bone<0:return false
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
	# Exact-topology progressive BVH found 12.5 degrees clean and 25 degrees
	# crossing the inner arm. This per-pose additive envelope rejects the known
	# collision-producing overdrive while the point probes cover torso, arm,
	# horns, collar and vest geometry.
	if _base_rotation_valid:
		var additive:=rad_to_deg(_base_rotation.angle_to(_rig.get_bone_pose_rotation(_veil_bone)))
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
	_open=false
	_base_rotation=_rig.get_bone_pose_rotation(_veil_bone)
	_base_rotation_valid=true
	var ok:=layer.end_pose(delta,wind,velocity,flags)
	_base_rotation_valid=false
	return ok
func reset()->void:
	if _ready:layer.reset()
	_open=false;_base_rotation_valid=false
