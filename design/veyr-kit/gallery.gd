extends Node3D
## Standalone model browser. Reads original binary glTFs on disk, no import cache.

const Folio := preload("res://folio.gd")
const Landscape := preload("res://landscape.gd")
const Turntable := preload("res://turntable.gd")
const Anchors := preload("res://anchors.gd")
const People := preload("res://people/pose.gd")
const Fauna := preload("res://fauna/pose.gd")
const DIRS := ["people", "fauna", "props"]
const LEADS := ["Traveler", "Ward", "Weaver", "Windshot", "Steamer"]
const DEFAULT_ZOOM := 1.0

var camera := Camera3D.new()
var turntable := Turntable.new()
var sky := Landscape.new()
var menu := Folio.new()
var anchors := Anchors.new()
var lights: Array[DirectionalLight3D] = []
var choices := [[], [], []]
var remembered := [0, 0, 0]
var group := -1
var chosen := -1
var figure: Node3D
var extent := Vector3.ZERO
var clock := 0.0
var orbit := Vector2.ZERO
var drag := 0
var pan := Vector2.ZERO
var zoom := DEFAULT_ZOOM


func _ready() -> void:
	_scan()
	_studio()
	_layer(sky, -1)
	_layer(anchors, 1)
	anchors.camera = camera
	menu.sections = choices
	_layer(menu, 2)
	menu.command.connect(_command)
	get_viewport().size_changed.connect(_compose)
	var arguments := OS.get_cmdline_user_args()
	menu.motion = not arguments.has("--still")
	menu.pins = arguments.has("--sockets")
	menu.visible = not arguments.has("--clean")
	var model := arguments.find("--model")
	if model >= 0 and model + 1 < arguments.size():
		var target := arguments[model + 1].get_file().get_basename().to_lower()
		for section in DIRS.size():
			for i in choices[section].size():
				if choices[section][i].get_file().get_basename().to_lower() == target:
					_choose(section, i)
					return
		push_warning("Okänd modell %s" % target)
	_next_group(1)


func _scan() -> void:
	for section in DIRS.size():
		var folder := "res://" + str(DIRS[section])
		if not DirAccess.dir_exists_absolute(folder):
			continue
		for file in DirAccess.get_files_at(folder):
			if file.get_extension().to_lower() == "glb":
				choices[section].append(folder.path_join(file))
		choices[section].sort()
	# Keep the reference bearer beside the four roles, then villagers alphabetically.
	for i in range(LEADS.size() - 1, -1, -1):
		var path := "res://people/%s.glb" % LEADS[i]
		if choices[0].has(path):
			choices[0].erase(path)
			choices[0].push_front(path)


func _layer(item: Control, order: int) -> void:
	var canvas := CanvasLayer.new()
	canvas.layer = order
	add_child(canvas)
	canvas.add_child(item)
	item.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)


func _studio() -> void:
	var env := Environment.new()
	env.background_mode = Environment.BG_CANVAS
	env.background_canvas_max_layer = -1
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("e2edff")
	env.ambient_light_energy = 0.54
	var lighting := WorldEnvironment.new()
	lighting.environment = env
	add_child(lighting)
	for spec in [["fff0d4", 1.50], ["badfff", 0.43], ["ffdea2", 1.12]]:
		var light := DirectionalLight3D.new()
		light.light_color = Color(spec[0])
		light.light_energy = spec[1]
		light.light_specular = 0.26
		add_child(light)
		lights.append(light)
	lights[0].shadow_enabled = true
	lights[0].directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	lights[0].shadow_opacity = 0.82
	lights[0].shadow_blur = 1.85
	add_child(turntable)
	turntable.visible = false
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.keep_aspect = Camera3D.KEEP_HEIGHT
	add_child(camera)
	camera.current = true


func _next_group(direction: int) -> void:
	for increment in range(1, DIRS.size() + 1):
		var target := posmod(group + increment * direction, DIRS.size())
		if not choices[target].is_empty():
			_choose(target, remembered[target])
			return


