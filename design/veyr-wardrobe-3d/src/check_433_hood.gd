extends SceneTree
# Confirm each production-distance imported hood retains both manual fold controls.
func _initialize() -> void:
    GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
    await process_frame
    var rows := []
    for path in OS.get_cmdline_user_args():
        var doc := GLTFDocument.new()
        var state := GLTFState.new()
        if doc.append_from_file(path, state) != OK:
            quit(2)
            return
        var scene := doc.generate_scene(state)
        root.add_child(scene)
        var found := false
        for mesh: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
            if mesh.get_blend_shape_count() == 0:
                continue
            if mesh.get_blend_shape_count() != 2 or mesh.skin == null:
                quit(3)
                return
            var names := []
            var defaults := []
            for i in mesh.get_blend_shape_count():
                names.append(str(mesh.mesh.get_blend_shape_name(i)))
                defaults.append(mesh.get_blend_shape_value(i))
                if absf(defaults[-1]) > 0.00001:
                    quit(7)
                    return
                mesh.set_blend_shape_value(i, 1.0)
                if absf(mesh.get_blend_shape_value(i) - 1.0) > 0.00001:
                    quit(4)
                    return
                mesh.set_blend_shape_value(i, 0.0)
            if not names.has("Lowered") or not names.has("Clearance"):
                quit(5)
                return
            rows.append({"file":path.get_file(), "tier":path.get_base_dir().get_file(), "mesh":str(mesh.name), "names":names, "default_values":defaults})
            found = true
        scene.free()
        if not found:
            quit(6)
            return
    print("GODOT_HOOD "+JSON.stringify(rows))
    quit(0)
