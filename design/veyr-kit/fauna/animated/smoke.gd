extends SceneTree
# Run from the animated directory with godot --headless --script "$PWD/smoke.gd" -- "$PWD".
var fail_count := 0
var clip_count := 0
var tested := 0

func _initialize() -> void:
    run.call_deferred()

func require(ok: bool, message: String) -> void:
    if not ok:
        push_error(message)
        fail_count += 1

func inspect_asset(path: String) -> void:
    var doc := GLTFDocument.new()
    var state := GLTFState.new()
    var err := doc.append_from_file(path, state)
    require(err == OK, "GLB import failed " + path)
    if err != OK:
        return
    var scene := doc.generate_scene(state)
    root.add_child(scene)
    var skels := scene.find_children("*","Skeleton3D",true,false)
    var players := scene.find_children("*","AnimationPlayer",true,false)
    var meshes := scene.find_children("*","MeshInstance3D",true,false)
    require(skels.size()==1 and players.size()==1 and meshes.size()>0,path)
    if skels.size()!=1 or players.size()!=1:
        scene.free()
        return
    var skeleton: Skeleton3D = skels[0]
    var player: AnimationPlayer = players[0]
    var clips := player.get_animation_list()
    require(clips.size()>=2 and skeleton.get_bone_count()>=3,"No usable rig " + path)
    for mesh in meshes:
        require(mesh.skin != null and mesh.get_node_or_null(mesh.skeleton) == skeleton, "Unbound mesh " + str(mesh))
    for clip in clips:
        var anim := player.get_animation(clip)
        var changed := false
        var start: Array[Transform3D] = []
        skeleton.reset_bone_poses()
        player.play(clip)
        for k in 17:
            player.seek(anim.length * k / 16.0,true)
            player.advance(0)
            for i in skeleton.get_bone_count():
                var p := skeleton.get_bone_global_pose(i)
                require(p.is_finite(),path+" nonfinite pose")
                if k==0:
                    start.append(p)
                elif not start[i].is_equal_approx(p):
                    changed=true
        require(changed,path+" static clip "+clip)
        clip_count+=1
        player.stop()
    print(path.get_file().get_basename(), " bones=",skeleton.get_bone_count()," clips=",clips)
    scene.free()
    tested+=1

func run() -> void:
    GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
    var dir := OS.get_cmdline_user_args()[0]
    for file in DirAccess.get_files_at(dir):
        if file.ends_with(".glb"):
            inspect_asset(dir.path_join(file))
    require(tested==21 and clip_count==48, "Expected all 21 rigs and 48 clips")
    print("Godot ", Engine.get_version_info().string, " | GLBs ",tested," | clips ",clip_count," | failures ",fail_count)
    quit(1 if fail_count else 0)
