extends Control
## Public routes only. Personal discoveries stay off the chart.
enum Blad { HEM, KUST, OAR, DJUP, WORLD }
const GULD := Color("ffe6a9")
const SVARTA := Color("102330")
const GRON := Color("91ebcf")
const PAPPER := Color("fff5d9")
const BREDD := [3000.0, 8000.0, 8000.0, 8000.0]
# Fixed positions keep the home chart legible at large font sizes.
# If another symbol covers a label, try an open spot near its marker.
# Leth, Old Survey, then village, dungeon and region clockwise from the south.
const HEMTEXT := [
	Vector2(0.66, 0.71), Vector2(0.50, 0.365),
	Vector2(0.34, 0.68), Vector2(0.21, 0.82), Vector2(0.50, 0.91),
	Vector2(0.25, 0.57), Vector2(0.26, 0.24), Vector2(0.14, 0.34),
	Vector2(0.76, 0.33), Vector2(0.75, 0.16), Vector2(0.45, 0.09),
	Vector2(0.71, 0.43), Vector2(0.80, 0.81), Vector2(0.89, 0.57),
]
var spel: Node3D
var bilder: Dictionary
var adress: Label
var uppgift: Label
var tecken: Label
var coastal_details := false
var yard_details := false
var bank_details := false
var skala: Label
var mal: Label
var lista: VBoxContainer
var kartflik: Button
var flikar: Array[Button] = []

var blad := Blad.HEM
var mitt := Vector2.ZERO
var bredd := 3000.0
var ram := Rect2()
var namngivna := 0
var punkter: Array = []       # [name, XZ] or [name, XZ, elevation]
var knappar: Array[Button] = []
var pekad := -1
var grepp := false
var dragit := 0.0
var tid := 0.0
var upptaget: Array[Rect2] = []
var etiketter: Dictionary = {}
var strander: Dictionary = {}
var crossings := AStar2D.new()
var passage := PackedInt64Array()
var endpoints := Vector2i(-1, -1)
var fit_button: Button
var lower_quay: Array = []

func _plats() -> Vector2:
	var p: Vector3 = spel.varld.pos()
	return Vector2(p.x, p.z)

func _span() -> float:
	return 2.*spel.tabeller.atlas.world_half if blad == Blad.WORLD else BREDD[blad]

func _outside(q: Vector2) -> bool:
	return maxf(absf(q.x),absf(q.y)) > BREDD[Blad.KUST]*0.5

func oppna() -> void:
	# A wrapped destination can shrink the list under the focused button.
	var scroll: ScrollContainer = lista.get_meta("rulle")
	scroll.resized.connect(_keep_selection_visible.bind(scroll))
	var p: Vector3 = spel.varld.pos()
	var valt: Array = spel.hud.riktmarke
	var lage := Blad.HEM
	if p.y < -340: lage = Blad.DJUP
	elif _plats().length() > 1410.0: lage = Blad.KUST
	if not valt.is_empty():
		lage = Blad.KUST if valt[1].length() > 1410.0 else Blad.HEM
		if valt.size() >= 3 and valt[2] > 125: lage = Blad.OAR
		elif valt.size() >= 3 and valt[2] < -340: lage = Blad.DJUP
	if _outside(_plats()) or (not valt.is_empty() and _outside(valt[1])): lage = Blad.WORLD
	visa(lage)
	# A journal bearing can lie beyond the nearest settlement.
	if not valt.is_empty():
		mitt = valt[1]
		_begransa()

func _keep_selection_visible(scroll: ScrollContainer) -> void:
	var focus := get_viewport().gui_get_focus_owner()
	if focus in knappar: scroll.ensure_control_visible(focus)

