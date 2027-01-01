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
var sheet := preload("res://skript/survey_sheet.gd").new()
var distant := false
var walking := false
var sounding := -1
var groves := false
var town := -1
var house := -1
var level := -1
var lookout := -1
var twilight := false
var daylight := 0.
var sun_colour := Color.WHITE
var saved_colours := false
var saved_groves := false
# Sub-centimetre walking steps can round to zero near the edge of the map.
var remainder := Vector2.ZERO
var focus := Vector2.ZERO
var last_home := 0
var last_layer := 0
var last_far := 0
var game: Node
var camera: Camera3D
var ground: ShaderMaterial
var far_ground: ShaderMaterial   # the same land past the reach of the shadows
var regular_far: Shader
var regular: Shader
var previous := {}
var normal_focus: Control

func setup(host: Node) -> void:
	game = host
	camera = game.kam
	ground = game.varld.mark_mat
	far_ground = game.varld.mark_far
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
	add_child(sheet)
	sheet.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	sheet.half_span = atlas.world_half
	sheet.pins = atlas.far_places
	sheet.selected.connect(select_point)
	sheet.hide()
	hide()

func _tell(what: String, value: Variant) -> void:
	ground.set_shader_parameter(what, value)
	far_ground.set_shader_parameter(what, value)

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
	regular_far = far_ground.shader
	ground.shader = CLAY
	far_ground.shader = CLAY
	_tell("survey_colours", false)
	camera.environment = Environment.new()
	camera.environment.background_mode = Environment.BG_COLOR
	camera.environment.background_color = Color("f2f2f2")
	camera.fov = 65.
	active = true
	show()
	jump(0,0)

func close() -> void:
	if not active: return
	active = false
	leave_town()
	groves = false
	sounding = -1
	sheet.hide()
	hide()
	_tell("survey_twilight", null)
	_tell("survey_colours", null)
	ground.shader = regular
	far_ground.shader = regular_far
	_tell("pour_frame", previous.frame)
	_tell("pour_length", previous.length)
	camera.cull_mask = previous.mask
	camera.environment = previous.environment
	camera.transform = previous.pose
	camera.fov = previous.fov
	game.menyer.show()
	game.hud.visible = previous.hud
	game.fartfilter.visible = previous.filter
	Input.mouse_mode = previous.mouse
	if is_instance_valid(normal_focus): normal_focus.grab_focus()

# The street index is read lazily. Opening an ordinary terrain survey does
# not instantiate houses or ask the server to move the traveller.
func district_view(which: int, n: int, doorway := -1, storey := -1) -> void:
	var book: Array = game.varld.town_visits(which)
	if book.is_empty(): return
	if not distant:
		last_home = index
		last_layer = stratum
	if town < 0:
		daylight = game.sol.light_energy
		sun_colour = game.sol.light_color
		saved_colours = ground.get_shader_parameter("survey_colours")
		saved_groves = groves
		groves = true
		_tell("survey_colours", true)
		camera.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
		camera.environment.ambient_light_color = Color("c2d4eb")
		camera.environment.ambient_light_energy = 0.72
		camera.environment.background_color = Color("c6deea")
	distant = true
	sounding = -1
	stratum = which
	town = posmod(n,book.size())
	if town < sheet.pins.size(): last_far = town
	remainder = Vector2.ZERO
	var row: Array = book[town]
	var centre: Vector3 = row[1]
	var span: float = row[2]
	var stops_here: Array = row[4]
	walking = doorway >= 0
	house = posmod(doorway,stops_here.size()) if walking else -1
	level = -1
	apply_layers()
	var title := "%s    /    %s    ·    %d of %d" % [layers[stratum],row[0],town+1,book.size()]
	if not walking:
		var offset := Vector3(-0.44,1.18,0.55)*span
		if stratum == 2: offset.y = minf(offset.y,125.)
		camera.position = centre + offset
		camera.look_at(centre)
		title += "     ·     %d buildings" % row[3]
	else:
		var site: Array = stops_here[house]
		var floor_count: int = site[5]
		var target: Vector3 = site[4]
		var outside: Vector3 = site[2]
		var inside: Vector3 = site[3]
		title += "     ·     %s" % site[0]
		if storey >= 0 and site[0] != "Monument":
			level = posmod(storey,floor_count)
			var lift := Vector3.UP*float(site[6])*level
			camera.position = inside + lift
			camera.look_at(target+lift+Vector3.UP*1.35)
			title += "     ·     Floor %d of %d" % [level+1,floor_count]
		else:
			var at := Vector2(outside.x,outside.z)
			camera.position = Vector3(outside.x,eye_height(at),outside.z)
			camera.look_at(target+Vector3.UP*1.9)
	caption.text = "%s\n%s\n%s" % [title,Text.t("town_move"),Text.t("town_places")]

