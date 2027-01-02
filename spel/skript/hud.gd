extends Control
## Everything drawn on top of the world during play. A single surface, no nodes per figure.

var spel: Node3D
var status := ""
var riktmarke: Array = []
var bildtid := 0.0
var boss: Dictionary = {}
var party := preload("res://skript/party.gd").new()
var siffror := []      # damage numbers: [place, text, colour, time, large]
var rader := []        # events and chat: [text, colour, time]
var pratare := ["", "", 0.0]
var skylt := ["", "", 0.0]   # the name of the place when you arrive
var plats := ""
var sist_zon := -1
var hpvisad := 0.0
var skadad := 0.0
var gjort := {}        # which of the first pieces of advice are done
var inter := preload("res://typsnitt/Inter-Medium.otf")
var fet := preload("res://typsnitt/Inter-Bold.otf")
var titel := preload("res://typsnitt/Caladea-Bold.ttf")
const EL := [Color("e8fff8"), Color("ff8a2a"), Color("4fb8e8"), Color("bfeeff"), Color("c89aff")]
const FOLK := [Color("e8663f"), Color("3fb0d6"), Color("9cc0fa"), Color("b07be6"), Color("dcbc62")]
const MORK := Color(0.05, 0.07, 0.11, 0.62)
const LJUS := Color("f7f0df")
# Materials of the instrument: ink, gilded bronze, ivory, verdigris and red lacquer
const BLACK := Color("111a20")
const BRONS := Color("8a5a2b")
const GULD := Color("e2b566")
const ARG := Color("5fb3a4")
const LACK := Color("d63d2c")
const HJARTRAD := Vector2(88, 34)    # the middle of the first heart
const HJARTSTEG := Vector2(26, 34)
# Two lacquered blades around a bronze spine, in units of the heart's radius
var _blad: Array[PackedVector2Array] = [
	PackedVector2Array([Vector2(0.09, -0.5), Vector2(0.44, -1.05), Vector2(0.94, -0.6), Vector2(0.87, 0.04), Vector2(0.52, 0.55), Vector2(0.09, 1.1)]),
	PackedVector2Array([Vector2(-0.09, -0.5), Vector2(-0.44, -1.05), Vector2(-0.94, -0.6), Vector2(-0.87, 0.04), Vector2(-0.52, 0.55), Vector2(-0.09, 1.1)])]
var _infattning := PackedVector2Array([Vector2(0, -0.66), Vector2(0.42, -1.3), Vector2(1.17, -0.68), Vector2(1.08, 0.12), Vector2(0.66, 0.72), Vector2(0, 1.46),
	Vector2(-0.66, 0.72), Vector2(-1.08, 0.12), Vector2(-1.17, -0.68), Vector2(-0.42, -1.3), Vector2(0, -0.66)])
var _fjader_rot := PackedVector2Array()   # the feather of stamina: the roots and tips of the barbs
var _fjader_spets := PackedVector2Array()
var _fjader_spole := PackedVector2Array()
var _fjader_form := PackedVector2Array()
var _matare: Control      # redrawn only when the values change, not every frame
var _matvarde: Array = []

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_bygg_fjader()
	_matare = Control.new()
	_matare.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_matare.show_behind_parent = true
	_matare.draw.connect(_rita_matare)
	add_child(_matare)
	_matare.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
func rensa() -> void:
	_air_until = 0
	party = preload("res://skript/party.gd").new()
	_matvarde = []
	if _matare: _matare.queue_redraw()
	hpvisad = 0.0; skadad = 0.0; status = ""
	siffror = []; rader = []; boss = {}; pratare = ["", "", 0.0]; plats = ""; riktmarke = []; gjort = {}; sist_zon = -1; skylt = ["", "", 0.0]
func rad(t: String, f := LJUS) -> void:
	rader.append([t, f, 9.0])
	if rader.size() > 60: rader.pop_front()
func traff(h: Dictionary) -> void:
	if h.jag and h.skada > 0: skadad = 0.35
	if h.skada <= 0 and h.vad != 10: return
	var f := Color("ff7a66") if h.jag else (Color("ffd36b") if h.kritisk else LJUS)
	siffror.append([h.pos + Vector3(randf_range(-0.3, 0.3), 0, randf_range(-0.3, 0.3)), str(h.skada) if h.skada > 0 else "—", f, 0.9, h.kritisk])
	if siffror.size() > 40: siffror.pop_front()
func sag(n: String, arg: Array) -> void:
	var s := Text.EN
	var tb: Dictionary = spel.tabeller
	var a := arg.duplicate()
	var sak := func(x) -> String: return tb.saker[int(x)].namn[s] if tb.saker.has(int(x)) else str(x)
	match n:
		"fick": a[1] = sak.call(a[1])
		"salt": a[1] = sak.call(a[1])
		"tamjd": a[0] = tb.sorter[int(a[0])][s]
		"valde_folk", "vindpelare_tagen": a[0] = tb.regioner[int(a[0])].folk[s]
		"pelare_vackt", "karavan_start": a[0] = tb.regioner[int(a[0])].namn[s]
	var txt := Text.t(n) if a.is_empty() else (Text.t(n, a) if Text.t(n).count("%") == a.size() else Text.t(n))
	if n in ["pelare_vackt", "gapet_oppnas", "befriad"]:
		skylt = [txt, "", 6.0]; Ljud.spela("stort")
	elif n in ["fick", "salt", "karavan_framme"]: Ljud.spela("fynd")
	elif n in ["suck_hittad", "starkare", "tamjd"]: Ljud.spela("suck")
	elif n.begins_with("bjuden"): Ljud.spela("bjuden"); spel.menyer.inbjudan(n, a[0])
	rad(txt, Color("ffe9a8"))
func tal(vem: String, t: String) -> void:
	pratare = [Text.namn(vem), t, 4.0 + t.length() * 0.06]
	Ljud.spela("tal")
func chatt(h: Dictionary) -> void:
	var f: Color = [LJUS, Color("9fe0b0"), Color("9cc8ff"), Color("e8b0ff"), Color("ffd9a0"), Color("ff9fd0")][h.kanal]
	var k: String = Text.t("k_" + ["Nara", "Folk", "Grupp", "Klan", "Varlden", "Viska"][h.kanal])
	rad("[%s] %s: %s" % [k, h.fran, h.text], f)
func st(n: float) -> int:
	return int(n * float(Val.v.textstorlek))
