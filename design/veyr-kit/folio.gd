extends Control
## Canvas-space index and controls. All actions also have keyboard shortcuts.

signal command(key: String, number: int)

const SIDE := 302.0
const START := 165.0
const ROW := 41.0
const FOOT := 119.0
const INK := Color("123638")
const DEEP := Color("0d2b30")
const GOLD := Color("f5c46e")
const PAPER := Color("fff3d6")
const FADE := Color("abc8c0")
const GROUPS := ["Folk", "Djur", "Föremål"]
const HINTS := {
	"tab": "Byt samling  ·  1, 2, 3",
	"prev": "Föregående modell  ·  Q eller ↑",
	"next": "Nästa modell  ·  E eller ↓",
	"motion": "Växla mellan vilorörelse och grundform  ·  Mellanslag",
	"pins": "Visa fästpunkter  ·  F",
	"minus": "Zooma ut  ·  −", "plus": "Zooma in  ·  +",
	"reset": "Återställ kameran  ·  R",
	"hide": "Dölj eller visa arkivet  ·  H"
}

var title := SystemFont.new()
var font := ThemeDB.fallback_font
var sections: Array = []
var group := -1
var chosen := -1
var first := 0
var measure := Vector3.ZERO
var triangles := 0
var pin_count := 0
var motion := true
var pins := false
var units := 0.0
var trouble := ""
var hot := {}
var hovered := ""
var pressed := ""


func _ready() -> void:
	title.font_names = PackedStringArray(["Georgia", "Palatino Linotype", "DejaVu Serif", "Noto Serif", "Liberation Serif"])
	mouse_exited.connect(func(): hovered = ""; queue_redraw())
	resized.connect(_reveal)


func _rows() -> int:
	return maxi(1, floori((size.y - START - FOOT) / ROW))


func _reveal() -> void:
	if group >= 0:
		first = clampi(first, chosen - _rows() + 1, chosen)
		first = clampi(first, 0, maxi(0, sections[group].size() - _rows()))
	queue_redraw()


func select(section: int, index: int, bounds: Vector3, count: int, sockets: int, error: String) -> void:
	if section != group:
		first = 0
	group = section
	chosen = index
	measure = bounds
	triangles = count
	pin_count = sockets
	trouble = error
	_reveal()


func _hit(point: Vector2) -> String:
	for key: String in hot:
		if hot[key].has_point(point):
			return key
	return ""


func _has_point(point: Vector2) -> bool:
	return point.x < SIDE or _hit(point) != ""


func _get_tooltip(at_position: Vector2) -> String:
	var key := _hit(at_position)
	if key.begins_with("pick"):
		return sections[group][key.get_slice(".", 1).to_int()].get_file()
	return HINTS.get(key.get_slice(".", 0), "")


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion:
		var under := _hit(event.position)
		if hovered != under:
			hovered = under
			mouse_default_cursor_shape = CURSOR_POINTING_HAND if hovered else CURSOR_ARROW
			queue_redraw()
	elif event is InputEventMouseButton and group >= 0:
		var btn: int = event.button_index
		if btn == MOUSE_BUTTON_LEFT:
			var key := _hit(event.position)
			if event.pressed:
				pressed = key
			elif pressed != "" and pressed == key:
				command.emit(pressed.get_slice(".", 0), pressed.get_slice(".", 1).to_int())
				pressed = ""
			queue_redraw()
		elif event.pressed and event.position.x < SIDE:
			if btn == MOUSE_BUTTON_WHEEL_UP or btn == MOUSE_BUTTON_WHEEL_DOWN:
				first = clampi(first + (2 if btn == MOUSE_BUTTON_WHEEL_DOWN else -2),
					0, maxi(0, sections[group].size() - _rows()))
				queue_redraw()


func _text(content: String, x: float, y: float, pt: int, tint: Color, span := 0.0,
		center := false, serif := false) -> void:
	var face: Font = title if serif else font
	var align := HORIZONTAL_ALIGNMENT_CENTER if center else HORIZONTAL_ALIGNMENT_LEFT
	while span > 0 and pt > 11 and face.get_string_size(content, align, -1, pt).x > span:
		pt -= 1
	var baseline := 0.5 * (face.get_ascent(pt) - face.get_descent(pt))
	draw_string(face, Vector2(x, y + baseline).round(), content, align, span if span > 0 else -1, pt, tint)


func _line(a: Vector2, b: Vector2, color: Color, width := 1.0) -> void:
	draw_line(a, b, color, width, true)


func _diamond(center: Vector2, radius: float, color: Color) -> void:
	draw_colored_polygon(PackedVector2Array([center + Vector2.UP * radius,
		center + Vector2.RIGHT * radius, center + Vector2.DOWN * radius, center + Vector2.LEFT * radius]), color)


func _crest(p: Vector2) -> void:
	for side in [-1, 1]:
		var points := PackedVector2Array([p + Vector2(18 * side, -18), p + Vector2(14 * side, -1),
				p + Vector2(6 * side, 6), p + Vector2(0, 9), p + Vector2(0, 20)])
		draw_polyline(points, GOLD, 2.5, true)
		_diamond(points[0], 3.2, GOLD)
	_line(p + Vector2(0, -23), p + Vector2(0, -6), GOLD, 1.5)
	_diamond(p + Vector2(0, -5), 6, GOLD)
	_diamond(p + Vector2(0, 20), 3.2, GOLD)


