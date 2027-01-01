extends Node3D
## Nell's signal mill on Old Wick. The amber light is always the beacon.
## A single gold sail lets a traveller read the turn from either bank.
const WICK := 176
const RANGE := 310.0
const RELEASE := 345.0
const LOT := Vector3(-5.3, 0, -1.7)
const HUB := Vector3(0, 5.67, -2.72)
const PIN := Vector3(2.59, 8.44, 0)
const SPARS := 5
const RUST := Color("bf492e")
const WOOD := Color("623c30")
const BRASS := Color("e6ad58")
const TEAL := Color("376c66")
const CLOTH := Color("fff0c4")

var anchor := Vector3.INF
var rotor: MeshInstance3D
var vane: MeshInstance3D
var _frame: MeshInstance3D
var _axis := Vector2.ZERO

func setup(atlas: Dictionary) -> void:
	_unload()
	anchor = Vector3.INF
	var islands: Array = atlas.get("oar", [])
	if islands.size() <= WICK or islands[WICK][0] != "Old Wick":
		return
	var centre: Vector2 = islands[WICK][1]
	# downs::settlement places this lot on the flat inner seven metres.
	# Match klient::ting's -o.rot and o.s, then use the next face west
	# of the door's opposite face. Keep the vent and service steps clear.
	anchor = Vector3(centre.x, islands[WICK][2], centre.y) + LOT
	var yaw := -atan2(LOT.x, -LOT.z) - TAU / 12.0
	transform = Transform3D(Basis(Vector3.UP, yaw).scaled(Vector3.ONE * 1.24), anchor)
	_axis = Vector2(-sin(yaw), -cos(yaw))

func step(dt: float, active: bool, p: Vector3, wind: Vector2, reduced: bool) -> void:
	var distance := p.distance_squared_to(anchor)
	if not active or distance > RELEASE * RELEASE:
		if _frame:
			_unload()
		return
	if not _frame:
		if distance > RANGE * RANGE:
			return
		_build()
	# The real wind already eases to a stop on the turn of the tide.
	# Crosswind does not turn the shaft. Calm leaves the fork hanging.
	var drive := clampf(wind.dot(_axis), -1.0, 1.0)
	if reduced:
		vane.rotation.x = signf(drive) * 1.1 if absf(drive) >= 0.1 else 0.0
	else:
		var before := floorf(rotor.rotation.z * SPARS / TAU)
		rotor.rotation.z += drive * 0.64 * dt
		if floorf(rotor.rotation.z * SPARS / TAU) != before and distance < 70.0 * 70.0: Ljud.spela("sail", rotor.global_position, 0.6)
		vane.rotation.x = atan(3.0 * drive)

func _unload() -> void:
	if _frame:
		_frame.hide()
		_frame.queue_free()
		_frame = null
		rotor = null
		vane = null

func _build() -> void:
	# Three surfaces, one for each rigid part. No per-sail nodes or lights.
	var material := StandardMaterial3D.new()
	material.vertex_color_use_as_albedo = true
	material.vertex_color_is_srgb = true
	material.roughness = 0.86
	material.cull_mode = BaseMaterial3D.CULL_DISABLED
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	_mount(tool)
	_frame = _finish(tool, material, "WickBearing")
	add_child(_frame)
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	_wheel(tool)
	rotor = _finish(tool, material, "SignalMill")
	rotor.position = HUB
	_frame.add_child(rotor)
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	_tail(tool)
	vane = _finish(tool, material, "WindFork")
	vane.position = PIN
	_frame.add_child(vane)

static func _finish(tool: SurfaceTool, material: Material, label: String) -> MeshInstance3D:
	tool.generate_normals()
	tool.index()
	tool.set_material(material)
	var part := MeshInstance3D.new()
	part.name = label
	part.mesh = tool.commit()
	part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return part

static func _quad(m: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d: Vector3, colour: Color) -> void:
	m.set_color(colour)
	for point in [a, d, c, a, c, b]:
		m.add_vertex(point)

