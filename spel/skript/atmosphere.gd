extends Node3D
## Painted light for the open world, after docs/ART_DIRECTION.md.
## huvud.gd decides the hour, the weather and where the traveller stands.
## This turns them into shade, glow, cloud shadow, window light, drifting
## dust and shafts of low sun. Every part has a source in the world.
const WINDOW_LIGHTS := 4
const WINDOW_REACH := 45.0

var _env: Environment
var _sky: ShaderMaterial
var _fill := Color.BLACK
var _bounce := Color.BLACK
var _shade := 0.0
var _lamps := 0.0
var _night := 0.0
## How deep this land lies in snow or ash, from 0 to 1.
var snow := 0.0
var _mark := Vector2.ZERO
var _level := 1
var _motes := MultiMeshInstance3D.new()
var _mote_mat := ShaderMaterial.new()
var _flocks := MultiMeshInstance3D.new()
var _flock_mat := ShaderMaterial.new()
var _shower := MultiMeshInstance3D.new()
var rain := ShaderMaterial.new()
var _drift := Vector3.ZERO
var _drift_time := 0.0
var blown := Vector2.ZERO # the way the wind has pushed the water, in metres
var _blown_time := 0.0
var _rays := ColorRect.new()
var _ray_mat := ShaderMaterial.new()
# One point before each lit doorway, in world space.
var windows := PackedVector3Array()
var _lights: Array[OmniLight3D] = []

func setup(env: Environment, sky: ShaderMaterial) -> void:
	_env = env
	_sky = sky
	sky.set_shader_parameter("clouds", preload("res://bilder/clouds.png"))
	sky.set_shader_parameter("paint", preload("res://bilder/paint.png"))
	# Shade where things meet: under eaves, in the joints of a wall, at the foot of a tree.
	env.ssao_radius = 0.9
	env.ssao_intensity = 1.6
	env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN
	env.glow_strength = 1.0
	env.glow_bloom = 0.0
	env.glow_hdr_scale = 0.4
	for i in 7: env.set_glow_level(i, [0.0, 0.6, 1.0, 0.9, 0.5, 0.0, 0.0][i])
	# Shade leans violet and light leans warm. Black and white stay put.
	var grade := Gradient.new()
	grade.offsets = PackedFloat32Array([0.0, 0.22, 0.55, 0.82, 1.0])
	grade.colors = PackedColorArray([Color(0.012, 0.004, 0.026), Color(0.226, 0.210, 0.246), Color(0.558, 0.549, 0.545), Color(0.838, 0.826, 0.800), Color(1.0, 1.0, 0.985)])
	var ramp := GradientTexture1D.new()
	ramp.gradient = grade
	ramp.width = 256
	env.adjustment_color_correction = ramp
	_build_motes()
	for i in WINDOW_LIGHTS:
		var light := OmniLight3D.new()
		light.light_color = Color("ffb35c")
		light.omni_range = 9.0
		light.omni_attenuation = 1.1
		light.visible = false
		add_child(light)
		_lights.append(light)
	_ray_mat.shader = preload("res://skuggor/sunrays.gdshader")
	_rays.material = _ray_mat
	_rays.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_rays)
	_rays.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_rays.hide()

func _build_motes() -> void:
	var quad := QuadMesh.new()
	quad.size = Vector2(2, 2)
	var cloud := MultiMesh.new()
	cloud.transform_format = MultiMesh.TRANSFORM_3D
	cloud.use_custom_data = true
	cloud.mesh = quad
	cloud.instance_count = 700
	var rng := RandomNumberGenerator.new()
	rng.seed = 71
	for i in cloud.instance_count:
		cloud.set_instance_transform(i, Transform3D.IDENTITY)
		cloud.set_instance_custom_data(i, Color(rng.randf(), rng.randf(), rng.randf(), rng.randf()))
	_mote_mat.shader = preload("res://skuggor/motes.gdshader")
	_motes.multimesh = cloud
	_motes.material_override = _mote_mat
	_motes.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_motes.custom_aabb = AABB(Vector3.ONE * -20.0, Vector3.ONE * 40.0)
	_motes.hide()
	add_child(_motes)
	# The rain reuses the same seeded places, each with a faster fall.
	_shower.multimesh = MultiMesh.new()
	_shower.multimesh.transform_format = MultiMesh.TRANSFORM_3D
	_shower.multimesh.use_custom_data = true
	_shower.multimesh.mesh = quad
	_shower.multimesh.instance_count = 4200
	for i in 4200:
		_shower.multimesh.set_instance_transform(i, Transform3D.IDENTITY)
		_shower.multimesh.set_instance_custom_data(i, Color(rng.randf(), rng.randf(), rng.randf(), rng.randf()))
	rain.shader = preload("res://skuggor/rain.gdshader")
	_shower.material_override = rain
	_shower.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_shower.custom_aabb = _motes.custom_aabb
	_shower.hide()
	add_child(_shower)
	_build_flocks(rng)

