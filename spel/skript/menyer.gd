extends Control
## Alla menyer. Byggs av behållare så att de håller i alla skärmstorlekar och går att styra utan mus.

const Bilder := preload("res://skript/bilder.gd")
var spel: Node3D
var skarm := ""        # vilken meny som är öppen
var flik := "vaska"
var rot: Control
var innehall: VBoxContainer
var vantar_pa := []    # [handling, plats] när en ny tangent väljs
var knapp_vantar: Button
var bud := []
var bytet = null
var bild: ImageTexture
var chattrad: LineEdit
var kanal := "Nara"
var viskar := ""
var besked: Label
var fraga := []        # inbjudningar: [nyckel, namn, tid]
var fragruta: PanelContainer
var folk_senare := 0.0
var senaste_mer := ""
const LJUS := Color("f7f0df")
const TURKOS := Color("7fe8d8")
const FOLK := [Color("e8663f"), Color("3fb0d6"), Color("9cc0fa"), Color("b07be6"), Color("dcbc62")]

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	process_mode = Node.PROCESS_MODE_ALWAYS
	_tema()
	Text.bytt.connect(func(): if skarm != "": _rita_om.call_deferred())
	Val.andrat.connect(_tema)
	visa_huvud()

func _tema() -> void:
	var k := float(Val.v.textstorlek)
	var t := Theme.new()
	t.default_font = preload("res://typsnitt/Inter-Medium.otf")
	t.default_font_size = int(16 * k)
	var ruta := func(f: Color, kant := Color.TRANSPARENT, m := 10) -> StyleBoxFlat:
		var s := StyleBoxFlat.new()
		s.bg_color = f; s.set_corner_radius_all(8)
		s.content_margin_left = m + 4; s.content_margin_right = m + 4; s.content_margin_top = m * 0.6; s.content_margin_bottom = m * 0.6
		if kant.a > 0: s.border_color = kant; s.set_border_width_all(2)
		return s
	for typ in ["Button", "OptionButton"]:
		t.set_stylebox("normal", typ, ruta.call(Color(0.16, 0.21, 0.3, 0.92)))
		t.set_stylebox("hover", typ, ruta.call(Color(0.23, 0.31, 0.43, 0.96)))
		t.set_stylebox("pressed", typ, ruta.call(Color(0.12, 0.36, 0.38, 1)))
		t.set_stylebox("disabled", typ, ruta.call(Color(0.12, 0.14, 0.19, 0.7)))
		t.set_stylebox("focus", typ, ruta.call(Color(0, 0, 0, 0), TURKOS))
		t.set_color("font_color", typ, LJUS); t.set_color("font_hover_color", typ, Color.WHITE); t.set_color("font_focus_color", typ, Color.WHITE); t.set_color("font_disabled_color", typ, Color(LJUS, 0.4))
	t.set_stylebox("normal", "LineEdit", ruta.call(Color(0.07, 0.09, 0.14, 0.95), Color(0.3, 0.38, 0.5)))
	t.set_stylebox("focus", "LineEdit", ruta.call(Color(0, 0, 0, 0), TURKOS))
	t.set_stylebox("panel", "PanelContainer", ruta.call(Color(0.075, 0.1, 0.155, 0.93), Color.TRANSPARENT, 20))
	t.set_stylebox("focus", "CheckButton", ruta.call(Color(0, 0, 0, 0), TURKOS, 4))
	t.set_stylebox("focus", "HSlider", ruta.call(Color(0, 0, 0, 0), TURKOS, 4))
	t.set_color("font_color", "Label", LJUS)
	t.set_constant("separation", "VBoxContainer", 8); t.set_constant("separation", "HBoxContainer", 10)
	theme = t

func oppen() -> bool: return skarm != "" or chattrad != null
func tacker() -> bool: return skarm in ["huvud", "laddar"]
func stang_allt() -> void:
	skarm = ""; vantar_pa = []
	if rot: rot.queue_free(); rot = null
func fel(t: String) -> void:
	if besked and is_instance_valid(besked): besked.text = t
	else: spel.hud.rad(t, Color(1, 0.72, 0.6))
