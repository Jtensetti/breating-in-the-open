extends SceneTree

func _initialize() -> void:
	call_deferred("run")

func run() -> void:
	var path := "design/veyr-wardrobe-3d/rigged/V123.glb"
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if doc.append_from_file(path, state) != OK:
		quit(1); return
	var actor := doc.generate_scene(state)
	root.add_child(actor)
	var rig: Skeleton3D = actor.find_children("*", "Skeleton3D", true, false)[0]
	var player: AnimationPlayer = actor.find_children("*", "AnimationPlayer", true, false)[0]
	print("SHA ", FileAccess.get_sha256(path))
	for i in rig.get_bone_count():
		print("BONE ", i, " ", rig.get_bone_name(i), " parent=", rig.get_bone_name(rig.get_bone_parent(i)) if rig.get_bone_parent(i) >= 0 else "-")
	for mesh: MeshInstance3D in actor.find_children("*", "MeshInstance3D", true, false):
		print("MESH ", mesh.name, " vertices=", mesh.mesh.get_faces().size())
	for name in player.get_animation_list():
		print("CLIP ", name, " length=", player.get_animation(name).length)
	quit()