func skriv(p: Vector2, t: String, n: float, f := LJUS, font: Font = null, mitt := 0) -> float:
	font = font if font else inter
	var s := st(n)
	var w := font.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, s).x
	var q := p - Vector2(w * 0.5 * mitt, 0)
	draw_string_outline(font, q, t, HORIZONTAL_ALIGNMENT_LEFT, -1, s, maxi(3, s / 4), Color(0.03, 0.05, 0.08, 0.75 * f.a))
	draw_string(font, q, t, HORIZONTAL_ALIGNMENT_LEFT, -1, s, f)
	return w
func ruta(r: Rect2, f := MORK, rund := 8.0) -> void:
	var s := StyleBoxFlat.new()
	s.bg_color = f
	s.set_corner_radius_all(int(rund))
	draw_style_box(s, r)
func _process(dt: float) -> void:
	visible = spel.inne and not spel.menyer.tacker()
	for s in siffror: s[3] -= dt
	siffror = siffror.filter(func(s): return s[3] > 0.0)
	for r in rader: r[2] -= dt
	pratare[2] -= dt; skylt[2] -= dt; skadad -= dt
	if visible: queue_redraw()

func ikon(p: Vector2, r: float, el: int, f: Color) -> void:
	# Each element has its own form, not only a colour
	match el:
		1:
			var v := PackedVector2Array()
			for q in [[0, -1], [0.35, -0.35], [0.62, -0.5], [0.72, 0.25], [0.4, 0.85], [0, 1], [-0.4, 0.85], [-0.72, 0.25], [-0.5, -0.2], [-0.28, -0.05]]: v.append(p + Vector2(q[0], q[1]) * r)
			draw_colored_polygon(v, f)
		2:
			var v := PackedVector2Array([p + Vector2(0, -r)])
			for i in 9:
				var a := -0.5 + i / 8.0 * (PI + 1.0)
				v.append(p + Vector2(cos(a) * 0.66, sin(a) * 0.66 + 0.28) * r)
			draw_colored_polygon(v, f)
		3:
			for i in 3:
				var a := i * PI / 3.0 + PI / 6.0
				var d := Vector2(cos(a), sin(a)) * r
				draw_line(p - d, p + d, f, r * 0.17, true)
				for s in [-1.0, 1.0]:
					var m: Vector2 = p + d * 0.62 * s
					draw_line(m, m + d.rotated(0.8) * 0.36 * s, f, r * 0.13, true)
					draw_line(m, m + d.rotated(-0.8) * 0.36 * s, f, r * 0.13, true)
		4:
			var v := PackedVector2Array()
			for q in [[0.25, -1], [-0.6, 0.15], [-0.08, 0.15], [-0.3, 1], [0.62, -0.25], [0.08, -0.25]]: v.append(p + Vector2(q[0], q[1]) * r)
			draw_colored_polygon(v, f)
		_:
			draw_arc(p + Vector2(0.12, -0.28) * r, r * 0.42, PI * 0.5, PI * 2.2, 12, f, r * 0.17, true)
			draw_line(p + Vector2(-0.95, 0.14) * r, p + Vector2(0.12, 0.14) * r, f, r * 0.17, true)
			draw_line(p + Vector2(-0.6, 0.55) * r, p + Vector2(0.62, 0.55) * r, f, r * 0.17, true)
# Small outlines in brass. The material shows in the tool only when it is there.
func _redskap(p: Vector2, j: Dictionary) -> void:
	var id: int = j.verktyg
	var metall := Color("f4d398")
	var full: bool = id == 1 or j.mangd[id - 1] > 0
	var ton := Color(EL[id - 1], 1.0 if full else 0.28)
	draw_circle(p, 28, Color("0d202ad9"), true, -1.0, true)
	draw_arc(p, 25.5, 0, TAU, 48, Color(metall, 0.26 if j.vila > 0 else 0.78), 1.5, true)
	draw_set_transform(p)
	match id:
		1: # Two legs, leather folds and a nozzle
			draw_colored_polygon(PackedVector2Array([Vector2(-10, -9), Vector2(9, -3), Vector2(9, 3), Vector2(-10, 9), Vector2(-7, 0)]), Color("b66a40"))
			for k in [-1, 1]:
				draw_line(Vector2(-16, 11 * k), Vector2(9, 3 * k), metall, 3, true)
			draw_line(Vector2(-6, 0), Vector2(11, 0), LJUS, 1.5, true)
			draw_line(Vector2(9, 0), Vector2(18, 0), metall, 4, true)
		2: # Crossed legs with an ember in the grip
			for k in [-1, 1]:
				draw_polyline(PackedVector2Array([Vector2(7 * k, 15), Vector2(-8 * k, -8), Vector2(-5 * k, -14)]), metall, 2.5, true)
			draw_circle(Vector2(0, 4), 3, LJUS)
			if full: draw_circle(Vector2(0, -10), 4, ton)
		3:
			draw_circle(Vector2(0, 4), 11, ton)
			draw_arc(Vector2(0, 4), 11, -1.18, 4.32, 24, LJUS, 2, true)
			for k in [-1, 1]: draw_line(Vector2(4 * k, -6), Vector2(4 * k, -13), LJUS, 2, true)
			draw_line(Vector2(-6, -13), Vector2(6, -13), metall, 4, true)
		4:
			draw_line(Vector2(-13, 13), Vector2(-2, 2), metall, 4, true)
			draw_colored_polygon(PackedVector2Array([Vector2(-9, -5), Vector2(1, -15), Vector2(15, -1), Vector2(5, 9), Vector2(-2, 5), Vector2(-5, 2)]), ton)
			draw_polyline(PackedVector2Array([Vector2(1, -15), Vector2(-9, -5), Vector2(-4, 4), Vector2(5, 9), Vector2(15, -1)]), metall, 2, true)
		5:
			for k in [-1, 1]:
				draw_line(Vector2(-10, 11 * k), Vector2(10, 11 * k), metall, 3, true)
				draw_line(Vector2(0, 11 * k), Vector2(0, 17 * k), LJUS, 2, true)
			ikon(Vector2.ZERO, 8, 4, ton)
	draw_set_transform(Vector2.ZERO)

