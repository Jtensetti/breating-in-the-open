extends SceneTree
# Move the imported fan node, including its mesh origin, around the same point as in Blender.
func _initialize() -> void:
    var args := OS.get_cmdline_user_args()
    var converter := GLTFDocumentExtensionConvertImporterMesh.new()
    GLTFDocument.register_gltf_document_extension(converter)
    var heights := {"613":1.12, "623":1.17, "633":1.15, "643":1.09}
    for code in args.slice(1):
        var doc := GLTFDocument.new()
        var state := GLTFState.new()
        if doc.append_from_file(args[0].path_join("glb").path_join(code+".glb"),state) != OK:
            quit(1)
            return
        var scene := doc.generate_scene(state)
        var fan := scene.find_child("Tail fan",true,false) as MeshInstance3D
        if not fan:
            quit(1)
            return
        var home := fan.transform
        var centre := Vector3(0,432,-66)*(float(heights[code])/910.0)
        var points := PackedVector3Array()
        for surface in fan.mesh.get_surface_count():
            points.append_array(fan.mesh.surface_get_arrays(surface)[Mesh.ARRAY_VERTEX])
        var bounds := []
        for axis in [Vector3.RIGHT,Vector3.UP]:
            for degrees in range(-24,25,4):
                var rotation := Basis(axis,deg_to_rad(degrees))
                fan.transform = Transform3D(rotation,centre-rotation*centre)*home
                var box := AABB(fan.transform*points[0],Vector3.ZERO)
                for p in points:
                    box=box.expand(fan.transform*p)
                var row := []
                for p in [box.position,box.end]:
                    for i in 3:
                        row.append(roundi(p[i]*1000))
                bounds.append(row)
        fan.transform=home
        print("FANS ",JSON.stringify({"id":code,"bounds_mm":bounds}))
        scene.free()
    GLTFDocument.unregister_gltf_document_extension(converter)
    quit(0)
