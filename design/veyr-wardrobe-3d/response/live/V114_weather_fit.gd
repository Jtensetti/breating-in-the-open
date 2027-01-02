extends RefCounted
## V114: hash-bound bounded additive response for the swept crest only. Wings,
## tail fans, coat panels, battery, collar, sight and locomotion remain wholly
## animator-owned. Guards are fitted from the exact imported close mesh and
## independently checked with full-section BVH.
const Layer = preload("wardrobe_live_layer.gd")
const SHA := "dbeb271880e96c82a26ee61a39ea4b2ac713aca944eb7e2c3ae4120e4d02d80d"
## Exact normalized `scale` coefficients from the current close binding and
## shared profile registry. They are artistic calibration, not tissue data.
const FEATHER_TISSUE := {"map":"feather","flexibility":0.72,"absorbency":0.36,"damping":0.56}
const CHAINS = [
	["head", ["crest"], 0.10, 1.65, FEATHER_TISSUE]
]
var layer:Layer
var _rig:Skeleton3D
var _probes:Array=[]
var _triangle_guards:Array=[]
var _triangle_base:Array=[]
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
	var path:String=get_script().resource_path.get_base_dir().path_join("V114_weather_probes.json")
	var d:Variant=JSON.parse_string(FileAccess.get_file_as_string(path))
	if not d is Dictionary or d.get("sha")!=sha:return false
	_rig=rig
	for row in d.probes:
		var a:=point(row[5]); var b:=point(row[6]); var dist:=float(row[4])
		if a.is_empty() or b.is_empty() or not is_finite(dist) or dist<=0:return false
		_probes.append([a,b,dist*dist])
	# These exact weighted vertices are the two crest/collar triangle pairs that
	# rejected the first three fitted candidates in the independent BVH audit.
	# Keep them as a narrow-phase candidate test; the broader fitted point probes
	# remain the conservative broad phase.
	var crest_1146:=point([["crest",0.57167923,0.13982739,-0.00416662,-0.12183549],["head",0.42830548,0.13982739,0.05341878,-0.08381534]])
	var crest_1151:=point([["crest",0.72442204,0.14217046,-0.01174454,-0.15959659],["head",0.27556267,0.14217046,0.01707832,-0.09657056]])
	var crest_1154:=point([["crest",0.70392919,0.13743822,-0.00363278,-0.14501304],["head",0.29605556,0.13743822,0.03375951,-0.09610341]])
	var collar_691:=point([["chest",1.0,0.15607786,0.4142842,-0.08402813]])
	var collar_701:=point([["chest",1.0,0.12386996,0.41711513,-0.10678079]])
	var collar_702:=point([["chest",1.0,0.1247793,0.41036014,-0.10828617]])
	var collar_698:=point([["chest",1.0,0.15141727,0.41482548,-0.07886004]])
	for terms in [crest_1146,crest_1151,crest_1154,collar_691,collar_701,collar_702,collar_698]:
		if terms.is_empty():return false
	_triangle_guards=[[[crest_1146,crest_1151,crest_1154],[collar_691,collar_701,collar_702]],[[crest_1146,crest_1151,crest_1154],[collar_698,collar_701,collar_691]]]
	_rig.force_update_all_bone_transforms();_triangle_base=[]
	for triangles in _triangle_guards:_triangle_base.append(triangles_intersect(triangles[0],triangles[1]))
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
func segment_triangle(p0:Vector3,p1:Vector3,a:Vector3,b:Vector3,c:Vector3)->bool:
	var direction:=p1-p0;var edge1:=b-a;var edge2:=c-a
	var h:=direction.cross(edge2);var det:=edge1.dot(h)
	if absf(det)<0.00000001:return false
	var inv:=1.0/det;var s:=p0-a;var u:=inv*s.dot(h)
	if u<0.0 or u>1.0:return false
	var q:=s.cross(edge1);var v:=inv*direction.dot(q)
	if v<0.0 or u+v>1.0:return false
	var t:=inv*edge2.dot(q)
	return t>=0.0 and t<=1.0
func triangles_intersect(ta:Array,tb:Array)->bool:
	var a:=[skin(ta[0]),skin(ta[1]),skin(ta[2])];var b:=[skin(tb[0]),skin(tb[1]),skin(tb[2])]
	for i in 3:
		if segment_triangle(a[i],a[(i+1)%3],b[0],b[1],b[2]):return true
		if segment_triangle(b[i],b[(i+1)%3],a[0],a[1],a[2]):return true
	return false
func clearance()->bool:
	_rig.force_update_all_bone_transforms()
	for i in _triangle_guards.size():
		if triangles_intersect(_triangle_guards[i][0],_triangle_guards[i][1]) and (i>=_triangle_base.size() or not _triangle_base[i]):return false
	for row in _probes:
		var gap2:=skin(row[0]).distance_squared_to(skin(row[1]))
		if not is_finite(gap2) or gap2<row[2]:return false
	return true
func begin_pose()->bool:
	if not _ready or _open or not layer.begin_pose():return false
	_open=true;return true
func end_pose(delta:float,wind:Vector3,velocity:Vector3,flags:int)->bool:
	if not _ready or not _open:return false
	_rig.force_update_all_bone_transforms();_triangle_base=[]
	for triangles in _triangle_guards:_triangle_base.append(triangles_intersect(triangles[0],triangles[1]))
	_open=false;return layer.end_pose(delta,wind,velocity,flags)
func reset()->void:
	if _ready:layer.reset()
	_triangle_base.clear()
	_open=false
