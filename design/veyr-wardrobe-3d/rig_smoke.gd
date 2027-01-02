extends SceneTree
## Load rigged GLBs in the engine and confirm that their clips move the skeleton.
## godot --headless --script "$PWD/rig_smoke.gd" -- /absolute/path/to/folder
## check.gd stays the test for static studies: it rejects every animated file by design.

var failures := 0


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var files := Array(DirAccess.get_files_at(args[0])).filter(func(f): return f.ends_with(".glb")) if args.size() == 1 else []
	if files.is_empty():
		printerr("Usage: godot --headless --script rig_smoke.gd -- /absolute/folder/with/glb/files")
		quit(2)
		return
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
	await process_frame
	for file in files:
		_check(args[0].path_join(file))
	print("Checked %d files. Failures: %d" % [files.size(), failures])
	quit(1 if failures else 0)


func _fail(file: String, message: String) -> void:
	failures += 1
	printerr("FAIL ", file, "  ", message)


func _check(path: String) -> void:
	var file := path.get_file()
	var document := GLTFDocument.new()
	var state := GLTFState.new()
	if document.append_from_file(path, state) != OK:
		return _fail(file, "cannot load")
	var scene := document.generate_scene(state)
	if scene == null:
		return _fail(file, "cannot generate a scene")
	root.add_child(scene)
	var skeletons := scene.find_children("*", "Skeleton3D", true, false)
	var players := scene.find_children("*", "AnimationPlayer", true, false)
	var meshes := scene.find_children("*", "MeshInstance3D", true, false)
	if skeletons.size() != 1 or players.size() != 1:
		_fail(file, "found %d skeletons and %d animation players, expected one of each" % [skeletons.size(), players.size()])
	else:
		var skeleton: Skeleton3D = skeletons[0]
		var player: AnimationPlayer = players[0]
		for mesh: MeshInstance3D in meshes:
			if not mesh.get_parent() is BoneAttachment3D and (mesh.skin == null or mesh.get_node_or_null(mesh.skeleton) != skeleton):
				_fail(file, "%s is not bound to the skeleton" % mesh.name)
		var report := PackedStringArray()
		for clip in player.get_animation_list():
			var animation := player.get_animation(clip)
			var moved := _motion(player, skeleton, clip, animation.length)
			report.append("%s %.0f°%s" % [clip, moved, " loop" if animation.loop_mode == Animation.LOOP_LINEAR else ""])
			if moved < 0.5:
				_fail(file, "%s does not move the skeleton" % clip)
		print("%s  %d bones  %d meshes  %s" % [file, skeleton.get_bone_count(), meshes.size(), ", ".join(report)])
	scene.free()


## Largest rotation in degrees, or travel in centimetres, that any bone makes away from the first pose.
func _motion(player: AnimationPlayer, skeleton: Skeleton3D, clip: String, length: float) -> float:
	var first: Array[Transform3D] = []
	var most := 0.0
	player.play(clip)
	for step in 25:
		player.seek(length * step / 25.0, true)
		for bone in skeleton.get_bone_count():
			var pose := skeleton.get_bone_pose(bone)
			if step == 0:
				first.append(pose)
			else:
				var angle := first[bone].basis.get_rotation_quaternion().angle_to(pose.basis.get_rotation_quaternion())
				most = maxf(most, maxf(rad_to_deg(angle), 100.0 * first[bone].origin.distance_to(pose.origin)))
	return most
