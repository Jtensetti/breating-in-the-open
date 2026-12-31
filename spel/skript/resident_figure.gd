class_name ResidentFigure
extends MeshInstance3D
## Shows one ResidentModel and moves it between its clips.

const SHADER := preload("res://skuggor/resident.gdshader")
enum Clip { IDLE, WALK, CRAFT, SIT }

var model: ResidentModel
var _clip := Clip.IDLE
var _time := 0.0
var _old_clip := Clip.IDLE
var _old_time := 0.0
var _blend := 1.0
var _present := 0.0

func dress(from: ResidentModel, bones: Texture2D, phase: float) -> void:
	model = from
	mesh = model.far
	_time = phase
	var mat := ShaderMaterial.new()
	mat.shader = SHADER
	mat.set_shader_parameter("bones", bones)
	material_override = mat
	# Reaching arms and long strides leave the box of the rest pose.
	extra_cull_margin = 1.0

func rows(clip: Clip, time: float) -> Vector3:
	var span: Vector3 = [model.idle, model.walk, model.craft, model.sit][clip]
	var f := fposmod(time / span.z, 1.0) * span.y
	return Vector3(span.x + floorf(f), span.x + fposmod(floorf(f) + 1.0, span.y), f - floorf(f))

## `rate` is the speed of the clip. The walk follows the ground covered.
func step(delta: float, clip: Clip, rate: float, close: bool, leaving: bool) -> void:
	if clip != _clip:
		_old_clip = _clip
		_old_time = _time
		_clip = clip
		_time = 0.0
		_blend = 0.0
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

func gone() -> bool:
	return _present <= 0.0
