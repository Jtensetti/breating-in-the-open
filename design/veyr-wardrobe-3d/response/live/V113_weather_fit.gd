extends RefCounted
## V113: hash-bound bounded additive response for the existing two-joint
## central beard plait. The rail lift, wrists, gauntlets, cuffs, pockets, arms,
## horns and legs remain wholly animator-owned. Guards are fitted from the exact
## imported close mesh and independently checked with full-section BVH.
const Layer = preload("wardrobe_live_layer.gd")
const SHA := "321d8bb7c3402d9fe0f375b06df11f49831b3b00e738ca2f1bb189c059314e9d"
## Exact normalized `scale` coefficients from the current close binding and
## shared profile registry. They are artistic calibration, not tissue data.
const HAIR_TISSUE := {"map":"hair","flexibility":0.86,"absorbency":0.58,"damping":0.48}
const CHAINS = [
	["head", ["plait","beard_tip"], 0.24, 0.62, HAIR_TISSUE]
]
var layer:Layer
var _rig:Skeleton3D
var _probes:Array=[]
var _pose_base:Dictionary={}
var _ready:=false
var _open:=false

func register_chains(l:Layer,rig:Skeleton3D,guard:Callable,calibration:bool)->bool:
	for row in CHAINS:
		var root:=rig.find_bone(row[0]); var first:=rig.find_bone(row[1][0]); var last:=rig.find_bone(row[1][-1])
		if root<0 or first<0 or last<0:return false
		var anchor:=rig.get_bone_global_rest(root); var distal:=rig.get_bone_global_rest(last)
		var tip:=anchor.basis.inverse()*(distal.origin-anchor.origin)
		if first==last:tip=anchor.basis.inverse()*distal.basis.y
		if not l.add_chain(row[0],PackedStringArray(row[1]),tip,float(row[2]),float(row[3]),guard,calibration,row[4]):return false
	return true

func install(rig:Skeleton3D,sha:String)->bool:
	if layer!=null or not is_instance_valid(rig) or sha!=SHA:return false
	var path:String=get_script().resource_path.get_base_dir().path_join("V113_weather_probes.json")
	var d:Variant=JSON.parse_string(FileAccess.get_file_as_string(path))
	if not d is Dictionary or d.get("sha")!=sha:return false
	_rig=rig
	for row in d.probes:
		var a:=point(row[5]); var b:=point(row[6]); var dist:=float(row[4])
		if a.is_empty() or b.is_empty() or not is_finite(dist) or dist<=0:return false
		_probes.append([a,b,dist*dist])
	layer=Layer.new(rig)
	_ready=not _probes.is_empty() and register_chains(layer,rig,clearance,false)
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
	# The plait is authored immediately in front of the vest. Exact-topology BVH
	# fitting found the local positive-X bend to be the inward direction. Reject
	# that half-space rather than letting reverse wind push triangles through the
	# vest. The opposite half-space remains responsive.
	for n in ["plait","beard_tip"]:
		var i:=_rig.find_bone(n)
		if _pose_base.has(i):
			var q:Quaternion=_pose_base[i].inverse()*_rig.get_bone_pose_rotation(i)
			var bend:=q.get_axis()*q.get_angle()
			if bend.x>0.00005:return false
	for row in _probes:
		var gap2:=skin(row[0]).distance_squared_to(skin(row[1]))
		if not is_finite(gap2) or gap2<row[2]:return false
	return true
func begin_pose()->bool:
	if not _ready or _open or not layer.begin_pose():return false
	_open=true;return true
func end_pose(delta:float,wind:Vector3,velocity:Vector3,flags:int)->bool:
	if not _ready or not _open:return false
	_pose_base.clear()
	for n in ["plait","beard_tip"]:
		var i:=_rig.find_bone(n);_pose_base[i]=_rig.get_bone_pose_rotation(i)
	# Exact-topology fitting showed that negative model-X relative air drives the
	# already close beard/vest junction inward. Preserve the signed input but
	# suppress that unsafe half-space; positive-X, updraft and carrier-relative
	# components still drive the bounded response.
	var strength:=0.0 if wind.x<0.0 else 1.0
	_open=false;return layer.end_pose(delta,wind,velocity,flags,strength)
func reset()->void:
	if _ready:layer.reset()
	_pose_base.clear()
	_open=false
