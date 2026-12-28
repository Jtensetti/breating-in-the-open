extends Control
## Label sockets in two rails. Sort by projection to keep nearby grips legible.

var camera: Camera3D
var sockets: Array[Node3D] = []
var sidebar := 0.0


func _ready() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE


func _draw() -> void:
	if not camera:
		return
	var rails := [[], []]
	for socket in sockets:
		var point := camera.unproject_position(socket.global_position)
		if point.x < sidebar or point.x > size.x or point.y < 0 or point.y > size.y:
			continue
		var side := 0 if point.x < (sidebar + size.x) * 0.5 else 1
		rails[side].append({"point": point, "label": String(socket.name)})
	for side in 2:
		var labels: Array = rails[side]
		labels.sort_custom(func(a, b): return a.point.y < b.point.y)
		var prev := 115.0
		for i in labels.size():
			var entry: Dictionary = labels[i]
			var point: Vector2 = entry.point
			var y := clampf(point.y, prev, size.y - 115 - (labels.size() - i - 1) * 36)
			var box := Rect2(sidebar + 28 if side == 0 else size.x - 143, y - 14, 115, 28)
			prev = y + 36
			var end := Vector2(box.end.x if side == 0 else box.position.x, y)
			draw_line(point, end, Color("173a3e"), 3, true)
			draw_line(point, end, Color("ffcb6f"), 1.3, true)
			draw_rect(box, Color("163235"))
			draw_string(ThemeDB.fallback_font, box.position + Vector2(0, 19), entry.label,
				HORIZONTAL_ALIGNMENT_CENTER, 115, 14, Color("fff3d6"))
			draw_circle(point, 7.5, Color("163235"), true, -1, true)
			draw_circle(point, 5, Color("ffce66"), true, -1, true)
			draw_circle(point, 2, Color("163235"), true, -1, true)
