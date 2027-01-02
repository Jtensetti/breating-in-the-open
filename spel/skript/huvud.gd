extends Node3D
## The hub of the game: the world, the camera, input and your own server.

const Hud := preload("res://skript/hud.gd")
const Menyer := preload("res://skript/menyer.gd")
var gard := preload("res://skript/gard.gd").new()
var fyrar := preload("res://skript/fyrar.gd").new()
var worksites := preload("res://skript/worksites.gd").new()
var picnic := preload("res://skript/picnic.gd").new()
var wind_sails := preload("res://skript/wind_sails.gd").new()
var shade := preload("res://skript/market_shade.gd").new()
var commons_wildlife := preload("res://skript/commons_wildlife.gd").new()
var crossings := preload("res://skript/crossings.gd").new()
var rain_mask: ImageTexture
var rescue_lines := preload("res://skript/rescue_lines.gd").new()
var rescue_seen := 0
var wards := preload("res://skript/wards.gd").new()
var yards := preload("res://skript/yards.gd").new()
var yard_family := preload("res://skript/yard_family.gd").new()
var river_shoal := preload("res://skript/river_shoal.gd").new()
var _water_sound := 0.0
var waterline := preload("res://skript/waterline.gd").new()
var orange_line := preload("res://skript/orange_line.gd").new()
var sodra := preload("res://skript/sodra.gd").new()
var fartfilter := ColorRect.new()
var fartmat := ShaderMaterial.new()
var senaste := Vector2.ZERO
var varld: Varldsvy
var kam := Camera3D.new()
var _soft: MeshInstance3D
var sol := DirectionalLight3D.new()
var miljo := Environment.new()
var himmel := ShaderMaterial.new()
var hav := MeshInstance3D.new()
var molnmat := ShaderMaterial.new()
var atmosphere := preload("res://skript/atmosphere.gd").new()
var detail := preload("res://skript/detail.gd").new()
var review_rain := 0.0    # rain=1 in the pilot, where no server sends weather
var review_deep := 0.0   # metres of water over a picture taken without a world
var hold_detail := false   # the pilot's pictures always show full detail
var residents := preload("res://skript/residents.gd").new()
var contact := preload("res://skript/contact.gd").new()
var hud: Control
var menyer: Control
var tabeller: Dictionary
var yaw := 0.6
var pitch := -0.18
var avstand := 4.45
var fri := 1.0
var skak := 0.0
var fov := 62.0
var inne := false
var forut: Dictionary = {}      # jag() from the last frame
var mer: Dictionary = {}        # JagMer
var varldmer: Dictionary = {}   # VarldMer
var narvarande := true
var hjalpserver := {}           # pipe to your own server
var port := 0
var anslutning := []            # [address, character, birthplace]
var omstart := 0.0
var extra_server := []          # the test can let time run faster
var spring_lage := false
var walking := false
var parera_lage := false
var hall := 0                   # keys that the test holds down
var klocka := -1.0              # forced time of day, for pictures
var importfil := PackedByteArray()
var auto: Node = null
var fast_kamera := []           # [place, goal] when pictures are taken
var skarm_ljus := 1.0
var meny_kamera := true
var survey := preload("res://skript/relief.gd").new()

func _ready() -> void:
	tabeller = Varldsvy.tabeller()
	varld = Varldsvy.new()
	var m := func(n: String) -> ShaderMaterial:
		var s := ShaderMaterial.new()
		s.shader = load("res://skuggor/%s.gdshader" % n)
		return s
	# The metal follows the same two sites as the firebreak. Resolve the
	# coordinate frame once, before the first terrain tile is streamed.
	var ground: ShaderMaterial = m.call("mark")
	var sites := varld.foundry_spill()
	var run := sites[2] - sites[1]
	var axis := run.normalized()
	ground.set_shader_parameter("pour_frame", Vector4(sites[1].x, sites[1].y, axis.x, axis.y))
	ground.set_shader_parameter("pour_length", run.length())
	ground.set_shader_parameter("film_axes", Vector4.ZERO)
	ground.set_shader_parameter("film_edges", Vector4.ZERO)
	ground.set_shader_parameter("rain_frame", Vector3.ZERO)
	varld.mark_mat = ground
	varld.court_glass = m.call("court_glass")
	varld.vatten_mat = m.call("vatten"); varld.gras_mat = m.call("gras"); varld.figur_mat = m.call("figur"); varld.tree_mat = m.call("tree")
	var variant := func(near: ShaderMaterial, define: String) -> ShaderMaterial:
		var s := ShaderMaterial.new()
		s.shader = Shader.new()
		s.shader.code = "#define %s\n" % define + near.shader.code
		return s
	varld.mark_far = variant.call(ground, "FAR"); varld.figur_far = variant.call(varld.figur_mat, "FAR"); varld.tree_far = variant.call(varld.tree_mat, "FAR")
	varld.figur_body = variant.call(varld.figur_mat, "BODY")
	varld.moln_mat = m.call("partikel_moln"); varld.ljus_mat = m.call("partikel_ljus"); varld.varning_mat = m.call("varning"); varld.is_mat = m.call("is"); varld.hall_air = m.call("hall_air")
	varld.gras_mesh = _grasmesh()
	add_child(varld)
	himmel.shader = load("res://skuggor/himmel.gdshader")
	var sky := Sky.new()
	sky.sky_material = himmel
	sky.radiance_size = Sky.RADIANCE_SIZE_32
	miljo.background_mode = Environment.BG_SKY
	miljo.sky = sky
	var bank := PlaneMesh.new()
	bank.size = Vector2(4600.,4600.)
	hav.mesh = bank
	hav.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	molnmat.shader = preload("res://skuggor/molnhav.gdshader")
	hav.material_override = molnmat
	add_child(hav)
	miljo.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	miljo.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	# Bright paths, snow and fire roll off toward cream instead of clipping.
	miljo.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	miljo.tonemap_white = 4.0
	miljo.adjustment_enabled = true
	miljo.adjustment_saturation = 1.17
	miljo.adjustment_contrast = 1.06
	miljo.fog_enabled = true
	miljo.fog_sky_affect = 0.0
	var we := WorldEnvironment.new()
	we.environment = miljo
	add_child(we)
	sol.shadow_enabled = true
	sol.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sol.directional_shadow_max_distance = 90.0
	sol.shadow_blur = 1.4
	# Low sun draws the shadow map's own grid on open sand with less.
	sol.shadow_normal_bias = 5.0
	add_child(atmosphere)
	atmosphere.setup(miljo, himmel)
	add_child(sol)
	kam.far = 3200.0
	kam.near = 0.12
	add_child(kam)
	kam.make_current()
	add_child(gard)
	gard.bygg(varld)
	atmosphere.windows = gard.windows
	add_child(fyrar)
	add_child(worksites)
	add_child(contact); add_child(residents)
	_screen_pass(preload("res://skuggor/outline.gdshader"), -1)   # before water and glass
	residents.setup(varld)
	add_child(picnic)
	add_child(commons_wildlife)
	for site in [wind_sails, shade, orange_line, waterline, crossings, wards, rescue_lines, yards, yard_family, river_shoal]:
		add_child(site)
		site.setup(tabeller.atlas)
	add_child(sodra)
	sodra.bygg(varld)
	# Only the three-dimensional picture passes the filter. The HUD lies on its own canvas.
	fartmat.shader = preload("res://skuggor/fart.gdshader")
	fartfilter.material = fartmat
	fartfilter.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(fartfilter)
	fartfilter.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	fartfilter.hide()
	var lager := CanvasLayer.new()
	add_child(lager)
	hud = Hud.new(); hud.spel = self
	lager.add_child(hud)
	menyer = Menyer.new(); menyer.spel = self
	lager.add_child(menyer)
	add_child(survey)
	survey.setup(self)
	Val.andrat.connect(_val)
	_val()
	get_tree().auto_accept_quit = false
	kam.position = Vector3(95, 338, 290)
	var arg := OS.get_cmdline_user_args()
	if arg.size() > 0 and ResourceLoader.exists("res://prov/auto.gd"):
		auto = load("res://prov/auto.gd").new()
		auto.spel = self
		add_child(auto)

