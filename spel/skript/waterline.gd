extends Node3D
## Only the server records the swim, the water drawn and the shared repair.
## These small signs at water level use the same bearings as the journal.
const BASKET := preload("res://verkstad/Windfall.glb")
const JOB := 41
const PIP := 8
const SPRING := 0
const COVE := 1
const BRIDGE := 2
const FOAM := [0,0xc0e2b9,0xc6f2f8,0,0xf6d8ad,0xd4eaff,0,0,0xffedb5,0xe8edbd,0xacebda,0xe7fcff]
const SKINS := [Color("de441d"),Color("f49e26"),Color("bb2427"),Color("c7d63f")]
const RANGE := 86.0
const RELEASE := 106.0

class Site:
	var ward: int
	var kind: int
	var frame: Transform3D
	var width: float
	var root: Node3D
	var flecks: MultiMesh
	var fruit: MultiMesh
	var net: Node3D

var sites: Array[Site] = []
var _time := 0.0
var _water_drop := 0.0
var _elapsed := 0.0
var _paint: StandardMaterial3D
var _pearl: SphereMesh
var _line: BoxMesh
var _courses: Array
var _tracked := -1
var _drifters: MultiMesh
var _carrier: Node3D
var _drift_time := 0.0
var _last_clock := 0.0
var _travel := PackedFloat64Array()
var _last_still := Vector3.INF
const LEAVES := 40
# Seed hulls, torn reed and chips of ice. These are surface tracers only.
const HULL := {1:"b6964e",2:"c78250",4:"efa843",5:"e7b655",8:"ef6935",9:"abc74c",10:"db945d",11:"c4efff"}

func setup(atlas: Dictionary) -> void:
	for s in sites: _remove(s)
	sites.clear()
	_release_course()
	_last_still = Vector3.INF
	_courses = atlas.waterlines
	_paint = StandardMaterial3D.new()
	_paint.vertex_color_use_as_albedo = true
	_paint.vertex_color_is_srgb = true
	_paint.roughness = 0.78
	_pearl = SphereMesh.new()
	_pearl.radial_segments = 8
	_pearl.rings = 4
	_pearl.material = _paint
	_line = BoxMesh.new()
	_line.material = _paint
	for river: Array in atlas.waterlines:
		var course: Array = river[1]
		_add(river[0], SPRING, course[0], course[1])
		_add(river[0], COVE, course[-4], course[-3])
		if river[0] == PIP:
			for span: Array in atlas.crossings:
				if span[0] == PIP:
					var centre: Vector3 = span[1]
					var water: Vector3 = course[5]
					# Orient +X downstream, square to the bridge rail.
					var back: Vector2 = span[2]
					var x := Vector3(back.y, 0, -back.x)
					if x.dot(course[6] - water) < 0: x = -x
					_add(PIP, BRIDGE, water, water + x)
					sites.back().width = span[3]
					sites.back().frame.origin.y = centre.y
					_water_drop = centre.y - water.y

func _add(ward: int, kind: int, at: Vector3, to: Vector3) -> void:
	var s := Site.new()
	s.ward = ward
	s.kind = kind
	var flow := Vector3(to.x - at.x, 0, to.z - at.z).normalized()
	s.frame = Transform3D(Basis(flow, Vector3.UP, flow.cross(Vector3.UP)), at)
	sites.append(s)

func _remove(s: Site) -> void:
	if s.root:
		s.root.hide()
		s.root.queue_free()
		s.root = null
		s.flecks = null
		s.fruit = null
		s.net = null

func _release_course() -> void:
	if _carrier:
		_carrier.hide()
		_carrier.queue_free()
		_carrier = null
		_drifters = null
	_tracked = -1

# Eight intervals per leg, timed on the server's swimming profile. Follow
# a particular leaf over cell seams and through the opening under the deck.
static func afloat(river: Array, t: float) -> Vector3:
	var course: Array = river[1]
	var times: PackedFloat32Array = river[2]
	var i := clampi(times.bsearch(t)-1,0,times.size()-2)
	var fraction := inverse_lerp(times[i],times[i+1],t)
	var a: Vector3 = course[i/8]
	return a.lerp(course[i/8+1],(i%8+fraction)/8.0)

# Keep each chip's time on its own course while it is in view. A frozen
# patch holds it at the upstream edge. Thawing never repays the lost time.
func _advance(river: Array, t: float, dt: float, period: float, ice: Callable) -> float:
	if not ice.is_valid(): return fposmod(t+dt,period)
	# Even the Adze advances less than 19 cm per substep.
	if ice.call(afloat(river,t)): return t
	while dt>0.0:
		var step_time := minf(0.125,dt)
		var target := fposmod(t+step_time,period)
		if ice.call(afloat(river,target)): break
		t = target
		dt -= step_time
	return t

