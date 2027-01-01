extends Control
## All menus. Built from containers so that they hold on every screen size and can be used without a mouse.

const Bilder := preload("res://skript/bilder.gd")
var spel: Node3D
var speaker := Vector3.INF
var start_origin: int = 0  # Session choice for a new traveller. The server owns saved positions.
var _calling_target := -1
var _calling_bearing: Array = []
var skarm := ""        # which menu is open
var flik := "vaska"
var rot: Control
var innehall: VBoxContainer
var vantar_pa := []    # [action, slot] while a new key is being chosen
var knapp_vantar: Button
var bud := []
var bud_laddade := false
var budlista: VBoxContainer
var saldo: Label
var varuval: OptionButton
var gate_notes: Button
var crossing_back: Button
var holding_back := false
var bytet = null
var kartblad := {}  # Cached relief maps shared between views
var kartflik: Button
var chattrad: LineEdit
var kanal := "Nara"
var viskar := ""
var besked: Label
var fraga := []        # invitations: [key, name, time]
var fragruta: PanelContainer
var senaste_storlek := 0.0
var senaste_mer := ""
const LJUS := Color("f7f0df")
const TURKOS := Color("7fe8d8")
const FOLK := [Color("e8663f"), Color("3fb0d6"), Color("9cc0fa"), Color("b07be6"), Color("dcbc62")]

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	process_mode = Node.PROCESS_MODE_ALWAYS
	_tema()

	Val.andrat.connect(_tema)
	visa_huvud()

func _tema() -> void:
	var k := float(Val.v.textstorlek)
	if is_equal_approx(k, senaste_storlek): return
	senaste_storlek = k
	if skarm != "": _rita_om.call_deferred()
	var t := Theme.new()
	t.default_font = preload("res://typsnitt/Inter-Medium.otf")
	t.default_font_size = int(16 * k)
	var ruta := func(f: Color, kant := Color.TRANSPARENT, m := 10) -> StyleBoxFlat:
		var s := StyleBoxFlat.new()
		s.bg_color = f; s.set_corner_radius_all(5)
		s.content_margin_left = m + 4; s.content_margin_right = m + 4; s.content_margin_top = m * 0.6; s.content_margin_bottom = m * 0.6
		if kant.a > 0: s.border_color = kant; s.set_border_width_all(2)
		return s
	for typ in ["Button", "OptionButton"]:
		t.set_stylebox("normal", typ, ruta.call(Color("27434bed")))
		t.set_stylebox("hover", typ, ruta.call(Color("37606a")))
		t.set_stylebox("pressed", typ, ruta.call(Color(0.12, 0.36, 0.38, 1)))
		t.set_stylebox("disabled", typ, ruta.call(Color(0.12, 0.14, 0.19, 0.7)))
		t.set_stylebox("focus", typ, ruta.call(Color(0, 0, 0, 0), TURKOS))
		t.set_color("font_color", typ, LJUS); t.set_color("font_hover_color", typ, Color.WHITE); t.set_color("font_focus_color", typ, Color.WHITE); t.set_color("font_disabled_color", typ, Color(LJUS, 0.4))
	t.set_stylebox("normal", "LineEdit", ruta.call(Color("0d222bf2"), Color("566867")))
	t.set_stylebox("focus", "LineEdit", ruta.call(Color(0, 0, 0, 0), TURKOS))
	t.set_stylebox("panel", "PanelContainer", ruta.call(Color("122832f5"), Color("705f47"), 20))
	t.set_stylebox("focus", "CheckButton", ruta.call(Color(0, 0, 0, 0), TURKOS, 4))
	t.set_stylebox("focus", "HSlider", ruta.call(Color(0, 0, 0, 0), TURKOS, 4))
	t.set_color("font_color", "Label", LJUS)
	t.set_constant("separation", "VBoxContainer", 8); t.set_constant("separation", "HBoxContainer", 10)
	theme = t

func oppen() -> bool: return skarm != "" or chattrad != null or holding_back
func tacker() -> bool: return skarm in ["huvud", "laddar"]
func stang_allt() -> void:
	speaker = Vector3.INF
	skarm = ""; vantar_pa = []
	if rot: rot.queue_free(); rot = null
# A listing is marked as owned for the very traveller who is logged in.
# The chat field and invitations also lie outside the ordinary menu panel.
func rensa_session() -> void:
	_calling_target = -1
	_calling_bearing = []
	stang_allt()
	_stang_chatt()
	kanal = "Nara"
	viskar = ""
	fraga.clear()
	_visa_fraga()
	bud = []
	bud_laddade = false
	bytet = null
	flik = "vaska"
func fel(t: String) -> void:
	if is_instance_valid(besked):
		if besked.has_meta("name_error"): besked.remove_meta("name_error")
		besked.text = t
		besked.visible = true
	else: spel.hud.rad(t, Color(1, 0.72, 0.6))
func _rita_om() -> void:
	match skarm:
		"huvud": visa_huvud()
		"flikar": visa_flikar(flik)
		"people": _people()
		"installningar": visa_installningar()
		"kontroller": visa_kontroller()
		"paus": visa_paus()
		"bok": visa_bok(boksida)

# ---- Byggstenar ----
func _panel(namn: String, bredd: float, rubrik := "", hojd := 0.0, vanster := false) -> VBoxContainer:
	if rot: rot.queue_free()
	skarm = namn
	speaker = Vector3.INF
	rot = Control.new()
	rot.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(rot)
	if namn not in ["huvud", "laddar", "nat", "utseende"]:
		var m := ColorRect.new()
		m.color = Color(0.02, 0.03, 0.06, 0.14 if namn == "arbete" else 0.45); m.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		rot.add_child(m)
	var mitt := MarginContainer.new()
	mitt.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	for s in ["left", "right", "top", "bottom"]: mitt.add_theme_constant_override("margin_" + s, 28 if s != "left" or not vanster else 70)
	rot.add_child(mitt)
	var p := PanelContainer.new()
	p.custom_minimum_size = Vector2(minf(bredd, size.x - 60), hojd)
	p.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN if vanster else Control.SIZE_SHRINK_CENTER
	p.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	mitt.add_child(p)
	var v := VBoxContainer.new()
	p.add_child(v)
	if rubrik != "": v.add_child(_text(rubrik, 30, LJUS, true))
	return v
func _text(t: String, n := 16, f := LJUS, titel := false) -> Label:
	var l := Label.new()
	l.text = t
	l.add_theme_font_size_override("font_size", int(n * float(Val.v.textstorlek)))
	l.add_theme_color_override("font_color", f)
	if titel: l.add_theme_font_override("font", preload("res://typsnitt/Caladea-Bold.ttf"))
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return l
func _knapp(t: String, f: Callable, aktiv := true) -> Button:
	var b := Button.new()
	b.text = t; b.disabled = not aktiv
	b.pressed.connect(func(): Ljud.klick(); f.call())
	return b
func _hrad(barn: Array) -> HBoxContainer:
	var h := HBoxContainer.new()
	for b in barn: h.add_child(b)
	return h
func _rulle(h := 380.0) -> VBoxContainer:
	var s := ScrollContainer.new()
	s.custom_minimum_size.y = minf(h, size.y - 230); s.size_flags_horizontal = Control.SIZE_EXPAND_FILL; s.size_flags_vertical = Control.SIZE_EXPAND_FILL
	s.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; s.follow_focus = true
	var v := VBoxContainer.new()
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	s.add_child(v); s.set_meta("lista", v)
	v.set_meta("rulle", s)
	return v
func _falt(t: String, ph: String, langd := 24) -> LineEdit:
	var e := LineEdit.new()
	e.text = t; e.placeholder_text = ph; e.max_length = langd; e.custom_minimum_size.x = 200; e.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return e
func _fokus(n: Node) -> void:
	for c in n.find_children("*", "Control", true, false):
		if c is Button and not c.disabled or c is LineEdit:
			c.grab_focus()
			return

# ---- Huvudmeny ----
# A split bell gate, leaves and a plumb. The lines scale with the text column.
class Sigill extends Control:
	func _draw() -> void:
		var guld := Color("eabd76")
		var mitt := size * 0.5
		for spegel in [-1, 1]:
			var x := Vector2(spegel, 0)
			var y := Vector2.DOWN
			draw_line(mitt + x * 34, mitt + x * (mitt.x - 12), Color(guld, 0.58), 1.0, true)
			draw_line(mitt + x * 43 + y * 4, mitt + x * (mitt.x - 32) + y * 4, Color(guld, 0.22), 1.0, true)
			draw_circle(mitt + x * (mitt.x - 8), 1.8, guld, true, -1, true)
			var gren := PackedVector2Array()
			for i in 17:
				var t := i / 16.0
				gren.append(mitt + x * (3 + 22 * t * t) + y * (13 - 25 * t))
			draw_polyline(gren, guld, 1.8, true)
			draw_colored_polygon(PackedVector2Array([mitt + x * 9 + y * 7, mitt + x * 26 + y * 3, mitt + x * 20 + y * 11]), guld)
		draw_line(mitt - Vector2(0, 15), mitt, guld, 1.4, true)
		draw_circle(mitt, 3.4, guld, true, -1, true)

func _startpanel(id: String) -> VBoxContainer:
	var v := _panel(id, 410.0 + 130.0 * maxf(0.0, Val.v.textstorlek - 1.0), "", 0, true)
	v.get_parent().add_theme_stylebox_override("panel", StyleBoxEmpty.new())
	v.add_theme_constant_override("separation", 12)
	# The right side of the picture shows the real island.
	var skugga := TextureRect.new()
	var ton := GradientTexture1D.new()
	ton.gradient = Gradient.new()
	ton.gradient.offsets = PackedFloat32Array([0.0, 0.48, 0.68, 1.0])
	ton.gradient.colors = PackedColorArray([Color("0c1a22f2"), Color("10252ce4"), Color("172a32ba"), Color("20354300")])
	skugga.texture = ton
	skugga.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	skugga.mouse_filter = Control.MOUSE_FILTER_IGNORE
	rot.add_child(skugga)
	rot.move_child(skugga, 0)
	skugga.set_anchors_and_offsets_preset(Control.PRESET_LEFT_WIDE)
	skugga.offset_right = v.get_parent().custom_minimum_size.x * 1.56 + 110.0
	return v

func _framtradande(b: Button) -> Button:
	var s := StyleBoxFlat.new()
	s.set_corner_radius_all(3)
	s.bg_color = Color("e9be78")
	s.set_content_margin_all(10)
	s.border_color = Color("fbd899")
	s.set_border_width_all(1)
	b.add_theme_stylebox_override("normal", s)
	var hover := s.duplicate() as StyleBoxFlat
	hover.bg_color = Color("ffdf9f")
	b.add_theme_stylebox_override("hover", hover)
	var tryckt := s.duplicate() as StyleBoxFlat
	tryckt.bg_color = Color("ce9c5e")
	b.add_theme_stylebox_override("pressed", tryckt)
	for k in ["font_color", "font_focus_color", "font_pressed_color", "font_hover_color"]:
		b.add_theme_color_override(k, Color("192d33"))
	b.add_theme_font_override("font", preload("res://typsnitt/Inter-Bold.otf"))
	b.custom_minimum_size.y = 48
	return b

# Invalid drafts stay in the menu, out of the saved scarf table.
var _name_draft := ""

func _namn(v: VBoxContainer) -> LineEdit:
	# Preserve excess input so a long paste cannot silently open a different traveller.
	var namn := _falt(_name_draft if _name_draft != "" else Val.v.namn, Text.t("skriv_namn"), 0)
	namn.accessibility_name = Text.t("skriv_namn")
	namn.keep_editing_on_text_submit = true
	namn.accessibility_description = Text.t("name_length")
	namn.custom_minimum_size.y = 46
	namn.text_changed.connect(func(t):
		var value: String = t.strip_edges()
		_name_draft = value if _name_problem(value) != "" else ""
		Val.v.namn = value if _name_draft == "" else ""
		if is_instance_valid(besked) and besked.get_meta("name_error", false):
			besked.visible = false
			besked.remove_meta("name_error"))
	v.add_child(namn)
	besked = _text("", 14, Color("ffc5a4"))
	besked.visible = false
	v.add_child(besked)
	return namn