# The heart is drawn on the gauge's surface and may be called only from there.
func hjarta(p: Vector2, r: float, fyll: float, f: Color) -> void:
	var plats_i := Transform2D(Vector2(r, 0), Vector2(0, r), p)
	var ram: PackedVector2Array = plats_i * _infattning
	_matare.draw_colored_polygon(ram.slice(0, ram.size() - 1), Color(BLACK, 0.92))
	_matare.draw_polyline(ram, BRONS, 2.6, true)
	_matare.draw_polyline(ram, GULD, 1.2, true)
	fyll = clampf(fyll, 0.0, 1.0)
	var topp := p.y - 1.05 * r
	var botten := p.y + 1.1 * r
	var yta := lerpf(botten, topp, fyll)
	for blad in _blad:
		var form: PackedVector2Array = plats_i * blad
		if fyll > 0.02:
			var bitar: Array[PackedVector2Array] = [form]
			if fyll < 0.995:
				bitar = Geometry2D.intersect_polygons(form, PackedVector2Array([Vector2(p.x - r * 2, yta), Vector2(p.x + r * 2, yta), Vector2(p.x + r * 2, p.y + r * 2), Vector2(p.x - r * 2, p.y + r * 2)]))
			for b in bitar:
				if b.size() < 3: continue
				var toner := PackedColorArray()
				var fran := INF
				var till := -INF
				for q in b:
					toner.append(f.lightened(0.16).lerp(f.darkened(0.34), clampf((q.y - topp) / (botten - topp), 0.0, 1.0)))
					if absf(q.y - yta) < 0.1: fran = minf(fran, q.x); till = maxf(till, q.x)
				_matare.draw_polygon(b, toner)
				# The ivory edge shows how much is left, without colour too.
				if fyll < 0.995 and till > fran: _matare.draw_line(Vector2(fran, yta), Vector2(till, yta), LJUS, 1.4, true)
	if fyll > 0.85:   # ljus i lackens slipade kant
		_matare.draw_polyline(plats_i * PackedVector2Array([Vector2(-0.45, -0.8), Vector2(-0.73, -0.53), Vector2(-0.69, -0.08)]), Color(LJUS, 0.7), 1.2, true)
	_matare.draw_line(p + Vector2(0, -0.66) * r, p + Vector2(0, 1.4) * r, GULD, 1.3, true)

# The lid of pressure in green copper, locked with a diagonal bolt
func _forseglat(p: Vector2, r: float) -> void:
	hjarta(p, r, 1.0, ARG.darkened(0.22))
	var d := Vector2(0.92, -0.92) * r
	_matare.draw_line(p - d, p + d, BLACK, 5.5, true)
	_matare.draw_line(p - d, p + d, LJUS, 2.4, true)
	for k in [-1.0, 1.0]:
		var q: Vector2 = p + d * k
		_matare.draw_circle(q, 3.2, BLACK, true, -1.0, true)
		_matare.draw_circle(q, 2.0, GULD, true, -1.0, true)

# The hand shows how many hearts the pressure of the deep has sealed, nought to three.
func _tryckur(m: Vector2, forseglade: int) -> void:
	var start := -PI * 1.25
	var spann := PI * 1.5
	_matare.draw_arc(m + Vector2(0, -26), 4.0, PI, TAU, 12, BLACK, 4.5, true)
	_matare.draw_arc(m + Vector2(0, -26), 4.0, PI, TAU, 12, GULD, 2.0, true)
	_matare.draw_circle(m, 25.5, BLACK, true, -1.0, true)
	_matare.draw_arc(m, 22.6, 0, TAU, 48, BRONS, 4.0, true)
	_matare.draw_arc(m, 23.2, PI * 0.95, PI * 1.8, 24, GULD, 2.4, true)
	_matare.draw_arc(m, 20.4, 0, TAU, 48, Color(GULD, 0.75), 0.9, true)
	_matare.draw_arc(m, 23.0, 0.35, 0.85, 8, ARG, 2.2, true)
	_matare.draw_arc(m, 23.4, 2.0, 2.28, 6, Color(ARG, 0.8), 1.8, true)
	if forseglade > 0:
		_matare.draw_arc(m, 15.5, start, start + spann * mini(forseglade, 3) / 3.0, 30, ARG, 5.0, true)
	for i in 13:
		var ut := Vector2.from_angle(start + spann * i / 12.0)
		var hel := i % 4 == 0
		_matare.draw_line(m + ut * (12.0 if hel else 15.5), m + ut * 18.4, LJUS if hel else Color(LJUS, 0.6), 1.7 if hel else 1.0, true)
	# Three engraved lines of wind under the hand
	for i in 3:
		_matare.draw_line(m + Vector2(-5.5 + i * 1.6, 9.0 + i * 3.0), m + Vector2(5.5 - i * 1.6, 9.0 + i * 3.0), Color(GULD, 0.7), 1.0, true)
	var v := Vector2.from_angle(start + spann * mini(forseglade, 3) / 3.0)
	var sida := v.orthogonal() * 2.3
	_matare.draw_colored_polygon(PackedVector2Array([m + v * 16.0, m + sida, m - v * 6.0, m - sida]), LACK)
	_matare.draw_line(m - v * 5.0, m + v * 15.0, LJUS, 1.0, true)
	_matare.draw_circle(m, 3.4, GULD, true, -1.0, true)
	_matare.draw_circle(m, 1.3, BLACK, true, -1.0, true)

func _hjartplats(i: int) -> Vector2:
	return HJARTRAD + Vector2(i % 10, floori(i / 10.0)) * HJARTSTEG

func _rita_matare() -> void:
	if _matvarde.is_empty(): return
	var antal: int = _matvarde[0]
	var visade: int = _matvarde[1]
	var hp: float = _matvarde[2] / 4.0
	var ton: Color = Color("ffb59e") if _matvarde[3] else LACK
	# A shared bronze rail carries the hearts and runs into the dial.
	var rader_n := ceili(visade / 10.0)
	for rad_i in rader_n:
		var y := HJARTRAD.y + rad_i * HJARTSTEG.y + 9.0
		var slut := _hjartplats(mini(visade, (rad_i + 1) * 10) - 1).x + 15.0
		if rad_i > 0:
			_matare.draw_line(Vector2(70, y - HJARTSTEG.y), Vector2(70, y), BLACK, 6.0, true)
			_matare.draw_line(Vector2(70, y - HJARTSTEG.y), Vector2(70, y), BRONS, 3.0, true)
		_matare.draw_line(Vector2(62 if rad_i == 0 else 70, y), Vector2(slut, y), BLACK, 7.0, true)
		_matare.draw_line(Vector2(62 if rad_i == 0 else 70, y), Vector2(slut, y), BRONS, 4.0, true)
		_matare.draw_line(Vector2(62 if rad_i == 0 else 70, y - 1), Vector2(slut, y - 1), GULD, 1.3, true)
		_matare.draw_circle(Vector2(slut, y), 4.2, BLACK, true, -1.0, true)
		_matare.draw_circle(Vector2(slut, y), 2.7, ARG, true, -1.0, true)
	for i in visade:
		if i < antal: hjarta(_hjartplats(i), 10.0, (hp - i * 20.0) / 20.0, ton)
		else: _forseglat(_hjartplats(i), 10.0)
	_tryckur(Vector2(42, 42), visade - antal)
	_kompassram(Vector2(_matare.size.x / 2, 26))