## Seven flocks of eighteen in one draw. Two bent wings and a body, eight triangles a bird.
func _build_flocks(rng: RandomNumberGenerator) -> void:
	var body := PackedVector3Array([Vector3(0.09, 0, 0), Vector3(0, 0, 0.55), Vector3(-0.09, 0, 0), Vector3(0.09, 0, 0), Vector3(-0.09, 0, 0), Vector3(0, 0, -0.5)])
	for s: float in [-1.0, 1.0]:
		var root_front := Vector3(0, 0, 0.2); var root_back := Vector3(0, 0, -0.16)
		var bend_front := Vector3(0.5 * s, 0, 0.3); var bend_back := Vector3(0.5 * s, 0, -0.06)
		body.append_array([root_front, bend_front, bend_back, root_front, bend_back, root_back, bend_front, Vector3(1.15 * s, 0, -0.1), bend_back])
	var shape := []
	shape.resize(Mesh.ARRAY_MAX)
	shape[Mesh.ARRAY_VERTEX] = body
	var bird := ArrayMesh.new()
	bird.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, shape)
	var birds := MultiMesh.new()
	birds.transform_format = MultiMesh.TRANSFORM_3D
	birds.use_custom_data = true
	birds.use_colors = true
	birds.mesh = bird
	birds.instance_count = 126
	var place := Color()
	for i in birds.instance_count:
		if i % 18 == 0: place = Color(rng.randf(), rng.randf(), rng.randf(), rng.randf())
		birds.set_instance_transform(i, Transform3D.IDENTITY)
		birds.set_instance_custom_data(i, place)
		birds.set_instance_color(i, Color(rng.randf(), rng.randf(), rng.randf(), rng.randf()))
	_flock_mat.shader = preload("res://skuggor/flock.gdshader")
	_flocks.multimesh = birds
	_flocks.material_override = _flock_mat
	_flocks.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_flocks.custom_aabb = AABB(Vector3.ONE * -420.0, Vector3.ONE * 840.0)
	_flocks.hide()
	add_child(_flocks)

## Sums the way travelled. Wind times clock would fling the whole lake sideways
## each time the wind turns, and the longer the game has run the further.
func blow(wind: Vector2, time: float) -> void:
	blown += wind * 0.25 * clampf(time - _blown_time, 0.0, 0.1)
	_blown_time = time

func quality(level: int) -> void:
	_level = level
	_env.glow_enabled = level > 0
	_motes.multimesh.visible_instance_count = [0, 380, 700][level]

## `open` is false in caves, halls and flooded workings, where rooms own their light.
func step(k: float, time: float, day: float, dawn: float, clouds: float, shower: float, region: int, land: Vector4, sun: Vector3, wind: Vector2, open: bool, camera: Camera3D) -> void:
	var fill := Color(0.075, 0.095, 0.175).lerp(Color(0.150, 0.155, 0.300), day).lerp(Color(0.215, 0.135, 0.285), dawn * 0.8)
	var bounce := Color(0.03, 0.036, 0.062).lerp(Color(0.235, 0.155, 0.105), day).lerp(Color(0.24, 0.12, 0.07), dawn * 0.8)
	# Pale ground sends more light back up, and in its own colour.
	bounce = bounce.lerp(Color(0.16, 0.20, 0.27) * land.x + Color(0.31, 0.21, 0.11) * land.y + Color(0.15, 0.085, 0.07) * land.z + Color(0.15, 0.16, 0.085) * land.w, 0.8 * day * minf(1.0, land.x + land.y + land.z + land.w))
	if not open:
		fill = Color.BLACK
		bounce = Color.BLACK
	_fill = _fill.lerp(fill, k)
	_bounce = _bounce.lerp(bounce, k)
	_shade = lerpf(_shade, clouds * 0.8 * day * (1.0 - 0.6 * dawn) * (1.0 - shower) if open else 0.0, k)
	_night = lerpf(_night, 1.0 - day if open else 0.0, k)
	# The Underfold never sees the sun, so its windows are always lit.
	_lamps = _night if open else 1.0 if camera.global_position.y < -300.0 else 0.0
	RenderingServer.global_shader_parameter_set("lampor", _lamps)
	var eye := Vector2(camera.global_position.x, camera.global_position.z)
	if eye.distance_to(_mark) > 35000.0:
		_mark = (eye / 51200.0).round() * 51200.0
		RenderingServer.global_shader_parameter_set("nollpunkt", _mark)
	RenderingServer.global_shader_parameter_set("himmelsken", Vector3(_fill.r, _fill.g, _fill.b))
	RenderingServer.global_shader_parameter_set("markstuds", Vector3(_bounce.r, _bounce.g, _bounce.b))
	RenderingServer.global_shader_parameter_set("molnskugga", Vector4(fposmod(time * 0.0021, 1.0), fposmod(time * 0.0009, 1.0), _shade, _night))
	# Snow and ash lie on trees and roofs. The home lands paint their own.
	var fall := Color(0.62, 0.68, 0.76).lerp(Color(0.25, 0.22, 0.21), land.z / maxf(land.x + land.z, 0.001))
	snow = smoothstep(0.35, 0.8, land.x) + 0.55 * smoothstep(0.45, 0.9, land.z) if open else 0.0
	RenderingServer.global_shader_parameter_set("nedfall", Vector4(fall.r, fall.g, fall.b, snow))
	_sky.set_shader_parameter("gryn", dawn if open else 0.0)
	# Lamps and lit glass bloom into the dark. By day only the sun and wet glints do.
	_env.glow_intensity = lerpf(0.32, 0.8, _night)
	_env.glow_hdr_threshold = lerpf(0.90, 0.50, _night)
	blow(wind, time)
	rain.set_shader_parameter("blown", blown)
	_step_motes(shower, time, day, region, land, sun, wind, open, camera)
	# Birds roost in the dark and sit out the rain.
	_flocks.visible = open and day > 0.3 and shower < 0.2
	_flocks.position = camera.global_position
	_flock_mat.set_shader_parameter("day", smoothstep(0.3, 0.6, day))
	_shower.visible = shower > 0.0
	_shower.position = camera.global_position
	rain.set_shader_parameter("amount", shower * [0.35, 0.7, 1.0][_level] * (0.4 if Val.v.mindre_rorelse else 1.0))
	_step_rays(day * (1.0 - shower), dawn, sun, open, camera)
	_step_windows(camera.global_position)