func _grasmesh() -> ArrayMesh:
	# Three long arched blades, three short ones, a skirt of seven low blades that
	# knits neighbouring tufts together, and one flower head. gras.gdshader folds the
	# head away where nothing blooms and explains UV and NORMAL. 82 vertices.
	var v := PackedVector3Array(); var u := PackedVector2Array(); var c := PackedColorArray(); var n := PackedVector3Array()
	var ix := PackedInt32Array()
	var hojder := PackedFloat32Array([0.66, 0.56, 0.48, 0.36, 0.31, 0.27, 0.25, 0.21, 0.27, 0.19, 0.24, 0.22, 0.18])
	for i in 13:
		var lang := i < 3
		var a := i * 2.4
		var r := Vector3(cos(a), 0, sin(a))
		var s := Vector3(-sin(a), 0, cos(a))
		var b := r * (0.03 + 0.025 * i if i < 6 else 0.17 + 0.045 * ((i * 3) % 7))
		var h := hojder[i]
		var fall := h * (0.5 if lang else 0.62)
		var halv := 0.009 if lang else (0.010 if i < 6 else 0.013)
		# Each level: height, how far the blade has leaned out, width
		var nivaer := PackedVector3Array([Vector3(0, 0, 1), Vector3(0.4, 0.1, 0.92), Vector3(0.78, 0.46, 0.6)]) if lang else PackedVector3Array([Vector3(0, 0, 1), Vector3(0.5, 0.25, 0.85)])
		var bas := v.size()
		for q in nivaer:
			var mitt := b + r * fall * q.y + Vector3.UP * h * q.x * (1.22 - 0.22 * q.x)
			v.append(mitt - s * halv * q.z); u.append(Vector2(0, q.x)); n.append(s)
			v.append(mitt + s * halv * q.z); u.append(Vector2(1, q.x)); n.append(s)
		var topp := v.size()
		v.append(b + r * fall + Vector3.UP * h); u.append(Vector2(0.5, 1)); n.append(s)
		for o in range(bas, topp - 2, 2):
			ix.append_array(PackedInt32Array([o, o + 2, o + 1, o + 1, o + 2, o + 3]))
		ix.append_array(PackedInt32Array([topp - 2, topp, topp - 1]))
	# The head sits on the longest blade, which points along X, and leans out a little
	var krona := Vector3(0.36, 0.66, 0)
	var upp := Vector3(0.45, 1, 0).normalized()
	var tvar := upp.cross(Vector3.BACK)
	var nav := v.size()
	v.append(krona); u.append(Vector2(2, 0.5)); n.append(Vector3.UP)
	for i in 5:
		for t: float in [-0.56, 0.56]:
			var w := i * TAU / 5.0 + t
			v.append(krona + (tvar * cos(w) + Vector3.BACK * sin(w)) * 0.098 + upp * 0.026)
			u.append(Vector2(3, 0.5 + signf(t) * 0.5)); n.append(Vector3.UP)
		ix.append_array(PackedInt32Array([nav, nav + 1 + i * 2, nav + 2 + i * 2]))
	c.resize(v.size()); c.fill(Color.WHITE)
	var ar := []
	ar.resize(Mesh.ARRAY_MAX)
	ar[Mesh.ARRAY_VERTEX] = v; ar[Mesh.ARRAY_TEX_UV] = u; ar[Mesh.ARRAY_COLOR] = c; ar[Mesh.ARRAY_NORMAL] = n
	ar[Mesh.ARRAY_INDEX] = ix
	# Each blade becomes one triangle a few metres out, and far off only six remain.
	var one := PackedInt32Array()
	var at := 0
	for i in 13:
		one.append_array(PackedInt32Array([at, at + (6 if i < 3 else 4), at + 1]))
		at += 7 if i < 3 else 5
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar, [], {0.016: one, 0.055: one.slice(0, 18)})
	return m