# The preview never changes the world clock or the daylight used on exit.
func street_light(late: bool) -> void:
	twilight = late
	_tell("survey_twilight",late)
	camera.environment.background_color = Color("19233f" if late else "c6deea")
	camera.environment.ambient_light_color = Color("8492bd" if late else "c2d4eb")
	camera.environment.ambient_light_energy = 0.42 if late else 0.72
	game.sol.light_color = Color("8ba3da") if late else sun_colour
	game.sol.light_energy = 0.17 if late else daylight

func next_lookout() -> void:
	var tour: Array = game.varld.town_tour()
	if tour.is_empty(): return
	lookout = posmod(lookout+1,tour.size())
	var frame: Array = tour[lookout]
	district_view(0,frame[0],frame[1])
	var at: Vector3 = frame[3]
	walking = frame[5]
	if walking: at.y = eye_height(Vector2(at.x,at.z))
	camera.position = at
	camera.look_at(frame[4])
	street_light(frame[6])
	var place: String = game.varld.town_visits(0)[town][0]
	var title := "%s    /    %s    ·    %d of %d" % [place,frame[2],lookout+1,tour.size()]
	caption.text = "%s\n%s\n%s" % [title,Text.t("town_move"),Text.t("town_places")]

func leave_town() -> void:
	if town < 0: return
	street_light(false)
	lookout = -1
	town = -1
	house = -1
	level = -1
	walking = false
	groves = saved_groves
	_tell("survey_colours", saved_colours)
	camera.environment.ambient_light_source = Environment.AMBIENT_SOURCE_BG
	camera.environment.background_color = Color("f2f2f2")

func street_key(code: Key) -> bool:
	match code:
		KEY_J: next_lookout()
		KEY_N: street_light(not twilight)
		KEY_B, KEY_TAB, KEY_HOME:
			leave_town()
			if code == KEY_TAB: jump(last_layer,last_home)
			else: travel(stratum,last_far)
		KEY_LEFT, KEY_RIGHT:
			district_view(stratum,town+(1 if code == KEY_RIGHT else -1))
		KEY_1, KEY_2, KEY_3:
			district_view(code-KEY_1,town)
		KEY_UP, KEY_DOWN:
			var count: int = game.varld.town_visits(stratum)[town][4].size()
			var next := 0 if house < 0 else posmod(house+(1 if code == KEY_DOWN else -1),count)
			district_view(stratum,town,next)
		KEY_G:
			district_view(stratum,town,-1 if walking else maxi(house,0))
		KEY_SPACE:
			district_view(stratum,town,maxi(house,0),level+1)
		KEY_M, KEY_R: return true
		_: return false
	return true

func survey_controls() -> String:
	return Text.t("survey_jump") + "     " + Text.t("survey_town") + ("     " + Text.t("survey_groves") if distant else "")

# V compares the same view with and without growth. A sounding always keeps
# its water, even when vegetation is switched off mid-stream.
func apply_layers() -> void:
	var mask := 1 << (16 + stratum)
	if distant and (groves or sounding >= 0):
		mask |= 1 << (13 + stratum)
	if distant and groves:
		mask |= 1 << (10 + stratum)
	if town >= 0:
		mask |= 1 << (7 + stratum) | 1 << (13 + stratum)
	camera.cull_mask = mask

func jump(which: int, n: int) -> void:
	distant = false
	groves = false
	sounding = -1
	walking = false
	stratum = which
	index = posmod(n, stops[stratum].size())
	var stop: Array = stops[stratum][index]
	apply_layers()
	camera.position = stop[1]+stop[2]
	camera.look_at(stop[1])
	caption.text = "%s    /    %s    %d of %d\n%s\n%s" % [layers[stratum],stop[0],index+1,stops[stratum].size(),Text.t("survey_move"),survey_controls()]

