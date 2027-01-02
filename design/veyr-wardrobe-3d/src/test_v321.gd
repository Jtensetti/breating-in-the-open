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
        if not (label.ends_with("apron") or label.ends_with("maple clog") or label=="Double sash" or label.ends_with("crescent hand")):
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
    if watch.size()!=9:
        printerr(watch.keys())
        quit(1)
        return
    var checks := {}
    var errors := 0
    var hip := sk.find_bone("hips")
    if hip<0:
        quit(1)
        return
    for clip in player.get_animation_list():
        var duration=player.get_animation(clip).length
        var count=roundi(duration*30)
        var lowest := INF
        var sole := INF
        var first := {}
        var displacement := {}
        var closest := INF
        player.play(clip)
        for f in count+1:
            player.seek(duration*f/count,true)
            sk.force_update_all_bone_transforms()
            var heading := sk.get_bone_global_pose(hip).affine_inverse()
            var bounds := {}
            for name in watch:
                var transforms := []
                for item in watch[name][1]:
                    transforms.append(sk.get_bone_global_pose(item[0])*item[1])
                var lo := Vector3(INF,INF,INF)
                var hi := -lo
                var cent := Vector3.ZERO
                var k := 0
                for a in watch[name][0]:
                    var positions: PackedVector3Array=a[Mesh.ARRAY_VERTEX]
                    var bones=a[Mesh.ARRAY_BONES]
                    var weights=a[Mesh.ARRAY_WEIGHTS]
                    var span=int(bones.size()/positions.size())
                    for i in positions.size():
                        var p := Vector3.ZERO
                        for j in range(i*span,(i+1)*span):
                            if weights[j]>0:
                                p+=(transforms[bones[j]]*positions[i])*weights[j]
                        if name.ends_with("apron"):
                            lowest=minf(lowest,p.y)
                        if name.ends_with("maple clog"):
                            sole=minf(sole,p.y)
                        var q:=heading*p
                        lo=lo.min(q);hi=hi.max(q);cent+=q;k+=1
                if k==0 or not lo.is_finite() or not hi.is_finite():
                    errors+=1
                    continue
                bounds[name]=[lo,hi]
                cent/=float(k)
                if f==0:
                    first[name]=cent
                    displacement[name]=0.0
                displacement[name]=maxf(displacement[name],1000*cent.distance_to(first[name]))
            if clip.begins_with("action"):
                var belt: Array=bounds["Double sash"]
                var centre: Vector3=(belt[0]+belt[1])/2.0
                for name in ["Left crescent hand","Right crescent hand"]:
                    var hand: Array=bounds[name]
                    var near: Vector3=centre.clamp(hand[0],hand[1])
                    closest=minf(closest,1000*near.distance_to(centre))
        var leaves := {}
        for name in displacement:
            if name.ends_with("apron"):
                leaves[name]=snappedf(displacement[name],.001)
        checks[clip]={"frames":count+1,"lowest_apron_mm":snappedf(lowest*1000,.001),
            "lowest_clog_mm":snappedf(sole*1000,.001),"leaf_relative_travel_mm":leaves,
            "sash_relative_travel_mm":snappedf(displacement["Double sash"],.001)}
        if clip.begins_with("action"):
            checks[clip]["closest_hand_box_to_sash_centre_mm"]=snappedf(closest,.001)
        if lowest<=0 or sole<-.001 or leaves.values().min()<.15 or displacement["Double sash"]>.1:
            errors+=1
    print("GLASS ",JSON.stringify({"version":Engine.get_version_info().string,"sha256":FileAccess.get_sha256(path),"clips":checks,"errors":errors}))
    actor.free()
    quit(0 if checks.size()==5 and errors==0 else 1)