func _val() -> void:
	var g := int(Val.v.grafik)
	varld.kvalitet = g
	varld.rackvidd = [700.0, 1300.0, 2100.0][int(Val.v.sikt)]
	var give: Dictionary = detail.STEPS[detail.step]
	sol.directional_shadow_max_distance = maxf([45.0, 80.0, 140.0][g] * give.reach, 1.0)
	get_viewport().mesh_lod_threshold = give.shape
	varld.vatten_mat.set_shader_parameter("quality", 1.0 if g > 0 and detail.step < 2 else 0.0)
	get_viewport().msaa_3d = [Viewport.MSAA_DISABLED, Viewport.MSAA_2X, Viewport.MSAA_4X][g]
	get_viewport().scaling_3d_scale = [0.75, 1.0, 1.0][g] * give.scale
	sol.shadow_enabled = g > 0 and give.reach > 0.0
	RenderingServer.directional_shadow_atlas_set_size(give.map, true)
	atmosphere.quality(g)
	miljo.ssao_enabled = g > 0 and detail.step == 0   # the first thing a hot computer gives up
	RenderingServer.global_shader_parameter_set("rorelse", 0.35 if Val.v.mindre_rorelse else 1.0)

# ---- Your own server ----
func nyckel() -> String:
	var f := "user://nyckel.txt"
	if not FileAccess.file_exists(f):
		var ny := FileAccess.open(f, FileAccess.WRITE)
		ny.store_string(Crypto.new().generate_random_bytes(16).hex_encode())
		ny.close()
	return FileAccess.get_file_as_string(f)
func serverfil() -> String:
	var n := "server.exe" if OS.get_name() == "Windows" else "server"
	for d in [OS.get_executable_path().get_base_dir(), ProjectSettings.globalize_path("res://").path_join("../target/release"), ProjectSettings.globalize_path("res://").path_join("../target/debug")]:
		if FileAccess.file_exists(d.path_join(n)):
			return d.path_join(n)
	return ""
func starta_server(publik: bool) -> bool:
	stoppa_server()
	var fil := serverfil()
	if fil == "":
		return false
	port = 7777 if publik else 20000 + randi() % 30000
	var a := ["world", "--port", str(port), "--file", OS.get_user_data_dir().path_join("min.varld"), "--with-parent"]
	if publik:
		a.append("--public")
	hjalpserver = OS.execute_with_pipe(fil, a + extra_server, false)
	return not hjalpserver.is_empty()
func stoppa_server() -> void:
	if hjalpserver.is_empty():
		return
	hjalpserver.stdio.close()   # the server saves and closes when the pipe closes
	var pid: int = hjalpserver.pid
	for i in 80:
		if not OS.is_process_running(pid):
			break
		OS.delay_msec(50)
	if OS.is_process_running(pid):
		OS.kill(pid)
	hjalpserver = {}
func _connect_session() -> void:
	# Only a host launched by this client can supply a local time scale.
	var rate := 1.0
	if not hjalpserver.is_empty() and anslutning[0] == "127.0.0.1:%d" % port:
		var option := extra_server.find("--tempo")
		if option >= 0 and option + 1 < extra_server.size():
			rate = float(extra_server[option + 1])
	varld.anslut(anslutning[0], anslutning[1], nyckel(), anslutning[2], rate)

func anslut(adress: String, namn: String) -> void:
	anslutning = [adress, namn, menyer.start_origin]
	_connect_session()
	if importfil.size() > 0:
		varld.importera(importfil)
		importfil = PackedByteArray()
	omstart = 0.0
func lamna_varlden() -> void:
	inne = false
	anslutning = []
	varld.koppla_fran()
	stoppa_server()
	mer = {}; varldmer = {}; forut = {}
	spring_lage = false
	walking = false
	parera_lage = false
	fyrar.rensa()
	worksites.clear_sites()
	picnic.clear_sites()
	menyer.rensa_session()
	hud.rensa()
	meny_kamera = true
	menyer.visa_huvud()
func _notification(n: int) -> void:
	if n == NOTIFICATION_WM_CLOSE_REQUEST:
		avsluta()
func avsluta(kod := 0) -> void:
	if Ljud.stoppar: return
	await Ljud.stoppa()
	varld.koppla_fran()
	stoppa_server()
	get_tree().quit(kod)

# ---- Inmatning ----
func skjut(sekunder: float) -> void:
	skak = maxf(skak, sekunder)
## The mouse steers the view. The game keeps track of it itself: the window can answer wrong, for example without a screen
var mus_last := false
func fangad() -> bool:
	return inne and not menyer.oppen()
func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and fangad() and mus_last:
		# Godot converts the movement to the measure of the menus. Convert back, so that the mouse is as fast in every window
		var k := 0.0026 * float(Val.v.kanslighet) * get_viewport().get_screen_transform().get_scale().x
		yaw -= e.relative.x * k
		pitch = clampf(pitch - e.relative.y * k * (-1.0 if Val.v.vand_y else 1.0), -1.35, 1.2)
	elif e is InputEventMouseButton and e.pressed and fangad() and e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
		avstand = clampf(avstand + (-0.5 if e.button_index == MOUSE_BUTTON_WHEEL_UP else 0.5), 2.5, 9.0)
