extends SceneTree
# Standalone preview, outside the playable project.
# godot --script src/preview_v121.gd -- /absolute/path/to/rigged/V121.glb

var CLIPS := ["idle-loop","walk-loop","run-loop","turn"]
var player: AnimationPlayer
var camera: Camera3D
var angle := 0.0
var distance := 3.75
var current := 4

func _initialize() -> void:
    await process_frame
    var args := OS.get_cmdline_user_args()
    var doc := GLTFDocument.new()
    var state := GLTFState.new()
    GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
    if args.is_empty() or doc.append_from_file(args[0],state)!=OK:
        quit(1)
        return
    var figure := doc.generate_scene(state)
    root.add_child(figure)
    player = figure.find_children("*","AnimationPlayer",true,false)[0]
    for clip in player.get_animation_list():
        if str(clip).begins_with("action_"):
            CLIPS.append(str(clip))
    if CLIPS.size()!=5:
        quit(1)
        return
    camera = Camera3D.new()
    root.add_child(camera)
    camera.fov = 37
    var world := WorldEnvironment.new()
    world.environment = Environment.new()
    world.environment.background_mode = Environment.BG_COLOR
    world.environment.background_color = Color("56626b")
    world.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
    world.environment.ambient_light_color = Color("faf2e2")
    world.environment.ambient_light_energy = .66
    root.add_child(world)
    for k in [1,-1]:
        var light := DirectionalLight3D.new()
        light.rotation_degrees = Vector3(-40,31 if k>0 else 207,0)
        light.light_energy = 1.15 if k>0 else .7
        root.add_child(light)
    var floor_mesh := MeshInstance3D.new()
    floor_mesh.mesh = PlaneMesh.new()
    root.add_child(floor_mesh)
    player.animation_finished.connect(func(_name): player.play(CLIPS[current]))
    root.window_input.connect(_input)
    select_clip(4)
    if "--check" in args:
        for i in CLIPS.size():
            select_clip(i)
            player.advance(.2)
            if player.current_animation!=CLIPS[i] or player.current_animation_position<.19:
                quit(1)
                return
        print("Five preview clips ready.")
        quit()

func select_clip(index: int) -> void:
    current=index
    player.play(CLIPS[current])
    root.title="Signal Light Operator   /   "+CLIPS[current]+"   /   1–5 clip    arrows orbit and zoom    space pause"

func _process(delta: float) -> bool:
    if camera:
        angle += delta*Input.get_axis("ui_left","ui_right")
        distance = clampf(distance+delta*Input.get_axis("ui_up","ui_down"),1.1,6)
        camera.position = Vector3(distance*sin(angle),1.16,distance*cos(angle))
        camera.look_at(Vector3(0,.94,0))
    return false

func _input(event: InputEvent) -> void:
    if player and event is InputEventKey and event.pressed and not event.echo:
        if event.keycode>=KEY_1 and event.keycode<=KEY_5:
            select_clip(event.keycode-KEY_1)
        if event.keycode==KEY_SPACE:
            player.speed_scale=1.0-player.speed_scale