func select_point(q: Vector2, pin: int) -> void:
	if not distant:
		last_home = index
		last_layer = stratum
	if pin >= 0:
		travel(stratum,pin)
		return
	focus = q
	travel(stratum,-1,true)

func travel(which: int, n: int, free := false) -> void:
	distant = true
	sounding = -1
	if free: walking = false
	stratum = which
	apply_layers()
	var nameplate: String = layers[stratum]
	var y: float
	if free:
		index = -1
		match stratum:
			0: y = game.varld.hojd(focus.x,focus.y)
			1:
				y = game.varld.sky_floor(focus.x,focus.y)
				if y==0.:
					nameplate = Text.t("survey_clear")
					y = 295.
			2: y = game.varld.cave_floor(focus.x,focus.y)
	else:
		index = posmod(n,sheet.pins.size())
		last_far = index
		var place: Array = sheet.pins[index]
		focus = place[1]
		y = place[2+stratum]
		nameplate = "%s    /    %s    %d of %d" % [layers[stratum],place[[0,5,6][stratum]],index+1,sheet.pins.size()]
	if not free and not sheet.pins[index][9][stratum].is_empty():
		nameplate += "     " + Text.t("survey_river")
	if walking:
		var place: Array = sheet.pins[index]
		var at: Vector2 = place[8] if stratum == 1 else focus
		var forward: Vector2 = place[7][stratum]
		camera.position = Vector3(at.x,eye_height(at),at.y)
		camera.look_at(camera.position + Vector3(forward.x, [0.08,0.12,0.19][stratum], forward.y)*12.)
		caption.text = "%s\n%s\n%s" % [nameplate,Text.t("survey_walk"),survey_controls()]
		return
	var centre := Vector3(focus.x,y,focus.y)
	camera.position = centre + Vector3(-124.,[115.,95.,112.][stratum],188.)
	camera.position.x = clampf(camera.position.x,-sheet.half_span,sheet.half_span)
	camera.position.z = clampf(camera.position.z,-sheet.half_span,sheet.half_span)
	if Vector2(camera.position.x,camera.position.z).distance_squared_to(focus)<1.:
		camera.position.x -= signf(focus.x)*124.
		camera.position.z -= signf(focus.y)*188.
	camera.look_at(centre)
	caption.text = "%s     X %.2f km    Z %.2f km\n%s\n%s" % [nameplate,focus.x/1000.,focus.y/1000.,Text.t("survey_move") + ("     " + Text.t("survey_stand") if index >= 0 else ""),survey_controls()]

# Use the terrain and water from just one layer. Keep the world pin so
# Home and the vertical layer keys return to the original landing.
func follow_water() -> void:
	if not distant or index < 0: return
	var pin: Array = sheet.pins[index]
	var points: Array = pin[9][stratum]
	if points.is_empty(): return
	walking = false
	sounding = (sounding + 1) % points.size()
	var point: Array = points[sounding]
	var target: Vector3 = point[1]
	var title: String = pin[9][3] if stratum == 0 else pin[5 if stratum == 1 else 6]
	var other: Vector3 = points[1 if sounding == 0 else 0][1]
	var axis := (other - target) if sounding == 0 else (target - other)
	axis.y = 0.
	axis = axis.normalized()
	var offset := Vector3(-axis.z, 0., axis.x) * 0.66 - axis * 0.75
	var eye: Vector3 = target + offset * [37., 14., 18.][stratum]
	eye.y = maxf(target.y + [18., 8., 10.][stratum], eye_height(Vector2(eye.x,eye.z)) + 4.)
	camera.position = eye
	apply_layers()
	camera.look_at(target)
	caption.text = "%s    /    %s    /    %s    %d of %d     %s\n%s\n%s" % [layers[stratum],title,point[0],sounding+1,points.size(),Text.t("survey_river"),Text.t("survey_move"),survey_controls()]

func eye_height(q: Vector2) -> float:
	if stratum == 2: return game.varld.cave_floor(q.x,q.y) + 1.65
	if stratum == 1: return game.varld.sky_floor(q.x,q.y) + 1.65
	return game.varld.survey_floor(q.x,q.y) + 1.65

