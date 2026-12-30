extends SceneTree
# V421. Seek exported tracks and skin the actual low hem and soles in pelvis heading space.
# godot --headless --script src/test_v421.gd -- /absolute/path/to/rigged/V421.glb

func _initialize() -> void:
    await process_frame
    var path = OS.get_cmdline_user_args()[0]
    var document := GLTFDocument.new()
    var state := GLTFState.new()
    GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
    if document.append_from_file(path, state) != OK:
        quit(1)
        return
    var figure := document.generate_scene(state)
    root.add_child(figure)
    var sk: Skeleton3D = figure.find_children("*","Skeleton3D",true,false)[0]
    var player: AnimationPlayer = figure.find_children("*","AnimationPlayer",true,false)[0]
    var watch := {}
    for instance: MeshInstance3D in figure.find_children("*","MeshInstance3D",true,false):
        var label := str(instance.name)
        if label not in ["West fall","Right sole","Left sole"]:
            continue
        var binds := []
        for j in instance.skin.get_bind_count():
            var bone = sk.find_bone(instance.skin.get_bind_name(j))
            if bone < 0:
                bone = instance.skin.get_bind_bone(j)
            if bone < 0:
                printerr("Missing bind")
                quit(1)
                return
            binds.append([bone,instance.skin.get_bind_pose(j)])
        if instance.mesh.get_surface_count() != 1:
            quit(1)
            return
        watch[label] = [instance.mesh.surface_get_arrays(0),binds]
    if watch.size()!=3:
        printerr(watch.keys())
        quit(1)
        return
    var joints := []
    for key in ["seal_01","seal_02","seal_03","seal_04","seal_05","shoulder_silk","silk_mid","silk_edge"]:
        joints.append(sk.find_bone(key))
    if -1 in joints:
        printerr("Missing spring")
        quit(1)
        return
    var records := {}
    var errors := 0
    for clip in player.get_animation_list():
        var duration = player.get_animation(clip).length
        var count = roundi(duration*30)
        var lowest_gap := INF
        var lowest_hem := INF
        var ground := INF
        var max_lift := -INF
        var excursions := []
        var first := []
        player.play(clip)
        for frame in count+1:
            player.seek(duration*frame/count,true)
            sk.force_update_all_bone_transforms()
            var root_pose := sk.get_bone_global_pose(sk.find_bone("hips"))
            var side := (root_pose.basis*sk.get_bone_global_rest(sk.find_bone("hips")).basis.inverse()).x.normalized()
            var hem_max := -INF
            var shoe_min := INF
            var sole_y := INF
            for j in joints.size():
                var q := sk.get_bone_pose_rotation(joints[j])
                if frame==0:
                    first.append(q)
                    excursions.append(0.0)
                excursions[j]=maxf(excursions[j],snappedf(rad_to_deg(q.angle_to(first[j])),.001))
            for key in watch:
                var a = watch[key][0]
                var transforms := []
                for item in watch[key][1]:
                    transforms.append(sk.get_bone_global_pose(item[0])*item[1])
                var positions: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
                var bones = a[Mesh.ARRAY_BONES]
                var weights = a[Mesh.ARRAY_WEIGHTS]
                var span = int(bones.size()/positions.size())
                for i in positions.size():
                    var p := Vector3.ZERO
                    for k in range(i*span,(i+1)*span):
                        if weights[k]>0:
                            p += (transforms[bones[k]]*positions[i])*weights[k]
                    if key=="West fall":
                        lowest_hem=minf(lowest_hem,p.y)
                        if p.y<.46:
                            hem_max=maxf(hem_max,side.dot(p))
                    else:
                        sole_y=minf(sole_y,p.y)
                        shoe_min=minf(shoe_min,side.dot(p))
            if not is_finite(hem_max) or not is_finite(shoe_min) or not is_finite(sole_y):
                errors+=1
            lowest_gap=minf(lowest_gap,shoe_min-hem_max)
            ground=minf(ground,sole_y)
            max_lift=maxf(max_lift,sole_y)
        records[clip]={"frames":count+1,"hem_height_mm":snappedf(lowest_hem*1000,.001),
            "side_gap_mm":snappedf(lowest_gap*1000,.001),"floor_mm":snappedf(ground*1000,.001),
            "max_lower_sole_mm":snappedf(max_lift*1000,.001),"spring_peak_deg":excursions}
        if lowest_gap<=0 or lowest_hem<0 or abs(ground)>.001 or (clip.begins_with("action") and excursions.min()<.1):
            errors+=1
    print("BUYER ",JSON.stringify({"version":Engine.get_version_info().string,"sha256":FileAccess.get_sha256(path),"clips":records,"errors":errors}))
    figure.free()
    quit(0 if records.size()==5 and errors==0 else 1)

