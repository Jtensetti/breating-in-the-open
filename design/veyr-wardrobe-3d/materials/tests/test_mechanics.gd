extends SceneTree
const Library = preload("../library.gd")
const Bridge = preload("../material_mechanics.gd")
const Layer = preload("../../response/live/wardrobe_live_layer.gd")
const Contact = preload("../../response/wardrobe_response.gd")
var n := 0
var failed := 0
func check(ok: bool, label: String) -> void:
	n += 1
	if not ok:
		failed += 1
		printerr("FAIL ",label)
func _initialize() -> void:
	call_deferred("run")
func rig() -> Skeleton3D:
	var s := Skeleton3D.new()
	root.add_child(s)
	s.add_bone("head")
	s.add_bone("tip")
	s.set_bone_parent(1,0)
	s.set_bone_rest(1, Transform3D(Basis.IDENTITY, Vector3.DOWN))
	return s
func angle(layer: Layer, s: Skeleton3D, flags: int, wind: Vector3) -> float:
	for i in 180:
		assert(layer.begin_pose())
		assert(layer.end_pose(1.0/60,wind,Vector3.ZERO,flags))
	return s.get_bone_pose_rotation(1).get_angle()
func run() -> void:
	var l := Library.new()
	var bridge := Bridge.new(l)
	var a := rig()
	var b := rig()
	var la := Layer.new(a)
	var lb := Layer.new(b)
	var safe := func(): return true # synthetic test only; not approval for actual geometry
	check(not bridge.register_chain(la,"metal",&"head",["tip"],Vector3.DOWN,10,2,safe),"rigid rejected")
	check(not bridge.register_chain(la,"fur_fox",&"head",["tip"],Vector3.DOWN,10,2,Callable()),"missing guard rejected")
	check(bridge.register_chain(la,"fur_fox",&"head",["tip"],Vector3.DOWN,10,2,safe),"fox")
	check(bridge.register_chain(lb,"fur_bear",&"head",["tip"],Vector3.DOWN,10,2,safe),"bear")
	var wind := Vector3(6,0,0)
	var dry_a := angle(la,a,0,wind)
	var dry_b := angle(lb,b,0,wind)
	check(dry_a>dry_b and dry_b>0,"fox vs bear dry flexibility")
	var wet_a := angle(la,a,2,wind)
	var wet_b := angle(lb,b,2,wind)
	check(wet_a<dry_a and wet_b<dry_b,"wet attenuates")
	check(wet_b/dry_b<wet_a/dry_a,"bear absorbs more")
	var frozen := angle(la,a,4,-wind)
	check(absf(frozen-wet_a)<0.0001,"freeze holds prior state")
	var thaw := angle(la,a,0,-wind)
	check(thaw>wet_a,"thaw restored flexibility")
	var c := Contact.new("fixture",a)
	check(bridge.register_contact(c,&"clasp","metal","metal",.12),"metal contact")
	check(bridge.register_contact(c,&"cloth","wool","fur_fox",.12),"cloth contact")
	check(not bridge.register_contact(c,&"unknown","neutral","metal",.12),"unresolved contact")
	var sep := c.contact(&"clasp",0.0,.01,Vector3.UP,Vector3.ZERO,Vector3.ZERO)
	var hit := c.contact(&"clasp",.1,0.0,Vector3.UP,Vector3.DOWN,Vector3.ZERO)
	check(sep.is_empty() and hit.get("cue")=="metal_clink","metal cue")
	var sep2 := c.contact(&"cloth",0.0,.01,Vector3.UP,Vector3.ZERO,Vector3.ZERO)
	var hit2 := c.contact(&"cloth",.1,0.0,Vector3.UP,Vector3.DOWN,Vector3.ZERO)
	check(sep2.is_empty() and hit2.get("cue")=="rustle","rustle cue")
	check(float(hit2.get("gain",1))<float(hit.get("gain",0)),"soft surfaces quieter")
	print("MATERIAL_MECHANICS ",JSON.stringify({"checks":n,"failures":failed,"fox_dry_deg":rad_to_deg(dry_a),"fox_wet_deg":rad_to_deg(wet_a),"bear_dry_deg":rad_to_deg(dry_b),"bear_wet_deg":rad_to_deg(wet_b),"scope":"synthetic guarded chain fixture only"}))
	quit(1 if failed else 0)