func _process(dt: float) -> void:
	if survey.active:
		survey.fly(dt)
		return
	if not hold_detail and detail.feed(dt): _val()
	dt = minf(dt, 0.25)
	var vill := Input.MOUSE_MODE_CAPTURED if fangad() and not Val.kontroll else (Input.MOUSE_MODE_HIDDEN if Val.kontroll else Input.MOUSE_MODE_VISIBLE)
	mus_last = vill == Input.MOUSE_MODE_CAPTURED
	if DisplayServer.get_name() != "headless" and Input.mouse_mode != vill:
		Input.mouse_mode = vill
	var dir := Vector2.ZERO
	var knappar := 0
	if fangad():
		var titt := Input.get_vector("titta_v", "titta_h", "titta_u", "titta_n") * 2.7 * float(Val.v.kanslighet) * dt
		yaw -= titt.x
		pitch = clampf(pitch - titt.y * 0.75 * (-1.0 if Val.v.vand_y else 1.0), -1.35, 1.2)
		var s := Input.get_vector("vanster", "hoger", "bak", "fram")
		dir = Vector2(sin(yaw), cos(yaw)) * s.y + Vector2(-cos(yaw), sin(yaw)) * s.x
		knappar = _knappar(s)
	var t0 := Time.get_ticks_usec()
	varld.day_clock(_day_fraction(varld.tid()))
	varld.bild(dt, dir, yaw, pitch, knappar, kam.position)
	hud.bildtid = lerpf(hud.bildtid, (Time.get_ticks_usec() - t0) / 1000.0, 0.05)
	_forbindelse(dt)
	if inne:
		var was_riding := int(forut.get("rider", -1)) >= 0
		forut = varld.jag()
		if was_riding != (forut.rider >= 0):
			# A quiet approach on foot should not lock the next ride to a walk.
			walking = false
			spring_lage = false
		if varld.ny_mer():
			var f: Variant = JSON.parse_string(varld.mer())
			if f is Dictionary:
				mer = f
				menyer.uppdatera()
		if varld.ny_varld():
			var f: Variant = JSON.parse_string(varld.varlden())
			if f is Dictionary:
				varldmer = f
				menyer.uppdatera()
		for h in varld.handelser():
			_handelse(h)
			if auto: auto.handelse(h)
	_kamera(dt)
	_ljussatt(dt)
	var tid := varld.tid()
	RenderingServer.global_shader_parameter_set("andning", varld.andning())
	var a := varld.andning()
	var p := varld.pos() if inne else kam.position
	var vind := varld.vind_vid(p) if inne else Vector2(0.55,0.26)
	RenderingServer.global_shader_parameter_set("vind",vind)
	residents.step(varld, _day_fraction(varld.tid()), kam.position, dt, varld.kvalitet, vind, atmosphere.snow)
	Ljud.murmur(Vector3(residents.voices.x, residents.voices.y, residents.voices.z), residents.voices.w)
	contact.step(varld, kam.position, dt, residents.places())
	if inne:
		residents.overhear(varld, hud)
		var cover: Image = varld.rain_cover()
		if cover != null:
			if rain_mask == null:
				rain_mask = ImageTexture.create_from_image(cover)
			else:
				rain_mask.update(cover)
			for wet: ShaderMaterial in [varld.mark_mat, atmosphere.rain]:
				wet.set_shader_parameter("rain_mask", rain_mask)
				wet.set_shader_parameter("rain_frame", varld.rain_frame())
	varld.vatten_mat.set_shader_parameter("high_water", varld.high_water())
	RenderingServer.global_shader_parameter_set("season", varld.season())
	varld.mark_mat.set_shader_parameter("film_axes", varld.ground_film(false) if inne else Vector4.ZERO)
	varld.mark_mat.set_shader_parameter("film_edges", varld.ground_film(true) if inne else Vector4.ZERO)
	gard.visible = p.y > -1000.0 and varld.hall() < 0
	fyrar.visible = gard.visible
	fyrar.steg(self,p)
	worksites.visible = gard.visible
	picnic.visible = gard.visible
	worksites.tick(self,p)
	picnic.tick(self,p)
	var outdoors := inne and gard.visible
	var signals: Array = varldmer.get("fyrar", [])
	var still: bool = Val.v.mindre_rorelse
	var mill_wind := vind
	if outdoors and p.distance_squared_to(wind_sails.anchor) <= wind_sails.RELEASE * wind_sails.RELEASE:
		mill_wind = varld.vind_vid(wind_sails.anchor)
	wind_sails.step(dt, outdoors, p, mill_wind, still)
	shade.step(dt, outdoors, p, vind, still, signals.has(float(shade.JOB)))
	varld.reduced_motion = still
	_water_sound -= dt
	if _water_sound <= 0.0:
		_water_sound = 0.2
		Ljud.river_signs(varld.river_signs() if outdoors else Vector4.ZERO)
	waterline.step(dt, outdoors, p, still, signals.has(float(waterline.JOB)), varld.tid(), varld.river_ice)
	var pace: Vector3 = forut.get("fart", Vector3.ZERO)
	river_shoal.step(dt, outdoors, p, still, pace.length(), tid)
	orange_line.step(dt, outdoors, p, still, signals.has(float(orange_line.JOB)), varld)
	commons_wildlife.update(self, p, dt)
	crossings.step(outdoors, p)
	wards.step(dt, outdoors, p, still, varld)
	rescue_lines.step(dt, outdoors, p, still, rescue_seen, _day_fraction(tid) * 24.0)
	yards.step(outdoors,p)
	yard_family.step(dt, outdoors, p, still, forut, knappar, varld)
	gard.steg(dt,outdoors,p,tid,vind)
	sodra.visible = gard.visible and p.y > -300.0
	sodra.steg(p,tid,varldmer.get("klapp") if inne and sodra.visible else null)
	var styrka := float(Val.v.get("rorelseoskarpa",0.0)) if fangad() and not Val.v.mindre_rorelse else 0.0
	var lutning := Vector2(yaw,pitch)
	var delta := Vector2(wrapf(yaw-senaste.x,-PI,PI),pitch-senaste.y)
	senaste = lutning
	var drag := delta.limit_length(0.035)*styrka*0.4
	var flykt := clampf((forut.get("fart",Vector3.ZERO).length()-7.5)*0.001,0.0,0.022)*styrka
	fartfilter.visible = drag.length_squared()>0.0000005 or flykt>0.0005
	if fartfilter.visible:
		fartmat.set_shader_parameter("turn",drag)
		fartmat.set_shader_parameter("run",flykt)
	RenderingServer.global_shader_parameter_set("spelare", varld.pos() if inne else Vector3(0, -999, 0))
	if inne:
		Ljud.stamning({"pos": varld.pos(), "region": varld.region(), "strid": forut.get("strid", false), "mall": forut.get("mall", -1), "under": forut.pos.y < -300.0, "himmel": forut.pos.y > 125.0, "fart": forut.fart.length(), "lage": forut.lage, "andning": a, "kam": kam, "rain": varld.shower(), "roof": varld.sheltered(varld.pos()), "submerged": varld.submerged(kam.position)})
