extends RefCounted
## V203: hash-bound additive response for the two rear cap streamers only.
## Feelers, cap, plait, wings, sockets and the crosswind action stay animator-owned.
const Layer = preload("wardrobe_live_layer.gd")
const SHA := "0f2fc7af48306280296225c859f2d543ce2d8d0a7159258de98f8487facb7986"
const SILK := {"map":"stormkin_streamer_silk","flexibility":0.72,"absorbency":0.30,"damping":0.43}
const CHAINS = [
	["head", ["streamer.L"], 8.0, 0.90, SILK],
	["head", ["streamer.R"], 8.0, 0.90, SILK],
]
const BVH_FITTED_ADDITIVE_GUARD_DEGREES := 9.0
const PROBE_CLEARANCE_SAFETY := 1.00
var layer:Layer
var _rig:Skeleton3D
var _probes:Array=[]
var _ready:=false
var _open:=false
var _owned:Array[int]=[]
var _base:Array[Quaternion]=[]
var _axes:Array[Vector3]=[]
var _base_valid:=false

func register_chains(l:Layer,rig:Skeleton3D,guard:Callable,calibration:bool,limit_scale:=1.0)->bool:
	for row in CHAINS:
		var root:=rig.find_bone(row[0]);var first:=rig.find_bone(row[1][0])
		if root<0 or first<0:return false
		var anchor:=rig.get_bone_global_rest(root);var distal:=rig.get_bone_global_rest(first)
		var tip:=anchor.basis.inverse()*distal.basis.y
		# The left and right streamer rest frames are mirrored. Negating the left
		# local response axis makes one world-space crosswind bend both trailing
		# points in the same direction instead of folding the left into the crest.
		if row[1][0]=="streamer.L":tip=-tip
		if not l.add_chain(row[0],PackedStringArray(row[1]),tip,float(row[2])*limit_scale,float(row[3]),guard,calibration,row[4]):return false
	return true

func install(rig:Skeleton3D,sha:String,limit_scale:=1.0)->bool:
	if layer!=null or not is_instance_valid(rig) or sha!=SHA:return false
	var path:String=get_script().resource_path.get_base_dir().path_join("V203_weather_probes.json")
	var d:Variant=JSON.parse_string(FileAccess.get_file_as_string(path))
	if not d is Dictionary or d.get("sha")!=sha:return false
	_rig=rig
	for row in CHAINS:
		var b:=rig.find_bone(row[1][0]);if b<0:return false
		var root:=rig.find_bone(row[0]);var axis:=rig.get_bone_global_rest(root).basis.inverse()*rig.get_bone_global_rest(b).basis.y
		if row[1][0]=="streamer.L":axis=-axis
		_owned.append(b);_base.append(Quaternion.IDENTITY);_axes.append(axis.normalized())
	for row in d.get("probes",[]):
		var a:=point(row[5]);var b:=point(row[6]);var dist:=float(row[4])
		if a.is_empty() or b.is_empty() or not is_finite(dist) or dist<=0:return false
		# Preserve a runtime margin around the fitted surface samples.  The
		# calibration probes are deliberately inset; this restores most of the
		# measured clearance so pose interpolation cannot graze the cap crest.
		_probes.append([a,b,pow(dist*PROBE_CLEARANCE_SAFETY,2.0)])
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
	if _base_valid:
		for i in _owned.size():
			var q:=_base[i].inverse()*_rig.get_bone_pose_rotation(_owned[i]);var additive:=rad_to_deg(q.get_angle())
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
	for i in _owned.size():_base[i]=_rig.get_bone_pose_rotation(_owned[i])
	_base_valid=true;var ok:=layer.end_pose(delta,wind,velocity,flags);_base_valid=false
	return ok
func reset()->void:
	if _ready:layer.reset()
	_open=false;_base_valid=false
