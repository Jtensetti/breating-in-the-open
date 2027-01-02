extends Node3D
## Read packaged GLBs directly. No game session, server, imported resources or gameplay events.
const FOLDER := "res://fauna/animated/"
const SINGLE := [&"SetDown", &"Claw"]
const SPEEDS := [0.25, 0.5, 1.0, 1.5]
var converter := GLTFDocumentExtensionConvertImporterMesh.new()
var camera := Camera3D.new()
var roster := OptionButton.new()
var clips := OptionButton.new()
var speeds := OptionButton.new()
var play := Button.new()
var scrub := HSlider.new()
var stamp := Label.new()
var model: Node3D
var player: AnimationPlayer
var skeleton: Skeleton3D
var clip: StringName
var duration := 1.0
var cursor := 0.0
var running := true
var target := Vector3.ZERO
var span := 1.0
var zoom := 1.0
var orbit := Vector2(0.65, 0.22)
var files := PackedStringArray()

func _ready() -> void:
    GLTFDocument.register_gltf_document_extension(converter)
    camera.projection = Camera3D.PROJECTION_ORTHOGONAL
    camera.near = 0.005
    camera.far = 250.0
    var env := Environment.new()
    env.background_mode = Environment.BG_COLOR
    env.background_color = Color("25343e")
    env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
    env.ambient_light_color = Color("dfebff")
    env.ambient_light_energy = 0.58
    camera.environment = env
    add_child(camera)
    camera.current = true
    for setup in [[Vector3(-3,4,4), 1.55, "ffebcf"], [Vector3(3,2,2), 0.51, "baddff"], [Vector3(2,3,-4), 1.25, "ffd79e"]]:
        var light := DirectionalLight3D.new()
        add_child(light)
        light.position = setup[0]
        light.light_energy = setup[1]
        light.light_color = Color(setup[2])
        light.look_at(Vector3.ZERO)
    for f in DirAccess.get_files_at(FOLDER):
        if f.ends_with(".glb"):
            files.append(f)
    files.sort()
    _controls()
    if files.is_empty():
        push_error("No animated GLBs in " + FOLDER)
        get_tree().quit(1)
        return
    get_viewport().size_changed.connect(_compose)
    if "--check" in OS.get_cmdline_user_args():
        _check()
    else:
        _choose(maxi(0, files.find("Gallopenny.glb")))

func _exit_tree() -> void:
    GLTFDocument.unregister_gltf_document_extension(converter)

func _controls() -> void:
    var canvas := CanvasLayer.new()
    add_child(canvas)
    var panel := PanelContainer.new()
    canvas.add_child(panel)
    panel.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
    panel.grow_vertical = Control.GROW_DIRECTION_BEGIN
    panel.offset_left = 18
    panel.offset_right = -18
    panel.offset_bottom = -18
    var bg := StyleBoxFlat.new()
    bg.bg_color = Color("15212bea")
    bg.set_corner_radius_all(8)
    bg.set_content_margin_all(12)
    panel.add_theme_stylebox_override("panel",bg)
    var row := HBoxContainer.new()
    row.add_theme_constant_override("separation",12)
    panel.add_child(row)
    for field in [roster, clips, play, scrub, stamp, speeds]:
        row.add_child(field)
        field.custom_minimum_size = Vector2(95,40)
    roster.custom_minimum_size.x = 178
    clips.custom_minimum_size.x = 185
    for f in files:
        roster.add_item(f.get_basename())
    for rate in SPEEDS:
        speeds.add_item(str(rate) + "×")
    speeds.select(2)
    scrub.min_value = 0.0
    scrub.max_value = 1.0
    scrub.step = 0.0001
    scrub.size_flags_horizontal = Control.SIZE_EXPAND_FILL
    stamp.custom_minimum_size.x = 134
    stamp.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
    roster.item_selected.connect(_choose)
    clips.item_selected.connect(_start)
    play.pressed.connect(_toggle)
    scrub.value_changed.connect(_seek)