func _kompassram(c: Vector2) -> void:
	var b := minf(400, _matare.size.x * 0.32) / 2
	# The ink thins towards the sides so that the sky shows.
	for k in [-1.0, 1.0]:
		_matare.draw_polygon(PackedVector2Array([c + Vector2(0, -13), c + Vector2(b * k, -13), c + Vector2(b * k, 14), c + Vector2(0, 14)]),
			PackedColorArray([Color(BLACK, 0.74), Color(BLACK, 0.42), Color(BLACK, 0.42), Color(BLACK, 0.74)]))
		var q: Vector2 = c + Vector2(b * k, 0)
		_matare.draw_line(q + Vector2(0, -13), q + Vector2(0, 14), BLACK, 4.5, true)
		_matare.draw_line(q + Vector2(0, -13), q + Vector2(0, 14), GULD, 1.8, true)
		var spets := PackedVector2Array([q + Vector2(0, -6), q + Vector2(9 * k, 0), q + Vector2(0, 6)])
		_matare.draw_colored_polygon(spets, ARG)
		_matare.draw_polyline(spets, GULD, 1.5, true)
	_matare.draw_line(c + Vector2(-b, -13), c + Vector2(b, -13), GULD, 1.2, true)
	_matare.draw_line(c + Vector2(-b, 12), c + Vector2(b, 12), BLACK, 5.0)
	# A fixed hand for the direction of view
	_matare.draw_colored_polygon(PackedVector2Array([c + Vector2(-7, -19), c + Vector2(7, -19), c + Vector2(0, -8)]), BLACK)
	_matare.draw_colored_polygon(PackedVector2Array([c + Vector2(-4.6, -17.5), c + Vector2(4.6, -17.5), c + Vector2(0, -10)]), GULD)

func _bygg_fjader() -> void:
	for i in 15:
		var t := i / 14.0
		_fjader_spole.append(Vector2(5.0 * sin(t * PI * 0.75), 31.0 - 58.0 * t))
	var vanster := PackedVector2Array()
	for i in 10:
		var t := 0.16 + i * 0.078
		var fot := Vector2(5.0 * sin(t * PI * 0.75), 31.0 - 58.0 * t)
		var bredd := 6.5 + 6.5 * sin((i + 1) / 11.0 * PI)
		for k in [-1.0, 1.0]:
			var lut: float = bredd * (1.0 if k > 0 else 0.78)
			_fjader_rot.append(fot)
			_fjader_spets.append(fot + Vector2(lut * k, -7.5))
			if k < 0: vanster.append(fot + Vector2(-lut - 3.5, -7.5))
			else: _fjader_form.append(fot + Vector2(lut + 3.5, -7.5))
	vanster.reverse()
	_fjader_form.append(Vector2(4, -34))
	_fjader_form.append_array(vanster)
	_fjader_form.append(Vector2(-3, 27))
	_fjader_form.append(Vector2(0, 34))
	_fjader_form.append(Vector2(6, 27))

# A wind feather that empties from the top. The notch shows the low level without colour.
func _ork(q: Vector2, j: Dictionary) -> void:
	var kvar := clampf(float(j.ork) / float(j.maxork), 0.0, 1.0) * 10.0 if j.maxork > 0 else 0.0
	var lag: bool = j.trott or j.ork < 20
	var tomma := PackedVector2Array()
	var fulla := PackedVector2Array()
	for i in _fjader_rot.size():
		var rot := _fjader_rot[i]
		var spets := _fjader_spets[i]
		var del := clampf(kvar - floori(i / 2.0), 0.0, 1.0)
		tomma.append(rot); tomma.append(spets)
		if del > 0.02: fulla.append(rot); fulla.append(rot.lerp(spets, del))
	draw_set_transform(q)
	draw_colored_polygon(_fjader_form, Color(BLACK, 0.68))
	draw_multiline(tomma, Color(LJUS, 0.2), 1.2, true)
	if not fulla.is_empty(): draw_multiline(fulla, Color("ff8b66") if lag else Color("a5eadb"), 3.0, true)
	draw_polyline(_fjader_spole, BRONS, 3.2, true)
	draw_polyline(_fjader_spole, GULD, 1.5, true)
	var niva := _fjader_rot[clampi(ceili(20.0 / maxf(j.maxork, 1.0) * 10.0), 0, 9) * 2]
	draw_line(niva + Vector2(-4, 1), niva + Vector2(4, 1), LJUS, 1.6, true)
	if j.trott:   # a broken quill when stamina is gone
		draw_line(Vector2(-7, 4), Vector2(12, -7), BLACK, 5.0, true)
		draw_line(Vector2(-7, 4), Vector2(12, -7), Color("ff8b66"), 2.2, true)
	draw_set_transform(Vector2.ZERO)

# Air at the traveller and the wing's response are separate readings.
# A tired traveller can still lose height in a strong column.
var _air_at := Vector3.INF
var _air_until := 0
var _air_bands := 0

func _read_air(p: Vector3, now: int) -> int:
	# Refresh on a crossing even if the last sample was recent.
	if now >= _air_until or p.distance_squared_to(_air_at) >= 0.75 * 0.75:
		var air: float = spel.varld.uppvind()
		_air_at = p
		_air_until = now + 100
		# Normal open-wing sink is 1.9 m/s. One fold marks the weak fringe.
		_air_bands = int(air > 0.0) + int(air > 1.9) + int(air > 10.0)
	return _air_bands

func _feather_position(shoulder: Vector2) -> Vector2:
	# Stay between the place title and the action key. Leave the aim line clear.
	var x := clampf(shoulder.x + 64, size.x * 0.5 + 64, size.x * 0.66 - 46)
	var y := clampf(shoulder.y, size.y * 0.32, size.y * 0.60)
	return Vector2(x, y)

