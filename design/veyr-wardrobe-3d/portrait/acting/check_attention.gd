extends SceneTree
## godot --headless --script /absolute/check_attention.gd -- /absolute/rigged /absolute/report.json
## Data and both scripts live together. Each pair shares Animation resources.
const STEP := 1.0 / 30.0
const IDLE := "idle-loop"
const BATCH := 16
var roles: Dictionary
var layer_script: Script
var totals := {"models":0, "instances":0, "switches":0, "ticks":0, "native_idle_checks":0,
	"distinct_blink_pairs":0, "detaches":0, "motion_samples":0}
var failures := {}
var records := {}


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 2 or not DirAccess.dir_exists_absolute(args[0]):
		printerr("Usage: check_attention.gd -- <glb-folder> <report.json>")
		quit(2)
		return
	var here: String = get_script().resource_path.get_base_dir()
	layer_script = load(here.path_join("attention.gd"))
	roles = JSON.parse_string(FileAccess.get_file_as_string(here.path_join("roles.json")))
	Engine.max_fps = 1000
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
	await process_frame
	var batch := []
	for file in DirAccess.get_files_at(args[0]):
		if file.get_extension().to_lower() != "glb":
			continue
		var code := file.get_basename()
		totals.models += 1
		var doc := GLTFDocument.new()
		var state := GLTFState.new()
		if not roles.has(code) or doc.append_from_file(args[0].path_join(file),state) != OK:
			failures[code] = "Import or role missing"
			continue
		var scene := doc.generate_scene(state)
		if scene == null:
			failures[code] = "Invalid scene"
			continue
		records[code] = {"blink":0.0, "spread":0.0, "manual_left":0.0, "manual_right":0.0, "breath":0.0}
		for actor in [scene,scene.duplicate()]:
			root.add_child(actor)
			var layer = layer_script.new()
			if not layer.attach(actor,code,roles[code],1 if actor == scene else 2):
				failures[code] = "Failed attachment"
				layer.free()
				actor.free()
				continue
			var player: AnimationPlayer = layer._player
			var rig: Skeleton3D = layer.get_skeleton()
			player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
			rig.modifier_callback_mode_process = Skeleton3D.MODIFIER_CALLBACK_MODE_PROCESS_MANUAL
			var data := {"code":code, "scene":actor, "layer":layer, "player":player, "rig":rig,
				"base":Quaternion.IDENTITY, "saved":[], "peak":0.0}
			layer.modification_processed.connect(_sample.bind(data))
			batch.push_back(data)
			totals.instances += 1
		if batch.size() >= BATCH*2:
			await _run(batch)
			batch.clear()
	if not batch.is_empty():
		await _run(batch)
	for code in records:
		var r: Dictionary = records[code]
		if r.blink < 0.94 or r.spread < 0.3 or r.breath < 0.0004 or minf(r.manual_left,r.manual_right) < 0.8:
			failures[code] = "Missing motion or paired blink diversity"
		else:
			totals.distinct_blink_pairs += 1
	var f := FileAccess.open(args[1],FileAccess.WRITE)
	if not f:
		quit(2)
		return
	f.store_string(JSON.stringify({"engine":Engine.get_version_info().string,"counts":totals,
		"failures":failures,"actors":records},"\t")+"\n")
	f.close()
	print("Attention ",JSON.stringify(totals)," failures=",failures.size())
	quit(0 if not failures.size() and totals.models > 0 else 1)


func _sample(item: Dictionary) -> void:
	var current: Quaternion = item.rig.get_bone_pose_rotation(item.layer._chest)
	var value := (current - (item.base as Quaternion)).length()
	if item.player.current_animation != IDLE and value > 0.00001:
		totals.motion_samples += 1
		records[item.code].breath = maxf(records[item.code].breath,value)


func _read(item: Dictionary) -> Array:
	var result := []
	var layer = item.layer
	for i in layer._meshes.size():
		var v: float = layer._meshes[i].get_blend_shape_value(layer._indices[i])
		if not is_finite(v) or v < -0.0001 or v > 1.0001:
			failures[item.code] = "Weight outside normalized range"
		result.append(v)
	return result


func _run(batch: Array) -> void:
	var pairs := {}
	for item in batch:
		if not pairs.has(item.code):
			pairs[item.code] = []
		pairs[item.code].append(item)
	for clip in [IDLE,"walk-loop","run-loop","turn","plate",IDLE,"run-loop"]:
		for item in batch:
			var p: AnimationPlayer = item.player
			p.play(item.layer._action if clip == "plate" else clip)
			p.advance(0.0)
			if clip != IDLE and _read(item).max() > 0.0001:
				failures[item.code] = "Non-neutral switch into "+clip
			totals.switches += 1
		var ticks := 177 if clip == "walk-loop" else 19
		for i in ticks:
			for item in batch:
				var p: AnimationPlayer = item.player
				if p.current_animation_position + STEP >= p.current_animation_length:
					p.seek(0.0,true)
				if i == 0:
					item.layer.release_gaze()
				if clip != IDLE and i == ticks-16:
					item.layer.look_at_side(1.0)
				if clip != IDLE and i == ticks-8:
					item.layer.look_at_side(-1.0)
				p.advance(STEP)
				if clip == IDLE:
					item.saved = _read(item)
				item.base = item.rig.get_bone_pose_rotation(item.layer._chest)
				item.rig.advance(STEP)
			await process_frame
			for item in batch:
				totals.ticks += 1
				var layer = item.layer
				var values := _read(item)
				var restored: Quaternion = item.rig.get_bone_pose_rotation(layer._chest)
				if not restored.is_equal_approx(item.base):
					failures[item.code] = "Persistent chest rotation"
				if clip == IDLE:
					if values != item.saved:
						failures[item.code] = "Authored idle changed"
					totals.native_idle_checks += 1
					continue
				var record: Dictionary = records[item.code]
				var blink: float = values[layer._channels.find(0)]
				item.peak = maxf(blink,item.peak)
				item.now = blink
				record.blink = maxf(blink,record.blink)
				if i >= ticks-11 and i < ticks-8:
					record.manual_left = maxf(record.manual_left, values[layer._channels.find(1)])
				if i >= ticks-3:
					record.manual_right = maxf(record.manual_right, values[layer._channels.find(2)])
			if clip == "walk-loop":
				for code in pairs:
					var pair: Array = pairs[code]
					if pair.size() == 2:
						records[code].spread = maxf(records[code].spread,absf(pair[0].now-pair[1].now))
	for item in batch:
		var layer = item.layer
		var meshes = layer._meshes.duplicate()
		var indices = layer._indices.duplicate()
		layer.detach()
		for i in meshes.size():
			if absf(meshes[i].get_blend_shape_value(indices[i])) > 0.0001:
				failures[item.code] = "Leftover face on detach"
		if item.peak < 0.93:
			failures[item.code] = "No complete blink in window"
		layer.free()
		item.scene.free()
		totals.detaches += 1
