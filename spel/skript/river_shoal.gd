extends Node3D
## Fish run against the current. Their wakes point towards the spring while
## the leaves on the same waterline travel the other way.
const BUDGET := 20
const SIGHT := 38.0
# Flank, fin, school size, body scale and ground speed in metres per second.
const RUNS := {
	1:  ["95b973", "dfb046", 5, 0.65, 1.65], # The Bobbin
	2:  ["60adac", "ec9867", 4, 0.83, 2.30], # Shuttle Beck
	4:  ["cf7862", "ffc866", 3, 1.05, 2.55], # The Adze
	5:  ["88a0d4", "e7b5ee", 4, 0.76, 2.05], # Milk Run
	8:  ["e6af51", "c85031", 5, 0.72, 1.90], # The Pip
	9:  ["58aa93", "c9d46d", 5, 0.59, 1.48], # The Little Vote
	10: ["849ace", "b2e8eb", 3, 0.88, 2.46], # Needle Thread
	11: ["70abbe", "ea7e69", 4, 0.96, 2.24], # Meltwater
}

class Run:
	var ward: int
	var points: Array
	var bounds: AABB
	var metres := PackedFloat64Array([0.0])
	var alarm := PackedFloat32Array()

	func _init(row: Array) -> void:
		ward = row[0]
		points = row[1]
		bounds = AABB(points[0],Vector3.ZERO)
		for j in range(1,points.size()):
			var d: Vector3 = points[j]-points[j-1]
			metres.append(metres[-1]+Vector2(d.x,d.z).length())
			bounds = bounds.expand(points[j])
		bounds = bounds.grow(SIGHT+6.0)
		alarm.resize(maxi(1,roundi(metres[-1]/30.0)))

	func at(m: float) -> Vector3:
		var j := clampi(metres.bsearch(m),1,metres.size()-1)
		var a: Vector3 = points[j-1]
		return a.lerp(points[j],clampf(inverse_lerp(metres[j-1],metres[j],m),0.0,1.0))

var _runs: Array[Run] = []
var _active: Run
var _body: MultiMesh
var _tail: MultiMesh
var _wake: MultiMesh
var _elapsed := 0.0
var _clock := 0.0
var _frozen := Vector3.INF
var _used := 0

func setup(atlas: Dictionary) -> void:
	_clear()
	_runs.clear()
	for row: Array in atlas.waterlines:
		if RUNS.has(row[0]) and row[1].size() > 5:
			_runs.append(Run.new(row))

func _clear() -> void:
	if _active:
		_active.alarm.fill(0.0)
		_active = null
		_body.visible_instance_count = 0
		_tail.visible_instance_count = 0
		_wake.visible_instance_count = 0
	_used = 0
	_elapsed = 0.0
	_frozen = Vector3.INF

func _batch() -> MultiMesh:
	var batch := MultiMesh.new()
	batch.transform_format = MultiMesh.TRANSFORM_3D
	batch.instance_count = BUDGET
	batch.visible_instance_count = 0
	var node := MultiMeshInstance3D.new()
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.multimesh = batch
	add_child(node)
	return batch

static func _triangle(s: SurfaceTool, dye: Color, a: Vector3, b: Vector3, c: Vector3) -> void:
	s.set_color(dye)
	s.set_normal((c-a).cross(b-a).normalized())
	s.add_vertex(a)
	s.add_vertex(b)
	s.add_vertex(c)

static func _mesh(part: int, flank: Color, fin: Color) -> ArrayMesh:
	# The nose points along +X. The fork pivots at the narrowest ring.
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	var paint := StandardMaterial3D.new()
	paint.cull_mode = BaseMaterial3D.CULL_DISABLED
	paint.vertex_color_use_as_albedo = true
	paint.vertex_color_is_srgb = true
	paint.roughness = 0.46
	s.set_material(paint)
	if part == 0:
		var rings := [[0.38,0.018],[0.20,0.125],[-0.06,0.149],[-0.29,0.04]]
		var prior: Array[Vector3] = []
		for ring: Array in rings:
			var rim: Array[Vector3] = []
			for j in 8:
				var a := j*TAU/8.0
				rim.append(Vector3(ring[0],cos(a)*ring[1],sin(a)*ring[1]*0.64))
			if ring == rings[0] or ring == rings[-1]:
				for j in range(1,7):
					_triangle(s,flank.darkened(0.22),rim[0],rim[j],rim[j+1])
			for j in prior.size():
				var next := (j+1)%8
				var dye := flank
				if j in [0,7]: dye = flank.darkened(0.52)
				if j in [3,4]: dye = flank.lightened(0.68)
				_triangle(s,dye,prior[j],prior[next],rim[j])
				_triangle(s,dye,rim[j],prior[next],rim[next])
			prior = rim
		_triangle(s,fin,Vector3(0.08,0.127,0),Vector3(-0.15,0.22,0),Vector3(-0.12,0.10,0))
		for side in [-1.0,1.0]:
			_triangle(s,fin,Vector3(0.16,0,0.07*side),Vector3(-0.02,-0.05,0.21*side),Vector3(0.03,-0.09,0.04*side))
			_triangle(s,Color("162b34"),Vector3(0.28,0.04,0.059*side),Vector3(0.22,0.066,0.077*side),Vector3(0.22,0.01,0.083*side))
	elif part == 1:
		_triangle(s,fin,Vector3(0.02,0.032,0),Vector3(-0.15,0,0),Vector3(0.02,-0.032,0))
		for side in [-1.0,1.0]:
			_triangle(s,fin,Vector3(0.02,0.032*side,0),Vector3(-0.24,0.16*side,0),Vector3(-0.15,0,0))
	else:
		for side in [-1.0,1.0]:
			_triangle(s,Color("cbe9df"),Vector3(0.08,0,0.04*side),Vector3(-0.68,0,0.235*side),Vector3(-0.26,0,0.18*side))
	return s.commit()

