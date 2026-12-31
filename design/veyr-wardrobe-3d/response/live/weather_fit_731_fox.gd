extends RefCounted
## Plate 731: Hearthbound cherry picker; brush, ears, loaded fold, apron, ties and hem.
const Layer = preload("wardrobe_live_layer.gd")
const Triangle = preload("courier_fit_342.gd")
const PATCH_MARGIN_M:=0.00005
const FRAGILE_EDGE_M:=0.001
const FRAGILE_CHANGE_M:=0.0000005
const CHAINS = [["hips", ["brush_00", "brush_01", "brush_02", "brush_03", "brush_04", "brush_05", "brush_06"], 3.0, 2.0, "fur_fox"], ["head", ["ear.L", "ear_tip.L"], 1.3, 2.2, "fur_fox"], ["head", ["ear.R", "ear_tip.R"], 1.3, 2.2, "fur_fox"], ["hips", ["carrier", "load"], 1.8, 1.7, "linen"], ["hips", ["knot"], 1.6, 1.5, "cordage"], ["hips", ["panel.L", "hem.L"], 1.3, 1.75, "linen"], ["hips", ["vent.L"], 1.0, 1.5, "linen"], ["hips", ["panel.R", "hem.R"], 1.3, 1.75, "linen"], ["hips", ["vent.R"], 1.0, 1.5, "linen"]]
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
		if not l.add_chain(row[0],names,tip,float(row[2]),float(row[3]),guard,calibration,library.response_profile(row[4])):return false
	return true

func install(rig: Skeleton3D, sha: String, library: RefCounted) -> bool:
	if layer!=null or not is_instance_valid(rig) or not is_instance_valid(library): return false
	if library.roster("731","close").get("sha256")!=sha: return false
	var path: String=get_script().resource_path.get_base_dir().path_join("weather_probes_731_fox.json")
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
		var fitted={"a":[],"b":[],"baseline":[],"base_a":[],"base_b":[]}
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
		boxes.append(AABB(t[0],Vector3.ZERO).expand(t[1]).expand(t[2]).grow(PATCH_MARGIN_M))
	return boxes

static func separate_margin(axis:Vector3,a:PackedVector3Array,b:PackedVector3Array)->bool:
	if axis.length_squared()<1e-18:return false
	axis=axis.normalized()
	var a0:=axis.dot(a[0])
	var a1:=axis.dot(a[1])
	var a2:=axis.dot(a[2])
	var b0:=axis.dot(b[0])
	var b1:=axis.dot(b[1])
	var b2:=axis.dot(b[2])
	return maxf(maxf(a0,a1),a2)+PATCH_MARGIN_M<minf(minf(b0,b1),b2) or maxf(maxf(b0,b1),b2)+PATCH_MARGIN_M<minf(minf(a0,a1),a2)

static func overlaps_margin(a:PackedVector3Array,b:PackedVector3Array)->bool:
	for axis in [Vector3.RIGHT,Vector3.UP,Vector3.BACK]:
		if separate_margin(axis,a,b):return false
	var ea:=[a[1]-a[0],a[2]-a[1],a[0]-a[2]]
	var eb:=[b[1]-b[0],b[2]-b[1],b[0]-b[2]]
	var na:Vector3=ea[0].cross(ea[1])
	var nb:Vector3=eb[0].cross(eb[1])
	if separate_margin(na,a,b) or separate_margin(nb,a,b):return false
	for i in 3:
		if separate_margin(na.cross(ea[i]),a,b) or separate_margin(nb.cross(eb[i]),a,b):return false
		for j in 3:
			if separate_margin(ea[i].cross(eb[j]),a,b):return false
	return true

static func edge_gap(a:PackedVector3Array,b:PackedVector3Array)->float:
	var gap:=INF
	for i in 3:
		for j in 3:
			var points:=Geometry3D.get_closest_points_between_segments(a[i],a[(i+1)%3],b[j],b[(j+1)%3])
			if points.size()==2:gap=minf(gap,points[0].distance_to(points[1]))
	return gap

static func tri_changed(a:PackedVector3Array,b:PackedVector3Array)->bool:
	for i in 3:
		if a[i].distance_to(b[i])>FRAGILE_CHANGE_M:return true
	return false
func snapshot_patch()->void:
	_rig.force_update_all_bone_transforms()
	for p in _patches:
		p.baseline.clear()
		var a:=positions(p.a)
		var b:=positions(p.b)
		p.base_a=a
		p.base_b=b
		var ab:=bounds(a)
		var bb:=bounds(b)
		for i in a.size():
			for j in b.size():
				# Baseline uses the established 2-micron contact predicate. Candidate
				# checks below add the local 50-micron rejection margin only to motion.
				var hit:=ab[i].intersects(bb[j]) and Triangle.overlaps(a[i],b[j])
				p.baseline.append(1 if hit else 2 if edge_gap(a[i],b[j])<FRAGILE_EDGE_M else 0)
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
				if p.baseline[idx]==2 and (tri_changed(a[i],p.base_a[i]) or tri_changed(b[j],p.base_b[j])):
					patch_candidate_checks+=1
					patch_rejections+=1
					return false
				if p.baseline[idx]==0:
					patch_candidate_checks+=1
					if ab[i].intersects(bb[j]) and overlaps_margin(a[i],b[j]):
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
	for p in _patches:
		p.baseline.clear()
		p.base_a.clear()
		p.base_b.clear()
	return true
func end_pose(delta:float,wind:Vector3,velocity:Vector3,flags:int)->bool:
	if not _ready or not _open:return false
	_open=false
	snapshot_patch()
	return layer.end_pose(delta,wind,velocity,flags)
func reset()->void:
	if _ready:layer.reset()
	_open=false
	for p in _patches:
		p.baseline.clear()
		p.base_a.clear()
		p.base_b.clear()