func _air_gauge(feather: Vector2, p: Vector3, j: Dictionary) -> void:
	if j.mall >= 0 or j.nere > 0 or j.rider >= 0 or j.fast or j.lage not in [0, 1, 2] or spel.menyer.oppen():
		_air_until = 0
		return
	var bands := _read_air(p, Time.get_ticks_msec())
	var flying: bool = j.lage == 2
	if bands == 0 and not flying: return
	var vy: float = j.fart.y
	var climb := int(vy > 0.2) - int(vy < -0.2)
	_draw_air(feather + Vector2(46, 0), bands, flying, climb)

func _draw_air(at: Vector2, bands: int, flying: bool, climb: int) -> void:
	var scale_ui := clampf(Val.v.textstorlek, 1.0, 1.4)
	draw_set_transform(at, 0.0, Vector2.ONE * scale_ui)
	for i in bands:
		var y := 16 - i * 7
		var fold := PackedVector2Array([Vector2(-7, y), Vector2(0, y - 4), Vector2(7, y)])
		draw_polyline(fold, BLACK, 5.0, true)
		draw_polyline(fold, LJUS, 2.2, true)
	if flying:
		# The brass keel points with actual vertical speed, even outside a column.
		var wing := PackedVector2Array([Vector2(-12, -10), Vector2(-6, -12),
			Vector2(0, -12 - 6 * climb), Vector2(6, -12), Vector2(12, -10)])
		draw_polyline(wing, BLACK, 6.0, true)
		draw_polyline(wing, GULD, 3.0, true)
		draw_circle(wing[2], 2.0, LJUS)
	draw_set_transform(Vector2.ZERO)

# A named world boss signals the approach before the 40 m fight starts.
# Keep the rescue roads quiet and leave instance introductions unchanged.
func _boss_title(plate: Dictionary, player: Vector3, mall: int) -> String:
	var nameplate: String = plate.get("namn", "")
	if nameplate.is_empty():
		return spel.tabeller.sorter[plate.sort][Text.EN]
	if mall < 0 and player.distance_squared_to(plate.pos) > 60.0 * 60.0:
		return ""
	return Text.namn(nameplate)