func visa(n: int) -> void:
	blad = n as Blad
	kartflik.focus_neighbor_bottom = kartflik.get_path_to(flikar[n])
	flikar[n].set_pressed_no_signal(true)
	for i in flikar.size():
		if i != n: flikar[i].set_pressed_no_signal(false)
	grepp = false
	pekad = -1
	etiketter.clear()
	strander.clear()
	tecken.text = Text.t(["kart_grans", "kart_gren", "kart_led", "kart_kaj", "kart_global"][n])
	var lager := _lager()
	if not bilder.has(lager):
		var bild: Image
		match lager:
			Blad.HEM: bild = spel.varld.kartbild(640)
			Blad.KUST: bild = spel.varld.kustbild(640)
			Blad.WORLD: bild = spel.varld.survey_relief(800)
			Blad.DJUP: bild = spel.varld.djupbild(768)
		bilder[lager] = ImageTexture.create_from_image(bild)
	var tb: Dictionary = spel.tabeller
	var a: Dictionary = tb.atlas
	punkter = []
	coastal_details = false
	yard_details = false
	bank_details = false
	match blad:
		Blad.WORLD:
			var y: float = spel.varld.pos().y
			var height := 4 if y < -340. else (3 if y>150. else 2)
			for pin in a.far_places:
				punkter.append([pin[[0,5,6][height-2]],pin[1],pin[height]])
			punkter.append([Text.MARKNAD,tb.la])
		Blad.HEM:
			punkter = [[Text.MARKNAD, tb.la], [Text.PASSAGE, Vector2.ZERO]]
			for i in 4:
				punkter.append([Text.BYAR[i], tb.byar[i]])
				punkter.append([tb.mallar[i].namn[Text.EN], tb.dungeons[i]])
				punkter.append([Text.BERG if i == 0 else tb.regioner[i].namn[Text.EN], tb.regioner[i].mitt])
		Blad.KUST:
			for ort in a.kust: punkter.append([ort[0], ort[1]])
			for ort in a.kust:
				for k in [3, 5]: punkter.append([ort[k], ort[k + 1]])
		Blad.OAR:
			for i in a.oar.size():
				var o: Array = a.oar[i]
				punkter.append([Text.o_namn(a.oar,i),o[1],o[2]])
			var har := _plats()
			var narmast := func(b, c): return har.distance_squared_to(b[1]) < har.distance_squared_to(c[1])
			punkter.sort_custom(narmast)
			# Show nearby labels first. The list still includes every landing.
			namngivna = mini(24,punkter.size())
		Blad.DJUP:
			punkter.append([Text.FORRAD, Vector2(a.kaj.x, a.kaj.z), a.kaj.y])
			if _dial_visible(spel.varldmer.get("gap", false), spel.varld.pos()):
				punkter.append([Text.SPEGEL, Vector2.ZERO, a.spegel])
			for site in a.get("deep_sites", []):
				punkter.append(site)
			for lift in a.get("regional_lifts", []):
				punkter.append(lift)
	_bygg_lista()
	bredd = _span() if blad == Blad.WORLD else [3000.0, 8000.0, 680.0, 400.0][blad]
	mitt = Vector2.ZERO
	if blad == Blad.OAR or blad == Blad.DJUP:
		mitt = _plats() if blad == Blad.OAR or spel.varld.pos().y < -340 else punkter[0][1]
		if spel.hud.riktmarke in punkter: mitt = spel.hud.riktmarke[1]
	_begransa()
	_las_plats()

# The freight cages can now reach the depths while the central Rift is sealed.
# A visitor who actually stands at the dial can still identify it.
static func _dial_visible(open: bool, p: Vector3) -> bool:
	return open or (p.y < -340 and Vector2(p.x, p.z).length() < 45)

func _lager() -> int:
	return Blad.KUST if blad == Blad.OAR else blad

func _bygg_lista() -> void:
	for b in knappar:
		lista.remove_child(b)
		b.queue_free()
	knappar.clear()
	var rulle: ScrollContainer = lista.get_meta("rulle")
	rulle.scroll_vertical = 0
	var grupp := ButtonGroup.new()
	grupp.allow_unpress = true
	var work_by_point := {}
	if blad == Blad.OAR:
		for island in spel.tabeller.atlas.oar:
			work_by_point[island[1]] = island[5].work
	for i in punkter.size():
		var punkt: Array = punkter[i]
		var b := Button.new()
		b.text = punkt[0]
		b.toggle_mode = true
		b.button_group = grupp
		b.button_pressed = punkt == spel.hud.riktmarke
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.clip_text = true
		b.add_theme_color_override("font_pressed_color", GULD)
		b.tooltip_text = punkt[0]
		if blad == Blad.OAR:
			b.tooltip_text += " · " + work_by_point[punkt[1]]
		if blad == Blad.KUST:
			var kust: Array = spel.tabeller.atlas.kust
			var nr := i if i < kust.size() else (i - kust.size()) / 2
			if i >= 3 * kust.size():
				var j := i - 3 * kust.size()
				var chart: Array = spel.tabeller.atlas.chart_details
				var banks: Array = spel.tabeller.atlas.banks
				if j < chart.size():
					nr = int(chart[j][3])
				elif j < chart.size() + banks.size():
					nr = int(banks[j - chart.size()][3])
				else:
					nr = j - chart.size() - banks.size()
					var yard: Dictionary = spel.tabeller.atlas.yards[nr]
					b.tooltip_text += " · " + yard.mount + "\n" + yard.people + " · " + yard.hall
			b.tooltip_text += " · " + kust[nr][2]
		if punkt.size() > 2:
			b.tooltip_text += " · " + Text.t("kart_hojd", [roundi(punkt[2])])
		b.accessibility_name = b.tooltip_text
		b.pressed.connect(_markera.bind(i))
		b.focus_entered.connect(_peka.bind(i))
		b.focus_exited.connect(_peka.bind(-1))
		lista.add_child(b)
		knappar.append(b)

