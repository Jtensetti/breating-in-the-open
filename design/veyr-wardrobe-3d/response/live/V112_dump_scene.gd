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
	print("BONES ", rig.get_bone_count())
	for i in rig.get_bone_count():
		print(i, " ", rig.get_bone_name(i), " parent=", rig.get_bone_parent(i), " rest=", rig.get_bone_global_rest(i).origin)
	print("MESHES")
	for mesh: MeshInstance3D in actor.find_children("*", "MeshInstance3D", true, false):
		var used := {}
		var vertices := 0
		for surface in mesh.mesh.get_surface_count():
			var arrays := mesh.mesh.surface_get_arrays(surface)
			var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
			var joints = arrays[Mesh.ARRAY_BONES]
			var weights = arrays[Mesh.ARRAY_WEIGHTS]
			vertices += points.size()
			if joints != null and weights != null:
				for j in joints.size():
					if weights[j] > 0.00001:
						var bind := int(joints[j])
						var bone := rig.find_bone(mesh.skin.get_bind_name(bind))
						if bone < 0: bone = mesh.skin.get_bind_bone(bind)
						used[rig.get_bone_name(bone)] = true
		print(mesh.name, " vertices=", vertices, " bones=", used.keys())
	print("ANIMATIONS")
	for library_name in player.get_animation_library_list():
		var library := player.get_animation_library(library_name)
		for animation_name in library.get_animation_list():
			var animation := library.get_animation(animation_name)
			var paths := []
			for track in animation.get_track_count(): paths.append(String(animation.track_get_path(track)))
			print(animation_name, " length=", animation.length, " tracks=", animation.get_track_count(), " paths=", paths)
	actor.free()
	quit()
