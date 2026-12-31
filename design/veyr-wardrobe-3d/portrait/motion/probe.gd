extends SceneTree
## godot --headless --script "$PWD/probe.gd" -- "$PWD/rigged" "$PWD/godot.json"
## Standalone GLB playback test. No imported scene or game client is needed.
const ACTIVE := ["idle-loop", "walk-loop", "run-loop", "turn", "greeting"]
const SOURCE := ["source-idle", "source-walk", "source-run", "source-turn"]
const COMMON := ["hips", "spine", "chest", "neck", "head", "shoulder.L", "upper_arm.L",
	"forearm.L", "hand.L", "shoulder.R", "upper_arm.R", "forearm.R", "hand.R",
	"thigh.L", "shin.L", "foot.L", "toe.L", "thigh.R", "shin.R", "foot.R", "toe.R"]
const EPS := 0.0001
var totals := {"models":0, "clips":0, "active_clips":0, "loop_checks":0,
	"wrap_checks":0, "switches":0, "samples":0, "pose_checks":0, "weight_checks":0}
var failures := {}
var actors := {}
var by_clip := {}
var code: String
var rig: Skeleton3D
var player: AnimationPlayer
var common := PackedInt32Array()
var facial := []

func fail(reason: String) -> void:
	if not failures.has(code):
		failures[code] = []
	if reason not in failures[code]:
		failures[code].append(reason)

func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 2 or not DirAccess.dir_exists_absolute(args[0]):
		printerr("Usage: probe.gd -- <absolute glb-folder> <absolute report.json>")
		quit(2)
		return
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
	Engine.max_fps = 1000
	await process_frame
	for label in ACTIVE:
		by_clip[label] = {}
	for file in DirAccess.get_files_at(args[0]):
		if file.get_extension().to_lower() != "glb":
			continue
		code = file.get_basename()
		totals.models += 1
		var doc := GLTFDocument.new()
		var state := GLTFState.new()
		if doc.append_from_file(args[0].path_join(file), state) != OK:
			fail("GLB import failed")
			continue
		var actor := doc.generate_scene(state)
		if actor == null:
			fail("No generated scene")
			continue
		root.add_child(actor)
		probe(actor)
		actor.free()
		facial.clear()
		if totals.models % 10 == 0:
			print("Godot playback: ", totals.models, " actors, ", failures.size(), " failed")
			await process_frame
	var unique := {}
	var duplicates := {}
	for label in ACTIVE:
		unique[label] = by_clip[label].size()
		for ids in by_clip[label].values():
			if ids.size() > 1:
				if not duplicates.has(label):
					duplicates[label] = []
				duplicates[label].append(ids)
				for id in ids:
					code = id
					fail("Duplicate sampled motion: " + label)
	var ok: bool = totals.models > 0 and failures.is_empty()
	var report := {"engine":Engine.get_version_info().string, "ok":ok, "counts":totals,
		"unique_motion":unique, "duplicates":duplicates, "failures":failures, "actors":actors,
		"method":{"signature":"SHA-256 of local rotations relative to frame zero, rounded to 0.0001 quaternion components, 21 common bones, 16 equally spaced phases. Excludes rig proportions and duration.",
		"sampling":"At least 30 Hz, with exact endpoints. Native loop mode disabled only for endpoint comparison. Runtime wrapping and live crossfades tested separately.",
		"loop_tolerances":{"position_m":0.001,"basis_component":0.001,"blend_shape":0.001},
		"scope":"AnimationPlayer in a headless scene. Signatures detect identical sampled motion, not perceptual similarity. No rendering, game physics or contact tests."}}
	var out := FileAccess.open(args[1], FileAccess.WRITE)
	if not out:
		quit(2)
		return
	out.store_string(JSON.stringify(report, "\t") + "\n")
	out.close()
	print("Godot playback ", JSON.stringify(totals), " unique=", JSON.stringify(unique), " failed=", failures.size())
	quit(0 if ok else 1)

func probe(actor: Node) -> void:
	var rigs := actor.find_children("*", "Skeleton3D", true, false)
	var players := actor.find_children("*", "AnimationPlayer", true, false)
	if players.size() != 1 or rigs.size() != 1:
		fail("Expected one skeleton and one player")
		return
	rig = rigs[0]
	player = players[0]
	player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	rig.modifier_callback_mode_process = Skeleton3D.MODIFIER_CALLBACK_MODE_PROCESS_MANUAL
	common.clear()
	for bone in COMMON:
		var i := rig.find_bone(bone)
		if i < 0:
			fail("Missing bone " + bone)
			return
		common.append(i)
	var shapes := {}
	var meshes := actor.find_children("*", "MeshInstance3D", true, false)
	for mesh in meshes:
		for i in mesh.get_blend_shape_count():
			var name := String(mesh.mesh.get_blend_shape_name(i))
			shapes[name] = shapes.get(name, 0) + 1
			facial.append([mesh, i, name])
	for name in ["Blink", "LookLeft", "LookRight"]:
		if not shapes.has(name):
			fail("Missing morph " + name)
	var clips := {}
	actors[code] = {"bones":rig.get_bone_count(), "meshes":meshes.size(), "shapes":shapes, "clips":clips}
	var named := []
	for label in player.get_animation_list():
		if label.begins_with("action_"):
			named.append(label)
	if named.size() != 1:
		fail("Expected one plate action")
	for label in ACTIVE + SOURCE + named:
		if not player.has_animation(label):
			fail("Missing " + label)
			continue
		var result := play_clip(label)
		clips[label] = result
		if result.is_empty():
			continue
		var digest: String = result.motion
		if label in ACTIVE:
			if not by_clip[label].has(digest):
				by_clip[label][digest] = []
			by_clip[label][digest].append(code)
		elif label in SOURCE:
			var replacement: String = ACTIVE[SOURCE.find(label)]
			if clips.get(replacement, {}).get("motion") == digest:
				fail("Unchanged animation: " + replacement)
	if failures.has(code):
		return
	var current := ""
	player.stop()
	for label in ACTIVE + named + ["idle-loop"]:
		player.play(label, 0.12 if current else 0.0)
		player.advance(0.0)
		for i in 6:
			player.advance(1.0 / 30.0)
			check_sample("transition into " + label)
		if player.current_animation != label or absf(player.current_animation_position - 0.2) > EPS:
			fail("Playback did not advance into " + label)
		if current:
			totals.switches += 1
		current = label