func _choose(section: int, index: int) -> void:
	if choices[section].is_empty():
		return
	anchors.sockets.clear()
	if is_instance_valid(figure):
		figure.free()
	figure = null
	turntable.visible = false
	anchors.visible = false
	clock = 0
	group = section
	chosen = posmod(index, choices[group].size())
	remembered[group] = chosen
	var path: String = choices[group][chosen]
	var document := GLTFDocument.new()
	var state := GLTFState.new()
	if document.append_from_file(path, state) == OK:
		figure = document.generate_scene(state) as Node3D
	if not figure:
		_error("Kunde inte läsa " + path.get_file())
		return
	add_child(figure)
	for part: Node3D in figure.find_children("*", "Node3D", true, false):
		# All socket nodes in this kit are empty transforms below the model root.
		if part.get_class() == "Node3D" and part.get_parent() != figure:
			anchors.sockets.append(part)
	var bounds := AABB()
	var started := false
	var triangles := 0
	var surfaces: Array[PackedVector3Array] = []
	for part: MeshInstance3D in figure.find_children("*", "MeshInstance3D", true, false):
		for surface in part.mesh.get_surface_count():
			var data := part.mesh.surface_get_arrays(surface)
			var points: PackedVector3Array = part.global_transform * data[Mesh.ARRAY_VERTEX]
			surfaces.append(points)
			var count: int = data[Mesh.ARRAY_INDEX].size() if data[Mesh.ARRAY_INDEX] != null else points.size()
			triangles += int(count / 3.0)
			for vertex in points:
				if not started:
					bounds.position = vertex
					started = true
				bounds = bounds.expand(vertex)
	if not started or bounds.size.length() < 0.001:
		_error("Ingen synlig geometri i " + path.get_file())
		return
	extent = bounds.size
	figure.position -= Vector3(bounds.get_center().x, bounds.position.y, bounds.get_center().z)
	# A swept circle prevents the apparent size changing as the camera orbits.
	var radius_squared := 0.0
	for points in surfaces:
		for vertex in points:
			var offset := vertex - bounds.get_center()
			radius_squared = maxf(radius_squared, offset.x * offset.x + offset.z * offset.z)
	turntable.scale = Vector3.ONE * maxf(sqrt(radius_squared) * 1.07, extent.y * 0.32)
	turntable.visible = true
	menu.select(group, chosen, extent, triangles, anchors.sockets.size(), "")
	_reset_camera()


func _error(reason: String) -> void:
	if figure:
		figure.free()
		figure = null
	menu.select(group, chosen, Vector3.ZERO, 0, 0, reason)
	menu.visible = true
	menu.units = 0
	push_warning(reason)


func _reset_camera() -> void:
	orbit = [Vector2(-19, 10), Vector2(-36, 16), Vector2(-26, 19)][group]
	pan = Vector2.ZERO
	zoom = DEFAULT_ZOOM
	_compose()


func _compose() -> void:
	var sidebar := Folio.SIDE if menu.visible else 0.0
	sky.sidebar = sidebar
	sky.queue_redraw()
	anchors.sidebar = sidebar
	anchors.visible = menu.visible and menu.pins and not anchors.sockets.is_empty()
	if not figure:
		return
	var frame := get_viewport().get_visible_rect().size
	var aw := frame.x - sidebar
	var ah := frame.y - (232.0 if menu.visible else 78.0)
	var yaw := deg_to_rad(orbit.x)
	var pitch := deg_to_rad(orbit.y)
	var orientation := Basis(Vector3.UP, yaw)
	var radius := turntable.scale.x
	var top := extent.y * cos(pitch) + radius * sin(pitch)
	var bottom := radius * (sin(pitch) + 0.117 * cos(pitch))
	var height := top + bottom
	var width := 2.0 * radius
	var scale_world := maxf(width / (aw * 0.85), height / ah) / zoom
	camera.size = frame.y * scale_world
	var dist := maxf(extent.length() * 2.25, 0.25)
	camera.near = dist * 0.05
	camera.far = dist * 2.0
	var view := orientation * Basis(Vector3.RIGHT, -pitch)
	var center := view.y * (height * 0.5 - bottom) - view.x * sidebar * 0.5 * scale_world
	center += (view.y * pan.y - view.x * pan.x) * scale_world
	camera.transform = Transform3D(view, center + view.z * dist)
	lights[0].directional_shadow_max_distance = dist * 1.8
	var positions := [Vector3(-1, 1.5, 1.3), Vector3(1, 0.55, 0.8), Vector3(0.7, 1.1, -1.3)]
	for i in 3:
		lights[i].look_at_from_position(orientation * positions[i], Vector3.ZERO)
	menu.units = scale_world
	menu.queue_redraw()
	anchors.queue_redraw()