# Match giltigt_namn before launch. The server still checks every request.
var _unsupported := RegEx.create_from_string(r"[^\p{Alphabetic}\p{N} -]")
var _letter := RegEx.create_from_string(r"\p{Alphabetic}")

func _name_problem(value: String) -> String:
	if value.is_empty(): return "skriv_namn"
	if value.length() < 2 or value.length() > 16: return "name_length"
	if value.contains("  "): return "name_space"
	if _unsupported.search(value): return "name_symbols"
	if not _letter.search(value): return "name_letter"
	return ""

func _check_name(field: LineEdit) -> bool:
	var value := field.text.strip_edges()
	var problem := _name_problem(value)
	if problem != "":
		fel(Text.t(problem))
		besked.set_meta("name_error", true)
		field.grab_focus()
		return false
	_name_draft = ""
	Val.v.namn = value
	return true

func _apply_appearance() -> void:
	if spel.varld.has_method("provfigur"):
		Val.choose_ancestry(Val.ancestry())
		Val.choose_calling(Val.calling())
		_preview_profile()
		Val.byt_sjal(Val.sjal())
		spel.varld.set("sjal", Val.sjal())

func _spara_resenar() -> void:
	_apply_appearance()
	Val.spara()

func _lokalt(publik: bool, namn: LineEdit) -> void:
	if not _check_name(namn): return
	_spara_resenar()
	if not spel.starta_server(publik):
		fel(Text.t("server_saknas"))
		return
	visa_laddar()
	spel.anslut("127.0.0.1:%d" % spel.port, Val.v.namn)

func visa_huvud() -> void:
	var v := _startpanel("huvud")
	var titel := _text(Text.t("titel").replace(" in the ", "\nin the "), 64, LJUS, true)
	titel.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	titel.add_theme_font_size_override("font_size", clampi(_storlek(64), 57, 72))
	titel.add_theme_constant_override("line_spacing", -14)
	titel.add_theme_color_override("font_shadow_color", Color("07141caa"))
	titel.add_theme_constant_override("shadow_offset_y", 3)
	v.add_child(titel)
	var ornament := Sigill.new()
	ornament.custom_minimum_size.y = 40
	v.add_child(ornament)
	var namn := _namn(v)
	var start := _framtradande(_knapp(Text.t("spela_ensam"), _lokalt.bind(false, namn)))
	start.tooltip_text = Text.t("spela_ensam_om")
	v.add_child(start)
	namn.text_submitted.connect(func(_t): _lokalt(false, namn))
	var val := HBoxContainer.new()
	v.add_child(val)
	var skapare: bool = spel.varld.has_method("provfigur")
	if skapare:
		_preview_profile()
		spel.varld.set("sjal", Val.sjal())
		var utseende := _knapp(Text.t("utseende"), visa_utseende)
		utseende.tooltip_text = Text.t("appearance_hint")
		utseende.accessibility_description = utseende.tooltip_text
		utseende.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		val.add_child(utseende)
	var fler := _knapp(Text.t("flera"), visa_nat)
	fler.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	val.add_child(fler)
	if skapare:
		var links := HFlowContainer.new()
		links.alignment = FlowContainer.ALIGNMENT_CENTER
		links.add_child(_arrival_button())
		# A tool for builders. An exported game has neither this button nor the key.
		if spel.get("survey") != null and OS.has_feature("editor"):
			var terrain := _knapp(Text.t("survey"), func(): spel.survey.open())
			terrain.name = "TerrainSurvey"
			terrain.flat = true
			terrain.add_theme_font_size_override("font_size", _storlek(15))
			links.add_child(terrain)
		v.add_child(links)
	var r := HFlowContainer.new()
	r.alignment = FlowContainer.ALIGNMENT_CENTER
	r.add_theme_constant_override("h_separation", 4)
	v.add_child(r)
	for k in [["installningar", visa_installningar], ["importera", _importera], ["krediter", visa_om], ["avsluta", func(): spel.avsluta()]]:
		var b := _knapp(Text.t(k[0]), k[1])
		b.flat = true
		b.add_theme_font_size_override("font_size", _storlek(14))
		r.add_child(b)
	# A press on A from the previous screen must not start a server.
	namn.grab_focus()
	namn.select_all()

func _storlek(n: int) -> int:
	return roundi(n * float(Val.v.textstorlek))

func visa_nat() -> void:
	var v := _startpanel("nat")
	v.add_child(_text(Text.t("flera"), 34, LJUS, true))
	var namn := _namn(v)
	var adr := _falt(Val.v.adress, Text.t("adress"), 80)
	adr.custom_minimum_size.y = 44
	v.add_child(adr)
	var anslut := func():
		if not _check_name(namn): return
		if adr.text.strip_edges() == "":
			fel(Text.t("adress"))
			adr.grab_focus()
			return
		Val.v.adress = adr.text.strip_edges()
		_spara_resenar()
		visa_laddar()
		spel.anslut(Val.v.adress if ":" in Val.v.adress else Val.v.adress + ":7777", Val.v.namn)
	adr.text_submitted.connect(func(_t): anslut.call())
	v.add_child(_framtradande(_knapp(Text.t("anslut"), anslut)))
	v.add_child(HSeparator.new())
	v.add_child(_knapp(Text.t("oppna"), _lokalt.bind(true, namn)))
	v.add_child(_text(Text.t("oppna_om"), 14, Color(LJUS, 0.85)))
	v.add_child(_knapp(Text.t("tillbaka"), visa_huvud))
	(adr if Val.v.namn != "" else namn).grab_focus()

class Provfot extends Control:
	func _draw() -> void:
		draw_set_transform(Vector2(size.x * 0.5, size.y * 0.932), 0.0, Vector2(1.0, 0.17))
		for i in 12:
			draw_circle(Vector2.ZERO, 86.0 - i * 4.0, Color("07191d", 0.075), true, -1, true)
		draw_arc(Vector2.ZERO, 89.0, 0, TAU, 88, Color("eabd76", 0.42), 1.5, true)

func _vridknapp(fot: Control, scen: MultiMeshInstance3D, hoger: bool) -> void:
	var vinkel := PI / 4.0 if hoger else -PI / 4.0
	var b := _knapp("›" if hoger else "‹", func(): scen.rotate_y(vinkel))
	b.tooltip_text = Text.t("vrid_h" if hoger else "vrid_v")
	b.accessibility_name = b.tooltip_text
	b.flat = true
	b.add_theme_font_size_override("font_size", 36)
	b.add_theme_color_override("font_color", Color("f4d296"))
	fot.add_child(b)
	b.set_anchors_and_offsets_preset(Control.PRESET_CENTER_RIGHT if hoger else Control.PRESET_CENTER_LEFT)
	b.custom_minimum_size = Vector2(52, 64)
	b.grow_horizontal = Control.GROW_DIRECTION_BEGIN if hoger else Control.GROW_DIRECTION_END
	b.grow_vertical = Control.GROW_DIRECTION_BOTH

# The pennant shows a local object. It never represents a pledge.
class LandingPennant extends Control:
	const CLOTH := ["225c62", "913f2e", "1f5671", "3e536b", "654169"]
	const THREAD := Color("ffe6ad")
	var port := 0

	func _draw() -> void:
		var scale_factor := minf(size.x / 52.0, size.y / 62.0)
		draw_set_transform(size * 0.5, 0, Vector2.ONE * scale_factor)
		var cloth := PackedVector2Array([Vector2(-19,-24),Vector2(19,-24),Vector2(19,28),Vector2(0,20),Vector2(-19,28)])
		draw_colored_polygon(cloth, Color(CLOTH[port]))
		cloth.append(cloth[0])
		draw_polyline(cloth, Color("d9b36b"), 1.2, true)
		draw_line(Vector2(-24,-25),Vector2(24,-25), Color("d9b36b"), 3, true)
		for edge: int in [-1,1]:
			draw_circle(Vector2(24 * edge,-25), 2, THREAD)
			draw_dashed_line(Vector2(16 * edge,-21), Vector2(16 * edge,20), Color("ebcc84"), 1, 3)
		match port:
			0: # Tuning bell
				draw_arc(Vector2(0,-5), 8, PI, TAU, 18, THREAD, 2, true)
				draw_polyline(PackedVector2Array([Vector2(-8,-5),Vector2(-11,5),Vector2(11,5),Vector2(8,-5)]), THREAD, 2, true)
				draw_circle(Vector2(0,9), 2.5, THREAD)
			1: # Nella's scored loaf
				draw_set_transform(size * 0.5, -0.35, Vector2(1.0,0.65) * scale_factor)
				draw_circle(Vector2.ZERO, 12, THREAD, false, 2.4, true)
				for x in [-5,0,5]: draw_line(Vector2(x - 1,-6),Vector2(x + 1,4),THREAD,2,true)
			2: # A net with one mended knot
				for sign_x: int in [-1,1]:
					for x in [-12,-4,4]:
						draw_line(Vector2(x * sign_x,-11),Vector2((x + 8) * sign_x,0),THREAD,1.6,true)
						draw_line(Vector2((x + 8) * sign_x,0),Vector2(x * sign_x,11),THREAD,1.6,true)
				draw_circle(Vector2(4,0), 3, THREAD)
			3: # A raised sled runner
				draw_line(Vector2(-10,-5),Vector2(7,-5),THREAD,3,true)
				for x in [-7,5]: draw_line(Vector2(x,-5),Vector2(x + 2,6),THREAD,2,true)
				draw_line(Vector2(-12,6),Vector2(5,6),THREAD,2,true)
				draw_arc(Vector2(5,-1),7,0,PI / 2,12,THREAD,2,true)
			4: # Toma's rain gauge
				draw_polyline(PackedVector2Array([Vector2(-10,1),Vector2(-6,10),Vector2(6,10),Vector2(10,1)]),THREAD,2,true)
				draw_circle(Vector2(0,-5), 4, THREAD)
				draw_colored_polygon(PackedVector2Array([Vector2(-4,-5),Vector2(0,-14),Vector2(4,-5)]), THREAD)

func _arrival_button() -> Button:
	var place: String = Text.START if start_origin == 0 else Text.BYAR[start_origin - 1]
	var button := _knapp(Text.t("arrival_at", [place]), func(): visa_utseende(true))
	button.name = "NewArrival"
	button.flat = true
	button.add_theme_font_size_override("font_size", _storlek(15))
	button.add_theme_color_override("font_color", Color("f4d296"))
	button.accessibility_description = Text.t("origin_rule")
	button.tooltip_text = button.accessibility_description
	return button

func _starting_point(v: VBoxContainer) -> OptionButton:
	var title := _text(Text.t("origin"), 21, Color("f4d296"), true)
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(title)
	var choice := OptionButton.new()
	choice.name = "StartOrigin"
	choice.accessibility_name = title.text
	choice.custom_minimum_size.y = 44
	choice.add_item("%s · %s" % [Text.START, Text.t("origin_neutral")], 0)
	for i in Text.BYAR.size():
		choice.add_item("%s · %s" % [Text.BYAR[i], spel.tabeller.regioner[i].folk[Text.EN]], i + 1)
	choice.select(start_origin)
	v.add_child(choice)
	var flag := LandingPennant.new()
	flag.custom_minimum_size = Vector2(52, 62)
	flag.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var rumour := _text("", 16, LJUS, true)
	rumour.name = "LandingStory"
	rumour.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	var row := _hrad([flag, rumour])
	v.add_child(row)
	var show_place := func(index: int):
		flag.port = index
		flag.queue_redraw()
		rumour.text = Text.t("landing_%d" % index)
		choice.accessibility_description = rumour.text + " " + Text.t("origin_rule")
	show_place.call(start_origin)
	choice.item_selected.connect(func(index: int):
		start_origin = index
		show_place.call(index)
		Ljud.klick())
	var note := _text(Text.t("origin_rule"), 15, Color(LJUS, 0.9))
	note.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(note)
	return choice

