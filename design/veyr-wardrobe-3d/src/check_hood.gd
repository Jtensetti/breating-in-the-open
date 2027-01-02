extends SceneTree
# Inspect the actual Godot blend shape arrays in the imported GLB.
func _initialize() -> void:
    var args := OS.get_cmdline_user_args()
    var converter := GLTFDocumentExtensionConvertImporterMesh.new()
    GLTFDocument.register_gltf_document_extension(converter)
    for code in args.slice(1):
        var doc := GLTFDocument.new()
        var state := GLTFState.new()
        if doc.append_from_file(args[0].path_join("glb").path_join(code+".glb"),state) != OK:
            quit(1)
            return
        var scene := doc.generate_scene(state)
        var hood := scene.find_child("Folding hood",true,false) as MeshInstance3D
        if not hood or hood.get_blend_shape_count()!=2 or hood.find_blend_shape_by_name("Clearance")!=1 or hood.find_blend_shape_by_name("Lowered")!=0:
            printerr("Missing hood key on ",code)
            quit(1)
            return
        var mesh := hood.mesh as ArrayMesh
        var base_top := -INF
        var folded_top := -INF
        var moved := 0
        var peaks := PackedFloat32Array()
        peaks.resize(21)
        peaks.fill(-INF)
        for surf in mesh.get_surface_count():
            var pts: PackedVector3Array = mesh.surface_get_arrays(surf)[Mesh.ARRAY_VERTEX]
            var key: PackedVector3Array = mesh.surface_get_blend_shape_arrays(surf)[0][Mesh.ARRAY_VERTEX]
            var mid: PackedVector3Array = mesh.surface_get_blend_shape_arrays(surf)[1][Mesh.ARRAY_VERTEX]
            for i in pts.size():
                var q := mid[i]
                if mesh.blend_shape_mode==Mesh.BLEND_SHAPE_MODE_RELATIVE:
                    q+=pts[i]
                var p := key[i]
                if mesh.blend_shape_mode==Mesh.BLEND_SHAPE_MODE_RELATIVE:
                    p+=pts[i]
                for j in 21:
                    var y := lerpf(pts[i].y,q.y,j*0.1) if j<=10 else lerpf(q.y,p.y,(j-10)*0.1)
                    peaks[j]=maxf(peaks[j],y)
                base_top=maxf(base_top,pts[i].y)
                folded_top=maxf(folded_top,p.y)
                if pts[i].distance_to(p)>0.001:
                    moved+=1
        var travel := []
        for j in 21:
            hood.set_blend_shape_value(1,1.0-absf(j*0.1-1))
            hood.set_blend_shape_value(0,maxf(0,j*0.1-1))
            travel.append(roundi(1000*(base_top-peaks[j])))
        var drop := roundi(1000*(base_top-folded_top))
        if moved<1000 or drop<150 or not is_equal_approx(hood.get_blend_shape_value(0),1.0):
            printerr("Check ",code," drop ",drop," moved ",moved)
            quit(1)
            return
        print("FOLD ",JSON.stringify({"id":code,"moved_over_1mm":moved,"drop_mm":drop,"top_offsets_mm":travel}))
        scene.free()
    GLTFDocument.unregister_gltf_document_extension(converter)
    quit(0)
