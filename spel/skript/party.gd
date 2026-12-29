extends RefCounted
## Party membership owns the rows. Nearby nameplates only supply readings.
const INK := Color("111a20")
const BRASS := Color("e2b566")
const IVORY := Color("f7f0df")
const INTER := preload("res://typsnitt/Inter-Medium.otf")

var _members := []
var _self_id := -1
var _width := 0.0
var _size := 0
var rows := {}
var readings := {}
var height := 0.0

func _label(full: String, limit: float) -> String:
	# Keep both ends of a long name so that similar family names remain distinct.
	if INTER.get_string_size(full, HORIZONTAL_ALIGNMENT_LEFT, -1, _size).x <= limit: return full
	for length in range(full.length() - 2, 1, -1):
		var short := full.left(ceili(length * 0.5)) + "…" + full.right(floori(length * 0.5))
		if INTER.get_string_size(short, HORIZONTAL_ALIGNMENT_LEFT, -1, _size).x <= limit: return short
	return "…"

func _layout(members: Array, self_id: int, width: float, font_size: int) -> void:
	_members = members.duplicate(true)
	_self_id = self_id
	_width = width
	_size = font_size
	rows.clear()
	for member in members:
		var id := int(member[0])
		if id != self_id: rows[id] = {"name": str(member[1])}
	var count := rows.size()
	var columns := 2 if count > 8 else 1
	var lines := ceili(float(count) / columns)
	var advance := ceilf(INTER.get_height(_size)) + 5.0
	var cell := floorf((width * 0.34 - 24.0) / columns)
	height = lines * advance
	var index := 0
	var by_label := {}
	for row in rows.values():
		var column := floori(float(index) / lines)
		row.box = Rect2(24 + column * cell, (index % lines) * advance, cell, advance)
		row.label = _label(row.name, cell - 30.0)
		if not by_label.has(row.label): by_label[row.label] = []
		by_label[row.label].append(row)
		index += 1
	# Keep the initial and the first differing letters of similar names.
	for matches in by_label.values():
		if matches.size() < 2: continue
		var prefix: String = matches[0].name
		for row in matches:
			while not row.name.begins_with(prefix): prefix = prefix.left(-1)
		for row in matches:
			row.label = _label(prefix.left(1) + "…" + row.name.substr(maxi(1, prefix.length() - 1)), cell - 30.0)
	# If two abbreviations still coincide, include the latter player's row.
	var used := {}
	index = 0
	for row in rows.values():
		index += 1
		if used.has(row.label):
			var suffix := " #%d" % index
			var reserve := INTER.get_string_size(suffix, HORIZONTAL_ALIGNMENT_LEFT, -1, _size).x
			row.label = _label(row.name, cell - 30.0 - reserve) + suffix
		used[row.label] = true

func update(members: Array, self_id: int, plates: Array, width: float, font_size: int) -> void:
	if _self_id != self_id or _width != width or _size != font_size or _members != members:
		_layout(members, self_id, width, font_size)
	# skyltar omits distant, crowded-out and fallen actors. A missing sample
	# cannot tell us which of these happened. Never retain the previous fill.
	readings.clear()
	if rows.is_empty(): return
	for plate in plates:
		if plate.grupp and not plate.fiende and rows.has(plate.id) and plate.hp > 0.0:
			readings[plate.id] = minf(1.0, plate.hp)

func paint(canvas: Control, top: float, high_contrast: bool) -> void:
	var blue := Color("9cc8ff") if not high_contrast else Color("64b5ff")
	var amber := Color("ff9879") if not high_contrast else Color("ffb000")
	for id in rows:
		var row: Dictionary = rows[id]
		var at: Vector2 = row.box.position + Vector2(0, top)
		var hp: float = readings.get(id, -1.0)
		var low := hp >= 0.0 and hp <= 0.3
		var colour := amber if low else blue
		var glass := Rect2(at + Vector2(3, 3), Vector2(7, _size))
		if hp < 0.0:
			var centre := glass.get_center()
			canvas.draw_line(centre - Vector2(5, 0), centre + Vector2(5, 0), INK, 5)
			canvas.draw_line(centre - Vector2(4, 0), centre + Vector2(4, 0), IVORY, 2)
		else:
			canvas.draw_rect(glass.grow(2), INK)
			canvas.draw_rect(glass.grow(1), BRASS, false, 1)
			var fill := maxf(1, roundf(glass.size.y * hp))
			canvas.draw_rect(Rect2(glass.position.x, glass.end.y - fill, glass.size.x, fill), colour)
			if low:
				# A pennant marks low health even with colour or motion cues off.
				var tip := glass.position + Vector2(0, 3)
				canvas.draw_colored_polygon(PackedVector2Array([tip, tip + Vector2(-10, -4), tip + Vector2(-10, 4)]), IVORY)
		var baseline := at + Vector2(18, INTER.get_ascent(_size))
		canvas.draw_string_outline(INTER, baseline, row.label, HORIZONTAL_ALIGNMENT_LEFT, -1, _size, 4, INK)
		canvas.draw_string(INTER, baseline, row.label, HORIZONTAL_ALIGNMENT_LEFT, -1, _size, IVORY if low else blue)
