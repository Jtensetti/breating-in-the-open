extends Control
## Painted-paper backdrop. The gallery camera and the ground are real 3D.

var sky := GradientTexture2D.new()
var sidebar := 0.0


func _ready() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	var colors := Gradient.new()
	colors.offsets = PackedFloat32Array([0.0, 0.30, 0.57, 0.78, 1.0])
	colors.colors = PackedColorArray([
		Color("a9cfd3"), Color("d7e4d7"), Color("fae9c2"),
		Color("ecdbba"), Color("e5cfa8")])
	sky.gradient = colors
	sky.fill_to = Vector2(0, 1)
	sky.width = 2
	sky.height = 512


func _ridge(outline: Array, tint: Color, flip: bool) -> void:
	var shape := PackedVector2Array()
	for point: Vector2 in outline:
		var ratio := 1.0 - point.x if flip else point.x
		shape.append(Vector2(lerpf(sidebar, size.x, ratio), size.y * point.y))
	draw_colored_polygon(shape, tint)


func _draw() -> void:
	draw_texture_rect(sky, Rect2(Vector2.ZERO, size), false)
	var w := size.x - sidebar
	var h := size.y
	var sun := Vector2(sidebar + 0.8 * w, 0.30 * h)
	for i in range(6, 0, -1):
		draw_circle(sun, h * (0.079 + i * 0.016), Color("fff3c512"))
	draw_circle(sun, h * 0.079, Color("fff7d1eb"), true, -1, true)
	for bank in [false, true]:
		var shift := 0.054 if bank else 0.0
		_ridge([Vector2(0, 0.38 + shift), Vector2(0.06, 0.41 + shift),
			Vector2(0.088, 0.45 + shift), Vector2(0.138, 0.46 + shift),
			Vector2(0.15, 0.44 + shift), Vector2(0.16, 0.31 + shift),
			Vector2(0.182, 0.305 + shift), Vector2(0.20, 0.42 + shift),
			Vector2(0.244, 0.44 + shift), Vector2(0.282, 0.55),
			Vector2(0.4, 0.60), Vector2(0.35, 0.644), Vector2(0, 0.66)],
			Color("8fb0ae40"), bank)
		_ridge([Vector2(0, 0.50 - shift), Vector2(0.038, 0.48 - shift),
			Vector2(0.09, 0.50), Vector2(0.114, 0.534), Vector2(0.193, 0.56),
			Vector2(0.24, 0.62), Vector2(0, 0.64)], Color("6c9e9748"), bank)
	# Small suspended mesas around the opening in the cloud bank.
	for island: Vector3 in [Vector3(0.136, 0.216, 1.2), Vector3(0.074, 0.264, 0.40),
			Vector3(0.22, 0.266, 0.23), Vector3(0.92, 0.322, 0.64)]:
		var center := Vector2(sidebar + island.x * w, island.y * h)
		var bounds := h * 0.040 * island.z
		var points := PackedVector2Array()
		for value: Vector2 in [Vector2(-1, 0), Vector2(-0.2, -0.07), Vector2(1, 0),
				Vector2(0.74, 0.32), Vector2(0.39, 0.39), Vector2(-0.16, 0.99),
				Vector2(-0.39, 0.55), Vector2(-0.78, 0.48)]:
			points.append(center + value * bounds)
		draw_colored_polygon(points, Color("67929a5a"))
		draw_line(points[0], points[2], Color("ffedc5"), 2, true)
	# Sunlit water and a warm, flat foreground.
	draw_rect(Rect2(0, h * 0.616, size.x, h * 0.087), Color("c2d6c9"))
	for i in range(50):
		var x := sidebar + fposmod(143.72 * i, w)
		var y := (0.624 + 0.064 * fposmod(0.723 * i, 1)) * h
		draw_line(Vector2(x, y), Vector2(x + 11 + i % 8 * 4, y),
				Color("fff5d583"), 1.4, true)
	draw_line(Vector2(0, h * 0.616), Vector2(size.x, h * 0.616), Color("fff4d6"), 2)