# Reuse the traveller mesh and material without creating a player.
func _preview_profile() -> void:
	# The network's existing calling field describes the body only.
	spel.varld.set("calling", Val.ancestry())
	spel.varld.set("craft", Val.calling())

func _profile_choice(kind: String, key: String, value: int) -> OptionButton:
	var option := OptionButton.new()
	option.name = kind
	option.accessibility_name = Text.t(key)
	option.custom_minimum_size.y = 44
	option.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	for i in 5:
		option.add_item(Text.t("%s_%d" % [key, i]))
	option.select(value + 1)
	return option

func visa_utseende(choose_home := false) -> void:
	var v := _startpanel("utseende")
	v.get_parent().custom_minimum_size.y = minf(720.0, size.y - 60.0)
	v.add_theme_constant_override("separation", 7)
	var ancestry := _profile_choice("Ancestry", "ancestry", Val.ancestry())
	var choice := _profile_choice("Calling", "calling", Val.calling())
	v.add_child(_hrad([ancestry, choice]))
	var story := _text("", 15, Color("f4d296"))
	story.name = "CallingStory"
	story.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(story)
	var vy := SubViewport.new()
	vy.size = Vector2i(640, 720)
	vy.transparent_bg = true
	vy.own_world_3d = true
	vy.msaa_3d = Viewport.MSAA_4X
	vy.render_target_update_mode = SubViewport.UPDATE_WHEN_VISIBLE
	v.add_child(vy)
	var scen := MultiMeshInstance3D.new()
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.use_custom_data = true
	var show_calling := func(index: int):
		_preview_profile()
		mm.mesh = spel.varld.call("provfigur")
		story.text = Text.t("calling_story_%d" % index)
		choice.accessibility_description = story.text + " " + Text.t("origin_rule")
	show_calling.call(choice.selected)
	mm.instance_count = 1
	mm.set_instance_transform(0, Transform3D.IDENTITY)
	mm.set_instance_color(0, Color("c9a24a", 0.17))
	scen.multimesh = mm
	scen.material_override = spel.varld.figur_mat
	vy.add_child(scen)
	var kamera := Camera3D.new()
	kamera.fov = 31
	vy.add_child(kamera)
	kamera.look_at_from_position(Vector3(0.88, 1.28, 3.83), Vector3(0, 0.97, 0))
	var miljo := Environment.new()
	miljo.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	miljo.ambient_light_color = Color("bacbe2")
	miljo.ambient_light_energy = 0.75
	kamera.environment = miljo
	var sol := DirectionalLight3D.new()
	vy.add_child(sol)
	sol.light_color = Color("fff0d4")
	sol.look_at_from_position(Vector3(-2, 3, 2), Vector3.ZERO)
	var fot := Provfot.new()
	fot.custom_minimum_size.y = 166
	fot.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(fot)
	var modell := Bilder.bild(vy.get_texture(), 0)
	fot.add_child(modell)
	modell.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_vridknapp(fot, scen, false)
	_vridknapp(fot, scen, true)
	var namn := _text("", 17, LJUS, true)
	namn.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	var valj := func(i: int):
		Val.byt_sjal(i)
		spel.varld.set("sjal", i)
		mm.set_instance_custom_data(0, Color(i * 8.0, 0, 0, 0))
		namn.text = "%s · %s" % [Text.t("byt_sjal"), Text.t("sjal_%d" % i)]
	var rad := HBoxContainer.new()
	rad.add_theme_constant_override("separation", 6)
	v.add_child(_hrad([namn, rad]))
	for i in 4:
		var b := _knapp("◆", valj.bind(i))
		b.tooltip_text = Text.t("sjal_%d" % i)
		b.accessibility_name = b.tooltip_text
		b.add_theme_color_override("font_color", Color(["f6a518", "cf3b2a", "48bce0", "b58ade"][i]))
		b.add_theme_color_override("font_focus_color", b.get_theme_color("font_color"))
		b.add_theme_color_override("font_hover_color", b.get_theme_color("font_color"))
		b.add_theme_font_size_override("font_size", 28)
		b.custom_minimum_size = Vector2(48, 48)
		rad.add_child(b)
	var origin := _starting_point(v)
	ancestry.item_selected.connect(func(index: int):
		Val.choose_ancestry(index - 1)
		show_calling.call(choice.selected))
	choice.item_selected.connect(func(index: int):
		Val.choose_calling(index - 1)
		show_calling.call(index))
	var back := _framtradande(_knapp(Text.t("tillbaka"), _utseende_klart))
	v.add_child(back)
	for swatch in rad.get_children():
		swatch.focus_neighbor_bottom = swatch.get_path_to(origin)
	origin.focus_neighbor_bottom = origin.get_path_to(back)
	back.focus_neighbor_top = back.get_path_to(origin)
	var vald := Val.sjal()
	valj.call(vald)
	if choose_home: origin.grab_focus()
	else: ancestry.grab_focus()

func _utseende_klart() -> void:
	Val.spara()
	visa_huvud()

func _sky() -> TextureRect:
	var vy := Bilder.bild(preload("res://bilder/himmel.webp"), 0)
	vy.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	vy.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	return vy

## Keep the sky up until there is ground to stand on. It never takes a click,
## and a slow computer gets to see the world after five seconds anyway.
func curtain() -> void:
	var vy := _sky()
	vy.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(vy)
	var until := Time.get_ticks_msec() + 5000
	while spel.inne and spel.varld.hall() < 0 and Time.get_ticks_msec() < until:
		var net: Dictionary = spel.varld.natlage()
		if net.terrain_tiles > 0 and (net.missing_at < 0.0 or net.missing_at > 250.0): break
		await get_tree().process_frame
	create_tween().tween_property(vy, "modulate:a", 0.0, 0.0 if Val.v.mindre_rorelse else 0.35).finished.connect(vy.queue_free)

func visa_laddar() -> void:
	var v := _panel("laddar", 420)
	var vy := _sky()
	rot.add_child(vy)
	rot.move_child(vy, 0)
	v.add_child(_text(Text.t("startar"), 26, LJUS, true))
	v.add_child(_text(Text.t("loggar_in"), 15, Color(LJUS, 0.7)))
	v.add_child(_knapp(Text.t("avbryt"), func(): spel.lamna_varlden()))
func visa_om() -> void:
	var v := _panel("om", 560, Text.t("krediter"))
	v.add_child(_text(Text.t("om_text"), 16))
	v.add_child(_knapp(Text.t("tillbaka"), _bakat)); _fokus(v)
func _importera() -> void:
	var d := FileDialog.new()
	d.file_mode = FileDialog.FILE_MODE_OPEN_FILE; d.access = FileDialog.ACCESS_FILESYSTEM; d.add_filter("*.traveller,*.karaktar", "Traveller"); d.use_native_dialog = false
	d.file_selected.connect(func(f): spel.importfil = FileAccess.get_file_as_bytes(f); fel(Text.t("importerad")))
	add_child(d); d.popup_centered_ratio(0.6)
func spara_karaktar(data: PackedByteArray) -> void:
	var f := OS.get_user_data_dir().path_join("%s.traveller" % spel.mer.get("namn", "traveller"))
	var ut := FileAccess.open(f, FileAccess.WRITE)
	ut.store_buffer(data); ut.close()
	spel.hud.rad(Text.t("exporterad", [f]), TURKOS)
func _bakat() -> void:
	if skarm == "utseende": _utseende_klart()
	elif spel.inne: visa_paus()
	else: visa_huvud()
func visa_paus() -> void:
	var v := _panel("paus", maxf(410.0, _storlek(342)), Text.t("titel"))
	v.add_child(_knapp(Text.t("fortsatt"), stang_allt))
	if not spel.mer.get("valt", false): v.add_child(_knapp(Text.t("g_valj_folk"), visa_valj_folk))
	v.add_child(_hrad([_knapp(Text.t("bok"), visa_bok.bind(0)), _knapp(Text.t("journal"), visa_flikar.bind("journal"))]))
	v.add_child(_knapp(Text.t("vaska"), visa_flikar.bind("vaska")))
	v.add_child(_knapp(Text.t("karta"), visa_flikar.bind("karta")))
	v.add_child(_knapp(Text.t("installningar"), visa_installningar))
	if spel.forut.get("mall", -1) >= 0: v.add_child(_knapp(Text.t("ga_ut"), func(): spel.kmd("GaUt"); stang_allt()))
	v.add_child(_knapp(Text.t("exportera"), func(): spel.kmd("Exportera")))
	v.add_child(_knapp(Text.t("till_menyn"), func(): spel.lamna_varlden()))
	v.add_child(_knapp(Text.t("avsluta"), func(): spel.avsluta()))
	_fokus(v)

var boksida := 0

func visa_bok(sida: int) -> void:
	boksida = wrapi(sida, 0, 4)
	var v := _panel("bok", 950, Text.t("bok"))
	var blad := Bilder.blad(boksida)
	for y in 3:
		var rad := HBoxContainer.new()
		v.add_child(rad)
		for x in 3:
			var i := y * 3 + x
			var namn: String = spel.tabeller.sorter[boksida * 9 + i][Text.EN]
			var kort := _hrad([Bilder.illustration(blad, i), _text(namn, 17)])
			kort.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			rad.add_child(kort)
	var fram := _knapp(Text.t("nasta"), visa_bok.bind(boksida + 1))
	var bak := _knapp(Text.t("forra"), visa_bok.bind(boksida - 1))
	v.add_child(_hrad([bak, _text("%d / 4" % (boksida + 1), 16, TURKOS), fram, _knapp(Text.t("tillbaka"), visa_paus)]))
	fram.grab_focus()

# ---- Settings ----
func visa_installningar() -> void:
	var v := _panel("installningar", 620, Text.t("installningar"))
	var l := _rulle(420); v.add_child(l.get_meta("rulle"))
	var val := func(k: String, namn: Array):
		var o := OptionButton.new()
		for n in namn: o.add_item(n)
		o.selected = int(Val.v[k]); o.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		o.item_selected.connect(func(i): Val.satt(k, i))
		l.add_child(_hrad([_text(Text.t(k)), o]))
	var reg := func(k: String, a: float, b: float, s: float):
		var o := HSlider.new()
		o.min_value = a; o.max_value = b; o.step = s; o.value = float(Val.v[k]); o.size_flags_horizontal = Control.SIZE_EXPAND_FILL; o.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		o.value_changed.connect(func(x): Val.satt(k, x))
		l.add_child(_hrad([_text(Text.t(k)), o]))
		return o
	var pa := func(k: String):
		var o := CheckButton.new()
		o.button_pressed = Val.v[k]; o.toggled.connect(func(x): Val.satt(k, x))
		l.add_child(_hrad([_text(Text.t(k)), o]))
		return o
	val.call("grafik", [Text.t("lag"), Text.t("mellan"), Text.t("hog")]); val.call("sikt", [Text.t("lag"), Text.t("mellan"), Text.t("hog")])
	reg.call("volym", 0, 1, 0.05); reg.call("musik", 0, 1, 0.05); reg.call("kanslighet", 0.2, 3, 0.1); reg.call("textstorlek", 0.8, 1.6, 0.1)
	var lugn: CheckButton = pa.call("mindre_rorelse")
	var oskarpa: HSlider = reg.call("rorelseoskarpa", 0, 1, 0.05)
	var uppdatera_reglage := func(aktiv: bool):
		oskarpa.editable = not aktiv
		oskarpa.get_parent().modulate.a = 0.5 if aktiv else 1.0
		oskarpa.focus_mode = Control.FOCUS_NONE if aktiv else Control.FOCUS_ALL
	lugn.toggled.connect(uppdatera_reglage)
	uppdatera_reglage.call(lugn.button_pressed)
	for k in ["visa_rad", "helskarm", "vsync", "vand_y", "vaxla_spring", "vaxla_parera", "farger", "visa_natlage"]: pa.call(k)
	v.add_child(_hrad([_knapp(Text.t("kontroller"), visa_kontroller), _knapp(Text.t("tillbaka"), _bakat)]))
	_fokus(v)