func _peka(i: int) -> void:
	pekad = i
	if i >= 0 and not ram.has_point(_pos(punkter[i][1])):
		mitt = punkter[i][1]
		_begransa()
	queue_redraw()

func _markera(i: int) -> void:
	Ljud.klick()
	var valt := knappar[i].button_pressed
	spel.hud.riktmarke = punkter[i] if valt else []
	if valt and not ram.has_point(_pos(punkter[i][1])):
		mitt = punkter[i][1]
		_begransa()
	_las_plats()

func _las_plats() -> void:
	if not spel.inne or not spel.forut.has("mall"): return
	var p: Vector3 = spel.varld.pos()
	var ort := Text.plats(spel.tabeller, p, spel.varld.region(), spel.varld.zon(), spel.forut.mall)
	adress.text = ort[0]
	uppgift.text = "" if spel.forut.mall >= 0 else "%s · %s\n%s" % [
		ort[1] if ort[1] != "" else ort[0], Text.t("kart_hojd", [roundi(p.y)]), ort[2]]
	var valt: Array = spel.hud.riktmarke
	_update_passage(p, valt)
	var beskrivning := Text.t("valj_marke")
	if not valt.is_empty():
		beskrivning = "%s · %d m" % [valt[0], roundi(_plats().distance_to(valt[1]))]
		if valt.size() >= 3: beskrivning += " · " + Text.t("kart_hojd", [roundi(valt[2])])
		if passage.size() > 2:
			beskrivning += "\n" + Text.t("chart_via", [Text.o_namn(spel.tabeller.atlas.oar, passage[1]), passage.size() - 1])
		elif not lower_quay.is_empty():
			beskrivning += "\n" + Text.t("chart_quay", [lower_quay[0]])
	mal.text = beskrivning
	queue_redraw()

# Use the chart's shoreline, including for a bearing at a worker's stall.
# Never snap a traveller down on the coast to an island overhead.
func _landing(islands: Array, point: Vector2, height: float) -> int:
	if height <= 125.0: return -1
	for i in islands.size():
		var island: Array = islands[i]
		if absf(height - island[2]) >= 12.0: continue
		var offset: Vector2 = point - island[1]
		if offset.length_squared() > island[3] * island[3]: continue
		if Geometry2D.is_point_in_polygon(offset, island[4].strand): return i
	return -1

# The six shafts and their works share the server's port order. Only
# recognise a public landmark or a mark within its local address radius.
func _approach(atlas: Dictionary, bearing: Array) -> Array:
	if blad != Blad.DJUP or spel.forut.mall >= 0 or bearing.size() < 3 or bearing[2] >= -340:
		return []
	var sites: Array = atlas.get("deep_sites", [])
	var lifts: Array = atlas.get("regional_lifts", [])
	for i in mini(sites.size(), lifts.size()):
		if sites[i][1].distance_squared_to(bearing[1]) < 65.0 * 65.0:
			return lifts[i]
	return []