func _step_motes(shower: float, time: float, day: float, region: int, land: Vector4, sun: Vector3, wind: Vector2, open: bool, camera: Camera3D) -> void:
	_motes.visible = open and _level > 0 and shower < 0.2 and not Val.v.mindre_rorelse
	if not _motes.visible: return
	_motes.position = camera.global_position
	_mote_mat.set_shader_parameter("sun", sun)
	_mote_mat.set_shader_parameter("day", day)
	# Ash near Old Kettle, seed fluff elsewhere, frost out of the pines. Far out
	# the ground decides: loose snow, blown salt, falling ash or marsh down.
	var far := minf(1.0, land.x + land.y + land.z + land.w)
	var dust: Color = [Color("ffc79a"), Color("fff0c2"), Color("eaf4ff"), Color("e6dcff")][clampi(region, 0, 3)]
	dust = dust.lerp(Color("f4faff") * land.x + Color("ffe2b0") * land.y + Color("a08c8c") * land.z + Color("f2ffd8") * land.w, far)
	_mote_mat.set_shader_parameter("dust", dust)
	_mote_mat.set_shader_parameter("lit", clampf(land.x * 0.9 + land.z * 0.7 + land.y * 0.3, 0.0, 1.0))
	var way := Vector3(wind.x, 0.0, wind.y).limit_length(1.0) * (0.22 + 1.9 * land.y + 0.5 * land.x) + Vector3(0.05, -0.035 - 0.75 * land.x - 0.42 * land.z, 0.02)
	# Sum the way travelled. Wind times clock would fling every mote when the wind turns.
	_drift += way * clampf(time - _drift_time, 0.0, 0.1)
	_drift_time = time
	_mote_mat.set_shader_parameter("drift", _drift)

func _step_rays(day: float, dawn: float, sun: Vector3, open: bool, camera: Camera3D) -> void:
	_rays.visible = false
	if not open or _level == 0 or day < 0.05 or sun.y < -0.05: return
	var ahead := -camera.global_basis.z.dot(sun)
	if ahead < 0.35: return
	var size := camera.get_viewport().get_visible_rect().size
	var at := camera.unproject_position(camera.global_position + sun * 500.0) / size
	var strength := (0.26 + 0.44 * dawn) * day * smoothstep(0.35, 0.72, ahead)
	if strength < 0.02: return
	_rays.visible = true
	_ray_mat.set_shader_parameter("sun", at)
	_ray_mat.set_shader_parameter("aspect", size.x / size.y)
	_ray_mat.set_shader_parameter("strength", strength)
	_ray_mat.set_shader_parameter("colour", Color("fff1cf").lerp(Color("ffc078"), dawn))

# The nearest lit windows spill onto the path. Distance fades them, so a
# light changes hands only once it is dark.
func _step_windows(eye: Vector3) -> void:
	var near: Array[Vector2] = []
	if _lamps > 0.02:
		for i in windows.size():
			var d := windows[i].distance_to(eye)
			if d < WINDOW_REACH: near.append(Vector2(d, i))
		near.sort_custom(func(a: Vector2, b: Vector2) -> bool: return a.x < b.x)
	var edge := near[WINDOW_LIGHTS].x if near.size() > WINDOW_LIGHTS else WINDOW_REACH
	for i in WINDOW_LIGHTS:
		var light := _lights[i]
		light.visible = i < near.size()
		if not light.visible: continue
		light.position = windows[int(near[i].y)]
		light.light_energy = 4.6 * _lamps * clampf((edge - near[i].x) / 4.0, 0.0, 1.0)