func visa_kontroller() -> void:
	var v := _panel("kontroller", 700, Text.t("kontroller"))
	var l := _rulle(400); v.add_child(l.get_meta("rulle"))
	l.add_child(_hrad([_text(""), _text(Text.t("tangent"), 13, Color(LJUS, 0.6)), _text(Text.t("kontroll"), 13, Color(LJUS, 0.6))]))
	for h in Val.HANDLINGAR:
		var r := [_text(Text.t("a_" + h))]
		for i in 2:
			var b := Button.new()
			b.text = Val.bindnamn(Val.bindningar[h][i]); b.size_flags_horizontal = Control.SIZE_EXPAND_FILL; b.name = "%s_%d" % [h, i]
			b.pressed.connect(func(): vantar_pa = [h, i]; knapp_vantar = b; b.text = Text.t("tryck_ny"); b.release_focus())
			r.append(b)
		l.add_child(_hrad(r))
	besked = _text("", 14, Color("ffe0a0")); v.add_child(besked)
	v.add_child(_hrad([_knapp(Text.t("aterstall"), func(): Val.aterstall_tangenter(); visa_kontroller()), _knapp(Text.t("tillbaka"), visa_installningar)]))
	_fokus(v)
func _input(e: InputEvent) -> void:
	# B also rolls. Keep gameplay input suspended until the menu press ends.
	if e is InputEventJoypadButton and e.is_action("ui_cancel"):
		holding_back = e.pressed and oppen()
	if vantar_pa.is_empty(): return
	if e is InputEventKey and e.pressed and e.physical_keycode == KEY_ESCAPE and vantar_pa[0] != "meny":
		vantar_pa = []; get_viewport().set_input_as_handled(); visa_kontroller(); return
	var b: Array = Val.tolka(e)
	if b.is_empty() or (b[0] in ["t", "m"]) != (vantar_pa[1] == 0): return
	get_viewport().set_input_as_handled()
	var h: String = vantar_pa[0]
	vantar_pa = []
	var annan: String = Val.bind_om(h, b)
	visa_kontroller()
	if annan != "": besked.text = Text.t("krock", [Text.t("a_" + annan)])

# ---- During play ----
func _unhandled_input(e: InputEvent) -> void:
	if not spel.inne: 
		if e.is_action_pressed("ui_cancel") and skarm != "huvud" and skarm != "laddar": _bakat()
		return
	if chattrad: 
		if e.is_action_pressed("ui_cancel"): _stang_chatt()
		return
	if e.is_action_pressed("meny") or (skarm != "" and e.is_action_pressed("ui_cancel")):
		if skarm == "": visa_paus()
		elif skarm == "ingang" and is_instance_valid(gate_notes) and gate_notes.button_pressed:
			gate_notes.button_pressed = false
		elif skarm == "crossings": crossing_back.pressed.emit()
		elif skarm == "people": visa_flikar("journal")
		elif skarm in ["installningar", "kontroller", "bok"]: _bakat()
		else: stang_allt()
	elif e.is_action_pressed("vaska"): _vaxla("vaska")
	elif e.is_action_pressed("karta"): _vaxla("karta")
	elif e.is_action_pressed("chatt") and skarm == "": visa_chatt()
	else: return
	get_viewport().set_input_as_handled()
func _vaxla(f: String) -> void:
	if skarm == "flikar" and flik == f: stang_allt()
	else: visa_flikar(f)
func _process(dt: float) -> void:
	if holding_back and not Input.is_action_pressed("ui_cancel"): holding_back = false
	if not spel.inne: return
	var j: Dictionary = spel.forut
	if j.get("nere", 0.0) > 0.0:
		if skarm != "nere":
			stang_allt()
			skarm = "nere"
			rot = Control.new(); rot.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); add_child(rot)
			var b := _knapp(Text.t("vakna"), func(): spel.kmd("VaknaUpp"))
			rot.add_child(b); b.set_anchors_and_offsets_preset(Control.PRESET_CENTER); b.position.y += 60; b.grab_focus()
	elif skarm == "nere": stang_allt()
	for f in fraga: f[2] -= dt
	if fraga.size() > 0 and fraga[0][2] <= 0: fraga.pop_front(); _visa_fraga()
	if fraga.size() > 0 and skarm == "" and Input.is_action_just_pressed("ui_accept") and Input.is_action_pressed("parera"): _svara(true)
func visa_valj_folk() -> void:
	var v := _panel("folk", maxf(980, 770 * Val.v.textstorlek), Text.t("valj_folk"))
	v.add_child(_text(Text.t("valj_folk_om"), 15, Color(LJUS, 0.8)))
	var h := HBoxContainer.new(); v.add_child(h)
	for i in 4:
		var r: Dictionary = spel.tabeller.regioner[i]
		var p := PanelContainer.new()
		var s := StyleBoxFlat.new()
		s.bg_color = Color(FOLK[i].darkened(0.68), 0.95); s.border_color = FOLK[i]; s.border_width_top = 5; s.set_corner_radius_all(5); s.set_content_margin_all(16)
		p.add_theme_stylebox_override("panel", s); p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var k := VBoxContainer.new(); p.add_child(k)
		k.add_child(Bilder.portratt(i))
		k.add_child(_text(r.folk[Text.EN], 24, FOLK[i].lightened(0.35), true))
		k.add_child(_text("%s · %s" % [Text.BYAR[i], r.namn[Text.EN]], 14, Color(LJUS, 0.84)))
		var om := _text(Text.t("folk_%d" % i), 15); om.size_flags_vertical = Control.SIZE_EXPAND_FILL; k.add_child(om)
		k.add_child(_knapp(Text.t("valj"), _bekrafta_folk.bind(i)))
		h.add_child(p)
	var senare := _knapp(Text.t("valj_senare"), stang_allt)
	v.add_child(senare)
	senare.grab_focus()

func _bekrafta_folk(i: int) -> void:
	var r: Dictionary = spel.tabeller.regioner[i]
	var v := _panel("bekrafta_folk", 530, r.folk[Text.EN])
	v.add_child(_text("%s · %s" % [Text.BYAR[i], r.namn[Text.EN]], 19, Color("f5cd92")))
	v.add_child(_text(Text.t("valj_folk_om"), 15))
	var bak := _knapp(Text.t("tillbaka"), visa_valj_folk)
	v.add_child(_framtradande(_knapp(Text.t("bekrafta_folk"), func():
		spel.kmd({"ValjFolk": i})
		stang_allt())))
	v.add_child(bak)
	bak.grab_focus()

# Brass fittings in the millwrights' sketches. The cart is shown side-on.
# The four hatch centres follow the Crucible floor plan in karna/src/mote.rs.
class CrewSketch extends Control:
	const BRASS := Color("efbd76")
	const INK := Color("11242c")
	const COPPER := Color("b47448")
	const AIR := Color("7fe8d8")
	var foundry: bool

	func _init(cart: bool) -> void:
		foundry = cart
		custom_minimum_size.y = 96
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _ring(p: Vector2, radius: float) -> void:
		draw_circle(p, radius, INK)
		draw_arc(p, radius, 0, TAU, 40, BRASS, 2.5, true)
		draw_arc(p, radius - 4, 0, TAU, 36, COPPER, 1.5, true)

	func _draw() -> void:
		var k := minf(size.x / 280, size.y / 96)
		draw_set_transform(size * 0.5, 0, Vector2(k, k))
		if foundry:
			draw_line(Vector2(-125,34), Vector2(125,34), COPPER, 3, true)
			draw_polyline(PackedVector2Array([Vector2(-70,-18), Vector2(-60,14), Vector2(60,14), Vector2(70,-18)]), BRASS, 4, true)
			draw_line(Vector2(-79,-18), Vector2(79,-18), COPPER, 3, true)
			for side in [-1,1]:
				var hub := Vector2(48 * side,18)
				_ring(hub,14)
				draw_circle(hub,4,BRASS)
				var hand := Vector2(105 * side,-26)
				draw_line(hub + Vector2(14 * side,0),hand,BRASS,3,true)
				draw_circle(hand,6,AIR)
			draw_line(Vector2(-48,18), Vector2(48,18), BRASS, 3, true)
			for x in [-15,0,15]:
				var p := Vector2(x, -6 if x else -30)
				draw_colored_polygon(PackedVector2Array([p, p + Vector2(5,12), p + Vector2(-5,12)]), AIR)
				draw_circle(p + Vector2(0,12),5,AIR)
		else:
			for side in [-1,1]:
				for row in [-1,1]:
					var vent := Vector2(72 * side,24 * row)
					draw_line(vent,Vector2.ZERO,COPPER,3,true)
					_ring(vent,16)
					for y in [-5,0,5]:
						draw_line(vent + Vector2(-7,y),vent + Vector2(7,y),AIR,2,true)
			_ring(Vector2.ZERO,26)
			draw_colored_polygon(PackedVector2Array([Vector2(3,-18),Vector2(13,6),Vector2(0,17),Vector2(-12,8),Vector2(-11,-6),Vector2(-6,0)]), BRASS)
			draw_circle(Vector2(0,8),5,COPPER)

func _crew_notes(mall: int) -> VBoxContainer:
	var notes := VBoxContainer.new()
	notes.add_child(CrewSketch.new(mall == 0))
	if mall == 0:
		notes.add_child(_text(Text.t("crew_cart")))
		var report := _text("", 15, Color("f5cd92"))
		report.name = "FoundryReport"
		notes.add_child(report)
	else:
		notes.add_child(_text(Text.t("crew_vents")))
		notes.add_child(_text(Text.t("crew_pressure"), 15, Color("f5cd92")))
	var hands := _text("", 15, TURKOS)
	notes.add_child(hands)
	hands.visibility_changed.connect(func():
		if hands.is_visible_in_tree(): hands.text = Val.fyll(Text.t("crew_hands")))
	return notes

# A neighbour can open the chest while we read. Keep focus and the selected limit.
func _update_gate() -> void:
	var party := rot.find_child("PartyEntry", true, false) as Label
	party.visible = int(spel.mer.get("gruppid", 0)) != 0
	var report := rot.find_child("FoundryReport", true, false) as Label
	if report:
		var whole: Variant = spel.varldmer.get("klapp")
		if whole == null: report.text = Text.t("crew_waiting")
		else: report.text = Text.t("crew_whole" if whole else "crew_pattern")