func check_sample(label: String) -> PackedFloat32Array:
	totals.samples += 1
	totals.pose_checks += rig.get_bone_count()
	for i in rig.get_bone_count():
		var pose := rig.get_bone_pose(i)
		if not pose.is_finite() or not rig.get_bone_global_pose(i).is_finite() or pose.basis.determinant() <= 0.0:
			fail("Invalid pose " + label + " " + rig.get_bone_name(i))
	var values := PackedFloat32Array()
	for channel in facial:
		var value: float = channel[0].get_blend_shape_value(channel[1])
		if not is_finite(value) or value < -EPS or value > 1.0 + EPS:
			fail("Invalid morph " + label + " " + channel[2])
		values.append(value)
	totals.weight_checks += values.size()
	return values

func play_clip(label: String) -> Dictionary:
	var anim := player.get_animation(label)
	var duration := anim.length
	if not is_finite(duration) or duration <= 0.0 or duration > 120.0 or anim.get_track_count() == 0:
		fail("Invalid clip " + label)
		return {}
	var loop := label.ends_with("-loop")
	var mode := anim.loop_mode
	if loop and mode != Animation.LOOP_LINEAR:
		fail("Missing loop playback " + label)
	# Temporarily sample the exact last pose instead of the wrapped first pose.
	anim.loop_mode = Animation.LOOP_NONE
	player.stop()
	rig.reset_bone_poses()
	player.play(label)
	player.advance(0.0)
	var steps := 16 * ceili(duration * 30.0 / 16.0 - 0.000001)
	var dt := duration / steps
	var bases := []
	var rotations := []
	for i in rig.get_bone_count():
		bases.append(rig.get_bone_pose(i))
	for i in common:
		rotations.append(rig.get_bone_pose_rotation(i).inverse())
	var initial := check_sample(label)
	var values := initial
	var peaks := {}
	var signature := PackedInt32Array()
	var peak_angle := 0.0
	for tick in range(1, steps + 1):
		player.advance(dt)
		if absf(player.current_animation_position - dt * tick) > EPS:
			fail("Clock mismatch " + label)
		values = check_sample(label)
		for j in values.size():
			var name: String = facial[j][2]
			peaks[name] = maxf(peaks.get(name, 0.0), values[j])
		if (tick * 16) % steps == 0:
			for j in common.size():
				var q: Quaternion = rotations[j] * rig.get_bone_pose_rotation(common[j])
				if q.w < 0.0:
					q = -q
				peak_angle = maxf(peak_angle, 2.0 * atan2(Vector3(q.x, q.y, q.z).length(), q.w))
				for component in [q.x, q.y, q.z, q.w]:
					signature.append(roundi(component * 10000.0))
	var hashctx := HashingContext.new()
	hashctx.start(HashingContext.HASH_SHA256)
	hashctx.update(signature.to_byte_array())
	var result := {"motion":hashctx.finish().hex_encode(), "seconds":duration,
		"peak_rotation_deg":rad_to_deg(peak_angle), "samples":steps + 1, "morph_peaks":peaks}
	if peak_angle < deg_to_rad(0.05):
		fail("No measurable joint rotation " + label)
	if label == "idle-loop" and (peaks.get("Blink", 0.0) < 0.5 or maxf(peaks.get("LookLeft", 0.0), peaks.get("LookRight", 0.0)) < 0.1):
		fail("Idle lacks blink or glance")
	totals.clips += 1
	if label in ACTIVE:
		totals.active_clips += 1
	anim.loop_mode = mode
	if loop:
		var pos := 0.0
		var basis := 0.0
		var face := 0.0
		for i in bases.size():
			var pose := rig.get_bone_pose(i)
			pos = maxf(pos, pose.origin.distance_to(bases[i].origin))
			for j in 3:
				var delta: Vector3 = (pose.basis[j] - bases[i].basis[j]).abs()
				basis = maxf(basis, delta[delta.max_axis_index()])
		for i in initial.size():
			face = maxf(face, absf(initial[i] - values[i]))
		result["seam"] = {"position_m":pos, "basis":basis, "morph":face}
		if maxf(pos, maxf(basis, face)) > 0.001:
			fail("Open loop " + label)
		totals.loop_checks += 1
		player.stop()
		player.play(label)
		player.advance(0.0)
		player.advance(duration + dt)
		check_sample("wrap " + label)
		if not player.is_playing() or absf(player.current_animation_position - dt) > EPS:
			fail("Loop did not wrap " + label)
		totals.wrap_checks += 1
	return result
