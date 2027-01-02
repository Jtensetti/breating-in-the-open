extends SceneTree
## Confirm all four individually skinned membranes decode as double-sided
## alpha surfaces with imported textures. Headless/CPU; no GPU sorting claim.
func _initialize() -> void:
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
	await process_frame
	var args := OS.get_cmdline_user_args()
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if args.size() != 1 or doc.append_from_file(args[0], state) != OK:
		quit(1)
		return
	var fig := doc.generate_scene(state)
	if fig == null:
		quit(1)
		return
	root.add_child(fig)
	var seen := 0
	var failed := false
	for mesh: MeshInstance3D in fig.find_children("*", "MeshInstance3D", true, false):
		if not "wing membrane" in mesh.name:
			continue
		seen += 1
		var m := mesh.mesh.surface_get_material(0) as BaseMaterial3D
		if mesh.skin == null or mesh.mesh.get_surface_count() != 1 or m == null or m.transparency != BaseMaterial3D.TRANSPARENCY_ALPHA_DEPTH_PRE_PASS or m.cull_mode != BaseMaterial3D.CULL_DISABLED or m.albedo_texture == null:
			failed = true
			continue
		print("MEMBRANE ", mesh.name, " skin=", mesh.skin != null, " texture=", m.albedo_texture.get_size(), " alpha_depth_prepass=true double_sided=true")
	fig.free()
	quit(1 if failed or seen != 4 else 0)
