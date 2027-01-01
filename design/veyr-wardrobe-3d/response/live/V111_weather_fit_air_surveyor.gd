extends RefCounted
## V111: hash-bound additive response for the silver topknot and the two fine
## feelers. The four translucent wings, their roots, back sockets, collar,
## instrument, jacket, pouch and ascent action remain animator-owned.
const Layer = preload("wardrobe_live_layer.gd")
const SHA := "483d73deb0cad7b3a7d4e265bbc348ca31462706d1e954dbf2400cfa2afb7c5d"
const FEELER_TISSUE := {"map":"scale","flexibility":0.11,"absorbency":0.16,"damping":0.74}
const TOPKNOT_TISSUE := {"map":"scale","flexibility":0.07,"absorbency":0.12,"damping":0.68}
const CHAINS = [
	["head", ["crest"], 6.0, 0.58, TOPKNOT_TISSUE],
	["head", ["feel.L"], 8.0, 0.66, FEELER_TISSUE],
	["head", ["feel.R"], 8.0, 0.66, FEELER_TISSUE],
]
const ANIMATOR_OWNED := [
	"head","neck","chest","fore_root.L","fore_mid.L","fore_tip.L",
	"fore_root.R","fore_mid.R","fore_tip.R","hind_root.L","hind_mid.L",
	"hind_tip.L","hind_root.R","hind_mid.R","hind_tip.R",
	"shoulder.L","upper_arm.L","forearm.L","hand.L",
	"shoulder.R","upper_arm.R","forearm.R","hand.R"
]
var layer:Layer
var _rig:Skeleton3D
var _probes:Array=[]
var _ready:=false
var _open:=false

func register_chains(target:Layer, rig:Skeleton3D, guard:Callable, calibration:bool)->bool:
	for row in CHAINS:
		var root:=rig.find_bone(row[0]);var first:=rig.find_bone(row[1][0]);var last:=rig.find_bone(row[1][-1])
		if root<0 or first<0 or last<0:return false
		var anchor:=rig.get_bone_global_rest(root);var distal:=rig.get_bone_global_rest(last)
		var tip:=anchor.basis.inverse()*(distal.origin-anchor.origin)
		if first==last:tip=anchor.basis.inverse()*distal.basis.y
		if not target.add_chain(row[0],PackedStringArray(row[1]),tip,float(row[2]),float(row[3]),guard,calibration,row[4]):return false
	return true

func install(rig:Skeleton3D,sha:String)->bool:
	if layer!=null or not is_instance_valid(rig) or sha!=SHA:return false
	var path:String=get_script().resource_path.get_base_dir().path_join("V111_weather_probes_air_surveyor.json")
	var d:Variant=JSON.parse_string(FileAccess.get_file_as_string(path))
	if not d is Dictionary or d.get("sha")!=sha:return false
	_rig=rig
	for row in d.probes:
		var a:=point(row[5]);var b:=point(row[6]);var dist:=float(row[4])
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
	for row in _probes:
		var gap2:=skin(row[0]).distance_squared_to(skin(row[1]))
		if not is_finite(gap2) or gap2<row[2]:return false
	return true

func begin_pose()->bool:
	if not _ready or _open or not layer.begin_pose():return false
	_open=true;return true
func end_pose(delta:float,wind:Vector3,velocity:Vector3,flags:int)->bool:
	if not _ready or not _open:return false
	_open=false;return layer.end_pose(delta,wind,velocity,flags)
func reset()->void:
	if _ready:layer.reset()
	_open=false