func visa_ingang(mall: int) -> void:
	var m: Dictionary = spel.tabeller.mallar[mall]
	var v := _panel("ingang", maxf(500, _storlek(440)), m.namn[Text.EN])
	var limit := mini(int(m.max) - 1, 8)
	var gate := VBoxContainer.new()
	v.add_child(gate)
	gate.add_child(_text(Text.t("foljare_om", [limit, m.max]), 15, Color(LJUS, 0.86)))
	var party := _text(Text.t("grupp_inga"), 15, Color("f5cd92"))
	party.name = "PartyEntry"
	gate.add_child(party)
	var choice := OptionButton.new()
	choice.name = "CrewLimit"
	choice.accessibility_name = Text.t("crew_limit")
	for count in range(1, limit + 1):
		choice.add_item(Text.t("crew_upto", [count]), count)
	choice.select(limit - 1)
	var enter := _knapp(Text.t("med_foljare"), func():
		spel.kmd({"GaIn": {"fyll": choice.get_selected_id()}})
		stang_allt())
	enter.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	gate.add_child(_hrad([enter, choice]))
	enter.focus_neighbor_right = enter.get_path_to(choice)
	choice.focus_neighbor_left = choice.get_path_to(enter)
	var without := _knapp(Text.t("med_grupp"), func(): spel.kmd({"GaIn": {"fyll": 0}}); stang_allt())
	gate.add_child(without)
	without.focus_neighbor_top = without.get_path_to(enter)
	choice.focus_neighbor_bottom = choice.get_path_to(without)
	var cancel := _knapp(Text.t("avbryt"), stang_allt)
	gate_notes = null
	if mall in [0,4]:
		var notes := _crew_notes(mall)
		notes.hide()
		v.add_child(notes)
		gate_notes = Button.new()
		gate_notes.text = Text.t("crew_notes")
		gate_notes.toggle_mode = true
		v.add_child(gate_notes)
		gate_notes.toggled.connect(func(open: bool):
			Ljud.klick()
			gate.visible = not open
			cancel.visible = not open
			notes.visible = open
			gate_notes.text = Text.t("tillbaka" if open else "crew_notes")
			gate_notes.grab_focus())
	v.add_child(cancel)
	_update_gate()
	enter.grab_focus()

const FLIKAR := ["vaska", "journal", "tillverka", "karta", "grupp", "klan", "handel", "folken"]
func visa_flikar(f: String) -> void:
	flik = f
	var v := _panel("flikar", 990, "", minf(600, size.y - 60))
	var r := HFlowContainer.new(); v.add_child(r)
	for x in FLIKAR:
		var b := _knapp(Text.t(x), visa_flikar.bind(x))
		if x == "karta": kartflik = b
		if x == f: b.add_theme_color_override("font_color", TURKOS); b.add_theme_color_override("font_focus_color", TURKOS); b.grab_focus.call_deferred()
		r.add_child(b)
	var x := _knapp("✕", stang_allt); r.add_child(x)
	innehall = VBoxContainer.new(); innehall.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(innehall)
	if f == "handel":
		bud = []
		bud_laddade = false
		spel.kmd("SeMarknad")
	_fyll()
func uppdatera() -> void:
	if skarm == "ingang": _update_gate()
	if skarm == "island": _update_barter()
	if skarm == "counter": _update_counter()
	if skarm == "flikar" and flik == "handel": _uppdatera_varor()
	if skarm == "flikar" and flik in ["vaska", "tillverka", "grupp", "klan", "folken"] and not (get_viewport().gui_get_focus_owner() is LineEdit): _fyll()
func _fyll() -> void:
	if not innehall or not is_instance_valid(innehall): return
	for c in innehall.get_children(): innehall.remove_child(c); c.queue_free()
	call("_flik_" + flik)
func antal(sak: int) -> int:
	for s in spel.mer.get("saker", []):
		if int(s[0]) == sak: return int(s[1])
	return 0
func saknamn(s: int) -> String: return spel.tabeller.saker[s].namn[Text.EN] if spel.tabeller.saker.has(s) else "?"
# A north-up sight in a forked brass frame. The kite's tip uses the chart's XZ axes.
class CrossingSight extends Control:
	const RIM := Color("efbd76")
	const BONE := Color("ffefd1")
	var course := Vector2.UP

	func _init() -> void:
		custom_minimum_size = Vector2(90, 90)
		size_flags_vertical = Control.SIZE_SHRINK_CENTER
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		var c := size * 0.5
		draw_circle(c, 39, Color("0d2028"))
		for side in [-1,1]:
			var a: float = -PI * 0.5 + side * 0.21
			draw_arc(c, 38, a, a + side * 2.92, 48, RIM, 2, true)
			draw_line(c + Vector2(8 * side, -37), c + Vector2(6 * side, -43), BONE, 2, true)
		draw_circle(c + Vector2.UP * 38, 4, Color("f57956"))
		for i in range(1,8):
			var spoke := Vector2.UP.rotated(i * PI / 4)
			draw_line(c + spoke * 33, c + spoke * 37, BONE, 2, true)
		var wing := course.orthogonal() * 9
		var tip := c + course * 29
		var keel := c - course * 13
		draw_line(keel, c - course * 26, RIM, 2, true)
		draw_colored_polygon(PackedVector2Array([tip,c + wing,keel]), BONE)
		draw_colored_polygon(PackedVector2Array([tip,c - wing,keel]), Color("53cfba"))
		draw_circle(c, 3, Color("854527"))

func _across(index: int) -> void:
	var islands: Array = spel.tabeller.atlas.oar
	var origin: Array = islands[index]
	var v := _panel("crossings", maxf(500, _storlek(390)), origin[0])
	v.get_parent().size_flags_horizontal = Control.SIZE_SHRINK_END
	var choice := OptionButton.new()
	choice.name = "NextIsland"
	choice.accessibility_name = Text.t("island_ask")
	for link in spel.tabeller.atlas.leder:
		if index not in link: continue
		var other := int(link[1] if link[0] == index else link[0])
		choice.add_item(Text.o_namn(islands,other), other)
	v.add_child(choice)
	var dial := CrossingSight.new()
	dial.name = "CrossingSight"
	var course := _text("",16,TURKOS)
	var worker := _text("",17,Color("f1c97e"),true)
	var offer := _text("",15)
	var column := VBoxContainer.new()
	column.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	column.add_child(course)
	column.add_child(worker)
	column.add_child(offer)
	v.add_child(_hrad([dial,column]))
	var rumour := _text("",18,LJUS,true)
	v.add_child(rumour)
	var show_route := func(slot: int):
		var id := choice.get_item_id(slot)
		var dest: Array = islands[id]
		var terms: Dictionary = dest[5]
		var offset: Vector2 = dest[1] - origin[1]
		dial.course = offset.normalized()
		dial.queue_redraw()
		var compass := ["N","NE","E","SE","S","SW","W","NW"]
		var heading := roundi(Vector2.UP.angle_to(offset) / (PI / 4.0))
		var rise := roundi(dest[2] - origin[2])
		var height := Text.t("island_level") if rise == 0 else Text.t("over" if rise > 0 else "under", [absi(rise)])
		course.text = Text.t("island_course", [compass[posmod(heading,8)], roundi(offset.length()), height])
		worker.text = "%s · %s" % [terms.worker, terms.work]
		offer.text = Text.t("island_offer", [saknamn(terms.receive), terms.count, saknamn(terms.give)])
		var tip := "island_word_%d_%d" % [index,id]
		rumour.visible = Text.finns(tip)
		rumour.text = Text.t(tip) if rumour.visible else ""
		choice.accessibility_description = "\n".join([course.text, worker.text, offer.text, rumour.text])
	choice.item_selected.connect(show_route)
	v.add_child(_knapp(Text.t("valj_marke"),func():
		var id := choice.get_selected_id()
		var dest: Array = islands[id]
		spel.hud.riktmarke = [Text.o_namn(islands,id),dest[1],dest[2]]
		stang_allt()))
	crossing_back = _knapp(Text.t("tillbaka"),island_visit.bind(index,origin[5].worker,true))
	v.add_child(crossing_back)
	show_route.call(0)
	choice.grab_focus()

# Local stories carry no marker or journal obligation. Trade is a separate
# choice. The server verifies this conversation and the worker's distance.
func island_visit(index: int, name_tag: String, returning := false) -> void:
	var islands: Array = spel.tabeller.atlas.oar
	if index < 0 or index >= islands.size() or not spel.inne: return
	var island: Array = islands[index]
	var terms: Dictionary = island[5]
	if terms.worker != name_tag: return
	var v := _panel("island",maxf(500,_storlek(390)),name_tag)
	v.get_parent().size_flags_horizontal = Control.SIZE_SHRINK_END
	v.add_child(_text("%s · %s" % [terms.work,island[0]],16,Color("f1c97e"),true))
	var lines := _rulle(maxf(134,_storlek(120)))
	v.add_child(lines.get_meta("rulle"))
	lines.add_child(_text(terms.line,19,LJUS,true))
	var options := HFlowContainer.new()
	v.add_child(options)
	var trade := _knapp(Text.t("island_deal",[terms.count,saknamn(terms.give),saknamn(terms.receive)]),func():
		stang_allt()
		spel.kmd({"Barter":index}))
	trade.name = "Barter"
	trade.set_meta("island",index)
	var stock := _text("",15,TURKOS)
	stock.name = "Stock"
	v.add_child(stock)
	options.add_child(_knapp(Text.t("ar_hej"),stang_allt))
	options.add_child(trade)
	var ask := _knapp(Text.t("island_ask"),_across.bind(index))
	v.add_child(ask)
	_update_barter()
	if returning: ask.grab_focus()
	else: _fokus.call_deferred(options)

# A bench in the outer towns. The server prices each unit and answers with the
# shelf as it stands, so this panel only ever shows what it was told.
var _keeper := {}
func ask_counter(who: Dictionary, line: String) -> void:
	_keeper = {"who": who, "line": line, "rows": []}
	spel.kmd({"Counter": {"seed": who.bench[0], "floor": who.bench[1]}})
## They know the traveller. Say that in place of the small talk.
func remembered(who: int, line: String) -> void:
	if _keeper.is_empty() or _keeper.who.id != who: return
	_keeper.line = line
	if skarm == "counter": (rot.find_child("Word", true, false) as Label).text = line
func counter(h: Dictionary) -> void:
	if _keeper.is_empty() or _keeper.who.bench != [h.seed, h.floor]: return
	_keeper.rows = h.rows
	if skarm == "counter": _update_counter()
	elif skarm == "": _show_counter()
func _show_counter() -> void:
	var v := _panel("counter", maxf(640, _storlek(560)), _keeper.who.name)
	var word := _text(_keeper.line, 19, LJUS, true)
	word.name = "Word"
	v.add_child(word)
	var purse := _text("", 15, TURKOS)
	purse.name = "Purse"
	v.add_child(purse)
	var list := _rulle(300)
	v.add_child(list.get_meta("rulle"))
	for row: Array in _keeper.rows:
		var good := int(row[0])
		var about := _text("", 15)
		about.name = "About%d" % good
		about.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var line := _hrad([Bilder.sak(good), about])
		for sell in [false, true]:
			var b := _knapp("", func():
				for now: Array in _keeper.rows:
					if int(now[0]) == good: spel.kmd({"Deal": {"seed": _keeper.who.bench[0], "floor": _keeper.who.bench[1], "good": good, "sell": sell, "price": int(now[2 if sell else 1])}}))
			b.name = "%s%d" % ["Sell" if sell else "Buy", good]
			b.custom_minimum_size.x = _storlek(128)
			line.add_child(b)
		list.add_child(line)
	v.add_child(_knapp(Text.t("ar_hej"), stang_allt))
	_update_counter()
	_fokus.call_deferred(v)
func _update_counter() -> void:
	var purse := rot.find_child("Purse", true, false) as Label
	purse.text = "%s: %d" % [Text.t("bris"), antal(0)]
	for row: Array in _keeper.rows:
		var good := int(row[0])
		var about := rot.find_child("About%d" % good, true, false) as Label
		if not about: continue
		about.text = Text.t("counter_own", [saknamn(good), antal(good)])
		if row[3] != "": about.text += "\n" + Text.t("counter_from", [row[3]])
		for sell in [false, true]:
			var price := int(row[2 if sell else 1])
			var b := rot.find_child("%s%d" % ["Sell" if sell else "Buy", good], true, false) as Button
			b.text = Text.t(("counter_full" if sell else "counter_none") if price == 0 else "counter_sell" if sell else "counter_buy", [] if price == 0 else [price])
			b.accessibility_description = about.text
			b.disabled = price == 0 or (antal(good) < 1 if sell else antal(0) < price)
			if b.disabled and b.has_focus(): _fokus(rot)

