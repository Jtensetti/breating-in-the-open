class_name ResidentFigure
extends MeshInstance3D
## Shows one ResidentModel and moves it between its clips.

const SHADER := preload("res://skuggor/resident.gdshader")
## Radians per second of the turn clip, a quarter turn in 1.2 seconds.
const QUARTER := 1.31
enum Clip { IDLE, WALK, CRAFT, SIT, TALK, TURN, EAT, CARRY }
## What the hands hold: turned shapes of radius, height and colour.
const CLAY := Color(0.62, 0.36, 0.24)
const WICKER := Color(0.66, 0.48, 0.27)
const THINGS := {
	Clip.EAT: [[0.0, 0.0, CLAY], [0.045, 0.0, CLAY], [0.082, 0.055, CLAY], [0.074, 0.055, CLAY], [0.066, 0.042, Color(0.80, 0.52, 0.22)], [0.0, 0.046, Color(0.86, 0.60, 0.28)]],
	Clip.CARRY: [[0.0, 0.0, WICKER], [0.15, 0.0, WICKER], [0.20, 0.10, WICKER * 1.12], [0.21, 0.20, WICKER], [0.185, 0.20, WICKER * 0.7], [0.17, 0.17, Color(0.74, 0.24, 0.17)], [0.10, 0.24, Color(0.86, 0.55, 0.20)], [0.0, 0.26, Color(0.55, 0.62, 0.24)]],
}
static var _things := {}

var model: ResidentModel
## Width, height and depth against the model.
var build := Vector3.ONE
var _clip := Clip.IDLE
var _time := 0.0
var _old_clip := Clip.IDLE
var _old_time := 0.0
var _blend := 1.0
var _present := 0.0
# How the body has moved: place, facing, speed, a slower copy of it and turns per second.
var _at := Vector3.INF
var _yaw := 0.0
var _speed := 0.0
var _drift := 0.0
var _spin := 0.0
var _look := Vector2.ZERO
var _own := 0.0
var _slope := Vector2.ZERO
var _held: MeshInstance3D

## `own` is one number from 0 to 1. Each trait reads it at its own stride, so
## tall people are not all stout or dressed in red.
func dress(from: ResidentModel, bones: Texture2D, phase: float, own := -1.0) -> void:
	model = from
	mesh = model.far
	_time = phase
	_own = absf(own)
	var mat := ShaderMaterial.new()
	mat.shader = SHADER
	mat.set_shader_parameter("bones", bones)
	mat.set_shader_parameter("parts_row", bones.get_height() - 1)
	var j := model.joints
	mat.set_shader_parameter("leg_left", Vector3i(j[0], j[1], j[2]))
	mat.set_shader_parameter("leg_right", Vector3i(j[3], j[4], j[5]))
	for part: Array in [["throat", j[6]], ["skull", j[7]]]:
		var rest := model.bones.get_pixel(part[1] * 3 + 1, model.bones.get_height() - 1)
		mat.set_shader_parameter(part[0], Vector3(rest.r, rest.g, rest.b))
	if own >= 0.0:
		var girth := lerpf(0.94, 1.09, fposmod(own * 17.3, 1.0))
		build = Vector3(girth, lerpf(0.95, 1.05, fposmod(own * 7.7, 1.0)), girth)
		# A small turn of the dye keeps a region's colours its own.
		mat.set_shader_parameter("dye", Vector3(lerpf(-0.5, 0.5, own), lerpf(0.72, 1.08, fposmod(own * 5.1, 1.0)), lerpf(0.78, 1.1, fposmod(own * 11.9, 1.0))))
		mat.set_shader_parameter("tone", lerpf(0.84, 1.08, fposmod(own * 23.7, 1.0)))
	material_override = mat
	# Reaching arms and long strides leave the box of the rest pose.
	extra_cull_margin = 1.0

func rows(clip: Clip, time: float) -> Vector3:
	var span: Vector3 = [model.idle, model.walk, model.craft, model.sit, model.talk, model.turn, model.eat, model.carry][clip]
	var f := fposmod(time / span.z, 1.0) * span.y
	return Vector3(span.x + floorf(f), span.x + fposmod(floorf(f) + 1.0, span.y), f - floorf(f))

## Put the figure on the ground at `at`. `slope` is the rise per metre east and
## south. The body leans into a start, back from a stop and into a bend, and the
## eyes find a traveller who comes close.
func stand(at: Vector3, yaw: float, slope: Vector2, eye: Vector3, delta: float) -> void:
	if _at == Vector3.INF or delta <= 0.0:
		_at = at
		_yaw = yaw
		_slope = slope
	else:
		var ease := 1.0 - exp(-10.0 * delta)
		_speed = lerpf(_speed, minf(Vector2(at.x - _at.x, at.z - _at.z).length() / delta, 3.0), ease)
		_spin = lerpf(_spin, clampf(angle_difference(_yaw, yaw) / delta, -4.0, 4.0), ease)
		_drift = lerpf(_drift, _speed, 1.0 - exp(-3.0 * delta))
		_slope = _slope.lerp(slope, ease)
		_at = at
		_yaw = yaw
	var lean := Vector3(clampf((_speed - _drift) * 0.16, -0.09, 0.09), 0.0, clampf(-_spin * _speed * 0.045, -0.08, 0.08))
	var facing := Basis(Vector3.UP, yaw)
	transform = Transform3D(facing * Basis.from_euler(lean), at).scaled_local(build)
	var mat: ShaderMaterial = material_override
	# Nobody sees the soles or the gaze of the far mesh.
	if mesh != model.near:
		if _look != Vector2.ZERO:
			_look = Vector2.ZERO
			mat.set_shader_parameter("slope", Vector2.ZERO)
			mat.set_shader_parameter("look", Vector2.ZERO)
		return
	var hill := Vector2(facing.x.x * _slope.x + facing.x.z * _slope.y, facing.z.x * _slope.x + facing.z.z * _slope.y)
	mat.set_shader_parameter("slope", hill)
	# Half a hip's width to the side. Ahead, half a stride.
	mat.set_shader_parameter("sink", -(0.10 * absf(hill.x) + (0.04 + 0.13 * minf(_speed, 1.5)) * absf(hill.y)))
	mat.set_shader_parameter("look", _gaze(facing.inverse() * (eye - at), delta))