func _update_passage(p: Vector3, bearing: Array) -> void:
	var pair := Vector2i(-1, -1)
	var atlas: Dictionary = spel.tabeller.atlas
	if blad == Blad.OAR and spel.forut.mall < 0 and bearing.size() >= 3:
		pair.x = _landing(atlas.oar, Vector2(p.x, p.z), p.y)
		pair.y = _landing(atlas.oar, bearing[1], bearing[2])
	var quay := _approach(atlas, bearing)
	if pair == endpoints and quay == lower_quay: return
	lower_quay = quay
	endpoints = pair
	passage.clear()
	if pair.x >= 0 and pair.y >= 0 and pair.x != pair.y:
		# Atlas indices are stable. The visible list is sorted by distance.
		if crossings.get_point_count() == 0:
			for i in atlas.oar.size():
				crossings.add_point(i, atlas.oar[i][1])
			for link in atlas.leder:
				crossings.connect_points(link[0], link[1], true)
		passage = crossings.get_id_path(pair.x, pair.y)
	fit_button.visible = not passage.is_empty() or not lower_quay.is_empty()
	if blad == Blad.OAR: _isle_key()

func fit_passage() -> void:
	if not lower_quay.is_empty():
		var bearing: Array = spel.hud.riktmarke
		if bearing.is_empty(): return
		var point: Vector2 = bearing[1]
		mitt = point.lerp(lower_quay[1], 0.5)
		bredd = point.distance_to(lower_quay[1]) * 1.4
		_begransa()
		return
	if passage.is_empty(): return
	var islands: Array = spel.tabeller.atlas.oar
	var bounds := Rect2(islands[passage[0]][1], Vector2.ZERO)
	for id in passage:
		var island: Array = islands[id]
		bounds = bounds.merge(Rect2(island[1], Vector2.ZERO).grow(island[3]))
	mitt = bounds.get_center()
	bredd = maxf(bounds.size.x, bounds.size.y) * 1.16
	_begransa()

func _isle_key() -> void:
	if not passage.is_empty():
		tecken.text = Text.t("chart_thread" if bredd <= 1000.0 else "chart_thread_far")
	else:
		tecken.text = Text.t("kart_galler" if bredd <= 1000.0 else "kart_led")

func _process(d: float) -> void:
	tid += d
	if tid >= 0.12:
		tid = 0.0
		_las_plats()

func _begransa() -> void:
	bredd = clampf(bredd, 80000. if blad == Blad.WORLD else 320., _span())
	var maxmitt: Vector2 = Vector2.ONE * (_span() - bredd) * 0.5
	mitt = mitt.clamp(-maxmitt, maxmitt)
	if blad == Blad.KUST and (coastal_details != (bredd <= 2400.0) or bank_details != (bredd <= 1200.0) or yard_details != (bredd <= 640.0)):
		yard_details = bredd <= 640.0
		bank_details = bredd <= 1200.0
		coastal_details = bredd <= 2400.0
		pekad = -1
		etiketter.clear()
		punkter.resize(3 * spel.tabeller.atlas.kust.size())
		if coastal_details:
			for stop: Array in spel.tabeller.atlas.chart_details:
				punkter.append([stop[0], stop[1], stop[2]])
		if bank_details:
			for bank: Array in spel.tabeller.atlas.banks:
				punkter.append([bank[0], bank[1], bank[2]])
		if yard_details:
			for yard: Dictionary in spel.tabeller.atlas.yards:
				var p: Vector3 = yard.site
				punkter.append([yard.name, Vector2(p.x,p.z), p.y])
		_bygg_lista()
	if blad == Blad.OAR:
		_isle_key()
	skala.text = Text.t("kart_km", [roundi(bredd/1000.)]) if blad == Blad.WORLD else Text.t("kart_bredd", [roundi(bredd)])
	queue_redraw()

func centrera() -> void:
	var har := Blad.KUST if _plats().length() > 1410.0 else Blad.HEM
	if spel.varld.pos().y > 125: har = Blad.OAR
	elif spel.varld.pos().y < -340: har = Blad.DJUP
	if _outside(_plats()): har = Blad.WORLD
	if blad != har: visa(har)
	bredd = minf(bredd, 900.0 if blad == Blad.OAR else 1600.0)
	mitt = _plats()
	_begransa()

func zooma(faktor: float, mus := Vector2.ZERO) -> void:
	var ny := clampf(bredd * faktor, 80000. if blad == Blad.WORLD else 320., _span())
	if ram.has_point(mus) and mus != Vector2.ZERO:
		mitt += (mus - ram.get_center()) * ((bredd - ny) / ram.size.x)
	elif ny < bredd and spel.hud.riktmarke in punkter:
		mitt = spel.hud.riktmarke[1]
	bredd = ny
	_begransa()

