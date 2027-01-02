extends SceneTree
# Standalone animated LOD preview; no game project scene or importer changes.
# godot --script lod/preview_lod.gd -- /absolute/wardrobe/directory V121
# Add --check for the transition/phase test.
var scenes: Array[Node3D] = []
var players: Array[AnimationPlayer] = []
var rigs: Array[Skeleton3D] = []
var cameras: Camera3D
var active := 0
var distance := 10.0
var angle := 0.0
var time := 0.0
var clip := "walk-loop"
var speed := 1.0
var held := false
var test_mode := false
var errors := 0
var switches: Array = []

func _initialize() -> void:
    await process_frame
    var a := OS.get_cmdline_user_args()
    if a.size()<2:
        quit(2)
        return
    test_mode=a.has("--check")
    GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
    for f in ["rigged","lod/40m","lod/120m"]:
        var path: String=a[0].path_join(f).path_join(a[1]+".glb")
        var state:=GLTFState.new()
        var doc:=GLTFDocument.new()
        if doc.append_from_file(path,state)!=OK:
            printerr("Failed import ",path)
            quit(2)
            return
        var n: Node3D=doc.generate_scene(state)
        root.add_child(n)
        scenes.append(n)
        var p: AnimationPlayer=n.find_children("*","AnimationPlayer",true,false)[0]
        players.append(p)
        rigs.append(n.find_children("*","Skeleton3D",true,false)[0])
        n.visible=false
        p.active=false
    var names:=players[0].get_animation_list()
    for p in players:
        if p.get_animation_list()!=names:
            errors+=1
        for name in names:
            if absf(p.get_animation(name).length-players[0].get_animation(name).length)>.001:
                errors+=1
    scenes[0].visible=true
    players[0].active=true
    select_clip(clip)
    if test_mode:
        # Distances intentionally cross hysteresis boundaries in both directions.
        # Each step advances the current clip, then checks the exact new time.
        for dist in [10.0,41.0,43.0,39.0,37.0,35.0,43.0,121.0,125.0,116.0,114.0,43.0,37.0,10.0]:
            tick(.137,dist)
        if switches.size()!=6 or active!=0:
            errors+=1
        for name in names:
            select_clip(name)
            tick(.225,125)
            tick(.137,10)
        print("LOD_SWITCH ",JSON.stringify({"version":Engine.get_version_info().string,"id":a[1],"clips":names,"switches":switches,"errors":errors}))
        quit(0 if errors==0 else 1)
        return
    cameras=Camera3D.new()
    cameras.fov=37
    root.add_child(cameras)
    var w:=WorldEnvironment.new()
    w.environment=Environment.new()
    w.environment.background_mode=Environment.BG_COLOR
    w.environment.background_color=Color("4e5e6a")
    w.environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
    w.environment.ambient_light_color=Color("f7eadb")
    w.environment.ambient_light_energy=.7
    root.add_child(w)
    var l:=DirectionalLight3D.new()
    l.rotation_degrees=Vector3(-42,30,0)
    root.add_child(l)
    root.window_input.connect(input_key)

func select_clip(name: String) -> void:
    clip=name
    time=0.0
    var p:=players[active]
    # A track constant at rest may be skipped by Godot's glTF importer.
    # Reset all local poses before switching clips, rather than carrying
    # an unkeyed joint's previous action into the next clip.
    p.stop()
    rigs[active].reset_bone_poses()
    p.play(clip)
    p.seek(time,true)
    p.pause()

# Godot disambiguates the close mesh named Seat and its attachment bone;
# consolidated LOD imports no longer have that duplicate node name.
func canonical(name: String) -> String:
    return name.trim_suffix("_2") if name=="Seat_2" or name.match("Spoon cloth ??_2") else name

func desired(d: float) -> int:
    if active==0:
        if d>=124.0:return 2
        if d>=42.0:return 1
        return 0
    if active==1:
        if d>=124.0:return 2
        if d<=36.0:return 0
        return 1
    if d<=36.0:return 0
    if d<=114.0:return 1
    return 2

func tick(delta: float,d: float) -> void:
    var duration:=players[active].get_animation(clip).length
    if not held:
        time=fposmod(time+delta*speed,duration)
    var next:=desired(d)
    if next!=active:
        var old:=active
        players[old].play(clip)
        players[old].seek(time,true)
        players[old].pause()
        rigs[old].force_update_all_bone_transforms()
        var before: Dictionary={}
        for i in rigs[old].get_bone_count():
            before[canonical(rigs[old].get_bone_name(i))]=rigs[old].get_bone_global_pose(i)
        players[old].stop(true)
        players[old].active=false
        scenes[old].visible=false
        active=next
        var p:=players[active]
        p.active=true
        # Hidden tier may still have the last played clip's local pose.
        p.stop()
        rigs[active].reset_bone_poses()
        p.play(clip)
        p.seek(time,true)
        p.pause()
        scenes[active].visible=true
        var mismatch:=absf(p.current_animation_position-time)
        rigs[active].force_update_all_bone_transforms()
        var pos_err:=0.0
        var angle_err:=0.0
        for i in rigs[active].get_bone_count():
            var name:=canonical(rigs[active].get_bone_name(i))
            if not before.has(name):
                errors+=1
                continue
            var prev: Transform3D=before[name]
            var now:=rigs[active].get_bone_global_pose(i)
            pos_err=maxf(pos_err,1000*prev.origin.distance_to(now.origin))
            angle_err=maxf(angle_err,rad_to_deg(prev.basis.get_rotation_quaternion().angle_to(now.basis.get_rotation_quaternion())))
        if pos_err>10.0 or angle_err>1.0:errors+=1
        # Paused AnimationPlayer retains assigned clip and time in Godot.
        if mismatch>.001:
            errors+=1
        switches.append({"from":old,"to":active,"distance_m":d,"clip":clip,
            "phase_s":snappedf(time,.000001),"time_error_s":snappedf(mismatch,.000001),"max_bone_origin_error_mm":snappedf(pos_err,.001),"max_bone_angle_error_deg":snappedf(angle_err,.001)})
    else:
        var p:=players[active]
        p.play(clip)
        p.seek(time,true)
        p.pause()
    var total:=0
    for i in scenes.size():
        if scenes[i].visible:total+=1
        if i!=active and players[i].active:errors+=1
    if total!=1:errors+=1

func _process(delta: float) -> bool:
    if cameras:
        angle+=delta*Input.get_axis("ui_left","ui_right")
        distance=clampf(distance+delta*Input.get_axis("ui_up","ui_down")*maxf(2,distance*.75),4,150)
        tick(delta,distance)
        cameras.position=Vector3(distance*sin(angle),1.0,distance*cos(angle))
        cameras.look_at(Vector3(0,.94,0))
        root.title="Veyr LOD preview — %dm  ·  tier %d  ·  %s  ·  arrows / space / 1–5" % [roundi(distance),active,clip]
    return false

func input_key(event: InputEvent) -> void:
    if event is InputEventKey and event.pressed and not event.echo:
        if event.keycode==KEY_SPACE:held=not held
        if event.keycode>=KEY_1 and event.keycode<=KEY_5:
            select_clip(players[0].get_animation_list()[event.keycode-KEY_1])

