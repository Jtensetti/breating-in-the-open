extends SceneTree
const Residents = preload("residents.gd")
const BaseLibrary = preload("../materials/library.gd")
const LOOPS := [&"idle-loop", &"walk-loop", &"run-loop"]
const SIZE := 230000
var library := Residents.new()
var used_layers := {}
var surfaces := [0, 0, 0, 0]
var exempt: Array[String] = []
var staggered := 0
var optional_marks := {"Cheek paint": 0, "Freckles": 0}

func _initialize() -> void:
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
	call_deferred("_run")

func _check_actor(path: String, id: String) -> bool:
	var loader := GLTFDocument.new()
	var state := GLTFState.new()
	if loader.append_from_file(path, state) != OK:
		return false
	var actor := loader.generate_scene(state)
	root.add_child(actor)
	if not library.bind(actor, id, "close", "bad").is_empty():
		return false
	var result := library.bind(actor, id, "close", FileAccess.get_sha256(path))
	if result.is_empty() or library.assign(result, "") or not library.assign(result, "resident/42"):
		return false
	var registry := library.roster(id, "close")
	var mask := 0
	for mesh in actor.find_children("*", "MeshInstance3D", true, false):
		var rows: Array = registry.meshes[mesh.name]
		for index in rows.size():
			var row: Array = rows[index]
			var expected: int = Residents.LAYERS.get(row[1], 0)
			var mat := mesh.get_surface_override_material(index) as ShaderMaterial
			if row[3] == "preserve-authored":
				if mat != null:
					return false
			elif expected == 0:
				if mat == null or mat.shader != BaseLibrary.SURFACE_SHADER:
					return false
			else:
				if mat == null or mat.shader != Residents.RESIDENT_SHADER or mat.get_shader_parameter("resident_layer") != expected:
					return false
				var source: ShaderMaterial = library._shared.find_key(mat)
				for named in source.shader.get_shader_uniform_list():
					if mat.get_shader_parameter(named.name) != source.get_shader_parameter(named.name):
						return false
				mask |= 1 << (expected - 1)
			surfaces[expected] += 1
	used_layers[id] = mask
	if not mask:
		exempt.append(id)
	var player := actor.find_children("*", "AnimationPlayer", true, false)[0] as AnimationPlayer
	player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	if Residents.stagger(result, player, &"walk-once"):
		return false
	for loop in LOOPS:
		var clip := player.get_animation(loop)
		var mode := clip.loop_mode
		if not Residents.stagger(result, player, loop) or not is_equal_approx(player.current_animation_position, result.resident.phase * clip.length) or clip.loop_mode != mode or player.speed_scale != 1.0:
			return false
		staggered += 1
	if not library.assign(result, "resident/28"):
		return false
	for mesh in result.resident_marks:
		if mesh.visible:
			return false
		optional_marks[mesh.name] += 1
	if not library.set_state(result, Vector4(1,0,0,0), Vector2.ZERO):
		return false
	if Residents.fade(result, NAN) or not Residents.fade(result, 24) or result.resident.weight != 0.5:
		return false
	if not Residents.fade(result, 32) or result.resident.weight != 0:
		return false
	for mesh in result.resident_marks:
		if not mesh.visible:
			return false
	for mesh in result.resident_targets:
		for param in Residents.PARAMETERS:
			if mesh.get_instance_shader_parameter(param) != Vector3.ONE:
				return false
	if not library.assign(result, "resident/42") or not result.resident.gains == Residents.recipe("resident/42").gains:
		return false
	for mesh in result.resident_targets:
		for i in 3:
			if not result.resident.gains[i].is_equal_approx(mesh.get_instance_shader_parameter(Residents.PARAMETERS[i])):
				return false
		if mesh.get_instance_shader_parameter(&"veyr_weather") != Vector4(1,0,0,0):
			return false
	actor.free()
	return true