func _follow(outdoors: bool, p: Vector3, now: float, ice: Callable) -> void:
	var nearest := -1
	if outdoors and p.y < 125.0 and p.y > -90.0 and p.length_squared()>2800.0*2800.0:
		for n in _courses.size():
			# River bounding boxes are disjoint at this distance.
			var course: Array = _courses[n][1]
			var limit := RELEASE if n==_tracked else RANGE
			for i in range(1,course.size()):
				if p.distance_squared_to(Geometry3D.get_closest_point_to_segment(p,course[i-1],course[i])) < limit*limit:
					nearest = n
					break
			if nearest>=0: break
	if nearest!=_tracked:
		_release_course()
		if nearest<0: return
		_tracked = nearest
		_last_clock = now
		_travel.resize(LEAVES)
		var profile: PackedFloat32Array = _courses[nearest][2]
		for i in LEAVES:
			_travel[i] = fposmod(now + profile[-1]*(i+0.18*sin(i*2.7))/LEAVES,profile[-1])
		_carrier = Node3D.new()
		add_child(_carrier)
		_carrier.position = _courses[nearest][1][5]
		_drifters = _batch(_carrier,_pearl,LEAVES*2)
		var dye := Color(HULL[_courses[nearest][0]])
		for i in LEAVES:
			_drifters.set_instance_color(2*i,dye.lightened(0.06*(i%4)))
			_drifters.set_instance_color(2*i+1,Color("d8f6ea"))
	if nearest<0: return
	var river: Array = _courses[nearest]
	var times: PackedFloat32Array = river[2]
	# Resuming a suspended window must not simulate hours in one frame.
	var dt := clampf(now-_last_clock,0.0,2.0)
	_last_clock = now
	var used := 0
	for i in LEAVES:
		var t := _travel[i]
		var pos := afloat(river,t)
		if dt>0.0:
			if p.distance_squared_to(pos) <= RELEASE*RELEASE:
				t = _advance(river,t,dt,times[-1],ice)
			else:
				t = fposmod(t+dt,times[-1])
			_travel[i] = t
			pos = afloat(river,t)
		if p.distance_squared_to(pos) > RANGE*RANGE: continue
		var forward := afloat(river,minf(t+0.5,times[-1]))-afloat(river,maxf(t-0.5,0.0))
		var axis := Vector3(forward.x,0,forward.z).normalized()
		var frame := Basis(axis,Vector3.UP,axis.cross(Vector3.UP))
		var size := clampf(minf(t,times[-1]-t)*0.45,0.001,1.0)
		var centre := pos+Vector3.UP*0.03-_carrier.position
		_pose(_drifters,used,Transform3D(frame.scaled_local(Vector3(0.39,0.078,0.18)*size),centre))
		_pose(_drifters,used+1,Transform3D(frame.scaled_local(Vector3(0.42,0.034,0.06)*size),centre-axis*0.38))
		used += 2
	_drifters.visible_instance_count = used

func step(dt: float, outdoors: bool, p: Vector3, still: bool, marked: bool, clock: float = -1.0, ice: Callable = Callable()) -> void:
	_elapsed += dt
	var animate := not still and _elapsed >= 1.0 / 24.0
	if animate: _time += _elapsed
	if not outdoors:
		_last_still = Vector3.INF
		_release_course()
	elif animate or (still and _last_still.distance_squared_to(p)>4.0):
		_last_still = p if still else Vector3.INF
		# Freeze the last visible positions while reduced motion is enabled.
		if not still: _drift_time = _time if clock<0.0 else clock
		_follow(outdoors,p,_drift_time,ice)
	if still or animate: _elapsed = 0.0
	for s in sites:
		var d := p.distance_squared_to(s.frame.origin)
		if not outdoors or d > RELEASE * RELEASE:
			if s.root: _remove(s)
			continue
		var fresh := s.root == null
		if fresh:
			if d > RANGE * RANGE: continue
			_build(s)
		if s.kind == BRIDGE and (s.net != null) != marked:
			if marked: _weave(s)
			else:
				s.net.hide()
				s.net.queue_free()
				s.net = null
			fresh = true
		if fresh or animate: _drift(s)

func _batch(root: Node3D, mesh: Mesh, count: int) -> MultiMesh:
	var m := MultiMesh.new()
	m.transform_format = MultiMesh.TRANSFORM_3D
	m.use_colors = true
	m.mesh = mesh
	m.instance_count = count
	var node := MultiMeshInstance3D.new()
	node.multimesh = m
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(node)
	return m

func _pose(batch: MultiMesh, index: int, pose: Transform3D) -> void:
	batch.set_instance_transform(index, pose)