## Turn and nod of the head toward somebody within four metres. Otherwise the
## gaze wanders, each at their own pace, and settles on the road while walking.
func _gaze(eye: Vector3, delta: float) -> Vector2:
	var flat := Vector2(eye.x, eye.z).length()
	var turn := atan2(eye.x, eye.z)
	var want := Vector2.ZERO
	if flat < 4.0 and flat > 0.3 and absf(turn) < 1.9:
		want = Vector2(clampf(turn, -1.1, 1.1), clampf(atan2(model.height * 0.92 - eye.y, flat), -0.35, 0.35))
	else:
		var beat := floorf(_time / (2.2 + 2.6 * _own) + _own * 40.0)
		want = Vector2(fposmod(sin(beat * 12.9898 + _own * 78.0) * 43758.5, 1.0) - 0.5, fposmod(sin(beat * 39.35 + _own * 11.0) * 24634.6, 1.0) * 0.3 - 0.1)
		want *= 0.35 if _clip in [Clip.WALK, Clip.CRAFT, Clip.EAT, Clip.CARRY] else 1.2
	_look = _look.lerp(want, 1.0 - exp(-5.0 * delta))
	return _look

## `rate` is the speed of the clip. The walk follows the ground covered.
func step(delta: float, clip: Clip, rate: float, close: bool, leaving: bool) -> void:
	# Feet shuffle through a turn on the spot, and keep to the ground covered
	# while a walk gathers and loses speed.
	if clip == Clip.IDLE and absf(_spin) > (0.25 if _clip == Clip.TURN else 0.6): clip = Clip.TURN
	if clip == Clip.TURN: rate = signf(_spin) * clampf(absf(_spin) / QUARTER, 0.5, 2.0)
	if clip in [Clip.WALK, Clip.CARRY] and _at != Vector3.INF: rate = clampf(_speed / (model.pace * build.y), 0.3 * rate, 1.4 * rate)
	if clip != _clip:
		_old_clip = _clip
		_old_time = _time
		_clip = clip
		_time = 0.0
		_blend = 0.0
		_hold(clip)
	_time += delta * rate
	_old_time += delta
	_blend = minf(1.0, _blend + delta * 3.5)
	_present = move_toward(_present, 0.0 if leaving else 1.0, delta * 2.2)
	var want := model.near if close else model.far
	if mesh != want: mesh = want
	cast_shadow = SHADOW_CASTING_SETTING_ON if close else SHADOW_CASTING_SETTING_OFF
	var mat: ShaderMaterial = material_override
	mat.set_shader_parameter("to_rows", rows(_clip, _time))
	mat.set_shader_parameter("blend", smoothstep(0.0, 1.0, _blend))
	if _blend < 1.0: mat.set_shader_parameter("from_rows", rows(_old_clip, _old_time))
	mat.set_shader_parameter("present", _present)

## Put the thing that belongs to a clip in the hands, or take it away.
func _hold(clip: Clip) -> void:
	if _held: _held.queue_free()
	_held = null
	if not THINGS.has(clip): return
	if not _things.has(clip): _things[clip] = _turned(THINGS[clip])
	_held = MeshInstance3D.new()
	_held.mesh = _things[clip]
	_held.position = model.bowl + Vector3(0.0, 0.03, 0.03) if clip == Clip.EAT else model.hold + Vector3(0.0, -0.08, 0.17)
	add_child(_held)

static func _turned(outline: Array) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for ring in outline.size() - 1:
		for i in 10:
			var corner := func(row: Array, k: int) -> void:
				st.set_smooth_group(-1)
				st.set_color(row[2])
				st.add_vertex(Vector3(row[0] * cos(TAU * k / 10.0), row[1], row[0] * sin(TAU * k / 10.0)))
			for c: Array in [[ring, i], [ring + 1, i], [ring + 1, i + 1], [ring, i], [ring + 1, i + 1], [ring, i + 1]]: corner.call(outline[c[0]], c[1])
	st.generate_normals()
	var mat := ShaderMaterial.new()
	mat.shader = Shader.new()
	mat.shader.code = preload("res://skript/worksites.gd").SHADE
	st.set_material(mat)
	return st.commit()

func gone() -> bool:
	return _present <= 0.0
