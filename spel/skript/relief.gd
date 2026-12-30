extends CanvasLayer
## Offline survey of the same streamed triangles used by the game. The camera
## never joins a session, writes a save or moves a traveller.

const CLAY := preload("res://skuggor/relief.gdshader")
var layers := [Text.YTA, Text.HOG, Text.DJUP]
var active := false
var stratum := 0
var index := 0
var stops := [[], [], []]
var caption := Label.new()
var game: Node
var camera: Camera3D
var ground: ShaderMaterial
var regular: Shader
var previous := {}
var normal_focus: Control

func setup(host: Node) -> void:
	game = host
	camera = game.kam
	ground = game.varld.mark_mat
	var atlas: Dictionary = game.tabeller.atlas
	# Each stop stores a name, look target and camera offset in world metres.
	for entry in [["Skeld",0,-950],["Merrowen",-950,0],["Kharoven",0,950],["Tavara",950,0],[Text.SLATT,0,0]]:
		stops[0].append([entry[0],Vector3(entry[1],30,entry[2]),Vector3(235,246,416)])
	for port in atlas.kust:
		var q: Vector2 = port[1]
		var radial := Vector3(q.x,0,q.y).normalized()
		stops[0].append([port[2],radial*420.0+Vector3(q.x,23,q.y),radial*500.0+Vector3.UP*240.0])
	for cut in atlas.cuts:
		var axis: Vector3 = cut[2]
		stops[0].append([cut[0],cut[1]+Vector3.UP*1.9,-axis*26-Vector3.UP*0.2])
	for island in atlas.oar:
		var extent: float = maxf(island[3], 40.0)
		stops[1].append([island[0],Vector3(island[1].x,island[2],island[1].y),Vector3(-1.3,1.27,1.65)*extent])
	for site in atlas.deep_sites:
		stops[2].append([site[0],Vector3(site[1].x,site[2],site[1].y),Vector3(-76,98,155)])
	for port in atlas.kust:
		var q: Vector2 = port[1]
		var ray := Vector3(q.x,0,q.y).normalized()
		stops[2].append([port[2],Vector3(q.x,-605,q.y)+ray*402.0,ray*199.0+Vector3.UP*120.0])
	caption.position = Vector2(22,18)
	caption.add_theme_font_size_override("font_size", 16)
	caption.add_theme_color_override("font_outline_color", Color("171b20"))
	caption.add_theme_constant_override("outline_size", 5)
	add_child(caption)
	hide()

func open() -> void:
	if active or game.inne or game.menyer.skarm != "huvud" or not game.anslutning.is_empty(): return
	normal_focus = get_viewport().gui_get_focus_owner()
	if normal_focus: normal_focus.release_focus()
	previous = {"mask":camera.cull_mask, "environment":camera.environment, "pose":camera.transform,
		"fov":camera.fov, "frame":ground.get_shader_parameter("pour_frame"),
		"length":ground.get_shader_parameter("pour_length"), "hud":game.hud.visible,
		"filter":game.fartfilter.visible, "mouse":Input.mouse_mode}
	game.menyer.hide()
	game.hud.hide()
	game.fartfilter.hide()
	regular = ground.shader
	ground.shader = CLAY
	camera.environment = Environment.new()
	camera.environment.background_mode = Environment.BG_COLOR
	camera.environment.background_color = Color("dddddd")
	camera.fov = 65.
	active = true
	show()
	jump(0,0)

func close() -> void:
	if not active: return
	active = false
	hide()
	ground.shader = regular
	ground.set_shader_parameter("pour_frame", previous.frame)
	ground.set_shader_parameter("pour_length", previous.length)
	camera.cull_mask = previous.mask
	camera.environment = previous.environment
	camera.transform = previous.pose
	camera.fov = previous.fov
	game.menyer.show()
	game.hud.visible = previous.hud
	game.fartfilter.visible = previous.filter
	Input.mouse_mode = previous.mouse
	if is_instance_valid(normal_focus): normal_focus.grab_focus()

func jump(which: int, n: int) -> void:
	stratum = which
	index = posmod(n, stops[stratum].size())
	var stop: Array = stops[stratum][index]
	camera.cull_mask = 1 << (16 + stratum)
	camera.position = stop[1]+stop[2]
	camera.look_at(stop[1])
	caption.text = "%s    /    %s    %d of %d\n%s\n%s" % [layers[stratum],stop[0],index+1,stops[stratum].size(),Text.t("survey_move"),Text.t("survey_jump")]

func _input(e: InputEvent) -> void:
	if not active:
		if e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_F8:
			open()
		if active: get_viewport().set_input_as_handled()
		return
	if e is InputEventKey and e.pressed and not e.echo:
		match e.keycode:
			KEY_ESCAPE, KEY_F8: close()
			KEY_1, KEY_2, KEY_3: jump(e.keycode - KEY_1,0)
			KEY_LEFT: jump(stratum,index-1)
			KEY_RIGHT: jump(stratum,index+1)
			KEY_HOME: jump(stratum,index)
			KEY_H: caption.visible = not caption.visible
	elif e is InputEventMouseMotion:
		camera.rotation.y -= 0.0026*e.relative.x
		camera.rotation.x = clampf(camera.rotation.x-0.0026*e.relative.y,-1.54,1.54)
	get_viewport().set_input_as_handled()

func fly(dt: float) -> void:
	if DisplayServer.get_name() != "headless": Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	var right := float(Input.is_physical_key_pressed(KEY_D))-float(Input.is_physical_key_pressed(KEY_A))
	var ahead := float(Input.is_physical_key_pressed(KEY_W))-float(Input.is_physical_key_pressed(KEY_S))
	var rise := float(Input.is_physical_key_pressed(KEY_E))-float(Input.is_physical_key_pressed(KEY_Q))
	var velocity := camera.basis.x*right-camera.basis.z*ahead+Vector3.UP*rise
	var speed := 165.0 if Input.is_key_pressed(KEY_SHIFT) else 17.0
	camera.position += velocity.limit_length(1.)*speed*minf(dt,0.07)
	var p := camera.position
	p.x = clampf(p.x,-4000.,4000.)
	p.z = clampf(p.z,-4000.,4000.)
	if stratum == 2:
		p.y = clampf(p.y,game.varld.cave_floor(p.x,p.z)+1.55,-365.)
	else:
		p.y = clampf(p.y,game.varld.hojd(p.x,p.z)+1.55,1100.)
	camera.position = p
	game.varld.bild(dt,Vector2.ZERO,0.,0.,0,p)