func _rita_om() -> void:
	match skarm:
		"huvud": visa_huvud()
		"flikar": visa_flikar(flik)
		"installningar": visa_installningar()
		"kontroller": visa_kontroller()
		"paus": visa_paus()
		"bok": visa_bok(boksida)

# ---- Byggstenar ----
func _panel(namn: String, bredd: float, rubrik := "", hojd := 0.0, vanster := false) -> VBoxContainer:
	if rot: rot.queue_free()
	skarm = namn
	rot = Control.new()
	rot.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(rot)
	if namn != "huvud" and namn != "laddar":
		var m := ColorRect.new()
		m.color = Color(0.02, 0.03, 0.06, 0.45); m.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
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
func visa_huvud() -> void:
	var v := _panel("huvud", 430, "", 0, true)
	v.add_child(_text(Text.t("titel"), 38, LJUS, true))
	v.add_child(_text(Text.t("undertitel"), 15, Color(TURKOS, 0.95)))
	v.add_child(HSeparator.new())
	var namn := _falt(Val.v.namn, Text.t("skriv_namn"), 16)
	namn.text_changed.connect(func(t): Val.v.namn = t.strip_edges())
	v.add_child(namn)
	besked = _text("", 14, Color("ffb59c"))
	var starta := func(publik: bool):
		if Val.v.namn == "": fel(Text.t("skriv_namn")); namn.grab_focus(); return
		Val.spara()
		if not spel.starta_server(publik): fel(Text.t("server_saknas")); return
		visa_laddar()
		spel.anslut("127.0.0.1:%d" % spel.port, Val.v.namn)
	var b := _knapp(Text.t("spela_ensam"), starta.bind(false)); v.add_child(b)
	v.add_child(_text(Text.t("spela_ensam_om"), 13, Color(LJUS, 0.6)))
	var b2 := _knapp(Text.t("oppna"), starta.bind(true)); b2.tooltip_text = Text.t("oppna_om"); v.add_child(b2)
	var adr := _falt(Val.v.adress, Text.t("adress"), 80)
	v.add_child(_hrad([adr, _knapp(Text.t("anslut"), func():
		if Val.v.namn == "": fel(Text.t("skriv_namn")); return
		Val.satt("adress", adr.text.strip_edges())
		visa_laddar()
		spel.anslut(Val.v.adress if ":" in Val.v.adress else Val.v.adress + ":7777", Val.v.namn))]))
	v.add_child(besked)
	var r := HFlowContainer.new()
	for k in [["installningar", visa_installningar], ["importera", _importera], ["krediter", visa_om], ["avsluta", func(): spel.avsluta()]]: r.add_child(_knapp(Text.t(k[0]), k[1]))
	v.add_child(r)
	(b if Val.v.namn != "" else namn).grab_focus()
func visa_laddar() -> void:
	var v := _panel("laddar", 420)
	var vy := Bilder.bild(preload("res://bilder/himmel.webp"), 0)
	rot.add_child(vy)
	rot.move_child(vy, 0)
	vy.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	vy.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	v.add_child(_text(Text.t("startar"), 26, LJUS, true))
	v.add_child(_text(Text.t("loggar_in"), 15, Color(LJUS, 0.7)))
	v.add_child(_knapp(Text.t("avbryt"), func(): spel.lamna_varlden()))
func visa_om() -> void:
	var v := _panel("om", 560, Text.t("krediter"))
	v.add_child(_text(Text.t("om_text"), 16))
	v.add_child(_knapp(Text.t("tillbaka"), _bakat)); _fokus(v)
func _importera() -> void:
	var d := FileDialog.new()
	d.file_mode = FileDialog.FILE_MODE_OPEN_FILE; d.access = FileDialog.ACCESS_FILESYSTEM; d.add_filter("*.karaktar"); d.use_native_dialog = true
	d.file_selected.connect(func(f): spel.importfil = FileAccess.get_file_as_bytes(f); fel(Text.t("importerad")))
	add_child(d); d.popup_centered_ratio(0.6)
func spara_karaktar(data: PackedByteArray) -> void:
	var f := OS.get_user_data_dir().path_join("%s.karaktar" % spel.mer.get("namn", "karaktar"))
	var ut := FileAccess.open(f, FileAccess.WRITE)
	ut.store_buffer(data); ut.close()
	spel.hud.rad(Text.t("exporterad", [f]), TURKOS)