func _draw() -> void:
	var j: Dictionary = spel.forut
	if j.is_empty(): return
	# Keep the speaker and the conversation legible. Retain the HUD in danger.
	if spel.menyer.speaker.is_finite() and not j.strid and j.nere <= 0.0: return
	var w := size.x
	var h := size.y
	var sp := Text.EN
	var kam: Camera3D = spel.kam
	var p: Vector3 = spel.varld.pos()
	# --- Names above figures ---
	boss = {}
	var boss_title := ""
	var plates: Array = spel.varld.skyltar(kam.position, 26)
	for g in plates:
		if g.boss and boss.is_empty():
			boss_title = _boss_title(g, p, j.mall)
			if not boss_title.is_empty(): boss = g
			continue
		if kam.is_position_behind(g.pos): continue
		# Let the same walls that stop the camera hide the enemy's gauge too.
		if g.fiende and spel.varld.kamera_fri(kam.position, g.pos) < 0.99: continue
		var q := kam.unproject_position(g.pos)
		var d: float = kam.position.distance_to(g.pos)
		var a := clampf(1.5 - d / 32.0, 0.0, 1.0)
		var f := Color("ff8a70") if g.fiende else (Color("9cc8ff") if g.grupp else LJUS)
		if Val.v.farger: f = Color("ffb000") if g.fiende else Color("64b5ff")
		f.a = a
		var y := q.y
		if g.hp < 0.999 or g.fiende:
			var b := 46.0
			ruta(Rect2(q.x - b / 2 - 1, y - 1, b + 2, 6), Color(0.04, 0.05, 0.08, 0.7 * a), 3)
			ruta(Rect2(q.x - b / 2, y, b * g.hp, 4), Color(f.r, f.g, f.b, a), 2)
			if g.sparr >= 0: ikon(Vector2(q.x + b / 2 + 9, y + 2), 6, g.sparr, Color(EL[g.sparr], a))
			y -= 5
		if g.namn != "" and (d < 17.0 or g.grupp or g.fiende or g.markt):
			var n: String = ("▲ " if g.fiende and Val.v.farger else "") + Text.namn(g.namn) + (" <%s>" % g.klan if g.klan != "" else "")
			skriv(Vector2(q.x, y), n, 13, f, null, 1)
			if g.markt: skriv(Vector2(q.x, y - 15), "✖ " + Text.t("markt_kort"), 12, Color(1, 0.3, 0.3, a), fet, 1)
	var upptaget: Array[Rect2] = []   # the numbers are laid beside each other, not on top
	for i in range(siffror.size() - 1, -1, -1):
		var s: Array = siffror[i]
		if kam.is_position_behind(s[0]): continue
		var q := kam.unproject_position(s[0] + Vector3.UP * (0.9 - s[3]) * 1.3)
		var r := Rect2(q - Vector2(18, 16), Vector2(36, 20)); var krock := true; var varv := 0
		while krock and varv < 4:   # four high at most, or a large blow becomes a tower of numbers
			krock = false; varv += 1
			for u in upptaget: if u.intersects(r): r.position.y = u.position.y - 20.5; krock = true
		if krock or q.y - r.position.y > 80.0: continue
		upptaget.append(r); q = r.position + Vector2(18, 16)
		skriv(q, s[1], 26 if s[4] else 18, Color(s[2], clampf(s[3] * 3.0, 0, 1)), fet, 1)
	# --- Hearts ---
	var per := 20.0
	hpvisad = lerpf(hpvisad, j.hp, 0.2)
	var antal := int(ceil(j.maxhp / per - 0.01))
	var visade := antal
	if p.y < -340.0 and j.mall < 0:
		var fynd := int(spel.mer.get("fron", 0))
		var grund := 5 + (fynd / 3 + 2) / 3
		# Pressure seals hearts. A diagonal bolt tells them from empty ones.
		visade = maxi(antal, grund)
	var blink: bool = j.hp <= j.maxhp * 0.3 and not Val.v.mindre_rorelse and int(Time.get_ticks_msec() / 250) % 2 != 0
	var nytt := [antal, visade, roundi(hpvisad * 4.0), blink, w]
	if nytt != _matvarde:
		_matvarde = nytt
		_matare.queue_redraw()
	var y0 := _hjartplats(visade - 1).y
	var tx := 78.0
	for s in [[1, 1, "ff8a2a"], [2, 2, "4fb8e8"], [4, 3, "bfeeff"], [8, 3, "9fc8e8"]]:
		if int(j.st) & s[0]: ikon(Vector2(tx + 7, y0 + 30), 8, s[1], Color(s[2])); tx += 24
	if j.matt > 0.0: tx += 14 + skriv(Vector2(tx, y0 + 35), "%s %d s" % [Text.t("ata"), ceil(j.matt)], 12, Color(LJUS, 0.7))
	if j.tryck > 0.01: skriv(Vector2(tx, y0 + 35), Text.t("morker", [roundi(j.tryck * 100)]), 12, Color("cee0ff"))
	var nu: int = spel.varld.material_nu()
	var material_visible: bool = nu > 0 and nu < EL.size() and j.nere <= 0
	var full: bool = material_visible and j.mangd[nu] >= j.kapacitet
	var shoulder := p + Vector3.UP * 1.5
	if not kam.is_position_behind(shoulder):
		var feather := _feather_position(kam.unproject_position(shoulder))
		# A cooking fire can offer both heat for the bellows and lift.
		if material_visible and Val.v.visa_rad and not full:
			feather.y = minf(feather.y, h * 0.5 - 64)
		if j.ork < j.maxork - 0.5 or j.trott:
			_ork(feather, j)
		_air_gauge(feather, p, j)
	# Empty hands leave the picture clear. The bellows have no magazine.
	var ly := h - 58.0
	if j.verktyg > 0:
		_redskap(Vector2(51, ly), j)
		skriv(Vector2(90, ly + st(5)), Text.verktyg(j.verktyg, j), 15, LJUS, fet)
	var c := Vector2(w / 2, h / 2)
	draw_circle(c, 2.4, Color(LJUS, 0.85))
	if material_visible:
		var ton := Color(EL[nu], 0.55 if full else 1.0)
		draw_arc(c, 15, 0, TAU, 32, ton, 2, true)
		ikon(c + Vector2(30, 0), 9, nu, ton)
		if Val.v.visa_rad and not full:
			skriv(c + Vector2(46, st(5)), "%s   %s" % [Val.knappnamn("hamta"), Text.t("hamta_%d" % nu)], 14)
	# --- What the use key does ---
	var feed_width := minf(610.0, w * 0.48)
	var action_bottom := 0.0
	var g: Array = spel.varld.anvand_nu()
	# The glide needs a clear view for landing. The choice of people
	# stays on E and shows again on the ground.
	var i_luften: bool = j.lage in [1,2,3] and not g.is_empty() and g[0] == "g_valj_folk"
	if g.size() > 0 and j.nere <= 0 and not i_luften:
		var t: String = Text.t("g_" + str(g[0]).trim_prefix("g_"))
		if g[0] == "ga_in": t += " " + spel.tabeller.mallar[g[2]].namn[sp]
		elif g[0] == "rid": t += " " + spel.tabeller.sorter[g[2]][sp]
		elif g[1] != "": t += " · " + Text.namn(g[1])
		var kk: String = Val.knappnamn("anvand")
		var fontstorlek := st(16)
		var tangent := fet.get_string_size(kk, 0, -1, fontstorlek).x
		var b := tangent + inter.get_string_size(t, 0, -1, fontstorlek).x + 50
		var hojd := inter.get_height(fontstorlek) + 18
		var y := h * 0.7
		action_bottom = y + hojd / 2
		feed_width = minf(feed_width, (w - b) / 2 - 40)
		ruta(Rect2((w - b) / 2, y - hojd / 2, b, hojd), Color("10252cdb"), 5)
		ruta(Rect2((w - b) / 2 + 6, y - hojd / 2 + 6, tangent + 14, hojd - 12), Color("f5d399"), 3)
		var bas := y + (inter.get_ascent(fontstorlek) - inter.get_descent(fontstorlek)) / 2
		draw_string(fet, Vector2((w - b) / 2 + 13, bas), kk, 0, -1, fontstorlek, Color("182234"))
		skriv(Vector2((w - b) / 2 + 32 + tangent, bas), t, 16)
	if j.mall >= 0 and j.nere <= 0 and spel.varld.has_method("order_nu"):
		var order := str(spel.varld.call("order_nu")).trim_prefix("o_")
		if order != "":
			var pos := Vector2(w / 2, h * 0.7 + st(38))
			var order_width := skriv(pos, "%s   %s" % [Val.knappnamn("vissla"), Text.t("o_" + order)], 14, LJUS, fet, 1)
			action_bottom = pos.y + fet.get_descent(st(14)) + 4
			feed_width = minf(feed_width, (w - order_width) / 2 - 40)
	if j.fast: skriv(Vector2(w / 2, h * 0.63), "! %s !" % Val.knappnamn("rulla"), 22, Color("ffb070"), fet, 1)
	if j.tamjer > 0.0 and j.rider >= 12 and j.rider <= 16 and j.nere <= 0.0:
		var cue: String = ["ride_graze", "ride_walk", "ride_water", "ride_wings", "ride_walk"][j.rider - 12]
		if j.tamjer <= 0.011:
			if j.rider == 15: cue = "ride_land"
			elif j.rider in [13, 16]: cue = "ride_stop"
		var centre := Vector2(w * 0.5, h * 0.76)
		ruta(Rect2(centre - Vector2(90, 0), Vector2(180, 10)))
		ruta(Rect2(centre + Vector2(-88, 2), Vector2(176 * clampf(1.0 - j.tamjer, 0, 1), 6)), Color("b8e85a"), 3)
		skriv(centre + Vector2(0, 12 + st(15)), Text.t(cue), 14, LJUS, fet, 1)
	if j.ater > 0.0:
		ruta(Rect2(w / 2 - 60, h * 0.76, 120, 10)); ruta(Rect2(w / 2 - 58, h * 0.76 + 2, 116 * (1.0 - j.ater / 3.0), 6), Color("ffd36b"), 3)
	# --- Kompass ---
	_kompass(Vector2(w / 2, 26), p)
	if not boss.is_empty():
		var bb := minf(520, w * 0.5)
		skriv(Vector2(w / 2, 74), boss_title, 22, LJUS, titel, 1)
		ruta(Rect2(w / 2 - bb / 2 - 3, 82, bb + 6, 14)); ruta(Rect2(w / 2 - bb / 2, 85, maxf(bb * boss.hp, 4), 8), Color("ff6a4a") if not boss.pa_kna else Color("7fe8d8"), 4)
		if boss.sparr >= 0: ikon(Vector2(w / 2 + bb / 2 + 22, 88), 11, boss.sparr, EL[boss.sparr])
	# --- Platsens namn ---
	_plats(j, p)
	if skylt[2] > 0.0 and boss.is_empty():
		var a := clampf(skylt[2] * 1.2, 0, 1)
		if skylt[1] != "": a *= clampf((4.5 - skylt[2]) * 2.4, 0, 1)
		var textbredd := titel.get_string_size(skylt[0], 0, -1, st(36)).x
		var grad := 36.0 * minf(1.0, (w * 0.81) / maxf(textbredd, 1.0))
		var bas := h * 0.18
		skriv(Vector2(w / 2, bas), skylt[0], grad, Color(LJUS, a), titel, 1)
		if skylt[1] != "":
			skriv(Vector2(w / 2, bas + st(24)), skylt[1], 14, Color("ffe6bb", a), fet, 1)
	# --- Advice ---
	var rd := _rad(j, p) if Val.v.visa_rad else ""
	if rd != "":
		var s := st(14)
		var bredd := minf(330, w * 0.3)
		var m := inter.get_multiline_string_size(rd, HORIZONTAL_ALIGNMENT_LEFT, bredd, s)
		ruta(Rect2(w - bredd - 38, 20, bredd + 22, m.y + 18))
		draw_rect(Rect2(w - bredd - 38, 28, 3, m.y + 2), Color("7fe8d8"))
		draw_multiline_string(inter, Vector2(w - bredd - 26, 29 + inter.get_ascent(s)), rd, HORIZONTAL_ALIGNMENT_LEFT, bredd, s, -1, LJUS)
	# --- Gruppen ---
	var top := y0 + 52.0
	party.update(spel.mer.get("grupp", []), int(j.id), plates, w, st(14))
	party.paint(self, top, Val.v.farger)
	# --- Samtal ---
	if pratare[2] > 0.0:
		var r := _speech_box(action_bottom)
		feed_width = minf(feed_width, r.position.x - 40)
		ruta(r, Color(0.06, 0.08, 0.13, 0.86), 12)
		var title_at := r.position + Vector2(24, 10 + titel.get_ascent(st(20)))
		draw_string(titel, title_at, pratare[0], 0, -1, st(20), Color("ffd98a"))
		var body_at := r.position + Vector2(24, 14 + titel.get_height(st(20)) + inter.get_ascent(st(17)))
		draw_multiline_string(inter, body_at, pratare[1], HORIZONTAL_ALIGNMENT_LEFT, r.size.x - 48, st(17), -1, LJUS)
	_draw_feed(top + party.height, ly - 55.0, maxf(120, feed_width))
	if status != "": skriv(Vector2(w / 2, h * 0.4), status, 18, Color("ffd0a0"), fet, 1)
	if j.nere > 0.0:
		draw_rect(Rect2(Vector2.ZERO, size), Color(0.05, 0.05, 0.1, 0.55))
		skriv(Vector2(w / 2, h * 0.42), Text.t("foll"), 44, LJUS, titel, 1)
		skriv(Vector2(w / 2, h * 0.42 + 32), Text.t("foll_om"), 16, Color(LJUS, 0.85), null, 1)
	elif skadad > 0.0:
		for i in 5: draw_rect(Rect2(Vector2.ZERO, size).grow(-i * 9), Color(1, 0.25, 0.15, skadad * (0.5 - i * 0.09)), false, 18)
	if Val.v.visa_natlage:
		var n: Dictionary = spel.varld.natlage()
		skriv(Vector2(w - 260, h - 14), "%d fps · %.1f ms · rtt %d ms · %d" % [Engine.get_frames_per_second(), bildtid, n.rtt, n.synliga], 12, Color(LJUS, 0.7))