func _two_actors(source: String) -> bool:
	var instances := []
	var bindings := []
	for tier in ["close", "close", "40m", "120m"]:
		var path := source.path_join("111.glb") if tier == "close" else source.get_base_dir().path_join("lod").path_join(tier).path_join("111.glb")
		var loader := GLTFDocument.new()
		var state := GLTFState.new()
		if loader.append_from_file(path, state) != OK:
			return false
		var actor := loader.generate_scene(state)
		root.add_child(actor)
		var bound := library.bind(actor, "111", tier, FileAccess.get_sha256(path))
		var key := "resident/29" if instances.size() == 1 else "resident/28"
		if bound.is_empty() or not library.assign(bound, key):
			return false
		if tier != "close" and (not bound.resident_targets.is_empty() or not bound.resident_marks.is_empty() or bound.resident != bindings[0].resident):
			return false
		instances.append(actor)
		bindings.append(bound)
	var left: MeshInstance3D = instances[0].find_child("Jacket skirt", true, false)
	var right: MeshInstance3D = instances[1].find_child("Jacket skirt", true, false)
	if left.get_surface_override_material(0) != right.get_surface_override_material(0):
		return false
	var prior: Vector3 = right.get_instance_shader_parameter(&"resident_cloth")
	if left.get_instance_shader_parameter(&"resident_cloth") == prior or bindings[0].resident_marks[0].visible or not bindings[1].resident_marks[0].visible:
		return false
	if not Residents.fade(bindings[0], 32.0) or right.get_instance_shader_parameter(&"resident_cloth") != prior:
		return false
	if not library.assign(bindings[0], "resident/28", false) or not bindings[0].resident_marks[0].visible:
		return false
	for actor in instances:
		actor.free()
	return true

func _run() -> void:
	var source := OS.get_cmdline_user_args()[0]
	if not _two_actors(source):
		printerr("FAIL paired instances or distance cuts")
		quit(1)
		return
	var files := DirAccess.get_files_at(source)
	files.sort()
	for file in files:
		if file.ends_with(".glb") and not _check_actor(source.path_join(file), file.get_basename()):
			printerr("FAIL ", file, " ", library.last_error)
			quit(1)
			return
	var plates := used_layers.keys()
	if plates.size() != 213 or exempt != ["V108"] or staggered != 639 or optional_marks != {"Cheek paint": 19, "Freckles": 8}:
		printerr("FAIL roster ", plates.size(), " exempt ", exempt, " loops ", staggered)
		quit(1)
		return
	# Stress fixture only. Plate choice belongs to the world, not to the wardrobe.
	var distinct := {}
	var adjacent := 0
	var repeats := 0
	var phases := []
	phases.resize(16)
	phases.fill(0)
	for id in plates:
		var seen := {}
		var previous := []
		for number in range(plates.find(id), SIZE, plates.size()):
			var key := "resident/%d" % number
			var data := Residents.recipe(key)
			var effective := []
			for layer in 3:
				if used_layers[id] & (1 << layer):
					effective.append(data.gains[layer])
			if not effective.is_empty():
				if previous == effective:
					adjacent += 1
				previous = effective
				seen[effective] = true
			else:
				repeats += 1
			phases[int(data.phase * 16)] += 1
		distinct[id] = seen.size()
	var dye_count := 0
	for count in distinct.values():
		dye_count += count
	if phases.min() < 13000 or phases.max() > 16000 or dye_count < 150000:
		printerr("FAIL dispersion ", phases, " ", dye_count)
		quit(1)
		return
	var previews := {}
	for key in ["resident/28", "resident/29"]:
		var settings := Residents.recipe(key)
		var groups := []
		for v in settings.gains:
			groups.append([v.x, v.y, v.z])
		previews[key] = groups
	print("RESIDENT_RESULT ", JSON.stringify({"toggle_meshes": optional_marks, "preview_marks": {"resident/28": Residents.recipe("resident/28").marks, "resident/29": Residents.recipe("resident/29").marks}, "preview_rgb_gains": previews, "layers": Residents.LAYERS, "godot": Engine.get_version_info().string, "close_rigs": plates.size(), "staggered_loops": staggered, "shared_resident_materials": library._shared.size(), "surfaces_unchanged_cloth_trim_hair": surfaces, "atlas_only": exempt, "fixture_size": SIZE, "atlas_only_residents": repeats, "distinct_plate_and_active_gain_keys": dye_count, "same_plate_consecutive_gain_matches_excluding_atlas": adjacent, "phase_bins": phases, "fixture": "resident/0 to resident/229999, sorted plate round-robin, gains only on eligible layers. Different keys can look alike. No game population or GPU load is measured."}, "  ", true, true))
	quit()