func _process(delta: float) -> void:
	if figure and menu.motion and group != 2:
		clock += delta
		_pose(clock)
		if anchors.visible:
			anchors.queue_redraw()
	var x := Input.get_axis("ui_left", "ui_right")
	if x != 0:
		_move(Vector2(-x * delta * 80, 0))


func _pose(time: float) -> void:
	if not figure:
		return
	match group:
		0: People.pose(figure, time)
		1: Fauna.pose(figure, time)


func _move(change: Vector2) -> void:
	orbit.x = wrapf(orbit.x + change.x, -180.0, 180.0)
	orbit.y = clampf(orbit.y + change.y, 3.0, 78.0)
	_compose()


func _zoom(factor: float) -> void:
	var current := zoom
	zoom = clampf(zoom * factor, 0.48, 5.0)
	pan *= zoom / current
	_compose()


func _command(key: String, number := 0) -> void:
	if group < 0:
		return
	match key:
		"tab": _choose(number, remembered[number])
		"pick": _choose(group, number)
		"next": _choose(group, chosen + 1)
		"prev": _choose(group, chosen - 1)
		"minus": _zoom(1.0 / 1.2)
		"plus": _zoom(1.2)
		"pins":
			menu.pins = not menu.pins
			_compose()
		"motion":
			if group != 2:
				menu.motion = not menu.motion
				clock = 0
				_pose(0.0)
				menu.queue_redraw()
				anchors.queue_redraw()
		"reset": _reset_camera()
		"hide":
			menu.visible = not menu.visible
			_compose()


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_WINDOW_FOCUS_OUT:
		drag = 0


func _input(event: InputEvent) -> void:
	if event is InputEventMouseButton and not event.pressed and event.button_index == drag:
		drag = 0
	elif event is InputEventMouseMotion and drag != 0:
		if drag == MOUSE_BUTTON_LEFT:
			_move(event.relative * Vector2(-0.4, 0.28))
		else:
			pan += event.relative
			_compose()
		get_viewport().set_input_as_handled()


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed:
		match event.button_index:
			MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT, MOUSE_BUTTON_MIDDLE: drag = event.button_index
			MOUSE_BUTTON_WHEEL_UP: _zoom(1.14)
			MOUSE_BUTTON_WHEEL_DOWN: _zoom(1.0 / 1.14)
	elif event is InputEventMagnifyGesture:
		_zoom(event.factor)
	elif event is InputEventPanGesture:
		_move(event.delta * Vector2(-3, 3))
	elif event is InputEventKey and event.pressed:
		if event.echo:
			return
		match event.keycode:
			KEY_1, KEY_2, KEY_3: _command("tab", event.keycode - KEY_1)
			KEY_TAB: _next_group(-1 if event.shift_pressed else 1)
			KEY_Q, KEY_UP: _command("prev")
			KEY_E, KEY_DOWN: _command("next")
			KEY_R, KEY_HOME: _command("reset")
			KEY_SPACE: _command("motion")
			KEY_F: _command("pins")
			KEY_H: _command("hide")
			KEY_MINUS, KEY_KP_SUBTRACT: _command("minus")
			KEY_PLUS, KEY_EQUAL, KEY_KP_ADD: _command("plus")
			KEY_W: _move(Vector2(0, 6))
			KEY_S: _move(Vector2(0, -6))
			KEY_ESCAPE:
				if not menu.visible:
					_command("hide")
				else:
					get_tree().quit()