func _update_barter() -> void:
	var trade := rot.find_child("Barter",true,false) as Button
	var stock := rot.find_child("Stock",true,false) as Label
	var terms: Dictionary = spel.tabeller.atlas.oar[trade.get_meta("island")][5]
	var owned := antal(terms.give)
	stock.text = Text.t("island_stock",[owned,saknamn(terms.give)])
	trade.accessibility_description = stock.text
	if owned < terms.count and trade.has_focus(): _fokus(trade.get_parent())
	trade.disabled = owned < terms.count

# Speaking to a resident never accepts a job or places a marker.
const TEACHERS := [0,1,2,3,4,5,6,7,8,9]
func _point_ahead(v: Container, nr: int) -> void:
	var all_jobs := arbeten()
	var destination: Array
	match nr:
		0, 1, 2, 3:
			var gate: Vector2 = spel.tabeller.dungeons[nr]
			destination = [gate.x,spel.varld.hojd(gate.x,gate.y),gate.y]
		5: destination = all_jobs[8].pos
		6: destination = all_jobs[7].pos
		7: destination = all_jobs[5].pos
		8: destination = all_jobs[0].pos
		9: destination = all_jobs[10].pos
		_: return
	var target := Text.t("next_%d" % nr)
	v.add_child(_knapp(Text.t("local_tip",[target]), _peka_arbete.bind(target,destination)))

func _local_line(nr: int) -> String:
	return Text.t("tal_ledare_%d" % nr) if nr < 5 else Text.t("local_%d" % nr)

# What this resident would bring up now, beyond their own first request.
func _chapters(nr: int, jobs: Array) -> Array:
	return jobs.filter(func(j): return j.get("hos") != null and int(j.hos) == nr and j.oppet and not j.klar)

func _conversation(a: Dictionary, lesson := false, rail := false) -> void:
	var nr := int(a.nr)
	var title: String = Text.namn("@ledare_%d" % nr) if nr < 6 else a.namn
	var jobs := arbeten()
	var v := _panel("arbete", 490, title)
	speaker = Vector3(a.pos[0],a.pos[1],a.pos[2])
	v.get_parent().size_flags_horizontal = Control.SIZE_SHRINK_END
	var voice := _local_line(nr)
	if rail and a.has("school"): voice = Text.t(a.school)
	elif lesson: voice = Val.fyll(Text.t("lesson_%d" % nr))
	elif a.has("utan"): voice = a.utan
	else:
		if a.klar: voice = a.svar
		for j in jobs:
			if j.klar and j.get("hos") != null and int(j.hos) == nr: voice = j.svar
	if nr == 0 and not lesson and spel.varldmer.get("klapp") != null:
		var news := Text.t("tal_klapp_hel" if spel.varldmer.klapp else "tal_klapp_monster")
		if a.klar: v.add_child(_text(news, 16, TURKOS))
		else: voice = news
	var lines := _rulle(175.0 if lesson else 130.0)
	v.add_child(lines.get_meta("rulle"))
	lines.add_child(_text(voice,19,LJUS,true))
	var options := HFlowContainer.new()
	v.add_child(options)
	if a.has("school") and not rail:
		options.add_child(_knapp(Text.t("ask_rail"), _conversation.bind(a, false, true)))
	if nr in TEACHERS and not lesson:
		options.add_child(_knapp(Text.t("ask_lesson" if nr == 6 else "ask_%d" % nr), _conversation.bind(a,true)))
	if not a.klar:
		options.add_child(_knapp(a.titel if a.aktiv else Text.t("ask_job"), _visa_arbete.bind(a,true)))
	for j in _chapters(nr, jobs):
		options.add_child(_knapp(("✓  " if j.aktiv and j.redo else "") + j.titel, _visa_arbete.bind(j,true)))
	if lesson or a.klar: _point_ahead(options,nr)
	options.add_child(_knapp(Text.t("ar_hej"),stang_allt))
	_fokus.call_deferred(options)

func _notes() -> void:
	var v := _panel("notes",620,Text.t("notes"))
	var r := _rulle(350)
	v.add_child(r.get_meta("rulle"))
	var notes: Array = JSON.parse_string(spel.varld.field_notes())
	if notes.is_empty(): r.add_child(_text(Text.t("journal_notes_empty")))
	for note in notes:
		r.add_child(_text(note[0],20,Color("f5c187"),true))
		r.add_child(_text(note[1]))
	v.add_child(_knapp(Text.t("journal"),visa_flikar.bind("journal")))
	_fokus.call_deferred(v)

func arbeten() -> Array:
	var a: Variant = JSON.parse_string(spel.varld.arbeten())
	return a if a is Array else []

func arbetsrad(nr: int, tack: bool, vem: String) -> void:
	var alla := arbeten()
	if nr < 0 or nr >= alla.size(): return
	if nr == _calling_target:
		# Only clear the lead we set, never a later manual map or journal pin.
		if is_same(spel.hud.riktmarke, _calling_bearing): spel.hud.riktmarke = []
		_calling_target = -1
		_calling_bearing = []
	if tack:
		spel.hud.tal(vem, alla[nr].svar)
	elif not oppen() and spel.inne:
		if alla[nr].aktiv and _chapters(nr, alla).is_empty():
			_visa_arbete(alla[nr], true)
		else:
			_conversation(alla[nr])

func _svara_arbete(nr: int, val: String) -> void:
	spel.kmd({"Arbete": {"nr": nr, "svar": val}})
	stang_allt()

func _peka_arbete(namn: String, p: Array) -> void:
	spel.hud.riktmarke = [namn, Vector2(p[0],p[2]), p[1]]
	stang_allt()

func _ledtrad(v: VBoxContainer, namn: String, pos: Variant, klar: bool) -> void:
	var h := _hrad([_text(("✓  " if klar else "·  ") + namn, 16, TURKOS if klar else LJUS)])
	v.add_child(h)
	if not klar and pos is Array: h.add_child(_knapp(Text.t("ar_visa"), _peka_arbete.bind(namn,pos)))

func _visa_arbete(a: Dictionary, samtal: bool) -> void:
	var nr := int(a.nr)
	var v := _panel("arbete", 520 if samtal else 610, a.titel)
	if samtal:
		speaker = Vector3(a.pos[0],a.pos[1],a.pos[2])
		v.get_parent().size_flags_horizontal = Control.SIZE_SHRINK_END
	v.add_child(_text(a.namn + "   ·   " + a.ort, 17, Color("f5c187")))
	var r := _rulle(305.0)
	v.add_child(r.get_meta("rulle"))
	if nr == 0 and spel.varldmer.get("klapp") != null:
		r.add_child(_text(Text.t("tal_klapp_hel" if spel.varldmer.klapp else "tal_klapp_monster"), 16, TURKOS))
	r.add_child(_text(a.svar if a.klar else a.fraga, 20, LJUS, true))
	if a.tand:
		r.add_child(_text(Text.t("ar_tand" if a.klar else "ar_granne"), 14, Color("f5c187")))
	var val := HFlowContainer.new()
	if not a.klar:
		r.add_child(HSeparator.new())
		for m in a.mal:
			if m.has("alt") and m.ok:
				_ledtrad(r, m.text if m.first else m.alt, null, true)
			else:
				_ledtrad(r, m.text, m.pos, m.ok)
				if m.has("alt"):
					_ledtrad(r, Text.t("ar_eller") + " " + m.alt, m.andra, false)
		r.add_child(HSeparator.new())
		if samtal and a.aktiv and a.redo:
			r.add_child(_text(Text.t("ar_valj"), 16, TURKOS))
			val.add_child(_knapp(a.lon, _svara_arbete.bind(nr,"Lamna")))
			val.add_child(_knapp(a.vara, _svara_arbete.bind(nr,"Varor")))
		else:
			r.add_child(_text(Text.t("ar_lon", [a.lon,a.vara]), 16, Color("f5c187")))
			if samtal and not a.aktiv:
				val.add_child(_knapp(Text.t("ar_ta"), _svara_arbete.bind(nr,"Ta")))
			elif a.aktiv and a.redo:
				r.add_child(_text(Text.t("ar_atervand",[a.namn]), 16, TURKOS))
	if samtal and a.has("school"):
		val.add_child(_knapp(Text.t("ask_rail"), _conversation.bind(a, false, true)))
	if nr in TEACHERS and samtal and a.aktiv and not a.redo:
		val.add_child(_knapp(Text.t("ask_lesson" if nr == 6 else "ask_%d" % nr), _conversation.bind(a,true)))
	if not samtal:
		val.add_child(_knapp(Text.t("ar_hitta",[a.namn]), _peka_arbete.bind(a.namn,a.pos)))
		if a.aktiv: val.add_child(_knapp(Text.t("ar_avsta"), _svara_arbete.bind(nr,"Avsta")))
		val.add_child(_knapp(Text.t("journal"), visa_flikar.bind("journal")))
	else:
		val.add_child(_knapp(Text.t("ar_sen" if not a.aktiv and not a.klar else "ar_hej"), stang_allt))
	v.add_child(val)
	_fokus.call_deferred(val)

# The flared hood and brass cage match the signal lamp beside the worker.
class JournalLamp extends Control:
	var lit: bool

	func _init(burning: bool) -> void:
		lit = burning
		custom_minimum_size = Vector2(32, 40) * float(Val.v.textstorlek)
		size_flags_vertical = Control.SIZE_SHRINK_BEGIN
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		var brass := Color("eabd76")
		draw_set_transform(Vector2.ZERO, 0, size / Vector2(32, 40))
		draw_arc(Vector2(16, 8), 4, PI, TAU, 12, brass, 1.6, true)
		draw_colored_polygon(PackedVector2Array([Vector2(4, 15), Vector2(13, 8),
			Vector2(19, 8), Vector2(28, 15)]), Color("218487"))
		draw_circle(Vector2(16, 24), 9, Color("ffaf48" if lit else "155962"), true, -1, true)
		if lit:
			draw_colored_polygon(PackedVector2Array([Vector2(17, 16), Vector2(20, 26),
				Vector2(16, 31), Vector2(12, 26)]), Color("fff5be"))
		for x in [-1, 1]:
			draw_polyline(PackedVector2Array([Vector2(16 + x * 7, 15), Vector2(16 + x * 10, 24),
				Vector2(16 + x * 7, 33)]), brass, 1.5, true)
		draw_line(Vector2(3, 15), Vector2(29, 15), brass, 1.5, true)
		draw_line(Vector2(8, 34), Vector2(24, 34), brass, 2, true)

func _met(a: Dictionary) -> bool:
	# A shared light or a task solved in advance is not a personal meeting.
	return a.get("kand", false)

func _people() -> void:
	var v := _panel("people", 690, Text.t("ar_mott"))
	var rows := _rulle(380)
	var scroll: ScrollContainer = rows.get_meta("rulle")
	# Scroll the whole entry once. Button-only focus scrolling would also move it.
	scroll.follow_focus = false
	v.add_child(scroll)
	var people := arbeten().filter(_met)
	people.sort_custom(func(a, b):
		if a.ort == b.ort: return a.namn.naturalnocasecmp_to(b.namn) < 0
		return a.ort.naturalnocasecmp_to(b.ort) < 0)
	var place := ""
	for a in people:
		var row := VBoxContainer.new()
		rows.add_child(row)
		if place != a.ort:
			place = a.ort
			row.add_child(_text(place, 22, Color("f5c187"), true))
		var entry := VBoxContainer.new()
		entry.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(_hrad([JournalLamp.new(a.tand), entry]))
		var find := _knapp(Text.t("ar_hitta", [a.namn]), _peka_arbete.bind(a.namn, a.pos))
		find.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
		find.accessibility_description = a.ort
		find.focus_entered.connect(scroll.ensure_control_visible.bind(row))
		entry.add_child(find)
		entry.add_child(_text(a.svar if a.klar else _local_line(int(a.nr)), 17, LJUS, true))
		if a.tand:
			entry.add_child(_text(Text.t("ar_tand" if a.klar else "ar_granne"), 14, Color("ffce70")))
	v.add_child(_knapp(Text.t("journal"), visa_flikar.bind("journal")))
	_fokus.call_deferred(v)