# A short reply should leave room for both the whistle and the party feed.
func _speech_box(action_bottom: float) -> Rect2:
	var name_width := titel.get_string_size(pratare[0], HORIZONTAL_ALIGNMENT_LEFT, -1, st(20)).x
	var line_width := inter.get_string_size(pratare[1], HORIZONTAL_ALIGNMENT_LEFT, -1, st(17)).x
	var width := clampf(maxf(name_width, line_width) + 50, 260, minf(680, size.x - 80))
	var body := inter.get_multiline_string_size(pratare[1], HORIZONTAL_ALIGNMENT_LEFT, width - 48, st(17))
	var height := body.y + titel.get_height(st(20)) + 28
	var top := maxf(size.y - 88 - height, action_bottom + 8)
	return Rect2((size.x - width) / 2, minf(top, size.y - height - 12), width, height)

# Lay out complete messages from the newest up, below the last party row.
func _draw_feed(top: float, bottom: float, width: float) -> int:
	var count := 0
	var font_size := st(14)
	for i in range(rader.size() - 1, -1, -1):
		var message: Array = rader[i]
		if message[2] <= 0.0 or count == 7: break
		var colour: Color = message[1]
		colour.a = clampf(message[2], 0, 1)
		var height := inter.get_multiline_string_size(message[0], HORIZONTAL_ALIGNMENT_LEFT, width, font_size).y
		if bottom - height < top + 5: break
		var at := Vector2(28, bottom - height + inter.get_ascent(font_size))
		draw_multiline_string_outline(inter, at, message[0], HORIZONTAL_ALIGNMENT_LEFT, width, font_size, -1, 4, Color("07141c", colour.a * 0.86))
		draw_multiline_string(inter, at, message[0], HORIZONTAL_ALIGNMENT_LEFT, width, font_size, -1, colour)
		bottom -= height + 4
		count += 1
	return count

