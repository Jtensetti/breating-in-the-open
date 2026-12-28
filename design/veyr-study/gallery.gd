extends Node3D
const Models := preload("res://models.gd")
var animal := Models.pibble()
var gate := Models.gate()
var eye := Camera3D.new()
var clock := 0.0
var show_gate := false
var angle := 0.32
var live := true

func _ready() -> void:
	add_child(animal)
	add_child(gate)
	add_child(eye)
	var sun := DirectionalLight3D.new()
	add_child(sun)
	sun.rotation_degrees = Vector3(-42, -32, 0)
	sun.light_energy = 1.15
	var sky := Environment.new()
	sky.background_mode = Environment.BG_COLOR
	sky.background_color = Color("e2d4b8")
	sky.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	sky.ambient_light_color = Color("dce5fc")
	sky.ambient_light_energy = 0.61
	eye.environment = sky
	eye.fov = 34.0
	_frame()

func _frame() -> void:
	animal.visible = not show_gate
	gate.visible = show_gate
	var focus := Vector3.UP * (4.5 if show_gate else 0.165)
	var distance := 18.0 if show_gate else 0.73
	eye.position = focus + Vector3(sin(angle), 0.12, cos(angle))*distance
	eye.look_at(focus)

func _unhandled_key_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_TAB: show_gate = not show_gate
			KEY_SPACE: live = not live
			KEY_LEFT: angle -= PI/6
			KEY_RIGHT: angle += PI/6
		_frame()

func _process(delta: float) -> void:
	if not live: return
	clock += delta
	animal.get_node("Chest").position.y = 0.003 * sin(clock * 2.8)
	gate.get_node("Bell").rotation.x = 0.09 * sin(clock * 1.9)