# First a neighbour, then a craft farther afield. These are invitations to
# visit, independent of meeting records, shared lamps or accepted work.
const CALLING_LEADS := [[0, 10], [1, 38], [2, 13], [3, 14]]

func _calling_lead(jobs: Array) -> Dictionary:
	var id := Val.calling()
	if id < 0: return {}
	var lead := {}
	for nr: int in CALLING_LEADS[id]:
		if nr >= jobs.size() or int(jobs[nr].nr) != nr: continue
		var job: Dictionary = jobs[nr]
		if job.aktiv: return {}
		if lead.is_empty() and not job.klar: lead = job
	return lead

func _visit_lead(nr: int) -> void:
	# The authoritative journal can change while its tab is open.
	var lead := _calling_lead(arbeten())
	if lead.is_empty() or int(lead.nr) != nr:
		_fyll()
		return
	_peka_arbete(lead.namn, lead.pos)
	_calling_target = nr
	_calling_bearing = spel.hud.riktmarke

func _flik_journal() -> void:
	var alla := arbeten()
	var links := HFlowContainer.new()
	innehall.add_child(links)
	links.add_child(_knapp(Text.t("notes"), _notes))
	if alla.any(_met):
		links.add_child(_knapp(Text.t("ar_mott"), _people))
	var r := _rulle(300.0)
	innehall.add_child(r.get_meta("rulle"))
	var lead := _calling_lead(alla)
	if not lead.is_empty():
		var detail := "%s   ·   %s\n%s" % [Text.t("calling_%d" % (Val.calling() + 1)), lead.ort, Text.t("calling_lead_%d" % int(lead.nr))]
		var find := _knapp(Text.t("ar_hitta", [lead.namn]), _visit_lead.bind(int(lead.nr)))
		find.name = "CallingLead"
		find.accessibility_description = detail
		r.add_child(_hrad([find, _text(detail, 16, Color("f5c187"))]))
	var tom := true
	for del in ["ar_pagar","ar_klara"]:
		var rubrik := false
		for a in alla:
			if not (a.klar or a.aktiv): continue
			if del != ("ar_klara" if a.klar else "ar_pagar"): continue
			if not rubrik:
				r.add_child(_text(Text.t(del), 22, Color("f5c187"), true))
				rubrik = true
				tom = false
			var b := _knapp(a.titel, _visa_arbete.bind(a,false))
			var info: String = a.namn + "   ·   " + a.ort
			if a.aktiv and a.redo: info = Text.t("ar_atervand",[a.namn])
			r.add_child(_hrad([b,_text(info,16,TURKOS if a.aktiv and a.redo else LJUS)]))
	if tom: r.add_child(_text(Text.t("ar_tom"),18,LJUS,true))
	if not spel.hud.riktmarke.is_empty():
		r.add_child(_knapp(Text.t("ar_rensa"),func(): spel.hud.riktmarke = []; _fyll()))

func _flik_vaska() -> void:
	var j: Dictionary = spel.forut; var m: Dictionary = spel.mer
	innehall.add_child(_text("%s   %s %d   %s %d   ·   %s" % [m.get("namn", ""), Text.t("hjartan"), int(ceil(j.maxhp / 20.0)), Text.t("ork"), j.maxork, Text.verktyg(j.verktyg, j)], 15, TURKOS))
	innehall.add_child(_text(Text.t("suckar", [m.get("suckar", []).size()]), 14, Color(LJUS, 0.7)))
	for k in [["drakt", 0], ["vapen", 1]]:
		var s = m.get(k[0])
		var r := [_text("%s: %s" % [Text.t(k[0]), saknamn(int(s)) if s != null else Text.t("inget")])]
		if s != null: r.push_front(Bilder.sak(int(s)))
		if s != null: r.append(_knapp(Text.t("ta_av"), func(): spel.kmd({"TaAv": k[1]})))
		innehall.add_child(_hrad(r))
	innehall.add_child(HSeparator.new())
	var l := _rulle(300); innehall.add_child(l.get_meta("rulle"))
	var n := 0
	for s in m.get("saker", []):
		var id := int(s[0])
		if int(s[1]) <= 0 or not spel.tabeller.saker.has(id): continue
		n += 1
		var d: Dictionary = spel.tabeller.saker[id]
		var r := [Bilder.sak(id), _text("%s  × %d" % [saknamn(id), int(s[1])])]
		if d.mat: r.append(_knapp(Text.t("ata"), func(): spel.kmd({"Ata": id}); stang_allt()))
		if d.utr.size() > 0: r.append(_knapp(Text.t("bar"), func(): spel.kmd({"Utrusta": id})))
		l.add_child(_hrad(r))
	if n == 0: l.add_child(_text(Text.t("tom_vaska"), 16, Color(LJUS, 0.6)))
	l.add_child(HSeparator.new())
	l.add_child(_text(Val.fyll(Text.t("verktyg_om")), 15, TURKOS))
	for id in range(1, 6):
		var namn := _text(Text.verktyg(id, j), 15, Color("f5d399") if id == j.verktyg else LJUS)
		var tips := _text(Text.t("kalla_%d" % id), 15, Color(LJUS, 0.8))
		tips.size_flags_stretch_ratio = 2.0
		l.add_child(_hrad([namn, tips]))
func _flik_tillverka() -> void:
	innehall.add_child(_text(Text.t("laga_vid"), 14, Color(LJUS, 0.7)))
	var l := _rulle(420); innehall.add_child(l.get_meta("rulle"))
	for q in spel.tabeller.recept:
		var ok := true; var ko := []
		for k in q.kostar:
			var har := antal(k[0]); ok = ok and har >= k[1]
			ko.append("%s %d/%d" % [saknamn(k[0]), har, k[1]])
		var t := _text("%s\n    %s" % [saknamn(q.sak), ", ".join(ko)], 15, LJUS if ok else Color(LJUS, 0.55))
		l.add_child(_hrad([Bilder.sak(q.sak), t, _knapp(Text.t("gor"), func(): spel.kmd({"Tillverka": q.sak}), ok)]))
func _flik_karta() -> void:
	var k := preload("res://skript/karta.gd").new()
	k.spel = spel
	k.kartflik = kartflik
	k.bilder = kartblad
	k.clip_contents = true
	k.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	k.size_flags_vertical = Control.SIZE_EXPAND_FILL
	k.custom_minimum_size = Vector2(365, 312)
	var rad := HBoxContainer.new()
	rad.add_theme_constant_override("separation", 20)
	rad.size_flags_vertical = Control.SIZE_EXPAND_FILL
	innehall.add_child(rad)
	var karta := VBoxContainer.new()
	karta.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	rad.add_child(karta)
	karta.add_child(k)
	var reglage := HBoxContainer.new()
	k.tecken = _text("", 13, Color(LJUS, 0.86))
	k.tecken.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	karta.add_child(k.tecken)
	karta.add_child(reglage)
	for val in [[Text.t("kart_mindre"), "−", 2.0], [Text.t("kart_storre"), "+", 0.5]]:
		var b := _knapp(val[1], k.zooma.bind(val[2]))
		b.tooltip_text = val[0]
		b.accessibility_name = val[0]
		reglage.add_child(b)
	reglage.add_child(_knapp(Text.t("kart_har"), k.centrera))
	k.fit_button = _knapp(Text.t("chart_fit"), k.fit_passage)
	k.fit_button.hide()
	reglage.add_child(k.fit_button)
	k.skala = _text("", 14)
	k.skala.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	reglage.add_child(k.skala)
	var v := VBoxContainer.new()
	v.custom_minimum_size.x = 340
	rad.add_child(v)
	k.adress = _text("", 24, LJUS, true)
	k.uppgift = _text("", 15, Color("f4d296"))
	v.add_child(k.adress)
	v.add_child(k.uppgift)
	v.add_child(HSeparator.new())
	var blad := HFlowContainer.new()
	v.add_child(blad)
	var grupp := ButtonGroup.new()
	var charts := ["kart_hem","kart_kust","kart_ovre","kart_djup","kart_world"]
	for i in charts.size():
		var b := _knapp(Text.t(charts[i]), k.visa.bind(i))
		b.toggle_mode = true
		b.button_group = grupp
		b.add_theme_color_override("font_pressed_color", TURKOS)
		blad.add_child(b)
		k.flikar.append(b)
	k.mal = _text("", 14, TURKOS)
	v.add_child(k.mal)
	k.lista = _rulle(124)
	v.add_child(k.lista.get_meta("rulle"))
	k.oppna()

func _flik_grupp() -> void:
	var m: Dictionary = spel.mer
	innehall.add_child(_text(Text.t("ar_inne", [int(spel.varldmer.get("inloggade", 0))]), 14, Color(LJUS, 0.7)))
	var g: Array = m.get("grupp", [])
	innehall.add_child(_text((Text.t("din_grupp") + ": " + ", ".join(g.map(func(x): return str(x[1])))) if g.size() > 1 else Text.t("ingen_grupp"), 16))
	var r := HFlowContainer.new(); innehall.add_child(r)
	if int(m.get("gruppid", 0)) != 0: r.add_child(_knapp(Text.t("lamna"), func(): spel.kmd("GruppLamna")))
	innehall.add_child(_text(Text.t("foljare_ingang"), 14, Color(LJUS, 0.78)))
	var n := _falt("", Text.t("namn"), 16)
	innehall.add_child(_hrad([n, _knapp(Text.t("bjud"), func(): spel.kmd({"GruppBjud": n.text})), _knapp(Text.t("k_Viska"), func(): viskar = n.text; stang_allt(); visa_chatt("Viska"))]))
	innehall.add_child(_text(Text.t("i_narheten"), 18, TURKOS))
	var l := _rulle(240); innehall.add_child(l.get_meta("rulle"))
	var nara: Array = spel.varld.narliggande()
	if nara.is_empty(): l.add_child(_text(Text.t("ingen_nara"), 15, Color(LJUS, 0.6)))
	for x in nara:
		l.add_child(_hrad([_text(x), _knapp(Text.t("bjud"), func(): spel.kmd({"GruppBjud": x})), _knapp(Text.t("byt"), func(): spel.kmd({"BytBjud": x})), _knapp(Text.t("duell"), func(): spel.kmd({"Duell": x})), _knapp(Text.t("blockera"), func(): spel.kmd({"Blockera": x})), _knapp(Text.t("rapportera"), visa_anmal.bind(x))]))
	for x in m.get("blockerade", []): l.add_child(_hrad([_text(x, 15, Color(LJUS, 0.5)), _knapp(Text.t("avblockera"), func(): spel.kmd({"Blockera": x}))]))
func visa_anmal(x: String) -> void:
	var v := _panel("anmal", 460, "%s: %s" % [Text.t("rapportera"), x])
	var t := _falt("", Text.t("skal"), 200); v.add_child(t)
	v.add_child(_hrad([_knapp(Text.t("skicka"), func(): spel.kmd({"Rapportera": {"namn": x, "text": t.text}}); stang_allt()), _knapp(Text.t("avbryt"), stang_allt)])); t.grab_focus()