func _index() -> void:
	draw_rect(Rect2(0, 0, SIDE, size.y), INK)
	draw_rect(Rect2(0, 0, SIDE, 104), DEEP)
	draw_rect(Rect2(SIDE - 3, 0, 3, size.y), Color("cda561"))
	_crest(Vector2(51, 52))
	_text("V E Y R", 94, 41, 31, PAPER, 171, false, true)
	_text("M O D E L L A R K I V     /     1.5.1", 94, 73, 11, GOLD, 182)
	for i in GROUPS.size():
		var box := Rect2(14 + i * 91, 108, 91, 44)
		var key := "tab.%d" % i
		var active: bool = not sections[i].is_empty()
		if active:
			hot[key] = box
		var color := GOLD if i == group else (PAPER if key == hovered else FADE)
		_text(GROUPS[i], box.position.x, 130, 16, color if active else Color("66928b"), 91, true)
		if i == group:
			draw_rect(Rect2(box.position.x + 12, 151, 67, 2), GOLD)
	if group < 0:
		return
	var entries: Array = sections[group]
	for row in mini(_rows(), entries.size() - first):
		var i := row + first
		var y := START + (row + 0.5) * ROW
		var key := "pick.%d" % i
		var box := Rect2(14, y - 19, SIDE - 32, 38)
		hot[key] = box
		var selected := i == chosen
		if selected or hovered == key:
			draw_rect(box, GOLD if selected else Color("285353"))
		_text("%02d" % (i + 1), 29, y, 13, INK if selected else FADE)
		_text(_display(entries[i]), 64, y, 16, DEEP if selected else PAPER, 186)
		if selected:
			_diamond(Vector2(SIDE - 38, y), 5, INK)
	if entries.size() > _rows():
		var scale_y := ROW * _rows() / entries.size()
		draw_rect(Rect2(SIDE - 12, START, 2, ROW * _rows()), Color("365a5c"))
		draw_rect(Rect2(SIDE - 12, START + first * scale_y, 2, _rows() * scale_y), GOLD)
	var top := size.y - FOOT
	draw_rect(Rect2(0, top, SIDE - 3, FOOT), DEEP)
	_text("M Å T T   I   V I L A", 26, top + 23, 12, GOLD)
	_text("%d  △" % triangles, 184, top + 23, 13, FADE, 102, true)
	for i in 3:
		var x := 10.0 + i * 93
		_text(["Bredd", "Höjd", "Djup"][i], x, top + 57, 14, FADE, 93, true)
		_text(("%.2f m" % measure[i]).replace(".", ","), x, top + 85, 17, PAPER, 93, true)


func _display(path: String) -> String:
	var base := path.get_file().get_basename()
	return base.capitalize() if group != 1 else base


func _button(key: String, at: Vector2, w: float, label: String, active := false, enabled := true) -> void:
	var rect := Rect2(at, Vector2(w, 42))
	if enabled:
		hot[key] = rect
	var hover := enabled and hovered == key
	var fill := (Color("ffdc91") if hover else GOLD) if active else (Color("265354") if hover else INK)
	draw_rect(rect, fill if enabled else Color("536867"))
	if label == "":
		var x := -6.0 if key == "prev" else 6.0
		var c := rect.get_center()
		draw_polyline(PackedVector2Array([c + Vector2(-x, -9), c + Vector2(x, 0),
			c + Vector2(-x, 9)]), PAPER, 2.25, true)
	else:
		_text(label, at.x, at.y + 21, 16, INK if active else (PAPER if enabled else FADE), w, true)


func _draw() -> void:
	hot.clear()
	_index()
	var center := (size.x + SIDE) * 0.5
	if group == -1:
		_text("Hittade inga GLB-filer", SIDE, size.y * 0.5, 28, INK, size.x - SIDE, true)
		return
	var entries: Array = sections[group]
	var name_text := _display(entries[chosen])
	_text(name_text, center - 190, 48, 37, INK, 380, true, true)
	for offset in [-1, 1]:
		var start := Vector2(center + 50 * offset, 86)
		var end := Vector2(center + 137 * offset, 86)
		_line(start, end, Color("53756c"))
		_diamond(end, 3.2, INK)
	_text("%02d   /   %02d" % [chosen + 1, entries.size()], center - 48, 86, 13, INK, 96, true)
	_button("prev", Vector2(center - 237, 31), 42, "")
	_button("next", Vector2(center + 195, 31), 42, "")
	var y := size.y - 88
	_button("motion", Vector2(center - 264, y), 132,
		"Statisk" if group == 2 else ("Rörelse på" if motion else "Rörelse av"), motion and group != 2, group != 2)
	_button("pins", Vector2(center - 130, y), 109, "Fästen  %d" % pin_count, pins and pin_count > 0, pin_count > 0)
	_button("minus", Vector2(center - 19, y), 46, "−")
	_button("plus", Vector2(center + 29, y), 46, "+")
	_button("reset", Vector2(center + 77, y), 100, "Återställ")
	_button("hide", Vector2(center + 179, y), 85, "Dölj  H")
	_text("Dra för att rotera    ·    Dra med höger musknapp för att flytta    ·    Hjul för zoom    ·    H visar menyn",
		center - 340, y + 65, 14, INK, 680, true)
	if units > 0.0:
		# Reference length in the plane parallel to the screen.
		var step := pow(10, floorf(log(135.0 * units) / log(10)))
		for factor in [5, 2]:
			if step * factor / units <= 135:
				step *= factor
				break
		var start := Vector2(size.x - 104, y + 29)
		var length := step / units
		_line(start - Vector2(length * 0.5, 0), start + Vector2(length * 0.5, 0), INK, 2)
		for i in [-1, 0, 1]:
			var p := start + Vector2(i * length * 0.5, 0)
			_line(p, p + Vector2(0, -5 if i == 0 else -9), INK, 2)
		_text(("%s m" % str(step)).replace(".", ","), start.x - 80, start.y - 22, 14, INK, 160, true)
	if trouble != "":
		_text(trouble, SIDE + 18, size.y * 0.5, 22, INK, size.x - SIDE - 36, true)
