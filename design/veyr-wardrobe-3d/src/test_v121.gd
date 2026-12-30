extends SceneTree
# Skin the imported working hand and lid. Measure the opening occupancy in the moving thigh frame.
func _initialize() -> void:
    await process_frame
    var path := OS.get_cmdline_user_args()[0]
    var document := GLTFDocument.new()
    var state := GLTFState.new()
    GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
    if document.append_from_file(path,state)!=OK:
        quit(1)
        return
    var figure := document.generate_scene(state)
    root.add_child(figure)
    var sk: Skeleton3D = figure.find_children("*","Skeleton3D",true,false)[0]
    var player: AnimationPlayer = figure.find_children("*","AnimationPlayer",true,false)[0]
    var watch := {}
    for instance: MeshInstance3D in figure.find_children("*","MeshInstance3D",true,false):
        var label := str(instance.name)
        if label not in ["Left digits","Left palm","Left pocket lid","Cowl"]:
            continue
        var binds := []
        for j in instance.skin.get_bind_count():
            var bone := sk.find_bone(instance.skin.get_bind_name(j))
            if bone < 0:
                bone = instance.skin.get_bind_bone(j)
            if bone < 0:
                quit(1)
                return
            binds.append([bone,instance.skin.get_bind_pose(j)])
        var arrays := []
        for surface in instance.mesh.get_surface_count():
            arrays.append(instance.mesh.surface_get_arrays(surface))
        watch[label]=[arrays,binds]
    if watch.size()!=4:
        printerr(watch.keys())
        quit(1)
        return
    var records := {}
    var errors := 0
    var mouth_i := sk.find_bone("PocketMouth")
    var thigh_i := sk.find_bone("thigh.L")
    var gaze_i := sk.find_bone("Gaze")
    for clip in player.get_animation_list():
        var duration := player.get_animation(clip).length
        var count := roundi(duration*30)
        var motion = {}
        var first_points = {}
        var ranges := {"gaze_azimuth_deg":[INF,-INF],"gaze_elevation_deg":[INF,-INF],"pocket_tip_depth_mm":[INF,-INF],"pocket_contained_vertices":[INF,-INF]}
        player.play(clip)
        for frame in count+1:
            player.seek(duration*frame/count,true)
            sk.force_update_all_bone_transforms()
            var mouth := sk.get_bone_global_pose(mouth_i).origin
            var down := sk.get_bone_global_pose(mouth_i).basis.y.normalized()
            var thigh := sk.get_bone_global_pose(thigh_i)*sk.get_bone_global_rest(thigh_i).affine_inverse()
            var lateral := (thigh.basis*Vector3(cos(.24),0,-sin(.24))).normalized()
            var depth_axis := down.cross(lateral).normalized()
            var gaze := sk.get_bone_global_pose(gaze_i).basis.y.normalized()
            var max_depth := -INF
            var inside := 0
            for key in watch:
                var transforms := []
                for item in watch[key][1]:
                    transforms.append(sk.get_bone_global_pose(item[0])*item[1])
                var verts := PackedVector3Array()
                for a in watch[key][0]:
                    var positions: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
                    var bones = a[Mesh.ARRAY_BONES]
                    var weights = a[Mesh.ARRAY_WEIGHTS]
                    var span := int(bones.size()/positions.size())
                    for i in positions.size():
                        var p := Vector3.ZERO
                        for k in range(i*span,(i+1)*span):
                            if weights[k]>0:
                                p += (transforms[bones[k]]*positions[i])*weights[k]
                        if not p.is_finite():
                            errors += 1
                        verts.append(p)
                        if key=="Left digits":
                            var rel := p-mouth
                            var z := rel.dot(down)
                            max_depth=maxf(max_depth,z*1000)
                            if z>0 and z<80*.0020821285 and absf(rel.dot(lateral))<40*.0020821285 and absf(rel.dot(depth_axis))<28*.0020821285:
                                inside+=1
                if frame==0:
                    first_points[key]=verts
                    motion[key]=0.0
                else:
                    for i in verts.size():
                        motion[key]=maxf(motion[key],verts[i].distance_to(first_points[key][i])*1000)
            var values := {"gaze_azimuth_deg":rad_to_deg(atan2(gaze.x,gaze.z)),"gaze_elevation_deg":rad_to_deg(asin(gaze.y)),"pocket_tip_depth_mm":max_depth,"pocket_contained_vertices":inside}
            for k in values:
                ranges[k][0]=minf(ranges[k][0],values[k])
                ranges[k][1]=maxf(ranges[k][1],values[k])
        records[clip]={"frames":count+1,"mesh_motion_mm":motion,"ranges":ranges}
        if str(clip).begins_with("action_"):
            if ranges.pocket_contained_vertices[1]<10 or absf(ranges.gaze_elevation_deg[1])>1.0 or ranges.gaze_azimuth_deg[1]-ranges.gaze_azimuth_deg[0]<28.0:
                errors+=1
    print("OPERATOR ",JSON.stringify({"version":Engine.get_version_info().string,"sha256":FileAccess.get_sha256(path),"clips":records,"errors":errors}))
    figure.free()
    quit(0 if records.size()==5 and errors==0 else 1)
