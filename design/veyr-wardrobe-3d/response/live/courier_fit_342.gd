extends RefCounted
## Opt-in 342 combined mantle, sash and membrane response. Never modifies the
## verified GLB or takes ownership of head, primary skeleton or hands.
const Layer = preload("wardrobe_live_layer.gd")
const CHAINS=["fore","hind"]
const SIDES=[".L",".R"]
const LIMIT_DEG=3.0
const CAPE_DEG=2.0
const SASH_DEG=2.0
const FREQUENCY_HZ=2.2
var layer: Layer
var _rig: Skeleton3D
var _probes: Array=[]
var _ready:=false
var _open:=false
var _patch_a:Array=[]
var _patch_b:Array=[]
var _patch_baseline:Array[bool]=[]
var patch_rejections:=0
var patch_candidate_checks:=0
var patch_baseline_hits:=0
# Offline comparison harness only; never disable in a gameplay registration.
var _test_only_no_patch:=false

func register_chains(l: Layer, rig: Skeleton3D, library: RefCounted, guard: Callable, calibration: bool) -> bool:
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
			if not l.add_chain("chest",names,tip,LIMIT_DEG,FREQUENCY_HZ,guard,calibration,library.response_profile("membrane")):return false
	# Cape joint rest direction follows the hand-tailored outer panel.
	var cape_index:=rig.find_bone("cape")
	if cape_index<0:return false
	var cape_tip:Vector3=chest.basis.inverse()*rig.get_bone_global_rest(cape_index).basis.y
	if not l.add_chain("chest",PackedStringArray(["cape"]),cape_tip,CAPE_DEG,2.7,guard,calibration,library.response_profile("embroidery")):return false
	var hips_i:=rig.find_bone("hips")
	var sash_i:=rig.find_bone("sash")
	var fringe_i:=rig.find_bone("fringe")
	if hips_i<0 or sash_i<0 or fringe_i<0:return false
	var hips:=rig.get_bone_global_rest(hips_i)
	var sash_tip:Vector3=hips.basis.inverse()*(rig.get_bone_global_rest(fringe_i).origin-rig.get_bone_global_rest(sash_i).origin)
	if not l.add_chain("hips",PackedStringArray(["sash","fringe"]),sash_tip,SASH_DEG,2.4,guard,calibration,library.response_profile("silk")):return false
	return true

func install(rig: Skeleton3D, sha: String, library: RefCounted) -> bool:
	if layer!=null or not is_instance_valid(rig) or not is_instance_valid(library): return false
	if library.roster("342","close").get("sha256")!=sha: return false
	var path: String=get_script().resource_path.get_base_dir().path_join("courier_probes_342.json")
	var d: Variant=JSON.parse_string(FileAccess.get_file_as_string(path))
	if not d is Dictionary or d.get("sha")!=sha: return false
	_rig=rig
	for row in d.probes:
		var a:=point(row[5])
		var b:=point(row[6])
		var dist:=float(row[4])
		if a.is_empty() or b.is_empty() or not is_finite(dist) or dist<=0:return false
		_probes.append([a,b,dist*dist])
	# Exact triangle patch from the independently reproduced failed reverse
	# trace. Check only new overlap, not pre-existing attachment/contact.
	if not d.has("patch"):return false
	for row in d.patch.triangles_a:
		var tri:=terms_triangle(row.vertices)
		if tri.size()!=3:return false
		_patch_a.append(tri)
	for row in d.patch.triangles_b:
		var tri:=terms_triangle(row.vertices)
		if tri.size()!=3:return false
		_patch_b.append(tri)
	if _patch_a.size()!=4 or _patch_b.size()!=10:return false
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

# Triangle separating axis test. A 2-micron conservative interval margin
# includes edge/tangent contacts. Coplanar axes included explicitly.
static func separate(axis:Vector3,a:PackedVector3Array,b:PackedVector3Array)->bool:
	if axis.length_squared()<1e-18:return false
	axis=axis.normalized()
	var a0:=axis.dot(a[0])
	var a1:=axis.dot(a[1])
	var a2:=axis.dot(a[2])
	var b0:=axis.dot(b[0])
	var b1:=axis.dot(b[1])
	var b2:=axis.dot(b[2])
	return maxf(maxf(a0,a1),a2)+0.000002<minf(minf(b0,b1),b2) or maxf(maxf(b0,b1),b2)+0.000002<minf(minf(a0,a1),a2)

static func overlaps(a:PackedVector3Array,b:PackedVector3Array)->bool:
	for axis in [Vector3.RIGHT,Vector3.UP,Vector3.BACK]:
		if separate(axis,a,b):return false
	var ea:=[a[1]-a[0],a[2]-a[1],a[0]-a[2]]
	var eb:=[b[1]-b[0],b[2]-b[1],b[0]-b[2]]
	var na:Vector3=ea[0].cross(ea[1])
	var nb:Vector3=eb[0].cross(eb[1])
	if separate(na,a,b) or separate(nb,a,b):return false
	for i in 3:
		if separate(na.cross(ea[i]),a,b) or separate(nb.cross(eb[i]),a,b):return false
		for j in 3:
			if separate(ea[i].cross(eb[j]),a,b):return false
	return true

func snapshot_patch()->void:
	_rig.force_update_all_bone_transforms()
	_patch_baseline.clear()
	var a:=patch_positions(_patch_a)
	var b:=patch_positions(_patch_b)
	for x in a:
		for y in b:
			var hit:=overlaps(x,y)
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
				if overlaps(x,y):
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
