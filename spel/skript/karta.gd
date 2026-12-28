extends Control
## En ytkarta med de allmänna vägarna. Inga fynd eller okända föremål.
var spel: Node3D
var bild: Texture2D
var s := 1.0
var o := Vector2.ZERO
var uppgift: Label
var adress: Label
const GULD := Color("ffe6a9")
const BLACK := Color("0d1923")

func _process(_d: float) -> void:
	queue_redraw()

func _pos(p: Vector2) -> Vector2:
	return o + (p + Vector2(1500, 1500)) / 3000.0 * s

func _draw() -> void:
	if not spel.inne or not spel.forut.has("mall"): return
	var tb: Dictionary = spel.tabeller
	var v: Dictionary = spel.varldmer
	var sp := Text.sprak
	var hud = spel.hud
	var p: Vector3 = spel.varld.pos()
	var ort := Text.plats(tb, p, spel.varld.region(), spel.varld.zon(), spel.forut.mall)
	adress.text = ort[0]
	uppgift.text = "" if spel.forut.mall >= 0 else "%s · %s\n%s" % [
		ort[1] if ort[1] != "" else ort[0], Text.t("kart_hojd", [roundi(p.y)]), ort[2]]
	s = minf(size.x, size.y)
	o = (size - Vector2(s, s)) * 0.5
	draw_texture_rect(bild, Rect2(o, Vector2(s, s)), false)
	draw_rect(Rect2(o, Vector2(s, s)), Color("e4c087"), false, 1)
	if not v.has("vackta"): return
	for i in 4:
		var r: Dictionary = tb.regioner[i]
		var q := _pos(r.mitt)
		draw_circle(q, 9, BLACK)
		draw_circle(q, 7, Color("7fe8d8") if v.vackta[i] else hud.FOLK[i])
		if v.vackta[i]: draw_circle(q, 3.5, BLACK)
		_namn(q + Vector2(0, -14 if i != 0 else 28), r.namn[sp], 17, hud.FOLK[i].lightened(0.5))
		var by := _pos(tb.byar[i])
		_diamant(by, 7, BLACK)
		_diamant(by, 5, Color.WHITE)
		var justering: Vector2 = [Vector2(43, 16), Vector2(-32, 24), Vector2(8, 24), Vector2(40, 22)][i]
		_namn(by + justering, Text.BYAR[i], 13, Color.WHITE)
		var d := _pos(tb.dungeons[i])
		draw_rect(Rect2(d - Vector2(5, 5), Vector2(10, 10)), BLACK)
		draw_rect(Rect2(d - Vector2(3, 3), Vector2(6, 6)), GULD)
		# Sätt långa namn i fria marginaler runt landmassan.
		var kant: Vector2 = [Vector2(0.225, 0.845), Vector2(0.205, 0.245),
				Vector2(0.78, 0.18), Vector2(0.82, 0.75)][i]
		var mal := o + kant * s
		draw_line(d, mal + Vector2(0, -4), Color(GULD, 0.8), 1.5, true)
		_namn(mal, tb.mallar[i].namn[sp], 14, GULD)
	var leth := _pos(tb.la)
	_diamant(leth, 6, BLACK)
	_diamant(leth, 4, GULD)
	_namn(leth + Vector2(21, 5), Text.MARKNAD, 16, GULD)
	_namn(_pos(Vector2.ZERO) + Vector2(0, 4), Text.PASSAGE, 13, Color("e7dbff"))
	_namn(o + Vector2(s / 2, 20), "N", 16, Color.WHITE)
	for i in v.vindpelare.size():
		var a = v.vindpelare[i].agare
		var q := _pos(tb.vindpelare[i])
		if a != null and a == v.overmakt:
			draw_arc(q, 11, 0, TAU, 24, GULD, 2, true)
		draw_colored_polygon(PackedVector2Array([q + Vector2(0, -8), q + Vector2(6, 5), q + Vector2(-6, 5)]), hud.FOLK[int(a)] if a != null else Color("dde1ed"))
	for b in v.baser:
		draw_circle(_pos(Vector2(b[2][0], b[2][1])), 4, Color("ffb070") if b[3] != null else Color("c8a878"))
	if not hud.riktmarke.is_empty():
		var m := _pos(hud.riktmarke[1])
		draw_arc(m, 13, 0, TAU, 36, BLACK, 4.5, true)
		draw_arc(m, 13, 0, TAU, 36, GULD, 2, true)
	if spel.forut.mall < 0:
		var q := _pos(Vector2(p.x, p.z))
		var a: float = spel.yaw
		var f := Vector2(sin(a), cos(a))
		var t := Vector2(-f.y, f.x)
		draw_colored_polygon(PackedVector2Array([q + f * 13, q - f * 6 + t * 7, q - f * 6 - t * 7]), BLACK)
		draw_colored_polygon(PackedVector2Array([q + f * 10, q - f * 4 + t * 5, q - f * 4 - t * 5]), Color.WHITE)

func _diamant(p: Vector2, r: float, f: Color) -> void:
	draw_colored_polygon(PackedVector2Array([p + Vector2.UP*r, p + Vector2.RIGHT*r, p + Vector2.DOWN*r, p + Vector2.LEFT*r]), f)

func _namn(p: Vector2, t: String, n: int, f: Color) -> void:
	var font: Font = spel.hud.titel
	var grad := roundi(n * clampf(Val.v.textstorlek, 1.0, 1.28))
	var w := font.get_string_size(t, 0, -1, grad).x
	var bas := Vector2(clampf(p.x - w / 2, o.x + 5, o.x + s - w - 5), p.y)
	draw_string_outline(font, bas, t, 0, -1, grad, 5, Color(BLACK, 0.9))
	draw_string(font, bas, t, 0, -1, grad, f)