func _pos(p: Vector2) -> Vector2:
	return ram.get_center() + (p - mitt) * (ram.size.x / bredd)

func _traff(p: Vector2) -> int:
	if not ram.has_point(p): return -1
	for i in etiketter:
		if etiketter[i].has_point(p): return i
	var avstand := 15.0 * 15.0
	var vald := -1
	for i in punkter.size():
		var q := _pos(punkter[i][1])
		if not ram.has_point(q): continue
		if blad == Blad.KUST and i >= spel.tabeller.atlas.kust.size() and bredd > 2400 and i != pekad and punkter[i] != spel.hud.riktmarke: continue
		var d := q.distance_squared_to(p)
		if strander.has(q) and Geometry2D.is_point_in_polygon(p, strander[q]): return i
		if d < avstand:
			avstand = d
			vald = i
	return vald

func _get_tooltip(at_position: Vector2) -> String:
	var i := _traff(at_position)
	return knappar[i].tooltip_text if i >= 0 else ""

func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton:
		if e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			zooma(0.5 if e.button_index == MOUSE_BUTTON_WHEEL_UP else 2.0, e.position)
			accept_event()
		elif e.button_index == MOUSE_BUTTON_LEFT:
			if e.pressed:
				grepp = ram.has_point(e.position)
				dragit = 0.0
			elif grepp:
				grepp = false
				var i := _traff(e.position)
				if dragit < 5.0 and i >= 0:
					knappar[i].button_pressed = not knappar[i].button_pressed
					knappar[i].grab_focus()
					_markera(i)
			accept_event()
	elif e is InputEventMouseMotion:
		if grepp and e.button_mask & MOUSE_BUTTON_MASK_LEFT:
			dragit += e.relative.length()
			mitt -= e.relative * (bredd / maxf(1, ram.size.x))
			_begransa()
		else:
			mouse_default_cursor_shape = CURSOR_POINTING_HAND if _traff(e.position) >= 0 else CURSOR_ARROW

