extends SceneTree
## Standalone Individual Motion viewer and 24-actor mixed-distance benchmark.
## See lod/MOTION-PREVIEW.md. Use a rendered Godot build for timings.

const Actor = preload("motion_lod_actor.gd")
const CLIPS := ["idle-loop", "walk-loop", "run-loop", "turn", "greeting"]
const DISTANCES := [10.0, 40.0, 120.0]
const WARMUP := 60
const MEASURE := 300
var wardrobe: String
var motion: String
var manifest: Dictionary
var camera: Camera3D
var subject: Actor
var code: String
var title: String
var distance := 10.0
var orbit := 0.3
var locked_frame := true
var held := false
var focus_y := 0.94
var roster := []
var sources := {}

func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() < 3 or args[2] == "--benchmark" and args.size() != 4:
		printerr("Usage: preview_motion_lod.gd -- wardrobe-root motion-root ID | --crowd | --benchmark output.json | --smoke")
		quit(2)
		return
	wardrobe = args[0]
	motion = args[1]
	var data = JSON.parse_string(FileAccess.get_file_as_string(motion.path_join("build.json")))
	if not data is Dictionary or data.is_empty():
		printerr("Motion manifest missing")
		quit(2)
		return
	manifest = data
	var mode := args[2]
	if mode != "--smoke" and DisplayServer.get_name() == "headless":
		printerr("This mode requires a rendered window. Use --smoke for a logic check without timing data.")
		quit(3)
		return
	if mode == "--benchmark":
		if FileAccess.file_exists(args[3]):
			printerr("Choose a fresh benchmark output path")
			quit(2)
			return
		Engine.max_fps = 0
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
	await process_frame
	stage()
	if mode in ["--crowd", "--benchmark", "--smoke"]:
		if not populate():
			quit(1)
			return
		if mode == "--benchmark":
			await measure(args[3])
			return
		if mode == "--crowd":
			root.title = "Veyr · Eight peoples at 10, 40 and 120 metres"
			return
		for i in 3:
			await process_frame
		for row in roster:
			if not camera.is_position_in_frustum(Vector3(row.x, 1, row.z)):
				printerr("Crowd actor outside camera: ", row.id)
				quit(1)
				return
		for a in sources.values():
			a.free()
		sources.clear()
		mode = "721"
	if not select_subject(mode):
		quit(1)
		return
	if args[2] == "--smoke":
		for i in 6:
			play(i)
			for d in [45.0, 126.0, 108.0, 10.0]:
				distance = d
				locked_frame = not locked_frame
				view()
				await process_frame
				if subject.player.current_animation != clip_name(i) or not camera.is_position_in_frustum(Vector3.UP * focus_y):
					printerr("Viewer smoke check failed")
					quit(1)
					return
		print("Viewer smoke passed. 24 crowd placements, 6 clips, 24 camera changes. No graphics timings.")
		quit(0)

func stage() -> void:
	camera = Camera3D.new()
	camera.fov = 39.0
	camera.near = 0.08
	camera.far = 240.0
	root.add_child(camera)
	var world := WorldEnvironment.new()
	var env := Environment.new()
	world.environment = env
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("33454c")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("dbe4ec")
	env.ambient_light_energy = 0.64
	root.add_child(world)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-42, -31, 0)
	sun.light_color = Color("fff0d4")
	sun.light_energy = 1.15
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 55.0
	root.add_child(sun)
	var back := DirectionalLight3D.new()
	back.rotation_degrees = Vector3(-21, 143, 0)
	back.light_color = Color("cde6ff")
	back.light_energy = 0.7
	root.add_child(back)
	var floor_mesh := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(280, 280)
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color("5b6769")
	mat.roughness = 0.86
	plane.material = mat
	floor_mesh.mesh = plane
	floor_mesh.position.y = -0.003
	root.add_child(floor_mesh)

func create_actor(id: String) -> Actor:
	if not id in manifest:
		printerr("Unknown plate ", id)
		return null
	var a := Actor.new()
	root.add_child(a)
	var err := a.load_plate(wardrobe, motion, id, manifest[id])
	if err:
		printerr(id, " ", err)
		a.free()
		return null
	return a