func _bakat() -> void:
	if spel.inne: visa_paus()
	else: visa_huvud()
func visa_paus() -> void:
	var v := _panel("paus", 360, Text.t("titel"))
	v.add_child(_knapp(Text.t("fortsatt"), stang_allt))
	v.add_child(_knapp(Text.t("bok"), visa_bok.bind(0)))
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
			var namn: String = spel.tabeller.sorter[boksida * 9 + i][Text.sprak]
			var kort := _hrad([Bilder.illustration(blad, i), _text(namn, 17)])
			kort.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			rad.add_child(kort)
	var fram := _knapp(Text.t("nasta"), visa_bok.bind(boksida + 1))
	var bak := _knapp(Text.t("forra"), visa_bok.bind(boksida - 1))
	v.add_child(_hrad([bak, _text("%d / 4" % (boksida + 1), 16, TURKOS), fram, _knapp(Text.t("tillbaka"), visa_paus)]))
	fram.grab_focus()

# ---- Inställningar ----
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
	var pa := func(k: String):
		var o := CheckButton.new()
		o.button_pressed = Val.v[k]; o.toggled.connect(func(x): Val.satt(k, x))
		l.add_child(_hrad([_text(Text.t(k)), o]))
	val.call("sprak", ["Svenska", "English"])
	val.call("grafik", [Text.t("lag"), Text.t("mellan"), Text.t("hog")]); val.call("sikt", [Text.t("lag"), Text.t("mellan"), Text.t("hog")])
	reg.call("volym", 0, 1, 0.05); reg.call("musik", 0, 1, 0.05); reg.call("kanslighet", 0.2, 3, 0.1); reg.call("textstorlek", 0.8, 1.6, 0.1)
	for k in ["helskarm", "vsync", "vand_y", "vaxla_spring", "vaxla_parera", "mindre_rorelse", "farger", "visa_natlage"]: pa.call(k)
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

# ---- Under spelet ----
func _unhandled_input(e: InputEvent) -> void:
	if not spel.inne: 
		if e.is_action_pressed("ui_cancel") and skarm != "huvud" and skarm != "laddar": _bakat()
		return
	if chattrad: 
		if e.is_action_pressed("ui_cancel"): _stang_chatt()
		return
	if e.is_action_pressed("meny") or (skarm != "" and e.is_action_pressed("ui_cancel")):
		if skarm == "": visa_paus()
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
	if not spel.inne: return
	folk_senare -= dt
	var j: Dictionary = spel.forut
	if j.get("nere", 0.0) > 0.0:
		if skarm != "nere":
			stang_allt()
			skarm = "nere"
			rot = Control.new(); rot.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); add_child(rot)
			var b := _knapp(Text.t("vakna"), func(): spel.kmd("VaknaUpp"))
			rot.add_child(b); b.set_anchors_and_offsets_preset(Control.PRESET_CENTER); b.position.y += 60; b.grab_focus()
	elif skarm == "nere": stang_allt()
	# Vid kanten av den första ön frågar himlen vart du hör
	if skarm == "" and folk_senare <= 0.0 and spel.mer.has("valt") and not spel.mer.valt:
		var p: Vector3 = spel.varld.pos()
		var o := Vector2(112, 318)
		if Vector2(p.x, p.z).distance_to(o) > 24.0 or p.y < 322.0: visa_valj_folk()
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
		s.bg_color = Color(FOLK[i].darkened(0.68), 0.95); s.border_color = FOLK[i]; s.border_width_top = 5; s.set_corner_radius_all(8); s.set_content_margin_all(16)
		p.add_theme_stylebox_override("panel", s); p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var k := VBoxContainer.new(); p.add_child(k)
		k.add_child(Bilder.portratt(i))
		k.add_child(_text(r.folk[Text.sprak], 24, FOLK[i].lightened(0.35), true))
		k.add_child(_text("%s · %s" % [r.namn[Text.sprak], Text.t("el_%d" % (i + 1))], 14, Color(LJUS, 0.75)))
		var om := _text(Text.t("folk_%d" % i), 15); om.custom_minimum_size.y = 110; k.add_child(om)
		k.add_child(_knapp(Text.t("valj"), func(): spel.kmd({"ValjFolk": i}); stang_allt(); folk_senare = 5.0))
		h.add_child(p)
	v.add_child(_knapp(Text.t("valj_senare"), func(): stang_allt(); folk_senare = 12.0))
	_fokus(h)