func _knappar(s: Vector2) -> int:
	var k := 0
	if Val.v.vaxla_spring:
		if Input.is_action_just_pressed("spring"):
			spring_lage = not spring_lage
		if s.length() < 0.2:
			spring_lage = false
	else:
		spring_lage = Input.is_action_pressed("spring")
	if Val.v.vaxla_parera:
		if Input.is_action_just_pressed("parera"):
			parera_lage = not parera_lage
	else:
		parera_lage = Input.is_action_pressed("parera")
	for p in [["hopp", 1], ["slag", 4], ["hamta", 8], ["bruka", 16], ["rulla", 32], ["surf", 128], ["vissla", 512], ["ata", 1024], ["byt", 2048]]:
		# Pressed and let go within one frame is still a press.
		if Input.is_action_pressed(p[0]) or Input.is_action_just_pressed(p[0]):
			k |= p[1]
	if Input.is_action_just_pressed("walk"):
		walking = not walking
		if walking: spring_lage = false
	if spring_lage: k |= 2
	elif walking: k |= 4096
	if parera_lage: k |= 256
	if Input.is_action_pressed("anvand") or Input.is_action_just_pressed("anvand"):
		var g: Array = varld.anvand_nu()
		var handling := str(g[0]).trim_prefix("g_") if not g.is_empty() else ""
		if handling in ["ward_trade", "ward_forge", "ward_cook"]:
			if Input.is_action_just_pressed("anvand"):
				if handling == "ward_trade": kmd({"Barter": int(g[2])})
				else: menyer.visa_flikar("tillverka")
		elif handling in ["greet", "counter"]:
			if Input.is_action_just_pressed("anvand"):
				var who: Dictionary = varld.greet()
				var line := residents.greet(who, hud)
				if not who.is_empty(): kmd({"Greet": who.id})
				if who.get("bench", []).size() == 2:
					hud.pratare[2] = 0.0 # The panel carries the same words.
					menyer.ask_counter(who, line)
		elif handling == "ferry":
			if Input.is_action_just_pressed("anvand"):
				var hours: Array = varld.ferry_hours().map(func(r: Array): return Text.t("ferry_now" if r[1] < 1 else "ferry_soon" if r[1] < 60 else "ferry_hour", [r[0]] if r[1] < 60 else [r[0], ceili(r[1] / 60.0)]))
				hud.tal(Text.t("ferry_board"), " ".join(PackedStringArray(hours)))
		elif handling in ["ga_in", "valj_folk"]:
			if Input.is_action_just_pressed("anvand"):
				if handling == "valj_folk": menyer.visa_valj_folk()
				else: menyer.visa_ingang(g[2])
		else:
			k |= 64
	return k
func _forbindelse(dt: float) -> void:
	if anslutning.is_empty():
		return
	var f := varld.fas()
	if f == 3 and not inne and varld.jag().maxhp > 0.0:
		inne = true
		rescue_seen = varld.rescue_mask()
		menyer.start_origin = 0
		meny_kamera = false
		yaw = 3.005
		pitch = -0.15
		if varld.pos().distance_to(Vector3(112,330,318)) < 2.0:
			# The path to the bridge with the bell to the right of the direction of travel.
			yaw = 3.31
			pitch = -0.121
			if not auto: open_eyes()
		menyer.stang_allt()
		menyer.curtain()
		hud.rensa()
	if not inne and anslutning.size() > 0 and not hjalpserver.is_empty() and not OS.is_process_running(hjalpserver.pid):
		lamna_varlden()   # your own server closed: the world is open somewhere else
		menyer.fel(Text.t("varlden_upptagen"))
	elif f == 4:
		var n := varld.nekad()
		if n == "ingen_varld" and omstart < 25.0:
			omstart += dt
			if fmod(omstart, 1.0) < dt:
				_connect_session()
		else:
			lamna_varlden()
			menyer.fel(Text.t("n_" + n) if Text.finns("n_" + n) else Text.t("n_fel"))
	elif inne and f != 3:
		hud.status = Text.t("tappad")
	else:
		hud.status = ""
func _handelse(h: Dictionary) -> void:
	match h.typ:
		"ljud": Ljud.spela(h.namn, h.pos, h.loud)
		"traff":
			hud.traff(h)
			if h.jag and h.skada > 0:
				skjut(0.25)
				if Val.kontroll: Input.start_joy_vibration(0, 0.3, 0.5, 0.2)
			elif h.kritisk: skjut(0.14)
		"nej": hud.rad(Text.t("n_" + h.nyckel) if Text.finns("n_" + h.nyckel) else Text.t("n_fel"), Color(1, 0.72, 0.6)); Ljud.spela("nej")
		"sag": hud.sag(h.nyckel, h.arg)
		"tal":
			var namn := str(h.nyckel)
			var reply := rescue_lines.reply(namn, rescue_seen)
			if not reply.is_empty():
				hud.tal(h.vem, Text.t(reply))
			elif namn.begins_with("neighbour_"):
				# The physical result counts even before accepting the job.
				var home := int(namn.get_slice("_", 1))
				var line := namn + "_after" if varld.worksite_done(home) else namn
				hud.tal(h.vem, Text.t(line))
			elif namn.begins_with("island_"):
				menyer.island_visit(int(namn.trim_prefix("island_")),h.vem)
			elif namn.begins_with("arbete_") or namn.begins_with("tack_"):
				menyer.arbetsrad(int(namn.get_slice("_",1)),namn.begins_with("tack_"),h.vem)
			else: hud.tal(h.vem, Text.t(namn))
		"journal":
			rescue_seen = varld.rescue_mask()
			if menyer.skarm == "flikar" and menyer.flik == "journal": menyer._fyll()
		"chatt": hud.chatt(h)
		"marknad": menyer.marknad(JSON.parse_string(h.json))
		"byte": menyer.byte(JSON.parse_string(h.json))
		"counter": menyer.counter(h)
		"known":
			var again := residents.again(h, hud)
			if again != "": menyer.remembered(h.who, again)
		"karaktar": menyer.spara_karaktar(h.data)
		"nere": pass
		"rum": yaw = 0.0 if h.mall >= 0 else yaw
## Send an intent to the server.
func kmd(k) -> void:
	varld.kmd(JSON.stringify(k))

# ---- Camera and light ----
# Compose a view across the pair, leaving room for the dialogue on the right.
# Never turn the player's controls or move through a wall to frame a speaker.
func _frame_speaker(p: Vector3, actor: Vector3) -> bool:
	var line := (actor - p) * Vector3(1,0,1)
	if line.length_squared() < 0.3 or line.length_squared() > 13.0: return false
	var centre := p.lerp(actor,0.5) + Vector3.UP*1.14
	var side := line.normalized().cross(Vector3.UP)
	for sign_side in [1.0,-1.0]:
		var observer := (side*float(sign_side) - line.normalized()*0.55).normalized()
		var right := Vector3.UP.cross(observer)
		var focus := centre + right*1.12
		var eye := focus + observer*3.25 + Vector3.UP*0.52
		if varld.kamera_fri(centre,eye) < 0.99: continue
		if varld.kamera_fri(eye,actor+Vector3.UP*1.48) < 0.99: continue
		kam.position = eye
		kam.look_at(focus)
		kam.fov = 38.0
		soften(eye.distance_to(actor))
		return true
	return false