func _choose(index: int) -> bool:
    var doc := GLTFDocument.new()
    var state := GLTFState.new()
    var path := FOLDER + files[index]
    if doc.append_from_file(path, state) != OK:
        push_error(path)
        return false
    var next := doc.generate_scene(state) as Node3D
    add_child(next)
    var meshes := next.find_children("*","MeshInstance3D",true,false)
    var players := next.find_children("*","AnimationPlayer",true,false)
    var rigs := next.find_children("*","Skeleton3D",true,false)
    if meshes.size()!=1 or players.size()!=1 or rigs.size()!=1:
        next.free()
        push_error("Unexpected rig " + path)
        return false
    if model:
        model.free()
    model = next
    player = players[0]
    skeleton = rigs[0]
    player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
    var bounds: AABB = meshes[0].global_transform * meshes[0].get_aabb()
    span = bounds.get_longest_axis_size()
    target = bounds.get_center()
    roster.select(index)
    clips.clear()
    clips.add_item("Idle")
    for key in player.get_animation_list():
        if key != "Idle":
            clips.add_item(key)
    zoom = 1.0
    _compose()
    _start(0)
    return true

func _compose() -> void:
    var view := get_viewport().get_visible_rect().size
    var radius := 3.0 * span
    camera.size = 1.55 * span * maxf(1.0,view.y/view.x) / zoom
    camera.position = target + radius * Vector3(sin(orbit.x)*cos(orbit.y),sin(orbit.y),cos(orbit.x)*cos(orbit.y))
    camera.look_at(target)
    camera.position -= camera.global_basis.y * camera.size * 0.05

func _start(index: int) -> void:
    clips.select(index)
    clip = clips.get_item_text(index)
    player.stop()
    skeleton.reset_bone_poses()
    player.play(clip)
    duration = player.get_animation(clip).length
    running = true
    cursor = 0
    _sample()

func _toggle() -> void:
    running = not running
    if running and cursor>=duration:
        cursor=0
    _sample()

func _seek(value: float) -> void:
    cursor = value * duration
    running = false
    _sample()

func _sample() -> void:
    player.seek(cursor,true)
    scrub.set_value_no_signal(cursor/duration)
    stamp.text = "%.2f / %.2f s" % [cursor,duration]
    play.text = "Pause" if running else ("Replay" if cursor>=duration else "Play")

func _process(delta: float) -> void:
    if player and running:
        cursor += delta * SPEEDS[speeds.selected]
        if cursor>=duration:
            if clip in SINGLE:
                cursor = duration
                running = false
            else:
                cursor = fmod(cursor,duration)
        _sample()

func _unhandled_input(event: InputEvent) -> void:
    if event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_LEFT:
        orbit.x -= event.relative.x*0.008
        orbit.y = clampf(orbit.y+event.relative.y*0.008,-1.45,1.45)
        _compose()
    if event is InputEventMouseButton and event.pressed:
        if event.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
            zoom = clampf(zoom * (1.13 if event.button_index==MOUSE_BUTTON_WHEEL_UP else 1.0/1.13),.4,6)
            _compose()
    if event is InputEventKey and event.pressed and not event.echo:
        match event.keycode:
            KEY_SPACE: _toggle()
            KEY_R:
                orbit = Vector2(.65,.22)
                zoom=1
                _compose()
            KEY_ESCAPE: get_tree().quit()

func _check() -> void:
    var count := 0
    for i in files.size():
        if not _choose(i) or span<=0.01 or not camera.transform.is_finite():
            get_tree().quit(1)
            return
        for c in clips.item_count:
            _start(c)
            var initial: Array[Transform3D] = []
            for bone in skeleton.get_bone_count():
                initial.append(skeleton.get_bone_global_pose(bone))
            _seek(.37)
            var moving := false
            for bone in skeleton.get_bone_count():
                var now := skeleton.get_bone_global_pose(bone)
                if not initial[bone].is_equal_approx(now):
                    moving=true
            if not moving:
                push_error(files[i]+" did not move in "+clip)
                get_tree().quit(1)
                return
            if running or absf(cursor/duration-.37)>.0001 or not skeleton.get_bone_global_pose(0).is_finite():
                get_tree().quit(1)
                return
            _toggle()
            _process(duration)
            if running == (clip in SINGLE):
                get_tree().quit(1)
                return
            count+=1
    print("Viewer checked %d figures and %d clips" % [files.size(),count])
    get_tree().quit(0 if count==48 and files.size()==21 else 1)