func visa_ingang(mall: int) -> void:
	var m: Dictionary = spel.tabeller.mallar[mall]
	var v := _panel("ingang", 420, m.namn[Text.sprak])
	v.add_child(_text(Text.t("ga_in_fraga"), 15, Color(LJUS, 0.8)))
	v.add_child(_knapp(Text.t("med_foljare"), func(): spel.kmd({"GaIn": {"fyll": 5 if mall < 4 else 8}}); stang_allt()))
	v.add_child(_knapp(Text.t("med_grupp"), func(): spel.kmd({"GaIn": {"fyll": 0}}); stang_allt()))
	v.add_child(_knapp(Text.t("avbryt"), stang_allt)); _fokus(v)

const FLIKAR := ["vaska", "tillverka", "karta", "grupp", "klan", "handel", "folken"]
func visa_flikar(f: String) -> void:
	flik = f
	var v := _panel("flikar", 940, "", minf(600, size.y - 60))
	var r := HFlowContainer.new(); v.add_child(r)
	for x in FLIKAR:
		var b := _knapp(Text.t(x), visa_flikar.bind(x))
		if x == f: b.add_theme_color_override("font_color", TURKOS); b.add_theme_color_override("font_focus_color", TURKOS); b.grab_focus.call_deferred()
		r.add_child(b)
	var x := _knapp("✕", stang_allt); r.add_child(x)
	innehall = VBoxContainer.new(); innehall.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(innehall)
	if f == "handel" and Vector2(spel.varld.pos().x, spel.varld.pos().z).distance_to(spel.tabeller.la) < 130: spel.kmd("SeMarknad")
	_fyll()
func uppdatera() -> void:
	if skarm == "flikar" and flik in ["vaska", "tillverka", "grupp", "klan", "folken"] and not (get_viewport().gui_get_focus_owner() is LineEdit): _fyll()
func _fyll() -> void:
	if not innehall or not is_instance_valid(innehall): return
	for c in innehall.get_children(): innehall.remove_child(c); c.queue_free()
	call("_flik_" + flik)
func antal(sak: int) -> int:
	for s in spel.mer.get("saker", []):
		if int(s[0]) == sak: return int(s[1])
	return 0
func saknamn(s: int) -> String: return spel.tabeller.saker[s].namn[Text.sprak] if spel.tabeller.saker.has(s) else "?"
func _flik_vaska() -> void:
	var j: Dictionary = spel.forut; var m: Dictionary = spel.mer
	innehall.add_child(_text("%s   %s %d   %s %d   %s %d   %s %d" % [m.get("namn", ""), Text.t("hjartan"), int(ceil(j.maxhp / 20.0)), Text.t("ork"), j.maxork, Text.t("ande"), j.maxande, Text.t("lungor"), j.lungor.size()], 15, TURKOS))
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
	if bild == null: bild = ImageTexture.create_from_image(spel.varld.kartbild(640))
	var k := preload("res://skript/karta.gd").new()
	k.spel = spel; k.bild = bild; k.size_flags_vertical = Control.SIZE_EXPAND_FILL; k.size_flags_horizontal = Control.SIZE_EXPAND_FILL; k.custom_minimum_size.y = 470
	innehall.add_child(k)
