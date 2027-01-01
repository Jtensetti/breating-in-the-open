extends RefCounted
## Plate 841: the bellfounder envoy's bell, clapper, asymmetric mantle,
## sash, coat train, ears and tail receive bounded additive response. The
## fitted point and exact triangle guards preserve the exported chest reach.
const Layer = preload("wardrobe_live_layer.gd")
const Triangle = preload("courier_fit_342.gd")
const CHAINS = [
	["rear", ["train"], 0.18, 1.05, "wool"],
	["front", ["sash"], 0.24, 1.35, "silk"],
	["chest", ["mantle"], 0.14, 0.90, "wool"],
	["chest", ["bell", "clapper"], 0.22, 1.45, "rigid"],
	["head", ["ear.L"], 0.10, 0.75, "fur_bear"],
	["head", ["ear.R"], 0.10, 0.75, "fur_bear"],
	["hips", ["tail"], 0.20, 1.20, "fur_bear"],
]
var layer:Layer
var _rig:Skeleton3D
var _probes:Array=[]
var _patches:Array=[]
var _ready:=false
var _open:=false
var patch_rejections:=0
var patch_candidate_checks:=0
var patch_baseline_hits:=0
var _test_only_no_patch:=false

func register_chains(l:Layer,rig:Skeleton3D,library:RefCounted,guard:Callable,calibration:bool)->bool:
	for row in CHAINS:
		var root:=rig.find_bone(row[0])
		var first:=rig.find_bone(row[1][0])
		var last:=rig.find_bone(row[1][-1])
		if root<0 or first<0 or last<0:return false
		var anchor:=rig.get_bone_global_rest(root)
		var r:=rig.get_bone_global_rest(last)
		var tip:=anchor.basis.inverse()*(r.origin-anchor.origin)
		# Single-bone cloth or feather chains use their distal rest axis.
		if first==last:tip=anchor.basis.inverse()*r.basis.y
		var names:=PackedStringArray(row[1])
		# The shared metal profile intentionally has zero flexibility. A hanging
		# rigid bell still rotates at its joints, so it uses the driver's bounded
		# default response rather than pretending the metal itself bends.
		var material_profile:Dictionary={} if row[4]=="rigid" else library.response_profile(row[4])
		if not l.add_chain(row[0],names,tip,float(row[2]),float(row[3]),guard,calibration,material_profile):return false
	return true

func install(rig: Skeleton3D, sha: String, library: RefCounted) -> bool:
	if layer!=null or not is_instance_valid(rig) or not is_instance_valid(library): return false
	if library.roster("841","close").get("sha256")!=sha: return false
	var path: String=get_script().resource_path.get_base_dir().path_join("weather_probes_841_bear.json")
	var d: Variant=JSON.parse_string(FileAccess.get_file_as_string(path))
	if not d is Dictionary or d.get("sha")!=sha: return false
	_rig=rig
	for row in d.probes:
		var a:=point(row[5])
		var b:=point(row[6])
		var dist:=float(row[4])
		if a.is_empty() or b.is_empty() or not is_finite(dist) or dist<=0:return false
		_probes.append([a,b,dist*dist])
	for patch in d.get("patches",[]):
		var fitted={"a":[],"b":[],"baseline":[]}
		for row in patch.triangles_a:
			var tri:=terms_triangle(row.vertices)
			if tri.size()!=3:return false
			fitted.a.append(tri)
		for row in patch.triangles_b:
			var tri:=terms_triangle(row.vertices)
			if tri.size()!=3:return false
			fitted.b.append(tri)
		if fitted.a.is_empty() or fitted.b.is_empty():return false
		_patches.append(fitted)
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
func skin(terms:Array)->Vector3:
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
func positions(terms:Array)->Array[PackedVector3Array]:
	var arr:Array[PackedVector3Array]=[]
	for tri in terms:
		var t:=PackedVector3Array()
		for v in tri:t.append(skin(v))
		arr.append(t)
	return arr
func bounds(tris:Array[PackedVector3Array])->Array[AABB]:
	var boxes:Array[AABB]=[]
	for t in tris:
		boxes.append(AABB(t[0],Vector3.ZERO).expand(t[1]).expand(t[2]).grow(0.000002))
	return boxes
func snapshot_patch()->void:
	_rig.force_update_all_bone_transforms()
	for p in _patches:
		p.baseline.clear()
		var a:=positions(p.a)
		var b:=positions(p.b)
		var ab:=bounds(a)
		var bb:=bounds(b)
		for i in a.size():
			for j in b.size():
				var hit:=ab[i].intersects(bb[j]) and Triangle.overlaps(a[i],b[j])
				p.baseline.append(hit)
				if hit:patch_baseline_hits+=1
func patch_clear()->bool:
	if _test_only_no_patch:return true
	for p in _patches:
		if p.baseline.is_empty():continue
		var a:=positions(p.a)
		var b:=positions(p.b)
		var ab:=bounds(a)
		var bb:=bounds(b)
		var idx:=0
		for i in a.size():
			for j in b.size():
				if not p.baseline[idx]:
					patch_candidate_checks+=1
					if ab[i].intersects(bb[j]) and Triangle.overlaps(a[i],b[j]):
						patch_rejections+=1
						return false
				idx+=1
	return true
func clearance()->bool:
	_rig.force_update_all_bone_transforms()
	for row in _probes:
		var gap2:=skin(row[0]).distance_squared_to(skin(row[1]))
		if not is_finite(gap2) or gap2<row[2]:return false
	return patch_clear()
func begin_pose()->bool:
	if not _ready or _open or not layer.begin_pose():return false
	_open=true
	for p in _patches:p.baseline.clear()
	return true
func end_pose(delta:float,wind:Vector3,velocity:Vector3,flags:int)->bool:
	if not _ready or not _open:return false
	_open=false
	snapshot_patch()
	return layer.end_pose(delta,wind,velocity,flags)
func reset()->void:
	if _ready:layer.reset()
	_open=false
	for p in _patches:p.baseline.clear()
