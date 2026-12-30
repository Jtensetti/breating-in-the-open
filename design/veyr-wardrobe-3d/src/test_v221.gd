extends SceneTree
# Test the actual imported skin at each animation frame. Report the lowest
# point of each of the four independent leather leaves and their motion
# relative to the hip heading. The BVH test in Blender handles intersections.
func _initialize() -> void:
    await process_frame
    var path = OS.get_cmdline_user_args()[0]
    var document := GLTFDocument.new()
    var state := GLTFState.new()
    GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
    if document.append_from_file(path,state)!=OK:
        quit(1)
        return
    var actor := document.generate_scene(state)
    root.add_child(actor)
    var sk: Skeleton3D=actor.find_children("*","Skeleton3D",true,false)[0]
    var player: AnimationPlayer=actor.find_children("*","AnimationPlayer",true,false)[0]
    var watch := {}
    for instance: MeshInstance3D in actor.find_children("*","MeshInstance3D",true,false):
        var label := str(instance.name)
        if not (label in ["Wound roll","Tool flower","Market hood","Porcelain"] or label.ends_with("harness") or label.ends_with("wound end") or label.ends_with("riding boot")):
            continue
        if instance.skin==null:
            quit(1)
            return
        var binds := []
        for j in instance.skin.get_bind_count():
            var bone=sk.find_bone(instance.skin.get_bind_name(j))
            if bone<0: bone=instance.skin.get_bind_bone(j)
            if bone<0:
                quit(1)
                return
            binds.append([bone,instance.skin.get_bind_pose(j)])
        var surfaces := []
        for k in instance.mesh.get_surface_count():
            surfaces.append(instance.mesh.surface_get_arrays(k))
        watch[label]=[surfaces,binds]
    if watch.size()!=10:
        printerr(watch.keys())
        quit(1)
        return
    var checks := {}
    var errors := 0
    var unit := 2.035780/910.0
    var head := sk.find_bone("head")
    var hood := sk.find_bone("tent")
    var hip := sk.find_bone("hips")
    if min(head,min(hip,hood))<0:
        quit(1)
        return
    for clip in player.get_animation_list():
        var duration=player.get_animation(clip).length
        var count=roundi(duration*30)
        var lowest:=INF
        var gap:=INF
        var samples:=0
        var relative_max:=0.0
        var hood_max:=0.0
        var before:=Quaternion.IDENTITY
        var before_hood:=Quaternion.IDENTITY
        player.play(clip)
        for f in count+1:
            player.seek(duration*f/count,true)
            sk.force_update_all_bone_transforms()
            var h:=sk.get_bone_global_pose(hood).basis.get_rotation_quaternion()
            var relative:=h.inverse()*sk.get_bone_global_pose(head).basis.get_rotation_quaternion()
            if f==0:
                before=relative
                before_hood=sk.get_bone_pose_rotation(hood)
            relative_max=maxf(relative_max,rad_to_deg(before.angle_to(relative)))
            hood_max=maxf(hood_max,rad_to_deg(before_hood.angle_to(sk.get_bone_pose_rotation(hood))))
            for name in watch:
                var transforms := []
                for item in watch[name][1]:
                    transforms.append(sk.get_bone_global_pose(item[0])*item[1])
                for a in watch[name][0]:
                    var positions: PackedVector3Array=a[Mesh.ARRAY_VERTEX]
                    var bones: PackedInt32Array=a[Mesh.ARRAY_BONES]
                    var weights: PackedFloat32Array=a[Mesh.ARRAY_WEIGHTS]
                    var span=int(bones.size()/positions.size())
                    for i in positions.size():
                        var p := Vector3.ZERO
                        for j in range(i*span,(i+1)*span):
                            if weights[j]>0:
                                p+=(transforms[bones[j]]*positions[i])*weights[j]
                        if not p.is_finite():
                            errors+=1
                        if name.ends_with("riding boot"):
                            lowest=minf(lowest,p.y)
                        if clip.begins_with("action") and f>=15 and f<=50 and (name in ["Wound roll","Tool flower"] or name.ends_with("harness") or name.ends_with("wound end")):
                            if absf(p.x)<=67*unit and p.z>=-133*unit and p.z<=-43*unit:
                                gap=minf(gap,p.y-326*unit)
                                samples+=1
        checks[clip]={"frames":count+1,"sole_min_mm":snappedf(lowest*1000,.001),"head_relative_travel_deg":snappedf(relative_max,.001),"hood_travel_deg":snappedf(hood_max,.001)}
        if lowest<-.001 or hood_max<.05:
            errors+=1
        if clip.begins_with("action"):
            checks[clip]["cantle_vertices"]=samples
            checks[clip]["cantle_vertical_gap_mm"]=snappedf(gap*1000,.001)
            if samples==0 or gap<0 or relative_max<20:
                errors+=1
    print("SADDLE ",JSON.stringify({"version":Engine.get_version_info().string,"sha256":FileAccess.get_sha256(path),"clips":checks,"errors":errors}))
    actor.free()
    quit(0 if checks.size()==5 and errors==0 else 1)