func _kompass(c: Vector2, p: Vector3) -> void:
	var b := minf(400, size.x * 0.32)
	var pos := func(a: float) -> float: return wrapf(spel.yaw - a, -PI, PI) / 1.5
	# The frame lies in the gauge's surface. Only the scale and the changing edge of the chart move here.
	var streck := PackedVector2Array()
	var kant := PackedVector2Array()
	var falt := TAU / 24.0 / 1.5
	for i in 48:
		var x: float = pos.call(i * TAU / 48.0)
		if i % 4 == 0 and x > -0.98 and x - falt < 0.98:
			kant.append(Vector2(c.x + maxf(x - falt, -0.98) * b / 2, c.y + 12))
			kant.append(Vector2(c.x + minf(x, 0.98) * b / 2, c.y + 12))
		if absf(x) > 0.96: continue
		var langd := 11.0 if i % 12 == 6 else (4.0 if i % 2 == 0 else 2.0)
		streck.append(Vector2(c.x + x * b / 2, c.y + 9.5 - langd))
		streck.append(Vector2(c.x + x * b / 2, c.y + 9.5))
	if not streck.is_empty(): draw_multiline(streck, Color(LJUS, 0.8), 1.2, true)
	if not kant.is_empty(): draw_multiline(kant, GULD.lerp(LJUS, 0.5), 2.6)
	var vs := [["S", 0.0], [Text.t("oster"), PI / 2], ["N", PI], [Text.t("vaster"), -PI / 2]]
	for v in vs:
		var x: float = pos.call(v[1])
		if absf(x) >= 0.93: continue
		var q := Vector2(c.x + x * b / 2, c.y)
		if v[0] == "N":   # north carries a red lacquer shield
			var s := st(12)
			var skold := PackedVector2Array([q + Vector2(0, -s), q + Vector2(s, -1), q + Vector2(0, s), q + Vector2(-s, -1), q + Vector2(0, -s)])
			draw_colored_polygon(skold.slice(0, 4), LACK.darkened(0.2))
			draw_polyline(skold, GULD, 1.4, true)
		skriv(Vector2(q.x, c.y + 5), v[0], 14, LJUS, fet, 1)
	if spel.forut.mall >= 0 or (not Val.v.visa_rad and riktmarke.is_empty()): return
	for m in _mal():
		var d := Vector2(m[0].x - p.x, m[0].y - p.z)
		var x: float = clampf(pos.call(atan2(d.x, d.y)), -0.95, 0.95)
		var q := Vector2(c.x + x * b / 2, c.y)
		# The goal is a small kite with spars, told from the north shield in greyscale too.
		var drake := PackedVector2Array([q + Vector2(0, -11), q + Vector2(7, -3), q + Vector2(0, 11), q + Vector2(-7, -3), q + Vector2(0, -11)])
		draw_polyline(drake, BLACK, 5.0, true)
		draw_colored_polygon(drake.slice(0, 4), m[1])
		draw_colored_polygon(PackedVector2Array([drake[0], drake[2], drake[3]]), Color(m[1]).darkened(0.28))
		draw_polyline(PackedVector2Array([drake[3], drake[1]]), BLACK, 1.3, true)
		draw_line(drake[0], drake[2], BLACK, 1.3, true)
		if m[2]:
			var namn := "" if riktmarke.is_empty() else str(riktmarke[0]) + " · "
			var avstand := "%d m" % d.length()
			if not riktmarke.is_empty():
				var dy := (float(riktmarke[2]) if riktmarke.size() >= 3 else float(spel.varld.hojd(m[0].x, m[0].y))) - p.y
				if absf(dy) >= (4.0 if riktmarke.size() >= 3 else 30.0):
					avstand += "   " + Text.t("over" if dy > 0 else "under", [roundi(absf(dy))])
			skriv(Vector2(c.x, c.y + 12 + st(16)), namn + avstand, 13, m[1], null, 1)
## What you are on your way to: [place, colour, show distance]
func _mal() -> Array:
	if not riktmarke.is_empty(): return [[riktmarke[1], Color("ffe4a0"), true]]
	var ut := []
	var m: Dictionary = spel.mer
	var v: Dictionary = spel.varldmer
	if m.is_empty() or v.is_empty() or not m.valt: return ut
	var tb: Dictionary = spel.tabeller
	var under: bool = spel.forut.pos.y < -340
	if under:
		if not v.gap: return [[Vector2(12, 562), Color("7fe8d8"), true]]
		return [[tb.regioner[2].mitt * 0.968, Color("7fe8d8"), true]]
	if v.gap: return [[Vector2.ZERO, Color("7fe8d8"), true]]
	var i := mal_region()
	if i >= 0: ut.append([tb.regioner[i].mitt, FOLK[i], true])
	return ut
func mal_region() -> int:
	var v: Dictionary = spel.varldmer
	for k in 4:
		var i := (int(spel.mer.folk) + k) % 4
		if not v.vackta[i]: return i
	return -1
func _plats(j: Dictionary, p: Vector3) -> void:
	var zon: int = spel.varld.zon()
	var ort := Text.plats(spel.tabeller, p, spel.varld.region(), zon, j.mall)
	if ort[0] == plats and sist_zon == zon: return
	plats = ort[0]
	sist_zon = zon
	var sammanhang := PackedStringArray()
	for i in [1, 2]:
		if ort[i] != "": sammanhang.append(ort[i])
	skylt = [plats, "   ·   ".join(sammanhang), 4.5]

func _rad(j: Dictionary, p: Vector3) -> String:
	var m: Dictionary = spel.mer
	var v: Dictionary = spel.varldmer
	if m.is_empty() or v.is_empty() or j.mall >= 0: return ""
	if v.utandning: return Text.t("rad_9")
	if not m.valt:
		if j.fart.length() > 1.0: gjort[0] = gjort.get(0, 0.0) + get_process_delta_time()
		# A missed key or an empty tool does not count as a try.
		var glod: int = j.mangd[1]
		if glod > 0: gjort[1] = 9.0
		if j.verktyg == 2 and glod < int(gjort.get("glod", 0)): gjort[2] = 9.0
		gjort["glod"] = glod
		if j.lage == 2: gjort[3] = 9.0
		for i in 4:
			if gjort.get(i, 0.0) < 2.5: return Val.fyll(Text.t("rad_%d" % i))
		return Text.t("rad_4")
	var tb: Dictionary = spel.tabeller
	var s := Text.EN
	if p.y > 125: return Text.t("rad_5", [Text.BYAR[int(m.folk)]])
	if p.y < -340 and not v.gap:
		var lower_quay: Vector3 = tb.atlas.kaj
		if Vector2(p.x, p.z).distance_to(Vector2(lower_quay.x, lower_quay.z)) < 22.0: return Text.t("g_old_kettle")
		return Text.t("regional_depth_hint")
	if v.gap: return Text.t("rad_8") if p.y < -340 else Text.t("rad_7")
	var i := mal_region()
	return Text.t("rad_6", [tb.regioner[i].namn[s]]) if i >= 0 else Text.t("rad_7")
