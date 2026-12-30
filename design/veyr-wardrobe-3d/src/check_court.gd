extends SceneTree
# Recreate each rigid probe on the imported mesh, in Y-up coordinates.
# Read only the section and pivot from the fixture. The runner compares bounds.
func _initialize() -> void:
    var args := OS.get_cmdline_user_args()
    var converter := GLTFDocumentExtensionConvertImporterMesh.new()
    GLTFDocument.register_gltf_document_extension(converter)
    var checks = JSON.parse_string(FileAccess.get_file_as_string(args[0].path_join("production/court-checks.json")))
    var fixtures := {}
    for test in checks:
        fixtures[test.id] = test.probes
    for code in args.slice(1):
        var doc := GLTFDocument.new()
        var state := GLTFState.new()
        if doc.append_from_file(args[0].path_join("glb").path_join(code+".glb"),state) != OK:
            quit(1)
            return
        var scene := doc.generate_scene(state)
        if not scene:
            quit(1)
            return
        var alpha := {}
        var bounds := []
        for obj in scene.find_children("*","MeshInstance3D",true,false):
            var values := []
            for index in obj.mesh.get_surface_count():
                var mat := obj.get_active_material(index) as BaseMaterial3D
                if mat and mat.albedo_color.a < 0.999:
                    if mat.transparency not in [BaseMaterial3D.TRANSPARENCY_ALPHA,BaseMaterial3D.TRANSPARENCY_ALPHA_DEPTH_PRE_PASS]:
                        printerr("Missing alpha mode on ",obj.name)
                        quit(1)
                        return
                    values.append(roundi(mat.albedo_color.a*1000))
            if not values.is_empty():
                values.sort()
                alpha[str(obj.name)] = values
        for test in fixtures[code]:
            var part := scene.find_child(test.section,true,false) as MeshInstance3D
            if not part:
                printerr("Missing ",test.section)
                quit(1)
                return
            var home := part.transform
            var centre := Vector3(test.pivot_m[0],test.pivot_m[1],test.pivot_m[2])
            var points := PackedVector3Array()
            for surface in part.mesh.get_surface_count():
                points.append_array(part.mesh.surface_get_arrays(surface)[Mesh.ARRAY_VERTEX])
            var rows := []
            for degrees in range(-15,16,5):
                var rotation := Basis(Vector3.RIGHT,deg_to_rad(degrees))
                part.transform = Transform3D(rotation,centre-rotation*centre)*home
                var box := AABB(part.transform*points[0],Vector3.ZERO)
                for p in points:
                    box=box.expand(part.transform*p)
                var row := []
                for p in [box.position,box.end]:
                    for i in 3:
                        row.append(roundi(p[i]*1000))
                rows.append(row)
            part.transform = home
            bounds.append(rows)
        print("MASK ",JSON.stringify({"id":code,"bounds_mm":bounds,"alpha_milli":alpha}))
        scene.free()
    GLTFDocument.unregister_gltf_document_extension(converter)
    quit(0)

