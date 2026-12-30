extends Control
## Quick travel for the offline camera. The relief is sampled on demand by the
## game extension. The selected XZ is always shared by all three strata.
signal selected(point: Vector2, pin: int)
var half_span: float
var pins: Array
var current := Vector2.ZERO
var relief: ImageTexture
var hovered := -1

func show_at(world: Node, p: Vector2) -> void:
	current = p
	hovered = -1
	if not relief:
		relief = ImageTexture.create_from_image(world.survey_relief(512))
	show()
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	queue_redraw()

func square() -> Rect2:
	var span := minf(size.x-56.,size.y-104.)
	return Rect2((size-Vector2.ONE*span)*0.5,Vector2.ONE*span)

func pixel(q: Vector2) -> Vector2:
	var rect := square()
	return rect.get_center()+q*rect.size.x/(2.*half_span)

func address(pos: Vector2) -> Vector2:
	var rect := square()
	return (pos-rect.get_center())*(2.*half_span/rect.size.x)

func nearest(pos: Vector2) -> int:
	var found := -1
	var radius := 10.
	for i in pins.size():
		var d := pixel(pins[i][1]).distance_to(pos)
		if d < radius:
			radius = d
			found = i
	return found

func point(pos: Vector2, click: bool) -> void:
	if not square().has_point(pos):
		hovered = -1
		queue_redraw()
		return
	hovered = nearest(pos)
	queue_redraw()
	if click:
		hide()
		selected.emit(address(pos),hovered)

func _draw() -> void:
	if not relief: return
	var rect := square()
	var font := ThemeDB.fallback_font
	var ink := Color("fbf6dd")
	draw_rect(Rect2(Vector2.ZERO,size),Color("0d171df5"))
	draw_texture_rect(relief,rect,false)
	for i in range(1,8):
		var d := rect.size.x*i/8.
		draw_line(rect.position+Vector2(d,0.),rect.end-Vector2(rect.size.x-d,0.),Color("ffffff20"))
		draw_line(rect.position+Vector2(0.,d),rect.end-Vector2(0.,rect.size.y-d),Color("ffffff20"))
	draw_rect(rect,Color("d4d7c6"),false,1.0)
	for i in pins.size():
		var p := pixel(pins[i][1])
		draw_circle(p,5.,Color("18212b"),true,-1.,true)
		draw_circle(p,3.,ink if hovered!=i else Color("ff9c40"),true,-1.,true)
	draw_arc(pixel(current),8.,0.,TAU,32,Color("ff9951"),2.,true)
	var nameplate: String = pins[hovered][0] if hovered>=0 else Text.t("survey_overview")
	draw_string(font,Vector2(0,33),nameplate,HORIZONTAL_ALIGNMENT_CENTER,size.x,19,ink)
	draw_string(font,Vector2(0,size.y-20),Text.t("survey_pick"),HORIZONTAL_ALIGNMENT_CENTER,size.x,15,ink)
