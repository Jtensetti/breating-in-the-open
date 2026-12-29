extends Node3D
## One local wildlife encounter on the loading terrace. No network entities,
## loot or collision. The adult teaches the same patient approach as a mount.
const Animal := preload("res://skript/yard_animal.gd")
enum { FEED, LEAD, NEST, BOLT, HIDE, RETURN }
const LOUD := 1 | 2 | 4 | 16 | 32 # jump, sprint, swing, tool, roll
const NEST_AT := 20.5
const HIDE_AT := 28.0
const CIRCUIT := 40.0
const SIZES := [1.18, 0.72, 0.59]
var _atlas: Dictionary
var _active := -1
var _family: Array[Animal] = []
var _phase := PackedFloat32Array([0.,0.,0.])
var _stride := 0.4
var _side := 1.0
var _load: AABB
var _state := FEED
var _metres := 0.0
var _trust := 0.0
var _followed := false
var _away := 0.0
var _young := 0.0
var _alert := 0.0

func setup(atlas: Dictionary) -> void:
	_leave()
	_atlas = atlas

func _leave() -> void:
	for animal in _family: animal.free()
	_family.clear()
	_active = -1

func _enter(ward: int) -> void:
	var yard: Dictionary = _atlas.yards[ward]
	var b: Vector2 = yard.back
	transform = Transform3D(Basis(Vector3(b.y,0,-b.x),Vector3.UP,Vector3(b.x,0,b.y)),yard.site)
	# Measure X towards the approach lane, whichever way the stacks face.
	var centre: Vector3 = _atlas.ward_centres[ward]
	_side = 1.0 if basis.x.dot(centre-position) >= 0.0 else -1.0
	_load = AABB(Vector3(-3.8,-0.42,-0.82),Vector3(7.6,yard.height+0.42,1.64))
	_active = ward
	_state = FEED
	_followed = false
	_metres = 0.0
	_alert = 0.0
	_trust = 0.0
	_young = 0.0
	_away = 0.0
	_stride = 0.04 * Animal.FRAME[Animal.COATS[ward][0]].y
	for i in 3:
		var animal := Animal.new()
		animal.setup(ward)
		animal.scale = Vector3.ONE*SIZES[i]
		animal.visible = false
		_phase[i] = i*1.9
		add_child(animal)
		_family.append(animal)

# Distance along a closed circuit. Even a startled adult has to go around
# the load rather than crossing it diagonally on the way to shelter.
func _at(m: float) -> Vector2:
	if m < 8.: return Vector2(2.-m,-4.)
	if m < 16.: return Vector2(-6.,m-12.)
	if m < 28.: return Vector2(m-22.,4.)
	if m < 36.: return Vector2(6.,32.-m)
	return Vector2(42.-m,-4.)

func _move(i: int, q: Vector2, look: Vector2, dt: float, still: bool, world: Object) -> void:
	var animal := _family[i]
	var x := _side*q.x
	var d := Vector2(x-animal.position.x,q.y-animal.position.z)
	var distance := d.length() if animal.visible else 0.0
	if not animal.visible or distance > 0.0:
		var feet := transform * Vector3(x,0.,q.y)
		animal.position = Vector3(x,world.hojd(feet.x,feet.z)-position.y,q.y)
	var direction := d if distance > 0.0 else Vector2(look.x*_side,look.y)
	if direction.length_squared() > 0.00001:
		var yaw := atan2(-direction.x,-direction.y)
		animal.rotation.y = rotate_toward(animal.rotation.y,yaw,dt*9.) if animal.visible else yaw
	animal.visible = true
	var travel := clampf(distance/maxf(0.001,dt),0.,1.)
	if not still:
		_phase[i] += TAU*distance/(_stride*SIZES[i]) if distance > 0.0 else dt*(2.+i*0.42)
	animal.pose(_phase[i],travel,_alert,still)

func step(dt: float, outdoors: bool, p: Vector3, still: bool, player: Dictionary, buttons: int, world: Object) -> void:
	if _active >= 0 and (not outdoors or p.distance_squared_to(position) > 48.*48.):
		_leave()
	if not outdoors: return
	if _active < 0:
		for i in _atlas.yards.size():
			if p.distance_squared_to(_atlas.yards[i].site) < 38.*38.:
				_enter(i)
				break
		if _active < 0: return

	var local := transform.inverse()*p
	var visitor := Vector2(local.x*_side,local.z)
	var velocity: Vector3 = player.get("fart",Vector3.ZERO)
	var quiet: bool = player.get("lage",0)==0 and player.get("rider",-1)<0 and not player.get("strid",false) \
		and (buttons & LOUD)==0 and Vector2(velocity.x,velocity.z).length()<=1.6
	var attentive: bool = not player.is_empty() and player.get("nere",0.0)<=0.0
	var adult := _at(_metres)
	if not _family[0].visible:
		_move(0,adult,Vector2.RIGHT,dt,still,world)
	var gap := visitor.distance_to(adult)
	var approach := false
	var danger := false
	if attentive:
		for i in 3:
			var body := _family[i]
			if not body.visible or local.distance_squared_to(body.position) > 6.*6.: continue
			if _load.intersects_segment(local+Vector3.UP*0.9,body.position+Vector3.UP*0.22) != null: continue
			if i==0: approach = true
			if not quiet or local.distance_to(body.position) < 1.7: danger = true

	dt = clampf(dt,0.,0.1)
	var look := Vector2.RIGHT
	_away = _away+dt if local.length_squared() > 14.*14. else 0.0
	if _state in [FEED,LEAD,NEST] and danger:
		_state = BOLT
	elif _state in [LEAD,NEST] and _away > 1.5:
		_state = RETURN
	match _state:
		FEED:
			_trust = _trust+dt if approach and gap >= 2.0 else 0.0
			if approach: look = visitor-adult
			if _trust >= 0.9: _state = LEAD
		LEAD:
			look = visitor-adult
			if approach and gap < 5.8:
				# Remember passing the far corner. Waiting beside the cargo or
				# walking straight to its back cannot bring the young out.
				if _metres >= 10. and visitor.x < -4.25 and absf(visitor.y) < 2.:
					_followed = true
				_metres = minf(NEST_AT,_metres+dt*lerpf(1.75,1.12,smoothstep(2.5,5.,gap)))
				if _metres == NEST_AT and _followed and visitor.y > 1.3: _state = NEST
		NEST:
			look = Vector2(0.,-1.)
		BOLT:
			_metres = minf(HIDE_AT,_metres+dt*5.6)
			if _metres == HIDE_AT: _state = HIDE
		HIDE:
			look = visitor-adult
			if _away > 1.5: _state = RETURN
		RETURN:
			_metres = minf(CIRCUIT,_metres+dt*2.7)
			if _metres == CIRCUIT:
				_metres = 0.0
				_trust = 0.0
				_followed = false
				_state = FEED

	var watching := _state in [LEAD,BOLT,HIDE] or (_state == FEED and approach)
	_alert = move_toward(_alert,1.0 if watching else 0.0,dt*3.2)
	_move(0,_at(_metres),look,dt,still,world)
	_young = move_toward(_young,1.5 if _state==NEST else 0.0,dt*(1. if _state==NEST else 3.))
	for i in [1,2]:
		var t := clampf(_young-0.5*(i-1),0.,1.)
		if t <= 0.0:
			_family[i].visible = false
			continue
		var den := Vector2(-2.8+1.5*(i-1),1.28)
		var end := Vector2(-2.26+1.47*(i-1),3.51+0.22*(i-1))
		_move(i,den.lerp(end,smoothstep(0.,1.,t)),_at(_metres)-end,dt,still,world)