static func _spar(m: SurfaceTool, a: Vector3, b: Vector3, radius: float, colour: Color, sides := 4) -> void:
	var axis := (b - a).normalized()
	var side := axis.cross(Vector3.RIGHT if absf(axis.y) > 0.9 else Vector3.UP).normalized() * radius
	var tip := side
	for i in sides:
		var next := side.rotated(axis, TAU * (i + 1) / sides)
		_quad(m, a + tip, a + next, b + next, b + tip, colour)
		for point in [a, a + tip, a + next, b, b + next, b + tip]:
			m.add_vertex(point)
		tip = next

static func _wash(angle: float, h: float) -> Vector3:
	# The same twelve facets and taper as modeller::wick, set off the stone.
	var radius := 1.902 - 0.46 * (h - 0.65) / 5.8
	return Vector3(cos(angle) * radius, h, sin(angle) * radius)

static func _mount(m: SurfaceTool) -> void:
	for i in 12:
		var a := TAU * i / 12.0
		var b := TAU * (i + 1) / 12.0
		var dye := RUST.lerp(BRASS, 0.085 * (i % 3))
		for h in [2.61, 4.95]:
			_quad(m, _wash(a,h), _wash(a,h+0.93), _wash(b,h+0.93), _wash(b,h), dye)
			_quad(m, _wash(a,h), _wash(b,h), _wash(b,h-0.09), _wash(a,h-0.09), TEAL)
	# Forked timber bearing bolted to the upper band.
	_spar(m, Vector3(0,HUB.y,-1.34), HUB, 0.17, WOOD, 8)
	for s in [-1, 1]:
		_spar(m, Vector3(0.61*s,4.76,-1.27), Vector3(0,HUB.y,-2.36), 0.11, TEAL)
	_spar(m, Vector3(0,HUB.y,-2.34), Vector3(0,HUB.y,-2.49), 0.23, BRASS, 8)
	_spar(m, Vector3(1.98,6.64,0), Vector3(1.98,PIN.y+0.13,0), 0.063, WOOD)
	_spar(m, Vector3(1.93,PIN.y,0), PIN+Vector3.RIGHT*0.28, 0.058, BRASS)

static func _canvas(t: float, u: float) -> Vector3:
	# A cut-back leech, bowed belly and a twisted trailing corner.
	var width := 0.12 + 1.13 * t * t
	return Vector3(width * u, 0.78 + 2.3*t - 0.55*t*u - 0.07*sin(PI*u),
		-width * (0.18*u + 0.14*sin(PI*u)*sin(PI*t)))

static func _wheel(m: SurfaceTool) -> void:
	_spar(m, Vector3(0,0,0.2), Vector3(0,0,-0.23), 0.29, TEAL, 10)
	_spar(m, Vector3(0,0,-0.22), Vector3(0,0,-0.32), 0.18, BRASS, 10)
	for i in SPARS:
		var arm := Basis(Vector3.BACK, TAU * i / SPARS)
		var spar_tip := arm * Vector3.UP * 3.16
		_spar(m, arm * Vector3.UP * 0.2, spar_tip, 0.068, WOOD)
		_spar(m, spar_tip, arm * _canvas(1,1), 0.032, BRASS)
		var adjacent := spar_tip.rotated(Vector3.BACK, -TAU / SPARS)
		_spar(m, arm * _canvas(1,1), adjacent, 0.015, WOOD)
		for j in 6:
			var a := j / 6.0
			var b := (j + 1) / 6.0
			var dye := BRASS if i == 0 else CLOTH
			if j == 4:
				dye = TEAL if i == 0 else RUST
			for k in 4:
				var u := k / 4.0
				var v := (k + 1) / 4.0
				_quad(m, arm * _canvas(a,u), arm * _canvas(b,u), arm * _canvas(b,v),
					arm * _canvas(a,v), dye.darkened(0.045 * (k % 2)))

static func _tail(m: SurfaceTool) -> void:
	var half := Vector3.RIGHT * 0.23
	var tip := Vector3.DOWN * 0.83
	_quad(m, -half, half, half+tip, -half+tip, RUST)
	m.set_color(BRASS)
	for point in [tip-half, tip, tip-half*1.1+Vector3.DOWN*0.48,
			tip, tip+half, tip+half*1.1+Vector3.DOWN*0.48]:
		m.add_vertex(point)