func _input(e: InputEvent) -> void:
	if not active:
		if e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_F8 and OS.has_feature("editor"):
			open()
		if active: get_viewport().set_input_as_handled()
		return
	if sheet.visible:
		if e is InputEventKey and e.pressed and not e.echo and e.keycode in [KEY_ESCAPE,KEY_M,KEY_F8]:
			sheet.hide()
			if e.keycode == KEY_F8: close()
		elif e is InputEventMouseMotion:
			sheet.point(e.position,false)
		elif e is InputEventMouseButton and e.pressed and e.button_index==MOUSE_BUTTON_LEFT:
			sheet.point(e.position,true)
		get_viewport().set_input_as_handled()
		return
	if e is InputEventKey and e.pressed and not e.echo:
		if town >= 0 and street_key(e.keycode):
			get_viewport().set_input_as_handled()
			return
		match e.keycode:
			KEY_B: district_view(stratum,maxi(index,0) if distant else 0)
			KEY_ESCAPE, KEY_F8: close()
			KEY_M:
				var p := camera.position
				sheet.show_at(game.varld,Vector2(p.x,p.z))
			KEY_TAB:
				if distant: jump(last_layer,last_home)
				else:
					last_home = index
					last_layer = stratum
					travel(stratum,last_far)
			KEY_1, KEY_2, KEY_3:
				if distant: travel(e.keycode - KEY_1,index,index<0)
				else: jump(e.keycode - KEY_1,0)
			KEY_LEFT, KEY_RIGHT, KEY_HOME:
				if e.keycode == KEY_HOME: groves = false
				var delta := int(e.keycode==KEY_RIGHT)-int(e.keycode==KEY_LEFT)
				if distant: travel(stratum,maxi(0,index)+delta,index<0 and delta==0)
				else: jump(stratum,index+delta)
			KEY_R: follow_water()
			KEY_V:
				if distant:
					groves = not groves
					apply_layers()
			KEY_G:
				if distant and index >= 0:
					walking = not walking
					travel(stratum,index)
			KEY_C:
				_tell("survey_colours", not ground.get_shader_parameter("survey_colours"))
			KEY_H: caption.visible = not caption.visible
	elif e is InputEventMouseMotion:
		camera.rotation.y -= 0.0026*e.relative.x
		camera.rotation.x = clampf(camera.rotation.x-0.0026*e.relative.y,-1.54,1.54)
	get_viewport().set_input_as_handled()

func fly(dt: float) -> void:
	if sheet.visible: return
	if DisplayServer.get_name() != "headless": Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	var right := float(Input.is_physical_key_pressed(KEY_D))-float(Input.is_physical_key_pressed(KEY_A))
	var ahead := float(Input.is_physical_key_pressed(KEY_W))-float(Input.is_physical_key_pressed(KEY_S))
	var rise := float(Input.is_physical_key_pressed(KEY_E))-float(Input.is_physical_key_pressed(KEY_Q))
	var velocity := camera.basis.x*right-camera.basis.z*ahead+Vector3.UP*rise
	var speed := 165.0 if Input.is_key_pressed(KEY_SHIFT) else 17.0
	if Input.is_key_pressed(KEY_CTRL): speed *= 6.
	var old := camera.position
	if walking:
		var heading := -camera.basis.z
		heading.y = 0.
		velocity = camera.basis.x*right + heading.normalized()*ahead
		speed = 6.5 if Input.is_key_pressed(KEY_SHIFT) else 1.55
	var delta := velocity.limit_length(1.)*speed*minf(dt,0.07)
	if walking and town >= 0:
		delta += Vector3(remainder.x,0.,remainder.y)
	var p := old + delta
	if walking and town >= 0:
		remainder = Vector2(delta.x-(p.x-old.x),delta.z-(p.z-old.z))
	p.x = clampf(p.x,-sheet.half_span,sheet.half_span)
	p.z = clampf(p.z,-sheet.half_span,sheet.half_span)
	if walking:
		p.y = eye_height(Vector2(p.x,p.z))
		if town >= 0:
			var intended := p
			p = game.varld.town_step(old,intended)
			if p.x != intended.x or p.z != intended.z: remainder = Vector2.ZERO
		# Stay on this island when the next step would leave its rim.
		if stratum == 1 and p.y < 150.: p = old
	elif stratum == 2:
		p.y = clampf(p.y,game.varld.cave_floor(p.x,p.z)+1.55,-365.)
	else:
		p.y = clampf(p.y,game.varld.hojd(p.x,p.z)+1.55,1100.)
	camera.position = p
	game.varld.bild(dt,Vector2.ZERO,0.,0.,0,p)