func select_subject(id: String) -> bool:
	subject = create_actor(id)
	if not subject:
		return false
	code = id
	title = manifest[id].direction.title
	var height := 0.0
	for part: MeshInstance3D in subject.meshes[0]:
		height = maxf(height, part.get_aabb().end.y)
	focus_y = clampf(height * 0.5, 0.45, 1.7)
	play(1)
	view()
	root.window_input.connect(handle_input)
	return true

func clip_name(index: int) -> String:
	return subject.action if index == CLIPS.size() else CLIPS[index]

func play(index: int) -> void:
	var p := subject.player
	p.stop()
	subject.rig.reset_bone_poses()
	p.play(clip_name(index))
	p.advance(0.0)
	p.speed_scale = 0.0 if held else 1.0

func handle_input(event: InputEvent) -> void:
	if not event is InputEventKey or not event.pressed or event.echo:
		return
	if event.keycode >= KEY_1 and event.keycode <= KEY_6:
		play(event.keycode - KEY_1)
	elif event.keycode == KEY_SPACE:
		held = not held
		subject.player.speed_scale = 0.0 if held else 1.0
	elif event.keycode == KEY_F:
		locked_frame = not locked_frame
	elif event.keycode in [KEY_Q, KEY_W, KEY_E]:
		var tier := [KEY_Q, KEY_W, KEY_E].find(event.keycode)
		# Approach 40 and 120 m from above their upper hysteresis threshold.
		subject.update_distance([10, 44, 126][tier])
		distance = DISTANCES[tier]
	view()

func _process(delta: float) -> bool:
	if is_instance_valid(subject):
		orbit += delta * Input.get_axis("ui_left", "ui_right")
		distance = clampf(distance * exp(delta * Input.get_axis("ui_up", "ui_down")), 3.0, 150.0)
		view()
	return false

func view() -> void:
	subject.update_distance(distance)
	var radius := focus_y * 3.65 if locked_frame else distance
	var target := Vector3.UP * focus_y
	camera.position = target + Vector3(sin(orbit), 0.0, cos(orbit)) * radius
	camera.look_at(target)
	root.title = "Veyr · %s %s · %s · %.1f m · %s · %s" % [code, title, subject.player.assigned_animation,
		distance, ["close", "40 m", "120 m"][subject.active], "fixed framing" if locked_frame else "actual distance"]

func populate() -> bool:
	camera.position = Vector3(0, 2.8, 0)
	camera.look_at(Vector3(0, 1.0, -21.0))
	# Three rows of eight people. Stagger the view angles, keep the requested
	# radial distances even in the outer columns, and distribute gait phases.
	var half_width := tan(deg_to_rad(camera.fov * 0.5)) * root.size.x / float(root.size.y)
	for row in 3:
		for col in 8:
			var id := "%d%d1" % [col + 1, row + 1]
			var a := create_actor(id)
			if not a:
				return false
			var fraction: float = (col - 3.5 + [-0.28, 0.15, 0.38][row]) * 0.23
			var ray := Vector3(half_width * fraction, 0.0, -1.0).normalized()
			var radius := sqrt(DISTANCES[row] * DISTANCES[row] - camera.position.y * camera.position.y)
			a.position = ray * radius
			a.update_distance([10, 44, 126][row])
			a.update_distance(DISTANCES[row])
			if a.active != row:
				printerr("Unexpected tier ", id)
				return false
			var clip: String = ["idle-loop", "walk-loop", "run-loop"][(row + col) % 3]
			var phase := fposmod((8 * row + col) * 0.61803398875, 1.0)
			a.player.play(clip)
			a.player.seek(a.player.get_animation(clip).length * phase, true)
			var surfaces := 0
			for mesh: MeshInstance3D in a.meshes[row]:
				surfaces += mesh.mesh.get_surface_count()
			roster.append({"id":id, "sha256":a.file_sha256, "clip":clip, "phase":phase,
				"x":a.position.x,"z":a.position.z, "tier":row,"distance_m":camera.position.distance_to(a.position),
				"active_meshes":a.meshes[row].size(),"active_surfaces":surfaces})
			sources[id] = a
	return true