func _flik_klan() -> void:
	var m: Dictionary = spel.mer
	if int(m.get("klan", 0)) == 0:
		innehall.add_child(_text(Text.t("ingen_klan"), 16))
		var n := _falt("", Text.t("klannamn"), 16)
		innehall.add_child(_hrad([n, _knapp(Text.t("grunda_klan"), func(): spel.kmd({"KlanGrunda": n.text}))]))
	else:
		var n := _falt("", Text.t("namn"), 16)
		innehall.add_child(_hrad([_text(Text.t("din_klan", [m.klannamn]), 20, TURKOS), _knapp(Text.t("lamna"), func(): spel.kmd("KlanLamna"))]))
		innehall.add_child(_hrad([n, _knapp(Text.t("bjud"), func(): spel.kmd({"KlanBjud": n.text}))]))
		innehall.add_child(_knapp(Text.t("grunda_bas"), func(): spel.kmd("BasGrunda")))
		innehall.add_child(_text(Text.t("bygg"), 16))
		var r := HFlowContainer.new(); innehall.add_child(r)
		for b in [["Byggmur", 31, "2/1/0"], ["Byggport", 32, "4/0/0"], ["Byggtorn", 33, "8/4/0"], ["Byggsmedja", 34, "6/6/2"]]:
			var c: PackedStringArray = b[2].split("/")
			var kost := []
			for i in 3: if int(c[i]) > 0: kost.append("%s %s" % [c[i], saknamn(i + 1)])
			r.add_child(_knapp("%s (%s)" % [spel.tabeller.sorter[sortnr(b[0])][Text.EN], ", ".join(kost)], func(): _bygg(b[0])))
		var o := OptionButton.new()
		for h in 24: o.add_item("%02d:00" % lokal_timme(h), h)
		o.item_selected.connect(func(i): spel.kmd({"BasTimme": i}))
		innehall.add_child(_hrad([_text(Text.t("bas_timme")), o]))
	innehall.add_child(_text(Text.t("baser"), 18, TURKOS))
	var l := _rulle(170); innehall.add_child(l.get_meta("rulle"))
	var bs: Array = spel.varldmer.get("baser", [])
	if bs.is_empty(): l.add_child(_text(Text.t("inga_baser"), 15, Color(LJUS, 0.6)))
	for b in bs:
		var r := [_text(str(b[1]))]
		if b[3] != null: r.append(_text(Text.t("belagras", [str(int(b[3].av))]), 14, Color("ffb070")))
		elif int(b[0]) != int(m.get("klan", 0)): r.append(_knapp(Text.t("belagra"), func(): spel.kmd({"Belagra": int(b[0])})))
		l.add_child(_hrad(r))
func lokal_timme(utc: int) -> int: return posmod(utc + int(Time.get_time_zone_from_system().bias / 60), 24)
func sortnr(n: String) -> int:
	return {"Byggmur": 31, "Byggport": 32, "Byggtorn": 33, "Byggsmedja": 34}[n]
func _bygg(s: String) -> void:
	var p: Vector3 = spel.varld.pos()
	var rot: float = round(spel.yaw / (PI / 8.0)) * PI / 8.0
	spel.kmd({"Bygg": {"sort": s, "x": p.x + sin(spel.yaw) * 5.0, "z": p.z + cos(spel.yaw) * 5.0, "rot": fposmod(-rot, TAU)}})
func _flik_handel() -> void:
	innehall.add_child(_text(Text.t("karavan"), 18, TURKOS))
	var r := HFlowContainer.new(); innehall.add_child(r)
	for i in 4: r.add_child(_knapp(spel.tabeller.regioner[i].namn[Text.EN], func(): spel.kmd({"Karavan": i})))
	innehall.add_child(_text(Text.t("karavan_om"), 13, Color(LJUS, 0.65)))
	saldo = _text("")
	innehall.add_child(_hrad([_text(Text.t("marknad"), 18, TURKOS), saldo, _knapp(Text.t("uppdatera"), func(): spel.kmd("SeMarknad"))]))
	var o := OptionButton.new()
	varuval = o
	_uppdatera_varor()
	var a := _falt("1", Text.t("antal"), 5); var p := _falt("5", Text.t("pris"), 6)
	a.custom_minimum_size.x = 70; p.custom_minimum_size.x = 70
	innehall.add_child(_hrad([o, _text(Text.t("antal"), 14), a, _text(Text.t("pris"), 14), p, _knapp(Text.t("salj"), func():
		if o.selected >= 0 and int(a.text) > 0 and int(p.text) > 0: spel.kmd({"Salj": {"sak": o.get_selected_id(), "antal": int(a.text), "pris": int(p.text)}}))]))
	budlista = _rulle(220)
	innehall.add_child(budlista.get_meta("rulle"))
	_visa_bud()

# Balance and listings can arrive in different frames. Keep price and number
# meanwhile, also when another player buys an item.
func _uppdatera_varor() -> void:
	saldo.text = "%s: %d" % [Text.t("bris"), antal(0)]
	var valt := varuval.get_selected_id()
	var varor: Array = spel.mer.get("saker", []).filter(func(s): return int(s[0]) not in [0, 12] and int(s[1]) > 0)
	if varuval.has_meta("varor") and varuval.get_meta("varor") == varor: return
	varuval.set_meta("varor", varor.duplicate(true))
	varuval.clear()
	for s in varor:
		var id := int(s[0])
		varuval.add_item("%s (%d)" % [saknamn(id), int(s[1])], id)
		if id == valt: varuval.select(varuval.item_count - 1)
	if valt >= 0 and valt != varuval.get_selected_id(): varuval.select(-1)

func _visa_bud() -> void:
	var l := budlista
	for barn in l.get_children():
		l.remove_child(barn)
		barn.queue_free()
	if not bud_laddade: return
	if bud.is_empty(): l.add_child(_text(Text.t("inga_bud"), 15, Color(LJUS, 0.6)))
	for b in bud: l.add_child(_hrad([Bilder.sak(int(b.sak)), _text("%s × %d" % [saknamn(int(b.sak)), int(b.antal)]), _text(str(b.saljare), 14, Color(LJUS, 0.6)), _text("%d %s" % [int(b.pris), Text.t("bris")], 15, Color("ffd98a")), _knapp(Text.t("kop") if not b.egen else Text.t("dra_tillbaka"), func(): spel.kmd({"Kop": {"id": b.id, "antal": 1 if not b.egen else int(b.antal)}}))]))
func marknad(b) -> void:
	bud = b if b is Array else []
	bud_laddade = true
	if skarm == "flikar" and flik == "handel": _visa_bud()
func _flik_folken() -> void:
	if not spel.mer.get("valt", false): innehall.add_child(_knapp(Text.t("g_valj_folk"), visa_valj_folk))
	innehall.add_child(_text(Text.t("fortroende"), 14, Color(LJUS, 0.75)))
	var v: Dictionary = spel.varldmer
	var par := [[0, 1], [0, 2], [0, 3], [1, 2], [1, 3], [2, 3]]
	var ordning: Array = spel.tabeller.get("par", par)
	if not v.has("par"): return
	for i in 6:
		var x := float(v.par[i])
		var f: Array = ordning[i]
		var relation := Text.relation(x, v.utandning)
		var b := ProgressBar.new(); b.value = x; b.size_flags_horizontal = Control.SIZE_EXPAND_FILL; b.show_percentage = false; b.custom_minimum_size.y = 14; b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		var farg := Color({"fientliga": "ff886c", "vaksamma": "ffcf75", "allierade": "aee285", "vila": "92dfdc"}[relation])
		var s := StyleBoxFlat.new(); s.bg_color = farg; s.set_corner_radius_all(6); b.add_theme_stylebox_override("fill", s)
		innehall.add_child(_hrad([_text("%s – %s" % [spel.tabeller.regioner[f[0]].folk[Text.EN], spel.tabeller.regioner[f[1]].folk[Text.EN]]), b, _text(Text.t(relation), 15, farg)]))
	if v.overmakt != null: innehall.add_child(_text(Text.t("overmakt", [spel.tabeller.regioner[int(v.overmakt)].folk[Text.EN]]), 15, Color("ffb070")))

func byte(b) -> void:
	if b == null:
		bytet = null
		if skarm == "byte": stang_allt()
		return
	bytet = b
	var v := _panel("byte", 720, Text.t("byte_med", [b.med]))
	var h := HBoxContainer.new(); v.add_child(h)
	for s in [["du_ger", b.mitt, b.jag_klar], ["du_far", b.ditt, b.du_klar]]:
		var k := VBoxContainer.new(); k.size_flags_horizontal = Control.SIZE_EXPAND_FILL; h.add_child(k)
		k.add_child(_text("%s · %s" % [Text.t(s[0]), Text.t("godkant") if s[2] else Text.t("vantar")], 17, Color("9fe05a") if s[2] else TURKOS))
		for x in s[1]: k.add_child(_text("%s × %d" % [saknamn(int(x[0])), int(x[1])]))
	var o := OptionButton.new()
	for s in spel.mer.get("saker", []): if int(s[1]) > 0 and int(s[0]) != 12: o.add_item("%s (%d)" % [saknamn(int(s[0])), int(s[1])], int(s[0]))
	var a := _falt("1", Text.t("antal"), 5)
	v.add_child(_hrad([o, a, _knapp(Text.t("lagg_i"), func():
		if o.item_count == 0: return
		var ny: Array = b.mitt.filter(func(x): return int(x[0]) != o.get_selected_id())
		if int(a.text) > 0: ny.append([o.get_selected_id(), int(a.text)])
		spel.kmd({"BytLagg": ny}))]))
	v.add_child(_hrad([_knapp(Text.t("godkann"), func(): spel.kmd("BytKlar")), _knapp(Text.t("avbryt"), func(): spel.kmd("BytAvbryt"); stang_allt())])); _fokus(v)
## Questions from others show in a corner and do not disturb a fight.
func inbjudan(n: String, namn: String) -> void:
	fraga = fraga.filter(func(f): return f[0] != n); fraga.append([n, namn, 30.0]); _visa_fraga()
func _visa_fraga() -> void:
	if fragruta: fragruta.queue_free(); fragruta = null
	if fraga.is_empty(): return
	fragruta = PanelContainer.new(); add_child(fragruta)
	var v := VBoxContainer.new(); fragruta.add_child(v); v.custom_minimum_size.x = 300
	v.add_child(_text(Text.t(fraga[0][0], [fraga[0][1]]), 16))
	v.add_child(_text("%s + %s" % [Val.knappnamn("parera"), "Enter" if not Val.kontroll else "A"], 13, Color(LJUS, 0.6)))
	v.add_child(_hrad([_knapp(Text.t("ja"), _svara.bind(true)), _knapp(Text.t("nej"), _svara.bind(false))]))
	fragruta.set_anchors_and_offsets_preset(Control.PRESET_CENTER_RIGHT, Control.PRESET_MODE_MINSIZE, 24)
func _svara(ja: bool) -> void:
	if fraga.is_empty(): return
	var f: Array = fraga.pop_front(); _visa_fraga()
	if ja: spel.kmd({"bjuden_grupp": "GruppJa", "bjuden_klan": "KlanJa", "bjuden_duell": "DuellJa", "bjuden_byt": {"BytBjud": f[1]}}[f[0]])

func visa_chatt(k := "") -> void:
	if k != "": kanal = k
	chattrad = LineEdit.new()
	chattrad.max_length = 200; chattrad.placeholder_text = "[%s%s] %s" % [Text.t("k_" + kanal), " " + viskar if kanal == "Viska" else "", Text.t("meddelande")]
	add_child(chattrad)
	chattrad.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT); chattrad.position = Vector2(24, size.y - 112); chattrad.size = Vector2(460, 36)
	chattrad.gui_input.connect(func(e: InputEvent):
		if e is InputEventKey and e.pressed and e.physical_keycode == KEY_TAB:
			var ks := ["Nara", "Folk", "Grupp", "Klan", "Varlden"]
			kanal = ks[(ks.find(kanal) + 1) % 5]
			chattrad.placeholder_text = "[%s] %s" % [Text.t("k_" + kanal), Text.t("meddelande")]; chattrad.accept_event()
		elif e.is_action_pressed("ui_cancel"): _stang_chatt())
	chattrad.text_submitted.connect(func(t: String):
		if t.strip_edges() != "": spel.kmd({"Chatt": {"kanal": kanal, "till": viskar, "text": t.strip_edges()}})
		_stang_chatt())
	chattrad.grab_focus.call_deferred()
func _stang_chatt() -> void:
	if chattrad: chattrad.queue_free(); chattrad = null
	if kanal == "Viska": kanal = "Nara"
