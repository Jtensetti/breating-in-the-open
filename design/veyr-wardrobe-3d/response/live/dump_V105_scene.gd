extends SceneTree

func _initialize() -> void:
	call_deferred("run")

func run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 1:
		quit(2)
		return
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if doc.append_from_file(args[0], state) != OK:
		quit(1)
		return
	var actor := doc.generate_scene(state)
	root.add_child(actor)
	var rig: Skeleton3D = actor.find_children("*", "Skeleton3D", true, false)[0]
	var player: AnimationPlayer = actor.find_children("*", "AnimationPlayer", true, false)[0]
	var bones: Array[String] = []
	for i in rig.get_bone_count():
		bones.append(rig.get_bone_name(i))
	var meshes: Dictionary = {}
	for node: MeshInstance3D in actor.find_children("*", "MeshInstance3D", true, false):
		var weighted: Dictionary = {}
		for surface in node.mesh.get_surface_count():
			var arrays := node.mesh.surface_get_arrays(surface)
			var joints = arrays[Mesh.ARRAY_BONES]
			var weights = arrays[Mesh.ARRAY_WEIGHTS]
			if joints == null or weights == null:
				continue
			for k in joints.size():
				if weights[k] <= 0.000001:
					continue
				var bind := int(joints[k])
				var bi := rig.find_bone(node.skin.get_bind_name(bind))
				if bi < 0:
					bi = node.skin.get_bind_bone(bind)
				if bi >= 0:
					weighted[rig.get_bone_name(bi)] = true
		meshes[String(node.name)] = weighted.keys()
	var animations: Dictionary = {}
	for name in player.get_animation_list():
		animations[String(name)] = player.get_animation(name).length
	print(JSON.stringify({"bones": bones, "meshes": meshes, "animations": animations}, "  "))
	actor.free()
	quit(0)
