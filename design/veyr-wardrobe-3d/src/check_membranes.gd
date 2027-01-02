extends SceneTree
# Inspect the actual Godot materials after GLTFDocument builds each scene.
# This checks import settings only. It does not evaluate depth sorting.

func _initialize() -> void:
    var args := OS.get_cmdline_user_args()
    if args.size() < 2:
        printerr("Pass the 3D directory and at least one plate ID")
        quit(1)
        return
    var folder := args[0]
    var failed := false
    var converter := GLTFDocumentExtensionConvertImporterMesh.new()
    GLTFDocument.register_gltf_document_extension(converter)
    for code in args.slice(1):
        var doc := GLTFDocument.new()
        var state := GLTFState.new()
        var path := folder.path_join("glb").path_join(code + ".glb")
        if doc.append_from_file(path, state) != OK:
            printerr("Cannot open ", path)
            failed = true
            continue
        var scene := doc.generate_scene(state)
        if scene == null:
            failed = true
            continue
        var data := {}
        var pending := [scene]
        while not pending.is_empty():
            var node: Node = pending.pop_back()
            pending.append_array(node.get_children())
            if not node is MeshInstance3D:
                continue
            var name := str(node.name)
            if not name.to_lower().ends_with("wing"):
                continue
            var values := []
            var solid := 0
            var modes := []
            for i in node.mesh.get_surface_count():
                var mat := node.get_active_material(i) as BaseMaterial3D
                if mat == null:
                    failed = true
                    continue
                var alpha := mat.albedo_color.a
                if mat.transparency == BaseMaterial3D.TRANSPARENCY_DISABLED and is_equal_approx(alpha, 1.0):
                    solid += 1
                elif mat.transparency in [BaseMaterial3D.TRANSPARENCY_ALPHA, BaseMaterial3D.TRANSPARENCY_ALPHA_DEPTH_PRE_PASS] and alpha > 0.0 and alpha < 1.0:
                    modes.append("alpha" if mat.transparency == BaseMaterial3D.TRANSPARENCY_ALPHA else "alpha_depth_prepass")
                    values.append(snappedf(alpha, 0.001))
                else:
                    printerr("Unexpected transparency mode ", code, " ", name, " ", mat.transparency, " ", alpha)
                    failed = true
            if values.is_empty() or solid == 0:
                failed = true

            data[name] = {"alpha":values, "blend_modes":modes, "opaque_surfaces":solid}
        scene.free()
        if data.size() != 4:
            failed = true
        print("MEMBRANES ", JSON.stringify({"id":code, "wings":data}, "", true))
    GLTFDocument.unregister_gltf_document_extension(converter)
    quit(1 if failed else 0)
