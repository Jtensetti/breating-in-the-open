extends SceneTree
# Replay all native imported GLB animation tracks; check transparency and
# independent garment/braided tassel motion in Godot 4.8 headless.
const ACT={"V112":"stairs","V212":"saddle"}
func _initialize() -> void:
    await process_frame
    var args := OS.get_cmdline_user_args()
    var converter := GLTFDocumentExtensionConvertImporterMesh.new()
    GLTFDocument.register_gltf_document_extension(converter)
    var errors := 0
    for code in args.slice(1):
        var path := args[0].path_join("rigged").path_join(code+".glb")
        var doc := GLTFDocument.new()
        var state := GLTFState.new()
        if doc.append_from_file(path,state)!=OK:
            errors+=1
            continue
        var fig := doc.generate_scene(state)
        root.add_child(fig)
        var sk: Skeleton3D=fig.find_children("*","Skeleton3D",true,false)[0]
        var p: AnimationPlayer=fig.find_children("*","AnimationPlayer",true,false)[0]
        var alpha := []
        for mesh: MeshInstance3D in fig.find_children("*","MeshInstance3D",true,false):
            for i in mesh.mesh.get_surface_count():
                var mat := mesh.mesh.surface_get_material(i) as StandardMaterial3D
                if mat and mat.transparency!=BaseMaterial3D.TRANSPARENCY_DISABLED:
                    var a := mat.albedo_color.a
                    if not a in alpha: alpha.append(a)
        if code=="V112":
            if not alpha.any(func(x):return absf(x-.48)<.01) or not alpha.any(func(x):return absf(x-.66)<.01):
                errors+=1
        var clips := {}
        var names := ["hips","head","thigh.L","thigh.R","hem.L","hem.R","sidehem.L","sidehem.R"]
        if code=="V212":names += ["beads.L","beads.R","drop.L","drop.R"]
        for clip in p.get_animation_list():
            var anim:=p.get_animation(clip)
            p.play(clip)
            var n:= roundi(anim.length*30)
            var homes := []
            var peaks := []
            for frame in n+1:
                p.seek(anim.length*frame/n,true)
                sk.force_update_all_bone_transforms()
                for i in names.size():
                    var j := sk.find_bone(names[i])
                    if j<0:
                        errors+=1
                        continue
                    var q := sk.get_bone_pose_rotation(j)
                    if frame==0:
                        homes.append(q)
                        peaks.append(0.)
                    else:peaks[i]=maxf(peaks[i],rad_to_deg(q.angle_to(homes[i])))
            var excursion:={}
            for i in names.size():excursion[names[i]]=peaks[i]
            clips[clip]={"frames":n+1,"local_excursion_deg":excursion}
        var action="action_"+code+"_"+ACT[code]
        if clips.size()!=5 or not action in clips:errors+=1
        elif code=="V112" and clips[action].local_excursion_deg["hem.L"]<10:errors+=1
        elif code=="V212" and clips[action].local_excursion_deg["head"]<25:errors+=1
        print("NAVE_VARIANT ",JSON.stringify({"id":code,"sha256":FileAccess.get_sha256(path),"version":Engine.get_version_info().string,"alpha_values":alpha,"clips":clips}))
        fig.free()
    quit(1 if errors else 0)
