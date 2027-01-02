extends SceneTree

func _initialize() -> void:
	call_deferred("run")

func run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 1:
		quit(2)
		return
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
	var document := GLTFDocument.new()
	var state := GLTFState.new()
	if document.append_from_file(args[0], state) != OK:
		quit(1)
		return
	var actor := document.generate_scene(state)
	root.add_child(actor)
	var rig: Skeleton3D = actor.find_children("*", "Skeleton3D", true, false)[0]
	var player: AnimationPlayer = actor.find_children("*", "AnimationPlayer", true, false)[0]
	print("SHA ", FileAccess.get_sha256(args[0]))
	print("BONES ", rig.get_bone_count())
	for i in rig.get_bone_count():
		print("B ", i, " ", rig.get_bone_name(i), " parent=", rig.get_bone_parent(i), " rest=", rig.get_bone_global_rest(i).origin)
	for mesh: MeshInstance3D in actor.find_children("*", "MeshInstance3D", true, false):
		var binds := PackedStringArray()
		if mesh.skin:
			for i in mesh.skin.get_bind_count():
				binds.append(mesh.skin.get_bind_name(i))
		print("M ", mesh.name, " surfaces=", mesh.mesh.get_surface_count(), " binds=", binds)
	for name in player.get_animation_list():
		var animation := player.get_animation(name)
		var keyed := PackedStringArray()
		for i in animation.get_track_count():
			var path := String(animation.track_get_path(i))
			if ":" in path:
				var bone := path.split(":")[-1]
				if bone not in keyed:
					keyed.append(bone)
		print("A ", name, " length=", animation.length, " keyed=", keyed)
	quit()