## A quad over the whole picture, drawn in the world's own order.
func _screen_pass(shader: Shader, priority: int) -> MeshInstance3D:
	var quad := MeshInstance3D.new()
	quad.mesh = QuadMesh.new()
	quad.mesh.size = Vector2(2, 2)
	quad.extra_cull_margin = 16384.0
	quad.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var mat := ShaderMaterial.new()
	mat.shader = shader
	mat.render_priority = priority
	quad.material_override = mat
	kam.add_child(quad)
	return quad

## Blur what lies well behind somebody `metres` away. Zero shows everything sharp.
func soften(metres: float) -> void:
	if _soft == null:
		if metres <= 0.0: return
		_soft = _screen_pass(preload("res://skuggor/soft.gdshader"), Material.RENDER_PRIORITY_MAX)
	_soft.visible = metres > 0.0
	_soft.material_override.set_shader_parameter("focus", metres)

## The one film moment (A1 to A3 in CINEMATOGRAPHY.md). A newcomer wakes in the
## grass and stands up. Any key, button or look gives the camera back at once,
## and the world runs on throughout.
var _waking := 1.0
var _woke := Vector2.ZERO
func open_eyes() -> void:
	if Val.v.mindre_rorelse: return
	_waking = 0.0
	_woke = Vector2(yaw, pitch)
func _wake(dt: float, p: Vector3) -> void:
	var busy := Input.is_anything_pressed() or _woke.distance_to(Vector2(yaw, pitch)) > 0.02
	_waking = minf(_waking + dt / (0.25 if busy else 7.0), 1.0)
	var ahead := Vector3(sin(yaw), 0, cos(yaw))
	var low := p + ahead * 0.5 + Vector3(-ahead.z, 0, ahead.x) * 0.95
	low.y = varld.sky_floor(low.x, low.z) + 0.18
	var k := smoothstep(0.3, 1.0, _waking)
	kam.position = low.lerp(kam.position, k)
	kam.rotation.x += lerpf(0.30, 0.0, k)
func _kamera(dt: float) -> void:
	skak = maxf(skak - dt, 0.0)
	if fast_kamera.size() == 2:
		kam.position = fast_kamera[0]
		kam.look_at(fast_kamera[1])
		return
	if meny_kamera:
		soften(0.0)
		var t := 0.0 if Val.v.mindre_rorelse else sin(Time.get_ticks_msec() * 0.00018)
		kam.position = Vector3(110.3+t*0.49,332.17+t*0.11,312.35)
		kam.fov = 52.0
		kam.look_at(Vector3(108.55,332.18,297))
		return
	var j := forut
	if j.is_empty():
		return
	var p: Vector3 = varld.pos()
	if menyer.speaker.is_finite() and not j.strid and j.nere <= 0.0 and not Val.v.mindre_rorelse and j.rider < 0:
		if _frame_speaker(p,menyer.speaker): return
	soften(0.0)
	var sikte := Vector3(sin(yaw) * cos(pitch), sin(pitch), cos(yaw) * cos(pitch))
	var hoger := Vector3(-cos(yaw), 0, sin(yaw))
	var rider: bool = j.rider >= 0
	var fart: float = j.fart.length()
	# Keep some near ground in view on a pony and see over a tall animal.
	var saddle := float(j.get("saddle_height", 1.5)) if rider else 0.0
	var vill := avstand + minf(0.82 * saddle, 4.8) + (1.3 if j.lage == 2 else 0.0)
	var boss: Dictionary = hud.boss
	if not boss.is_empty(): vill += 3.0
	var nav := p + Vector3.UP * ((saddle + 1.08 if rider else 1.47) - (0.5 if j.lage == 4 else 0.0))
	var bak := nav - sikte * vill + hoger * 0.38 + Vector3.UP * 0.35
	var f: float = varld.kamera_fri(nav, bak)
	fri = f if f < fri else lerpf(fri, f, 1.0 - exp(-dt * 5.0))
	kam.position = nav.lerp(bak, fri)
	kam.look_at(kam.position + sikte * 10.0 + Vector3.UP * 0.001)
	if _waking < 1.0: _wake(dt, p)
	if skak > 0.0 and not Val.v.mindre_rorelse:
		var s := skak * 0.35
		kam.position += Vector3(randf_range(-s, s), randf_range(-s, s), randf_range(-s, s)) * 0.6
	var vf := lerpf(62.,55.,smoothstep(185.,310.,p.y)) + clampf((fart - 6.0) * 0.8, 0.0, 13.0) * (0.0 if Val.v.mindre_rorelse else 1.0)
	fov = lerpf(fov, vf, 1.0 - exp(-dt * 4.0))
	kam.fov = fov
func _day_fraction(tid: float) -> float:
	return fposmod(tid / 1440.0 + 0.36, 1.0) if klocka < 0.0 else klocka

func _blanda(w: Vector4, a: Color, b: Color, c: Color, d: Color) -> Color:
	return a * w.x + b * w.y + c * w.z + d * w.w

# sun, its strength, fill, its strength, horizon, zenith, haze, daylight
const HALLS := [
	["fff0d8", 0.80, "c4c4d4", 0.50, "f2c79a", "4f92d4", 0.003, 1.0],
	["fff6e4", 0.80, "c4ccd8", 0.52, "c4e4ee", "4a97d6", 0.003, 1.0],
	["d8cce0", 0.56, "b4a8b4", 0.80, "4a3c62", "1c1a38", 0.006, 0.0],
	["e4e6c4", 0.72, "98b2bc", 0.84, "98b0b6", "5a7680", 0.019, 0.6],
	["ffe2c0", 1.1, "a4a6bc", 0.95, "75687a", "2c2a3c", 0.0026, 0.7],
	["fff6e0", 0.80, "c0d0d8", 0.52, "bce4ec", "3f93cc", 0.003, 1.0],
	["f6f8ff", 0.85, "a4b8e4", 0.48, "a4bee6", "5c80bc", 0.0018, 1.0],
	["ffdda4", 0.95, "a69ed0", 0.54, "f0bc9c", "4c4684", 0.003, 0.85],
	["ffeccc", 1.1, "90a2cc", 1.0, "4c6690", "1c2650", 0.0034, 0.3],
]