func _flik_grupp() -> void:
	var m: Dictionary = spel.mer
	innehall.add_child(_text(Text.t("ar_inne", [int(spel.varldmer.get("inloggade", 0))]), 14, Color(LJUS, 0.7)))
	var g: Array = m.get("grupp", [])
	innehall.add_child(_text((Text.t("din_grupp") + ": " + ", ".join(g.map(func(x): return str(x[1])))) if g.size() > 1 else Text.t("ingen_grupp"), 16))
	var r := HFlowContainer.new(); innehall.add_child(r)
	if int(m.get("gruppid", 0)) != 0: r.add_child(_knapp(Text.t("lamna"), func(): spel.kmd("GruppLamna")))
	for i in 4: r.add_child(_knapp("+ " + spel.tabeller.inriktning[i][Text.sprak], func(): spel.kmd({"Kalla": i})))
	r.add_child(_knapp(Text.t("skicka_hem"), func(): spel.kmd("SkickaHem")))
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
			for i in 3: if int(c[i]) > 0: kost.append("%s %s" % [c[i], saknamn(i + 1).to_lower()])
			r.add_child(_knapp("%s (%s)" % [spel.tabeller.sorter[sortnr(b[0])][Text.sprak], ", ".join(kost)], func(): _bygg(b[0])))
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
	for i in 4: r.add_child(_knapp(spel.tabeller.regioner[i].namn[Text.sprak], func(): spel.kmd({"Karavan": i})))
	innehall.add_child(_text(Text.t("karavan_om"), 13, Color(LJUS, 0.65)))
	innehall.add_child(_hrad([_text(Text.t("marknad"), 18, TURKOS), _text("%s: %d" % [Text.t("bris"), antal(0)]), _knapp(Text.t("uppdatera"), func(): spel.kmd("SeMarknad"))]))
	var o := OptionButton.new()
	for s in spel.mer.get("saker", []):
		if int(s[0]) != 0 and int(s[0]) != 12 and int(s[1]) > 0: o.add_item("%s (%d)" % [saknamn(int(s[0])), int(s[1])], int(s[0]))
	var a := _falt("1", Text.t("antal"), 5); var p := _falt("5", Text.t("pris"), 6)
	a.custom_minimum_size.x = 70; p.custom_minimum_size.x = 70
	innehall.add_child(_hrad([o, _text(Text.t("antal"), 14), a, _text(Text.t("pris"), 14), p, _knapp(Text.t("salj"), func():
		if o.item_count > 0 and int(a.text) > 0 and int(p.text) > 0: spel.kmd({"Salj": {"sak": o.get_selected_id(), "antal": int(a.text), "pris": int(p.text)}}))]))
	var l := _rulle(220); innehall.add_child(l.get_meta("rulle"))
	if bud.is_empty(): l.add_child(_text(Text.t("inga_bud"), 15, Color(LJUS, 0.6)))
	for b in bud: l.add_child(_hrad([Bilder.sak(int(b.sak)), _text("%s × %d" % [saknamn(int(b.sak)), int(b.antal)]), _text(str(b.saljare), 14, Color(LJUS, 0.6)), _text("%d %s" % [int(b.pris), Text.t("bris").to_lower()], 15, Color("ffd98a")), _knapp(Text.t("kop") if not b.egen else Text.t("ta_av"), func(): spel.kmd({"Kop": {"id": b.id, "antal": 1 if not b.egen else int(b.antal)}}))]))
func marknad(b) -> void:
	bud = b if b is Array else []
	if skarm == "flikar" and flik == "handel": _fyll()
func _flik_folken() -> void:
	innehall.add_child(_text(Text.t("fortroende"), 14, Color(LJUS, 0.75)))
	var v: Dictionary = spel.varldmer
	var par := [[0, 1], [0, 2], [0, 3], [1, 2], [1, 3], [2, 3]]
	var ordning: Array = spel.tabeller.get("par", par)
	for i in 6:
		var x := float(v.par[i]); var f: Array = ordning[i]
		var b := ProgressBar.new(); b.value = x; b.size_flags_horizontal = Control.SIZE_EXPAND_FILL; b.show_percentage = false; b.custom_minimum_size.y = 14; b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		var farg := Color("ff6a4a") if x < 30 else (Color("ffcf5a") if x < 60 else Color("9fe05a"))
		var s := StyleBoxFlat.new(); s.bg_color = farg; s.set_corner_radius_all(6); b.add_theme_stylebox_override("fill", s)
		innehall.add_child(_hrad([_text("%s – %s" % [spel.tabeller.regioner[f[0]].folk[Text.sprak], spel.tabeller.regioner[f[1]].folk[Text.sprak]]), b, _text(Text.t("fientliga" if x < 30 else ("vaksamma" if x < 60 else "allierade")), 15, farg)]))
	if v.overmakt != null: innehall.add_child(_text(Text.t("overmakt", [spel.tabeller.regioner[int(v.overmakt)].folk[Text.sprak]]), 15, Color("ffb070")))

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
## Frågor från andra visas i ett hörn och stör inte striden.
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