func _draw() -> void:
	if not spel.inne or not spel.forut.has("mall") or not bilder.has(_lager()): return
	var sida := minf(size.x, size.y)
	if sida < 20.0: return
	ram = Rect2((size - Vector2.ONE * sida) * 0.5, Vector2.ONE * sida)
	var bild: Texture2D = bilder[_lager()]
	var skala_px: Vector2 = bild.get_size() / _span()
	var utsnitt := Rect2(bild.get_size() * 0.5 + (mitt - Vector2.ONE * bredd * 0.5) * skala_px, bredd * skala_px)
	# Align terrain samples with pixel centres, including at high magnification.
	if blad != Blad.WORLD: utsnitt.position += Vector2(0.5, 0.5)
	draw_texture_rect_region(bild, ram, utsnitt)
	if blad == Blad.OAR: draw_rect(ram, Color("102b46cb"))
	# Two folds in the paper and a north mark with a bell weight.
	for andel in [0.333, 0.667]:
		var a := ram.position + Vector2(sida * andel, 0)
		var b := a + Vector2(0, sida)
		draw_line(a, b, Color(SVARTA, 0.16), 1.5)
		draw_line(a + Vector2.RIGHT, b + Vector2.RIGHT, Color(PAPPER, 0.17), 1.0)
	var norr := ram.position + Vector2(26, 34)
	draw_circle(norr, 13, Color(SVARTA, 0.8))
	draw_arc(norr, 13, 0, TAU, 28, GULD, 1, true)
	draw_colored_polygon(PackedVector2Array([norr + Vector2(0, -17), norr + Vector2(6, 3), norr, norr + Vector2(-6, 3)]), GULD)
	_diamant(norr + Vector2(0, 7), 3.5, PAPPER)
	upptaget = [Rect2(ram.position, Vector2(52, 50))]
	etiketter.clear()
	strander.clear()
	_namn(norr + Vector2(0, -21), "N", PAPPER, 13)
	var tb: Dictionary = spel.tabeller
	var v: Dictionary = spel.varldmer
	var hud = spel.hud
	if blad == Blad.HEM or blad == Blad.DJUP:
		_granser(tb)
	if blad == Blad.OAR:
		_rita_luftleder(tb.atlas)
	elif blad == Blad.KUST and coastal_details:
		_watercourses(tb.atlas)
	elif blad == Blad.HEM and v.has("vackta"):
		for i in v.vindpelare.size():
			var q := _pos(tb.vindpelare[i])
			if not ram.grow(-12.0).has_point(q): continue
			var a = v.vindpelare[i].agare
			upptaget.append(Rect2(q - Vector2.ONE * 7, Vector2.ONE * 14))
			if a != null and a == v.overmakt: draw_arc(q, 11, 0, TAU, 24, GULD, 2, true)
			draw_colored_polygon(PackedVector2Array([q + Vector2(0, -8), q + Vector2(6, 5), q + Vector2(-6, 5)]), hud.FOLK[int(a)] if a != null else PAPPER)
	if blad in [Blad.HEM, Blad.KUST]:
		for b in v.get("baser", []):
			var q := _pos(Vector2(b[2][0], b[2][1]))
			if ram.grow(-4.0).has_point(q):
				draw_circle(q, 4, Color("ffb070") if b[3] != null else Color("c8a878"))
	# Reserve room for the selected destination and the focused label first.
	var valt := punkter.find(spel.hud.riktmarke)
	var namn: Array[int] = []
	for i in punkter.size():
		var q := _pos(punkter[i][1])
		if not ram.grow(-4).has_point(q): continue
		var viktig := i == valt or i == pekad
		if blad == Blad.KUST and i >= tb.atlas.kust.size() and bredd > 2400 and not viktig: continue
		if blad == Blad.OAR and bredd > 1000. and i >= namngivna and not viktig: continue
		if blad == Blad.HEM and i >= 2 and (i - 2) % 3 == 2:
			var land := (i - 2) / 3
			var vaken: bool = v.has("vackta") and v.vackta[land]
			draw_circle(q, 9, SVARTA)
			draw_circle(q, 7, GRON if vaken else hud.FOLK[land])
			if vaken: draw_circle(q, 3.5, SVARTA)
		elif blad == Blad.HEM and i >= 2 and (i - 2) % 3 == 1:
			draw_rect(Rect2(q - Vector2(5, 5), Vector2(10, 10)), SVARTA)
			draw_rect(Rect2(q - Vector2(3, 3), Vector2(6, 6)), GULD)
		elif not strander.has(q):
			_diamant(q, 7, SVARTA)
			_diamant(q, 4.5, GULD if blad == Blad.OAR or i == 0 else PAPPER)
		if punkter[i] == lower_quay:
			draw_arc(q, 12, 0, TAU, 28, GRON, 2, true)
		if i == pekad: draw_arc(q, 10, 0, TAU, 32, GRON, 2, true)
		upptaget.append(Rect2(q - Vector2.ONE * 8, Vector2.ONE * 16))
		if viktig: namn.push_front(i)
		else: namn.append(i)
	var har := _pos(_plats())
	if spel.forut.mall < 0:
		upptaget.append(Rect2(har - Vector2.ONE * 11, Vector2.ONE * 22))
	for i in namn:
		var q := _pos(punkter[i][1])
		var viktig := i == valt or i == pekad
		_etikett(q, i, viktig)
	if not hud.riktmarke.is_empty():
		var m := _pos(hud.riktmarke[1])
		if ram.grow(-13).has_point(m):
			var radie := 8.0 if blad == Blad.DJUP and bredd <= 480.0 else 13.0
			draw_arc(m, radie, 0, TAU, 36, SVARTA, 4.5, true)
			draw_arc(m, radie, 0, TAU, 36, GULD, 2, true)
		else:
			var kant := ram.grow(-11)
			var rikt := m - kant.get_center()
			var spets := kant.get_center() + rikt * (kant.size.x * 0.5 / maxf(absf(rikt.x), absf(rikt.y)))
			_diamant(spets, 9.0, SVARTA)
			_diamant(spets, 6.0, GULD)
	if spel.forut.mall < 0:
		var yta := ram.grow(-14)
		var q := har.clamp(yta.position, yta.end)
		var f := Vector2(sin(spel.yaw), cos(spel.yaw)) if q == har else (har - q).normalized()
		var t := Vector2(-f.y, f.x)
		draw_colored_polygon(PackedVector2Array([q + f * 13, q - f * 6 + t * 7, q - f * 6 - t * 7]), SVARTA)
		draw_colored_polygon(PackedVector2Array([q + f * 10, q - f * 4 + t * 5, q - f * 4 - t * 5]), Color.WHITE)
	draw_rect(ram.grow(-1), GULD, false, 1.5)
	draw_rect(ram.grow(-4), Color(PAPPER, 0.45), false, 1.0)