func stats(values: Array) -> Variant:
	if values.is_empty():
		return null
	values.sort()
	return {"samples":values.size(), "median":values[ceili(0.5 * values.size()) - 1],
		"p95":values[ceili(0.95 * values.size()) - 1],"max":values.back()}

func measure(path: String) -> void:
	var viewport := root.get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(viewport, true)
	var size := root.size
	var frames := []
	var cpu := []
	var gpu := []
	var process := []
	var draws := []
	var primitives := []
	var shadows := []
	var heap := []
	var video := []
	var buffers := []
	var textures := []
	for i in WARMUP:
		await process_frame
	var last := Time.get_ticks_usec()
	for i in MEASURE:
		await process_frame
		var now := Time.get_ticks_usec()
		frames.append((now - last) * 0.001)
		last = now
		if size != root.size or not root.has_focus() or root.mode == Window.MODE_MINIMIZED:
			printerr("Window resized, hidden or unfocused. Discarding benchmark.")
			quit(3)
			return
		var render_cpu := RenderingServer.viewport_get_measured_render_time_cpu(viewport)
		var render_gpu := RenderingServer.viewport_get_measured_render_time_gpu(viewport)
		if render_cpu > 0:
			cpu.append(render_cpu)
		if render_gpu > 0:
			gpu.append(render_gpu)
		process.append(Performance.get_monitor(Performance.TIME_PROCESS) * 1000)
		draws.append(root.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME))
		primitives.append(root.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME))
		shadows.append(root.get_render_info(Viewport.RENDER_INFO_TYPE_SHADOW, Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME))
		heap.append(OS.get_static_memory_usage())
		video.append(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED))
		buffers.append(Performance.get_monitor(Performance.RENDER_BUFFER_MEM_USED))
		textures.append(Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED))
	if draws.min() <= 1 or primitives.min() <= 2:
		printerr("Missing rendered crowd counters. Discarding benchmark.")
		quit(3)
		return
	var report := {"engine":Engine.get_version_info().string,"os":OS.get_name(),"os_version":OS.get_version(),
		"cpu":OS.get_processor_name(),"threads":OS.get_processor_count(),"gpu":RenderingServer.get_video_adapter_name(),
		"gpu_vendor":RenderingServer.get_video_adapter_vendor(),"api":RenderingServer.get_video_adapter_api_version(),
		"renderer":RenderingServer.get_current_rendering_method(),"driver":RenderingServer.get_current_rendering_driver_name(),
		"display":DisplayServer.get_name(),"vsync":DisplayServer.window_get_vsync_mode(),"resolution_px":[size.x,size.y],
		"msaa_3d":root.msaa_3d,"render_scale":root.scaling_3d_scale,"warmup_frames":WARMUP,"measured_frames":MEASURE,
		"actors":roster,"frame_interval_ms":stats(frames),"engine_process_ms":stats(process),
		"viewport_cpu_ms":stats(cpu),"viewport_gpu_ms":stats(gpu),"visible_draw_calls":stats(draws),
		"visible_primitives":stats(primitives),"shadow_draw_calls":stats(shadows),
		"static_memory_bytes":stats(heap) if heap.max() > 0 else null,
		"video_bytes":stats(video) if video.max() > 0 else null,
		"render_buffer_bytes":stats(buffers) if buffers.max() > 0 else null,
		"texture_bytes":stats(textures) if textures.max() > 0 else null}
	var out := FileAccess.open(path, FileAccess.WRITE)
	if not out:
		quit(2)
		return
	out.store_string(JSON.stringify(report, "\t") + "\n")
	out.flush()
	var ok := out.get_error() == OK
	out.close()
	if ok:
		print("24 actors, mixed tiers. Frame interval p95: ", report.frame_interval_ms.p95, " ms. Report ", path)
	quit(0 if ok else 2)
