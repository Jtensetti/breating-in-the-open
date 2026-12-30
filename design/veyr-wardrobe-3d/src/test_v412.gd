extends SceneTree
# Skin actual packed vertex arrays of imported V412 for the bow.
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
        if not (label.ends_with("lilies") or label.ends_with("crescent hand") or label.ends_with("mourning boot")):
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
    if watch.size()!=6:
        printerr(watch.keys())
        quit(1)
        return
    var checks := {}
    var errors := 0
    var chest:=sk.find_bone("chest")
    var lily_left:=sk.find_bone("lily.L")
    var lily_right:=sk.find_bone("lily.R")
    if min(chest,min(lily_left,lily_right))<0:
        quit(1)
        return
    for clip in player.get_animation_list():
        var duration=player.get_animation(clip).length
        var count=roundi(duration*30)
        var lowest:=INF
        var gap:=INF
        var chest_max:=0.0
        var lily_peaks:=[0,0]
        var lily_max:=[0.0,0.0]
        var before:=Quaternion.IDENTITY
        var before_lily:=[Quaternion.IDENTITY,Quaternion.IDENTITY]
        player.play(clip)
        for f in count+1:
            player.seek(duration*f/count,true)
            sk.force_update_all_bone_transforms()
            var q:=sk.get_bone_global_pose(chest).basis.get_rotation_quaternion()
            var l=[sk.get_bone_pose_rotation(lily_left),sk.get_bone_pose_rotation(lily_right)]
            if f==0:
                before=q
                before_lily=l.duplicate()
            chest_max=maxf(chest_max,rad_to_deg(before.angle_to(q)))
            for j in 2:
                var a=rad_to_deg(before_lily[j].angle_to(l[j]))
                if a>lily_max[j]:
                    lily_max[j]=a
                    lily_peaks[j]=f
            var hands={}
            for name in watch:
                var transforms := []
                for item in watch[name][1]:
                    transforms.append(sk.get_bone_global_pose(item[0])*item[1])
                var positions_world:=PackedVector3Array()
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
                        if name.ends_with("mourning boot"):
                            lowest=minf(lowest,p.y)
                        if clip.begins_with("action") and f==32 and name.ends_with("crescent hand"):
                            positions_world.append(p)
                if not positions_world.is_empty():
                    hands[name]=positions_world
            if hands.size()==2:
                for a in hands["Left crescent hand"]:
                    for b in hands["Right crescent hand"]:
                        gap=minf(gap,a.distance_to(b))
        checks[clip]={"frames":count+1,"sole_min_mm":snappedf(lowest*1000,.001),"chest_travel_deg":snappedf(chest_max,.001),"lily_travel_deg":lily_max,"lily_peak_frames":lily_peaks}
        if lowest<-.001 or lily_max.min()<.05:
            errors+=1
        if clip.begins_with("action"):
            checks[clip]["bow_hand_vertex_gap_mm"]=snappedf(gap*1000,.001)
            if gap<.0005 or gap>.04 or chest_max<25 or lily_max.min()<12 or abs(lily_peaks[0]-lily_peaks[1])<3:
                errors+=1
    print("MEMORIAL ",JSON.stringify({"version":Engine.get_version_info().string,"sha256":FileAccess.get_sha256(path),"clips":checks,"errors":errors}))
    actor.free()
    quit(0 if checks.size()==5 and errors==0 else 1)

