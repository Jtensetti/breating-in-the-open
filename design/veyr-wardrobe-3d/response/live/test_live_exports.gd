extends SceneTree
## Calibration against actual imported GLBs. This does NOT approve collision
## geometry or an additive profile for any particular garment.
const Layer = preload("wardrobe_live_layer.gd")
const SAMPLES_PER_CLIP := 12
var failures := 0
var completed := 0
var sampled := 0
var applied := 0

func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() < 2:
		printerr("Usage: rigged-directory wind.json [plate IDs...]")
		quit(2)
		return
	var folder := args[0]
	var raw: Variant = JSON.parse_string(FileAccess.get_file_as_string(args[1]))
	if not raw is Array or raw.is_empty():
		printerr("No calibration registry")
		quit(2)
		return
	var ids := args.slice(2)
	var expected: Array = []
	for row in raw:
		if ids.is_empty() or row.get("id") in ids:
			expected.append(row)
	if expected.is_empty() or (not ids.is_empty() and expected.size() != ids.size()):
		printerr("Missing requested calibration IDs")
		quit(2)
		return
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
	await process_frame
	for entry in expected:
		if exercise(folder, entry):
			completed += 1
		else:
			failures += 1
	print("Live export calibration: %d/%d models, %d clip poses, %d poses with additive movement, %d failed" % [completed, expected.size(), sampled, applied, failures])
	quit(1 if failures or completed != expected.size() or sampled != expected.size() * 5 * SAMPLES_PER_CLIP else 0)

func exercise(folder: String, entry: Dictionary) -> bool:
	var plate: String = entry.id
	var filename := folder.path_join(plate + ".glb")
	var document := GLTFDocument.new()
	var state := GLTFState.new()
	if document.append_from_file(filename, state) != OK:
		printerr("FAIL ", plate, " import")
		return false
	var scene := document.generate_scene(state)
	if scene == null:
		printerr("FAIL ", plate, " scene")
		return false
	root.add_child(scene)
	var rigs := scene.find_children("*", "Skeleton3D", true, false)
	var players := scene.find_children("*", "AnimationPlayer", true, false)
	var ok := false
	if rigs.size() == 1 and players.size() == 1:
		ok = test_rig(rigs[0], players[0], entry, filename)
	else:
		printerr("FAIL ", plate, " expected one rig/player")
	scene.free()
	return ok

func test_rig(rig: Skeleton3D, player: AnimationPlayer, entry: Dictionary, filename: String) -> bool:
	var plate: String = entry.id
	var names := PackedStringArray(entry.chain)
	if names.is_empty():
		printerr("FAIL ", plate, " missing chain")
		return false
	var first := rig.find_bone(names[0])
	if first < 0:
		printerr("FAIL ", plate, " missing chain root")
		return false
	var parent := rig.get_bone_parent(first)
	if parent < 0:
		printerr("FAIL ", plate, " missing anchor")
		return false
	var layer := Layer.new(rig)
	# The registry identifies a tested joint chain, not certified hinges,
	# anatomical clearances or a physical garment profile.
	if not layer.add_chain(rig.get_bone_name(parent), names, Vector3.DOWN, 10.0, 2.0, Callable(), true):
		printerr("FAIL ", plate, " registration")
		return false
	var owned: Dictionary = {}
	for n in names:
		owned[rig.find_bone(n)] = true
	var clips := player.get_animation_list()
	if clips.size() != 5:
		printerr("FAIL ", plate, " clip count ", clips.size())
		return false
	var all_peak := 0.0
	var min_pose_movement := INF
	var local_count := 0
	var local_moved := 0
	for clip in clips:
		var length := player.get_animation(clip).length
		var last_base: Dictionary = {}
		var peak := 0.0
		for i in SAMPLES_PER_CLIP:
			if not layer.begin_pose():
				printerr("FAIL ", plate, " begin ", clip)
				return false
			# Restore the animated rotations before evaluating a new pose.
			for b in last_base:
				if not rig.get_bone_pose_rotation(b).is_equal_approx(last_base[b]):
					printerr("FAIL ", plate, " accumulated pose ", clip)
					return false
			if i == 0:
				player.play(clip)
			player.seek(length * float(i) / float(SAMPLES_PER_CLIP), true)
			last_base.clear()
			var unowned: Dictionary = {}
			var positions: Dictionary = {}
			for b in rig.get_bone_count():
				if owned.has(b):
					last_base[b] = rig.get_bone_pose_rotation(b)
					positions[b] = rig.get_bone_pose_position(b)
				else:
					unowned[b] = rig.get_bone_pose_rotation(b)
			var anchor_basis := (rig.global_basis * rig.get_bone_global_pose(parent).basis).orthonormalized()
			var wind := anchor_basis * Vector3(5, 0, 2)
			if not layer.end_pose(1.0/60, wind, Vector3.ZERO, 0):
				printerr("FAIL ", plate, " step ", clip)
				return false
			var total := 0.0
			for b in owned:
				var p := rig.get_bone_pose_rotation(b)
				var d := rad_to_deg(p.angle_to(last_base[b]))
				if not is_finite(d) or not rig.get_bone_pose_position(b).is_equal_approx(positions[b]):
					printerr("FAIL ", plate, " non-finite or moved joint origin ", clip)
					return false
				total += d
			for b in unowned:
				if not rig.get_bone_pose_rotation(b).is_equal_approx(unowned[b]):
					printerr("FAIL ", plate, " changed unowned bone ", clip)
					return false
			if total > 10.25:
				printerr("FAIL ", plate, " angular bound ", total)
				return false
			peak = maxf(total, peak)
			if total > 0.02:
				local_moved += 1
			local_count += 1
		all_peak = maxf(all_peak, peak)
		min_pose_movement = minf(min_pose_movement, peak)
		if peak < 0.05:
			printerr("FAIL ", plate, " no live movement on ", clip, " peak ", peak)
			return false
		layer.reset()
		for b in last_base:
			if not rig.get_bone_pose_rotation(b).is_equal_approx(last_base[b]):
				printerr("FAIL ", plate, " reset erased keyframe")
				return false
	sampled += local_count
	applied += local_moved
	print("LIVE_EXPORT ", JSON.stringify({"id":plate, "glb_sha256":FileAccess.get_sha256(filename),
		"chain":names, "clips":clips.size(), "samples":local_count, "moving_samples":local_moved,
		"max_sum_offset_deg":snappedf(all_peak, 0.001), "min_clip_peak_deg":snappedf(min_pose_movement, 0.001)}))
	return true
