extends Control
## Världskartan. Hemligheter står inte här.
var spel: Node3D
var bild: Texture2D
func _process(_d: float) -> void: queue_redraw()
func _draw() -> void:
	var s := minf(size.x, size.y); var o := Vector2((size.x - s) / 2, 0)
	var hud = spel.hud
	draw_texture_rect(bild, Rect2(o, Vector2(s, s)), false)
	draw_rect(Rect2(o, Vector2(s, s)), Color(0.9, 0.85, 0.7, 0.6), false, 2)
	var pos := func(p: Vector2) -> Vector2: return o + (p + Vector2(1500, 1500)) / 3000.0 * s
	var tb: Dictionary = spel.tabeller; var v: Dictionary = spel.varldmer; var sp := Text.sprak
	for i in 4:
		var r: Dictionary = tb.regioner[i]
		var q: Vector2 = pos.call(r.mitt)
		draw_circle(q, 9, Color(0.05, 0.07, 0.1)); draw_circle(q, 7, Color("7fe8d8") if v.vackta[i] else hud.FOLK[i])
		_namn(q + Vector2(0, -14), r.namn[sp], 17, hud.FOLK[i].lightened(0.5), true)
		_namn(pos.call(tb.byar[i]) + Vector2(0, 5), "⌂", 22, Color.WHITE, false)
		var d: Vector2 = pos.call(tb.dungeons[i])
		draw_rect(Rect2(d - Vector2(5, 5), Vector2(10, 10)), Color(0.05, 0.07, 0.1)); draw_rect(Rect2(d - Vector2(3, 3), Vector2(6, 6)), Color("ffd36b"))
		_namn(d + Vector2(0, 18), tb.mallar[i].namn[sp], 11, Color("ffe9a8"), false)
	_namn(pos.call(tb.la), Text.t("la"), 15, Color("ffe9a8"), true)
	_namn(o + Vector2(s / 2, s / 2 + 5), Text.t("gapet"), 13, Color("b8b0e0"), true)
	for i in v.vindpelare.size():
		var a = v.vindpelare[i].agare
		var q: Vector2 = pos.call(tb.vindpelare[i])
		draw_colored_polygon(PackedVector2Array([q + Vector2(0, -8), q + Vector2(6, 5), q + Vector2(-6, 5)]), hud.FOLK[int(a)] if a != null else Color(0.8, 0.8, 0.85))
	for b in v.baser: draw_circle(pos.call(Vector2(b[2][0], b[2][1])), 4, Color("ffb070") if b[3] != null else Color("c8a878"))
	var p: Vector3 = spel.varld.pos()
	if spel.forut.mall < 0:
		var q: Vector2 = pos.call(Vector2(p.x, p.z)); var a: float = spel.yaw
		var f := Vector2(sin(a), cos(a)); var t := Vector2(-f.y, f.x)
		draw_colored_polygon(PackedVector2Array([q + f * 13, q - f * 6 + t * 7, q - f * 6 - t * 7]), Color(0.05, 0.05, 0.08)); draw_colored_polygon(PackedVector2Array([q + f * 10, q - f * 4 + t * 5, q - f * 4 - t * 5]), Color.WHITE)
func _namn(p: Vector2, t: String, n: int, f: Color, titel: bool) -> void:
	var font: Font = spel.hud.titel if titel else spel.hud.inter
	var w := font.get_string_size(t, 0, -1, n).x
	draw_string_outline(font, p - Vector2(w / 2, 0), t, 0, -1, n, 5, Color(0.05, 0.06, 0.1, 0.8)); draw_string(font, p - Vector2(w / 2, 0), t, 0, -1, n, f)