func _enter(run: Run) -> void:
	_clear()
	_active = run
	position = run.points[5]
	if not _body:
		_body = _batch()
		_tail = _batch()
		_wake = _batch()
		_wake.mesh = _mesh(2,Color.WHITE,Color.WHITE)
	var form: Array = RUNS[run.ward]
	_body.mesh = _mesh(0,Color(form[0]),Color(form[1]))
	_tail.mesh = _mesh(1,Color(form[0]),Color(form[1]))

func _pose(batch: MultiMesh, slot: int, pose: Transform3D) -> void:
	batch.set_instance_transform(slot,pose)

func _swim(m: float, slot: int, group: int, alarm: float, scale_factor: float, rider: Vector3) -> void:
	var water := _active.at(m)
	var distance := water.distance_to(rider)
	if distance > SIGHT: return
	var phase := slot*2.7 + group*1.35
	# Tangent across a short chord softens the turns without cutting a corner.
	var ahead := (_active.at(m-1.6)-_active.at(m+1.6)).normalized()
	var side := ahead.cross(Vector3.UP).normalized()
	var surface := Basis(ahead,side.cross(ahead),side)
	var lane := (1.0 if slot%2==0 else -1.0) * (0.25+0.19*slot+alarm*1.03)
	water += side * (lane+0.14*sin(phase+_clock*1.72))
	var end := smoothstep(0.0,3.8,minf(m,_active.metres[-1]-m))
	# Dive under every deck, including the fruit net on The Pip.
	var open := smoothstep(3.0,8.0,absf(m-_active.metres[5])) * end
	var cycle := fposmod(_clock+phase*2.14,7.6+0.28*slot)
	var arc := clampf(cycle/0.64,0.0,1.0)
	var jump := open*(1.0-alarm)*4.0*arc*(1.0-arc)
	var depth := 0.093 + 0.028*sin(phase+_clock*2.5) + alarm*0.68 + (1.0-open)*0.82
	var size := scale_factor*(1.0-0.048*slot)
	var centre := water+Vector3.UP*(jump*0.49-depth)-position
	var pitch := (1.0-2.0*arc)*jump*1.16
	var beat := sin(_clock*15.0+phase)
	var fish := surface * Basis(Vector3.BACK,pitch) * Basis(Vector3.UP,0.08*beat)
	var body := Transform3D(fish.scaled_local(Vector3.ONE*size),centre)
	_pose(_body,_used,body)
	if distance < 23.0:
		var hinge := body.translated_local(Vector3(-0.29,0,0))
		_pose(_tail,_tail.visible_instance_count,hinge.rotated_local(Vector3.UP,0.56*beat))
		_tail.visible_instance_count += 1
	if open > 0.02 and jump < 0.65 and alarm < 0.85:
		var foam := size * open * (1.0-jump) * (1.0-alarm) * (1.0-smoothstep(SIGHT-6.0,SIGHT,distance))
		var spread := 1.0 + 1.4*smoothstep(0.86,1.0,arc)*(1.0-smoothstep(0.64,1.05,cycle))
		var ripple := surface.scaled_local(Vector3(foam,1,foam*spread))
		_pose(_wake,_wake.visible_instance_count,Transform3D(ripple,water-position+Vector3.UP*0.04))
		_wake.visible_instance_count += 1
	_used += 1

func step(dt: float, outdoors: bool, p: Vector3, still: bool, speed: float, time: float) -> void:
	if not outdoors:
		_clear()
		return
	_elapsed += dt
	if _elapsed < 1.0/30.0: return
	var elapsed := _elapsed
	_elapsed = 0.0
	if still and _frozen.distance_squared_to(p)<1.0: return
	var nearby: Run
	for run in _runs:
		if run.bounds.has_point(p):
			nearby = run
			break
	if not nearby:
		if _active: _clear()
		return
	if nearby != _active:
		_enter(nearby)
		_clock = time
	if not still: _clock = time
	_frozen = p if still else Vector3.INF
	var form: Array = RUNS[nearby.ward]
	var count := nearby.alarm.size()
	var length := nearby.metres[-1]
	# Let the last fish dive at the source before the leader returns to sea.
	var train := (int(form[2])-1)*0.73
	var period := length+train
	_used = 0
	_tail.visible_instance_count = 0
	_wake.visible_instance_count = 0
	for group in count:
		var lead := fposmod((group+0.31)*period/count-_clock*float(form[4])+train,period)-train
		var offset := p-nearby.at(lead)
		if offset.length_squared() > (SIGHT+5.0)*(SIGHT+5.0):
			nearby.alarm[group] = 0.0
			continue
		if not still:
			var rush := speed>2.65 and absf(offset.y)<2.7 and offset.length_squared()<36.0
			nearby.alarm[group] = move_toward(nearby.alarm[group],1.0 if rush else 0.0,elapsed*(3.8 if rush else 0.44))
		for slot in int(form[2]):
			var m := lead+slot*0.73
			if m < 0.0 or m > length: continue
			_swim(m,slot,group,nearby.alarm[group],form[3],p)
			if _used >= BUDGET: break
		if _used >= BUDGET: break
	_body.visible_instance_count = _used
