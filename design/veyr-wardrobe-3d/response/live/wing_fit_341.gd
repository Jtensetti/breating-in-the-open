extends RefCounted
## Opt-in 341 membrane-chain response. Never modifies the certified GLB or
## takes ownership of shoulder fall, wrap, root, or primary animation channels.
const Layer = preload("wardrobe_live_layer.gd")
const CHAINS=["fore","hind"]
const SIDES=[".L",".R"]
const LIMIT_DEG=3.0
const FREQUENCY_HZ=2.2
var layer: Layer
var _rig: Skeleton3D
var _probes: Array=[]
var _ready:=false

func register_chains(l: Layer, rig: Skeleton3D, profile: Dictionary, guard: Callable, calibration: bool) -> bool:
	var anchor:=rig.find_bone("chest")
	if anchor<0: return false
	var chest:=rig.get_bone_global_rest(anchor)
	for branch in CHAINS:
		for side in SIDES:
			var names:=PackedStringArray([branch+"_root"+side,branch+"_mid"+side,branch+"_tip"+side])
			var root_index:=rig.find_bone(names[0])
			var tip_index:=rig.find_bone(names[2])
			if root_index<0 or tip_index<0:return false
			# Actual anchor-local wing span from imported rest transforms.
			var tip:=chest.basis.inverse()*(rig.get_bone_global_rest(tip_index).origin-rig.get_bone_global_rest(root_index).origin)
			if not l.add_chain("chest",names,tip,LIMIT_DEG,FREQUENCY_HZ,guard,calibration,profile):return false
	return true

func install(rig: Skeleton3D, sha: String, library: RefCounted) -> bool:
	if layer!=null or not is_instance_valid(rig) or not is_instance_valid(library): return false
	if library.roster("341","close").get("sha256")!=sha: return false
	var path: String=get_script().resource_path.get_base_dir().path_join("wing_probes_341.json")
	var d: Variant=JSON.parse_string(FileAccess.get_file_as_string(path))
	if not d is Dictionary or d.get("sha")!=sha: return false
	_rig=rig
	for row in d.probes:
		var a:=point(row[5])
		var b:=point(row[6])
		var dist:=float(row[4])
		if a.is_empty() or b.is_empty() or not is_finite(dist) or dist<=0:return false
		_probes.append([a,b,dist*dist])
	layer=Layer.new(rig)
	_ready=not _probes.is_empty() and register_chains(layer,rig,library.response_profile("membrane"),clearance,false)
	return _ready

func point(terms: Array) -> Array:
	var arr:=[]
	var total:=0.0
	for term in terms:
		var i:=_rig.find_bone(term[0])
		var p:=Vector3(term[2],term[3],term[4])
		var w:=float(term[1])
		if i<0 or not p.is_finite() or not is_finite(w) or w<=0:return []
		arr.append([i,w,p])
		total+=w
	return arr if absf(total-1.0)<0.001 else []

func skin(terms: Array) -> Vector3:
	var p:=Vector3.ZERO
	for term in terms:p+=(_rig.get_bone_global_pose(term[0])*term[2])*term[1]
	return p

func clearance() -> bool:
	_rig.force_update_all_bone_transforms()
	for row in _probes:
		var gap2:=skin(row[0]).distance_squared_to(skin(row[1]))
		if not is_finite(gap2) or gap2<row[2]:return false
	return true

func begin_pose()->bool:
	return _ready and layer.begin_pose()
func end_pose(delta:float,wind:Vector3,velocity:Vector3,flags:int)->bool:
	return _ready and layer.end_pose(delta,wind,velocity,flags)
func reset()->void:
	if _ready:layer.reset()