# The air to return to when the camera comes up from under water.
var _dry_air := []
func _ljussatt(dt: float) -> void:
	if not _dry_air.is_empty():
		miljo.fog_light_color = _dry_air[0]; miljo.fog_density = _dry_air[1]
		_dry_air = []
	var tid := varld.tid()
	var kl := _day_fraction(tid)   # 0 = midnight, 0.5 = the middle of the day
	var j := forut
	var p: Vector3 = varld.pos() if inne else (kam.position if fast_kamera.size() == 2 else Vector3(112, 333, 318))
	var under: bool = p.y < -300.0 and j.get("mall", -1) < 0
	var mall: int = varld.hall()
	var h := sin((kl - 0.25) * TAU)
	var dag := smoothstep(-0.12, 0.25, h)
	var gryn := exp(-pow(h / 0.48, 2.0)) * smoothstep(-0.25, 0.0, h)
	var v := (kl - 0.25) * TAU
	# The sun keeps to the lower half of the sky, so every hour has raking light
	# and a shaded side. The sky draws its disc from the same arc.
	var arc := Vector3(cos(v) * 0.85, sin(v) * 0.66, 0.42)
	var sd := Vector3(arc.x, maxf(absf(arc.y), 0.24), arc.z).normalized()   # the moon shines at night
	var region := varld.region_vid(p)
	var topp := Color(0.03, 0.05, 0.13).lerp(Color(0.2, 0.47, 0.82), dag)
	var kant := Color(0.08, 0.12, 0.22).lerp(Color(0.74, 0.88, 0.94), dag).lerp(Color(0.98, 0.66, 0.44), gryn * 0.65)
	var sf := Color(0.45, 0.57, 0.85).lerp(Color(1.0, 0.91, 0.74), dag).lerp(Color(1.0, 0.68, 0.42), gryn * 0.7)
	var ens := lerpf(0.42, 0.68, dag)
	var amb := Color(0.42, 0.52, 0.78).lerp(Color(0.66, 0.75, 0.87), dag).lerp(Color(0.78, 0.62, 0.62), gryn * 0.4)
	var ae := lerpf(1.05, 0.56, dag)
	var dis := 0.0017
	var moln := 0.45
	if region == 0: kant = kant.lerp(Color(0.72, 0.52, 0.44) * lerpf(0.3, 1.0, dag), 0.55); moln = 0.75; dis = 0.0021
	elif region == 1: kant = kant.lerp(Color(0.72, 0.93, 0.88) * lerpf(0.3, 1.0, dag), 0.4)
	elif region == 2: kant = kant.lerp(Color(0.84, 0.91, 0.98) * lerpf(0.3, 1.0, dag), 0.6); moln = 0.6; dis = 0.0019
	elif region == 3: kant = kant.lerp(Color(0.62, 0.58, 0.78) * lerpf(0.3, 1.0, dag), 0.5); topp = topp.lerp(Color(0.24, 0.24, 0.48), 0.4 * dag); moln = 0.85
	# Past the home waters the air follows the ground: frost, dry salt, soot, damp.
	var land: Vector4 = varld.climate(p) if mall < 0 else Vector4.ZERO
	var fjarr := clampf(land.x + land.y + land.z + land.w, 0.0, 1.0)
	if fjarr > 0.0:
		var ljust := lerpf(0.26, 1.0, dag)
		var luft := _blanda(land, Color("dbe8f6"), Color("f6dcae"), Color("c48f78"), Color("bfe3d2"))
		var valv := _blanda(land, Color("4f86c4"), Color("2f7fc4"), Color("566a94"), Color("3c86bd"))
		var stral := _blanda(land, Color("f3f6ff"), Color("ffe9c4"), Color("ffd2a4"), Color("fff6dc"))
		kant = kant.lerp(luft * ljust, 0.72 * fjarr * (1.0 - 0.45 * gryn))
		topp = topp.lerp(valv, 0.65 * fjarr * dag * (1.0 - 0.6 * gryn))
		sf = sf.lerp(stral, 0.7 * fjarr * dag * (1.0 - gryn))
		dis = lerpf(dis, land.dot(Vector4(0.0015, 0.0016, 0.0024, 0.0019)), fjarr)
		moln = lerpf(moln, land.dot(Vector4(0.62, 0.34, 0.86, 0.66)), fjarr)
		# Snow and salt throw the sun back. Turn it down before they burn out.
		ens *= lerpf(1.0, land.dot(Vector4(0.82, 0.80, 0.96, 1.0)), fjarr * dag)
		# Pale ground under the moon is silver before it is blue.
		var silver := clampf(land.x + land.y, 0.0, 1.0) * (1.0 - dag)
		sf = sf.lerp(Color(0.56, 0.62, 0.74), 0.65 * silver)
		amb = amb.lerp(Color(0.46, 0.52, 0.66), 0.65 * silver)
	# After dark every horizon belongs to the same night, whatever the day's dust.
	kant = kant.lerp(Color(0.085, 0.135, 0.27), 0.72 * (1.0 - dag) * (1.0 - gryn))
	if p.y > 125.0 and mall < 0:
		dis = 0.00165
		topp = Color("10192e").lerp(Color("115da9"), dag)
		kant = Color("39496d").lerp(Color("abd9ef"),dag).lerp(Color("ffc788"),gryn*0.8)
		moln = 0.71
		amb = Color("7d9dce").lerp(Color("c4d2ef"),dag)
		ae = lerpf(0.83,0.51,dag)
		ens = lerpf(0.415,0.59,dag)
	# Warm raking light, cooler shade. Do not change the exposure in the rooms.
	if not under and mall<0:
		sf = sf.lerp(Color("ffb365"),gryn*0.68)
		amb = amb.lerp(Color("b6baff"),gryn*0.35)
		miljo.adjustment_contrast = lerpf(1.06,1.10,gryn)
		miljo.tonemap_exposure = lerpf(0.98, 1.24, dag)
		# The painted shade in ljus.gdshaderinc carries most of the old flat fill.
		ae *= lerpf(0.86, 0.56, dag)
		ens *= lerpf(1.0, 1.48, dag)
	else:
		miljo.adjustment_contrast = 1.06
		miljo.tonemap_exposure = 1.2
	# A shower takes the blue out of the sky and the edge off the sun.
	var shower := varld.shower() if inne else review_rain
	if shower > 0.0:
		var slate := Color("8b96a3") * lerpf(0.16, 1.0, dag)
		topp = topp.lerp(slate.darkened(0.25), 0.9 * shower)
		kant = kant.lerp(slate, 0.85 * shower)
		sf = sf.lerp(Color("cfd8e0"), 0.8 * shower)
		ens *= 1.0 - 0.68 * shower
		ae *= 1.0 + 0.35 * shower * dag
		moln = lerpf(moln, 1.0, shower)
		dis = lerpf(dis, 0.0042, shower)
	if varldmer.get("utandning", false): kant = kant.lerp(Color(1.0, 0.93, 0.7), 0.4); ens *= 1.12
	if under:
		amb = Color(0.42, 0.72, 0.82); ae = 1.15; ens = 0.3; sf = Color(0.4, 0.85, 0.95); kant = Color(0.04, 0.12, 0.15); topp = Color(0.02, 0.035, 0.08); dis = 0.0075; sd = Vector3(0.2, 1, 0.3).normalized()
	elif mall >= 0:
		# The nine halls. Light, fill, air at the horizon and overhead, from the plates.
		var hall: Array = HALLS[mall]
		sf = Color(hall[0]); ens = hall[1]; amb = Color(hall[2]); ae = hall[3]
		kant = Color(hall[4]); topp = Color(hall[5]); dis = hall[6]; dag = hall[7]; moln = 0.6
		# Under a roof the day comes almost straight down through the opening. The same as HIGH in rise.rs.
		sd = (Vector3(0.2, 0.97, -0.13) if mall in [4, 6, 8] else Vector3(0.45, 0.85, -0.3)).normalized()
	var k := 1.0 - exp(-dt * 1.6)
	if skarm_ljus > 0.99: k = 1.0; skarm_ljus = 0.0
	sol.light_color = sol.light_color.lerp(sf, k)
	sol.light_energy = lerpf(sol.light_energy, ens, k)
	# A roof forty metres up must still shade the floor right in front of the camera.
	sol.directional_shadow_pancake_size = 60.0 if mall in [4, 6, 8] else 20.0
	sol.look_at_from_position(Vector3.ZERO, -sd, Vector3.UP if absf(sd.y) < 0.98 else Vector3.RIGHT)
	miljo.ambient_light_color = miljo.ambient_light_color.lerp(amb, k)
	miljo.ambient_light_energy = lerpf(miljo.ambient_light_energy, ae, k)
	# Land far off turns blue and violet before it meets the pale horizon.
	var luft_f := kant.lerp(Color("a3b8ea"), (0.78 - 0.42 * fjarr) * dag * (1.0 - 0.5 * gryn) * (1.0 - shower)) if mall < 0 and not under else kant
	miljo.fog_light_color = miljo.fog_light_color.lerp(luft_f, k)
	# Low ground beyond the traveller fills with mist, most at dawn and dusk.
	# Around the islands it is the cloud sea that swallows what hangs below.
	miljo.fog_height = lerpf(miljo.fog_height, (p.y - 14.0) if p.y > 125.0 else (p.y - 6.0), k)
	miljo.fog_height_density = lerpf(miljo.fog_height_density, 0.0 if under or mall >= 0 else 0.011 if p.y > 125.0 else 0.012 + 0.03 * gryn, k)
	miljo.fog_sun_scatter = lerpf(miljo.fog_sun_scatter, 0.0 if under or mall >= 0 else (0.10 + 0.22 * gryn) * dag, k)
	miljo.fog_density = lerpf(miljo.fog_density, dis, k)
	var deep := varld.submerged(kam.position) if inne else review_deep
	if deep > 0.05:
		# Water takes the red first, and everything beyond a few metres.
		_dry_air = [miljo.fog_light_color, miljo.fog_density]
		miljo.fog_light_color = Color("2b7f86").lerp(Color("0d3a4a"), clampf(deep / 6.0, 0.0, 1.0)) * lerpf(0.25, 1.0, dag)
		miljo.fog_density = 0.085
	var sky := miljo.ambient_light_color.srgb_to_linear() * miljo.ambient_light_energy
	var beam := sol.light_color.srgb_to_linear() * sol.light_energy
	RenderingServer.global_shader_parameter_set("sunward", sd)
	RenderingServer.global_shader_parameter_set("sunlight", Vector3(beam.r, beam.g, beam.b))
	RenderingServer.global_shader_parameter_set("skylight", Vector3(sky.r, sky.g, sky.b))
	hav.visible = kam.position.y > 208. and not under and mall<0
	if hav.visible:
		hav.position = Vector3(kam.position.x,195.,kam.position.z)
		molnmat.set_shader_parameter("kant",kant)
		molnmat.set_shader_parameter("dag",dag)
		molnmat.set_shader_parameter("gryn",gryn)
		molnmat.set_shader_parameter("sol",sf)
		molnmat.set_shader_parameter("drift",Vector2(0.81,0.38)*cos(fposmod(tid,60.)*TAU/60.))
	himmel.set_shader_parameter("hojd", kam.position.y)
	himmel.set_shader_parameter("topp", topp); himmel.set_shader_parameter("kant", kant); himmel.set_shader_parameter("solf", sf)
	himmel.set_shader_parameter("soldir", arc); himmel.set_shader_parameter("natt", 1.0 - dag); himmel.set_shader_parameter("moln", moln); himmel.set_shader_parameter("skur", shower)
	himmel.set_shader_parameter("under", 1.0 if under or mall == 8 else 0.0); himmel.set_shader_parameter("t", fposmod(tid, 20000.0))
	varld.vatten_mat.set_shader_parameter("himmel", kant)
	varld.vatten_mat.set_shader_parameter("blown", atmosphere.blown)
	varld.vatten_mat.set_shader_parameter("zenit", topp)
	var air := miljo.fog_light_color.srgb_to_linear()
	RenderingServer.global_shader_parameter_set("horisont", Vector4(air.r, air.g, air.b, miljo.fog_density))
	atmosphere.step(k, tid, dag, gryn, moln, shower, region, land, arc.normalized(), varld.vind_vid(p) if inne else Vector2(0.55, 0.26), not under and mall < 0, kam)
