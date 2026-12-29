extends SceneTree
## godot --headless --path spel -s res://prov/yard_family.gd
const Family := preload("res://skript/yard_family.gd")
const QUIET := {"fart":Vector3.ZERO,"lage":0,"rider":-1,"strid":false,"nere":0.0}
const STEP := 0.05
const SIDES := [-29,39,-36,27,-38,34,41,-26,-35,25,-41,36]

class Ground extends RefCounted:
	var calls := 0
	func hojd(x: float, z: float) -> float:
		calls += 1
		return 18.+0.013*x-0.007*z

var world := Ground.new()
var family := Family.new()
var atlas := {"yards":[],"ward_centres":[]}
var frame: Transform3D
var side: float
var ward: int
var failures := 0
var checks := 0

func _initialize() -> void:
	_test.call_deferred()

func _check(ok: bool, why: String) -> void:
	checks += 1
	if not ok:
		if failures < 10: push_error("Ward %d: %s" % [ward,why])
		failures += 1

func _feet(q: Vector2) -> Vector3:
	var p := frame * Vector3(q.x*side,0.,q.y)
	p.y = world.hojd(p.x,p.z)
	return p

func _step(q: Vector2, player: Dictionary = QUIET, buttons := 0, still := false) -> void:
	family.step(STEP,true,_feet(q),still,player,buttons,world)
	for body in family._family:
		if not body.visible: continue
		var p := body.global_position
		var at := frame.inverse()*p
		_check(absf(at.x)<12. and absf(at.z)<8.,"Left the terrace")
		_check(absf(at.x)>3.8 or absf(at.z)>0.82,"Crossed solid cargo")
		_check(absf(p.y-world.hojd(p.x,p.z))<0.001,"Feet off collision terrain")

func _approach(still: bool) -> void:
	var player := QUIET.duplicate()
	var q := Vector2(6.,-5.)
	for i in 90: _step(q,player,4096,still)
	_check(family._active==ward and family.get_child_count()==3,"Not one family")
	_check(family._side==side and family._state==Family.LEAD,"Incorrect lane or approach")
	var adult := family._family[0]
	var waited := adult.position
	var head := adult.get_child(0) as Skeleton3D
	var before := head.get_bone_pose(head.find_bone("Nape"))
	for i in 48: _step(q,player,4096,still)
	_check(waited.is_equal_approx(adult.position),"Left the walker behind")
	_check(not family._family[1].visible and not family._family[2].visible,"Standing revealed the den")
	if still: _check(before.is_equal_approx(head.get_bone_pose(head.find_bone("Nape"))),"Idle drift")
	for target: Vector2 in [Vector2(-6.,-4.),Vector2(-6.,4.)]:
		while not q.is_equal_approx(target):
			var next := q.move_toward(target,STEP*1.35)
			player.fart = (_feet(next)-_feet(q))/STEP
			q = next
			_step(q,player,4096,still)
			if q.y < 1.3: _check(not family._family[1].visible,"Revealed before following")
	for i in 100: _step(q,QUIET,0,still)
	_check(family._state==Family.NEST,"Did not arrive at the den")
	for i in [1,2]:
		var young := family._family[i]
		_check(young.visible and young.scale.x < adult.scale.x and young.position.z>3.,"Missing young")
		_check(young.get_child(0) is Skeleton3D,"Missing rig")
	_step(q,QUIET,2)
	_check(family._state==Family.BOLT,"Sprint ignored")
	for i in 60: _step(q)
	_check(family._state==Family.HIDE and not family._family[1].visible,"Family did not retreat")
	for i in 160: _step(Vector2(17.,0.))
	_check(family._state==Family.FEED and not family._followed,"Backing off did not reset the encounter")

func _test() -> void:
	root.add_child(family)
	for i in 12:
		var axes := Basis(Vector3.UP,0.17+TAU*i/12.)
		var p := Vector3(380.+360.*i,0.,2470.+170.*sin(i))
		p.y = world.hojd(p.x,p.z)
		atlas.yards.append({"site":p,"back":Vector2(axes.z.x,axes.z.z),"height":1.05+0.07*i})
		atlas.ward_centres.append(p-axes.x*SIDES[i]-axes.z*60.)
	family.setup(atlas)
	for i in 12:
		ward = i
		frame = Transform3D(Basis(Vector3.UP,0.17+TAU*i/12.),atlas.yards[i].site)
		side = -signf(SIDES[i])
		# Running on the far side is screened even at close hearing range.
		_step(Vector2(2.,1.5),QUIET,2)
		_check(family._state==Family.FEED,"Detected through cargo")
		_approach(i%2==1)
	var q := Vector2(6.,-5.)
	for button in [1,2,4,16,32]:
		family.setup(atlas)
		_step(q,QUIET,button)
		_check(family._state==Family.BOLT,"Missed button %s" % button)
	for effect: Dictionary in [{"rider":0},{"strid":true},{"lage":1},{"fart":Vector3.RIGHT*1.62}]:
		family.setup(atlas)
		_step(q,QUIET.merged(effect,true))
		_check(family._state==Family.BOLT,"Missed danger %s" % [effect])
	family.setup(atlas)
	for i in 40: _step(q,QUIET.merged({"nere":2.},true))
	_check(family._state==Family.FEED,"Downed player started encounter")
	_step(Vector2(2.5,-4.))
	_check(family._state==Family.BOLT,"Allowed crowding")
	for i in 140: _step(q)
	_check(family._state==Family.HIDE,"Failed to go around the load")
	var calls := world.calls
	family.step(STEP,true,Vector3.ZERO,false,QUIET,0,world)
	_check(family.get_child_count()==0 and world.calls==calls,"Remote rigs or terrain queries")
	_step(q)
	family.step(STEP,false,_feet(q),false,QUIET,0,world)
	_check(family.get_child_count()==0 and family._active==-1,"Still present after disconnect")
	family.free()
	print("Yard families: %d checks, %d failures" % [checks,failures])
	quit(1 if failures else 0)
