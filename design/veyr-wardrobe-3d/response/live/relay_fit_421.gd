extends RefCounted
## Plate 421 individually fitted front panels, rear vents and scarf.
## Embroidered swallows follow the same vent joints as the coat.
const Layer = preload("wardrobe_live_layer.gd")
const Triangle=preload("courier_fit_342.gd")
const SIDES=[".L",".R"]
const LIMIT_DEG=2.0
const SCARF_DEG=1.5
var layer:Layer
var _rig:Skeleton3D
var _probes:Array=[]
var _ready:=false
var _open:=false
var _patch_a:Array=[]
var _patch_b:Array=[]
var _patch_baseline:Array[bool]=[]
var patch_rejections:=0
var patch_candidate_checks:=0
var patch_baseline_hits:=0
var _test_only_no_patch:=false

func register_chains(l:Layer,rig:Skeleton3D,library:RefCounted,guard:Callable,calibration:bool)->bool:
	var hi:=rig.find_bone("hips")
	var ch:=rig.find_bone("chest")
	if hi<0 or ch<0:return false
	var hip:=rig.get_bone_global_rest(hi)
	var chest:=rig.get_bone_global_rest(ch)
	for side in SIDES:
		for branch in ["panel","vent"]:
			var names:=PackedStringArray([branch+side,("drop" if branch=="panel" else "edge")+side])
			var a:=rig.find_bone(names[0])
			var b:=rig.find_bone(names[1])
			if a<0 or b<0:return false
			var tip:=hip.basis.inverse()*(rig.get_bone_global_rest(b).origin-rig.get_bone_global_rest(a).origin)
			if not l.add_chain("hips",names,tip,LIMIT_DEG,2.1,guard,calibration,library.response_profile("wool")):return false
	var si:=rig.find_bone("scarf")
	if si<0:return false
	var span:=chest.basis.inverse()*rig.get_bone_global_rest(si).basis.y
	return l.add_chain("chest",PackedStringArray(["scarf"]),span,SCARF_DEG,2.7,guard,calibration,library.response_profile("wool"))

func install(rig: Skeleton3D, sha: String, library: RefCounted) -> bool:
	if layer!=null or not is_instance_valid(rig) or not is_instance_valid(library): return false
	if library.roster("421","close").get("sha256")!=sha: return false
	var path: String=get_script().resource_path.get_base_dir().path_join("relay_probes_421.json")
	var d: Variant=JSON.parse_string(FileAccess.get_file_as_string(path))
	if not d is Dictionary or d.get("sha")!=sha: return false
	_rig=rig
	for row in d.probes:
		var a:=point(row[5])
		var b:=point(row[6])
		var dist:=float(row[4])
		if a.is_empty() or b.is_empty() or not is_finite(dist) or dist<=0:return false
		_probes.append([a,b,dist*dist])
	if not d.has("patch"):return false
	for row in d.patch.triangles_a:
		var tri:=terms_triangle(row.vertices)
		if tri.size()!=3:return false
		_patch_a.append(tri)
	for row in d.patch.triangles_b:
		var tri:=terms_triangle(row.vertices)
		if tri.size()!=3:return false
		_patch_b.append(tri)
	if _patch_a.is_empty() or _patch_b.is_empty():return false
	layer=Layer.new(rig)
	_ready=not _probes.is_empty() and register_chains(layer,rig,library,clearance,false)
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

func terms_triangle(rows:Array)->Array:
	var tri:=[]
	for row in rows:
		var terms:=point(row)
		if terms.is_empty():return []
		tri.append(terms)
	return tri

func patch_positions(terms:Array)->Array[PackedVector3Array]:
	var arr:Array[PackedVector3Array]=[]
	for tri in terms:
		var t:=PackedVector3Array()
		for v in tri:t.append(skin(v))
		arr.append(t)
	return arr

func snapshot_patch()->void:
	_rig.force_update_all_bone_transforms()
	_patch_baseline.clear()
	var a:=patch_positions(_patch_a)
	var b:=patch_positions(_patch_b)
	for x in a:
		for y in b:
			var hit:=Triangle.overlaps(x,y)
			_patch_baseline.append(hit)
			if hit:patch_baseline_hits+=1

func patch_clear()->bool:
	if _test_only_no_patch or _patch_baseline.is_empty():return true
	var a:=patch_positions(_patch_a)
	var b:=patch_positions(_patch_b)
	var idx:=0
	for x in a:
		for y in b:
			if not _patch_baseline[idx]:
				patch_candidate_checks+=1
				if Triangle.overlaps(x,y):
					patch_rejections+=1
					return false
			idx+=1
	return true

func clearance() -> bool:
	_rig.force_update_all_bone_transforms()
	for row in _probes:
		var gap2:=skin(row[0]).distance_squared_to(skin(row[1]))
		if not is_finite(gap2) or gap2<row[2]:return false
	return patch_clear()

func begin_pose()->bool:
	if not _ready or _open or not layer.begin_pose():return false
	_open=true
	_patch_baseline.clear()
	return true
func end_pose(delta:float,wind:Vector3,velocity:Vector3,flags:int)->bool:
	if not _ready or not _open:return false
	_open=false
	snapshot_patch()
	return layer.end_pose(delta,wind,velocity,flags)
func reset()->void:
	if _ready:layer.reset()
	_open=false
	_patch_baseline.clear()