# Sheltered villages overlap The Common. Omit the war boundary inside them.
func _granser(tb: Dictionary) -> void:
	var a: Dictionary = tb.atlas
	var skala_px := ram.size.x / bredd
	var inre := ram.grow(-4)
	var fred := PackedVector2Array()
	var krig := PackedVector2Array()
	var skydd := [[tb.la, a.lafred]]
	for by in tb.byar: skydd.append([by, a.byfred])
	if blad == Blad.DJUP:
		skydd = [[punkter[0][1], a.ficka]]
		for lift in a.get("regional_lifts", []):
			skydd.append([lift[1], a.ficka])
	else:
		for i in range(0, 96, 2):
			var mittlinje := Vector2.RIGHT.rotated(TAU * (i + 0.5) / 96.0) * float(a.krig)
			if skydd.any(func(ort): return mittlinje.distance_squared_to(ort[0]) < ort[1] * ort[1]): continue
			var p := _pos(mittlinje.rotated(-TAU / 192.0))
			var q := _pos(mittlinje.rotated(TAU / 192.0))
			if inre.has_point(p) and inre.has_point(q): krig.append(p); krig.append(q)
	for ort in skydd:
		var c := _pos(ort[0])
		var r := float(ort[1]) * skala_px
		if not inre.grow(r).has_point(c): continue
		var p := c + Vector2.RIGHT * r
		for i in range(1, 81):
			var q := c + Vector2.RIGHT.rotated(TAU * i / 80.0) * r
			if inre.has_point(p) and inre.has_point(q): fred.append(p); fred.append(q)
			p = q
	if not fred.is_empty():
		draw_multiline(fred, Color(SVARTA, 0.7), 3.2)
		draw_multiline(fred, GRON, 1.5, true)
	if not krig.is_empty():
		draw_multiline(krig, SVARTA, 3.8)
		draw_multiline(krig, Color("ffa380"), 1.8, true)

func _rita_luftleder(a: Dictionary) -> void:
	var stygn := PackedVector2Array()
	for led in a.leder:
		var start := _pos(a.oar[led[0]][1])
		var slut := _pos(a.oar[led[1]][1])
		if not ram.has_point(start) and not ram.has_point(slut): continue
		var langd := start.distance_to(slut)
		if langd > 0.0:
			# Keep route stitches inside the chart.
			var rikt := (slut - start) / langd
			for i in range(0, ceili(langd), 8):
				var q := start + rikt * i
				if ram.grow(-4).has_point(q):
					stygn.append(q)
					stygn.append(q + rikt * minf(4, langd - i))
	if not stygn.is_empty(): draw_multiline(stygn, Color(GULD, 0.8), 1.3, true)
	if not passage.is_empty():
		# Draw below the banks and lift symbols. Clip even when both ends
		# of a long crossing are beyond the edges of a zoomed-in chart.
		var thread := PackedVector2Array()
		for i in passage: thread.append(_pos(a.oar[i][1]))
		var paper := ram.grow(-5)
		var border := PackedVector2Array([paper.position, Vector2(paper.end.x, paper.position.y),
			paper.end, Vector2(paper.position.x, paper.end.y)])
		for segment in Geometry2D.intersect_polyline_with_polygon(thread, border):
			draw_polyline(segment, SVARTA, 5.0, true)
			draw_polyline(segment, Color("ffac60"), 2.5, true)
	var px := ram.size.x / bredd
	for o in a.oar:
		var q := _pos(o[1])
		if not ram.grow(-4).has_point(q): continue
		var r := maxf(o[3] * px, 2.0)
		if r < 5.0 or o.size() < 5 or not ram.grow(-r - 3.0).has_point(q):
			draw_circle(q, minf(r, 4.0), GRON, true, -1.0, true)
			continue
		var kort: Dictionary = o[4]
		var form: PackedVector2Array = Transform2D(0.0, Vector2.ONE * px, 0.0, q) * kort.strand
		strander[q] = form
		draw_polygon(form, kort.ton)
		form.append(form[0])
		draw_polyline(form, SVARTA, 3.5, true)
		draw_polyline(form, GULD, 1.15, true)
		if bredd > 1000.0: continue
		for brunn in kort.galler:
			var p := _pos(brunn)
			upptaget.append(Rect2(p - Vector2.ONE * 5, Vector2.ONE * 10))
			var pil := PackedVector2Array([p + Vector2(-4, 2), p + Vector2(0, -3), p + Vector2(4, 2)])
			draw_polyline(pil, SVARTA, 4.5, true)
			draw_polyline(pil, GRON, 2, true)