func _build(s: Site) -> void:
	s.root = Node3D.new()
	add_child(s.root)
	s.root.transform = s.frame
	if s.kind == BRIDGE:
		var basket: Node3D = BASKET.instantiate()
		s.root.add_child(basket)
		basket.transform = Transform3D(Basis(Vector3.BACK, -1.73), Vector3(s.width - 0.24, 1.38, 1.48))
	else:
		s.flecks = _batch(s.root, _pearl, 24)
		var water := Color.hex((int(FOAM[s.ward]) << 8) | 255)
		for i in 24:
			s.flecks.set_instance_color(i, water.lerp(Color.WHITE, 0.15 * (i % 5)))
	if s.ward == PIP and s.kind != SPRING:
		s.fruit = _batch(s.root, _pearl, 33)
		for i in 11:
			s.fruit.set_instance_color(i*3, SKINS[i % 4])
			s.fruit.set_instance_color(i*3+1, Color("723b22"))
			s.fruit.set_instance_color(i*3+2, Color("7ca732"))

func _drift(s: Site) -> void:
	if s.flecks:
		for i in 24:
			var t := fposmod(_time * 0.29 + i * 0.618, 1.0)
			var a := i * 2.4 + t * 1.6
			var h := 0.036 + 0.016 * sin(7.0*t + i)
			var p := Vector3(cos(a),0,sin(a)) * (0.18 + t * 1.28) + Vector3(t*t,h,0)
			if s.kind == COVE: p = Vector3(t * 7.0 - 3.5, h, sin(i * 5.2) * 4.1 + 0.32 * sin(a))
			var size := Vector3(0.7 if s.kind == COVE else 0.21, 0.054, 0.12) * sin(t*PI)
			_pose(s.flecks, i, Transform3D(Basis.from_scale(size), p))
	if not s.fruit: return
	for i in 11:
		var t := fposmod(_time * 0.065 + i * 0.618, 1.0)
		var wave := sin(_time*2.7 + i)
		var p := Vector3(cos(t*TAU) * (1.1 + i * 0.36), 0.045 + wave*0.022, sin(t*TAU) * 3.8)
		if s.kind == BRIDGE:
			p.y -= _water_drop
			p.x = 1.25 + 6.5*t
			p.z = sin(i*4.3) * 2.8
			if s.net:
				p.z = -1.1 + 0.22*i
				p.x = s.width + 0.57 - 0.26*p.z*p.z - 0.22*(i%2)
		# Fruit emerges below the deck, then slips beneath the next eddy.
		var size := 1.0
		if s.kind == BRIDGE and not s.net:
			size = maxf(0.001, smoothstep(0.0,0.12,minf(t,1.0-t)))
		var tilt := Basis(Vector3.BACK, wave*0.24).scaled(Vector3.ONE*size)
		var fruit := Transform3D(tilt, p)
		_pose(s.fruit, i*3, fruit * Transform3D(Basis.from_scale(Vector3(0.22,0.2,0.22)), Vector3.ZERO))
		_pose(s.fruit, i*3+1, fruit * Transform3D(Basis.from_scale(Vector3(0.019,0.09,0.019)), Vector3.UP*0.112))
		_pose(s.fruit, i*3+2, fruit * Transform3D(Basis.from_scale(Vector3(0.125,0.027,0.07)), Vector3(0.055,0.13,0)))

func _cord(m: MultiMesh, i: int, a: Vector3, b: Vector3, width: float) -> void:
	var z := (b - a).normalized()
	var y := z.cross(Vector3.RIGHT).normalized()
	var frame := Basis(y.cross(z)*width, y*width, b-a)
	_pose(m, i, Transform3D(frame,(a+b)*0.5))
	m.set_instance_color(i, Color("ffcd74") if i < 2 else Color("c29a65"))

func _knot(s: Site, col: int, row: int) -> Vector3:
	var z := (col-6) * 0.25
	return Vector3(s.width + 0.78 - 0.26*z*z - row*0.065, -_water_drop - 0.15 + 0.18*row, z)

func _weave(s: Site) -> void:
	# Leave the centre of the passage and the whole upstream side open.
	s.net = Node3D.new()
	s.root.add_child(s.net)
	var mesh := _batch(s.net, _line, 2 + 12*4 + 13*3)
	for i in 2:
		var top := Vector3(s.width, 1.02, (i*2-1)*1.5)
		_cord(mesh, i, top, _knot(s,i*12,3), 0.042)
	for j in 4:
		for i in 12:
			_cord(mesh, 2+j*12+i, _knot(s,i,j), _knot(s,i+1,j), 0.025)
	for j in 3:
		for i in 13:
			_cord(mesh, 50+j*13+i, _knot(s,i,j), _knot(s,i,j+1), 0.023)