func _diamant(p: Vector2, r: float, f: Color) -> void:
	draw_colored_polygon(PackedVector2Array([p + Vector2.UP*r, p + Vector2.RIGHT*r, p + Vector2.DOWN*r, p + Vector2.LEFT*r]), f)

func _etikett(q: Vector2, i: int, viktig: bool) -> void:
	var t: String = punkter[i][0]
	var n := roundi((16 if viktig else 14) * clampf(Val.v.textstorlek, 1.0, 1.28))
	var font: Font = spel.hud.titel
	var m := font.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, n) + Vector2(5, 2)
	var yta := ram.grow(-6.0)
	var rikt := 1.0 if q.x < ram.get_center().x else -1.0
	var avstand := m / 2.0 + Vector2.ONE * 12.0
	var val: Array[Vector2] = []
	var helt: bool = blad == Blad.HEM and bredd == BREDD[blad] and i < HEMTEXT.size()
	var sal := blad == Blad.HEM and i >= 2 and (i - 2) % 3 == 1
	if helt: val.append(ram.position + ram.size * HEMTEXT[i])
	for d in [Vector2(0,-1), Vector2(0,1), Vector2(rikt,0), Vector2(-rikt,0), Vector2(rikt,1), Vector2(-rikt,-1), Vector2(rikt,-1), Vector2(-rikt,1)]:
		val.append(q + d * avstand)
	for punkt in val:
		var mittpunkt := punkt.clamp(yta.position + m * 0.5, yta.end - m * 0.5)
		var ruta := Rect2(mittpunkt - m / 2.0, m)
		var krock := false
		for upptagen in upptaget:
			if ruta.intersects(upptagen):
				krock = true
				break
		if krock: continue
		var kant := q.clamp(ruta.position, ruta.end)
		if helt and q.distance_to(kant) > 14.0:
			var start := q + q.direction_to(kant) * 7.0
			draw_line(start, kant, Color(SVARTA, 0.74), 3.2, true)
			draw_line(start, kant, GULD if sal else PAPPER, 1.2, true)
		_namn(mittpunkt, t, GULD if viktig or sal else PAPPER, n)
		upptaget.append(ruta)
		etiketter[i] = ruta
		return

func _namn(p: Vector2, t: String, f: Color, n: int) -> void:
	var font: Font = spel.hud.titel
	var w := font.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, n).x
	var bas := Vector2(roundf(p.x - w / 2), roundf(p.y + (font.get_ascent(n) - font.get_descent(n)) / 2))
	draw_string_outline(font, bas, t, HORIZONTAL_ALIGNMENT_LEFT, -1, n, 5, Color(SVARTA, 0.92))
	draw_string(font, bas, t, HORIZONTAL_ALIGNMENT_LEFT, -1, n, f)

# Downstream chevrons and the public footbridges use the actual river course.
func _watercourses(atlas: Dictionary) -> void:
	var window := ram.grow(-5)
	for nodes: Array in atlas.streams:
		for j in range(1, nodes.size()):
			var a := _pos(nodes[j-1])
			var b := _pos(nodes[j])
			if not window.has_point(a) and not window.has_point(b): continue
			var u := a.clamp(window.position, window.end)
			var v := b.clamp(window.position, window.end)
			draw_line(u, v, Color("226779"), 3.8, true)
			draw_line(u, v, Color("82dacf"), 1.8, true)
			var mid := a.lerp(b, 0.5)
			if j % 4 == 2 and window.grow(-7).has_point(mid) and a.distance_to(b)>8.0:
				var d := a.direction_to(b)
				for side: int in [-1, 1]:
					draw_line(mid + d*2, mid - d*3 + d.orthogonal()*side*3, PAPPER, 1.6, true)
	for row: Array in atlas.crossings:
		var at := _pos(Vector2(row[1].x,row[1].z))
		if window.grow(-7).has_point(at):
			var end: Vector2 = row[2]*6
			draw_line(at-end,at+end,SVARTA,5,true)
			draw_line(at-end,at+end,GULD,2.4,true)
