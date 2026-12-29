extends Node3D
## The Ochre Reach. The dry ferry's canvas now hangs between market roofs.
## Every mast seats on a permanent stall. The palms can still be cut down.
const JOB := 19 # Merle Rust, Shade for three
const RANGE := 115.0
const RELEASE := 137.0
const OAK := Color("573330")
const HEMP := Color("bd874b")
const BRASS := Color("e6ad58")
const SALT := Color("ffedbb")
const CLAY := Color("bc4e39")
const LAGOON := Color("287476")
const INDIGO := Color("323352")
const UP := Vector3.UP
const RIGHT := Vector3.RIGHT

var tents := Vector3.INF
var awning := Vector3.INF
var site: Node3D
var repair: Node3D
var pennants: MultiMeshInstance3D
var _port := Vector2.ZERO
var _pins: Array[Vector3] = []
var _frame: Array[Transform3D] = []
var _dyes: Array[Color] = []
var _clock := 0.0
var _next := 0.0
var _still := false

func setup(atlas: Dictionary) -> void:
	_clear()
	tents = Vector3.INF
	awning = Vector3.INF
	for town: Array in atlas.get("kust", []):
		if town.size() < 7 or town[0] != "Salt Hoof":
			continue
		_port = town[1]
		# Both endpoints are level to 18 m. See YTTRE[3].gard in ytter.rs.
		var inland: Vector2 = town[4]
		var outer: Vector2 = town[6]
		awning = Vector3(inland.x, 12.0, inland.y)
		tents = Vector3(outer.x, 27.0, outer.y)
		break

func step(dt: float, active: bool, p: Vector3, wind: Vector2, reduced: bool, mended := false) -> void:
	if site and (not active or p.distance_squared_to(site.position) > RELEASE * RELEASE):
		_clear()
	if not active:
		return
	if not site:
		if p.distance_squared_to(tents) <= RANGE * RANGE:
			_build(tents, true)
		elif p.distance_squared_to(awning) <= RANGE * RANGE:
			_build(awning, false)
		else:
			return
	if repair:
		repair.visible = mended
	# A stationary visitor can see the new spar even with motion disabled.
	_clock += dt
	if reduced == _still and _next > 0.0 and (reduced or _clock < _next):
		return
	_still = reduced
	_next = _clock + 1.0 / 24.0
	var force := site.basis.inverse() * Vector3(wind.x, 0, wind.y)
	for i in _pins.size():
		var tug := 0.0 if reduced else 0.68 + 0.14 * sin(_clock * 3.2 + i * 0.9)
		var down := (Vector3.DOWN + force.limit_length(1.7) * tug).normalized()
		var tilt := Basis(Quaternion(Vector3.DOWN, down))
		_set_pin(i, Transform3D(tilt, _pins[i]))

func _set_pin(i: int, pose: Transform3D) -> void:
	pennants.multimesh.set_instance_transform(i, pose)

func _clear() -> void:
	if site:
		site.hide()
		site.queue_free()
	site = null
	repair = null
	pennants = null
	_pins.clear()
	_next = 0.0
	_clock = 0.0

func _build(at: Vector3, outer: bool) -> void:
	site = Node3D.new()
	site.name = "SevenTents" if outer else "LongAwning"
	# Local +Z runs down the road from the port. The two rows are symmetric.
	var forward := (at - Vector3(_port.x, at.y, _port.y)).normalized()
	site.transform = Transform3D(Basis(UP.cross(forward), UP, forward), at)
	add_child(site)
	var cloth := _surface()
	if outer:
		_market(cloth)
	else:
		_long_awning(cloth)
	_finish(site, cloth)
	var flag := _surface()
	_quad(flag, Vector3(-0.25, 0, 0), Vector3(0.25, 0, 0),
			Vector3(0.21, -0.62, 0.05), Vector3(-0.21, -0.62, 0.05), Color.WHITE)
	_quad(flag, Vector3(-0.21, -0.62, 0.05), Vector3(0.21, -0.62, 0.05),
			Vector3(0.20, -0.71, 0.03), Vector3(-0.20, -0.71, 0.03), Color("bd995d"))
	_quad(flag, Vector3(-0.20, -0.71, 0.03), Vector3(0.20, -0.71, 0.03),
			Vector3(0.17, -1.02, 0.09), Vector3(-0.15, -0.87, 0.09), Color.WHITE)
	flag.generate_normals()
	flag.set_material(_material())
	pennants = _batch(site, "FerryColours", flag.commit(), _pins.size())
	for i in _pins.size():
		pennants.multimesh.set_instance_color(i, [SALT, CLAY, BRASS][i % 3])

# Stations 0, 1 and 2 sit directly over the six side roofs at z = -8, 0, 8.
# The shallow V of each cross line leaves a 5.6 m strip of open sky.
func _line(row: int, x: float) -> Vector3:
	var h := 8.7 if row == 1 else 7.1
	return Vector3(x, h - 1.1 * (1.0 - absf(x) * 0.1), row * 8.0 - 8.0)

func _market(cloth: SurfaceTool) -> void:
	for row in 3:
		for side: float in [-1.0, 1.0]:
			var mast := _line(row, 10.0 * side)
			_mast(mast, 0.92)
			_rod(mast, _line(row, 0), 0.064, HEMP)
			if row < 2:
				var dye := CLAY if (side > 0) == (row == 0) else LAGOON
				_panel(cloth, mast, _line(row, 2.8 * side),
						_line(row + 1, 2.8 * side), _line(row + 1, 10 * side), dye)
			if row == 1:
				_load(_line(row, 6.6 * side), LAGOON if side > 0.0 else CLAY)
			if row == 0:
				for x: float in [1.4, 3.7, 6.0]:
					_pins.append(_line(0, x * side))
	_pins.append(_line(0, 0))
	var peak := Vector3(0, 10.1, 12)
	_mast(peak, 1.16)
	_rod(peak - 2.5 * RIGHT, peak + 2.5 * RIGHT, 0.15, OAK)
	for side: float in [-1.0, 1.0]:
		var tip := peak + 2.45 * side * RIGHT
		_rod(_line(2, 10 * side), tip, 0.066, HEMP)
		_panel(cloth, _line(2, 10 * side), _line(2, 0), peak, tip, INDIGO)

# At the other end of the trade road Merle has one roof and no fixed
# supports across the lane. The third yard and its sail arrive together.
func _long_awning(cloth: SurfaceTool) -> void:
	var peak := Vector3(0, 10.6, 12)
	_mast(peak, 1.16)
	var head := peak - UP * 2.0
	var foot := Vector3(0, 6.4, 1.4)
	_rod(head, foot, 0.18, OAK)
	_rod(peak, foot, 0.066, HEMP)
	_rod(head - RIGHT * 2.1, head + RIGHT * 2.1, 0.14, OAK)
	for i in 3:
		_pins.append(foot - RIGHT * (0.55 + i * 1.05))
	_rod(foot - RIGHT * 3.8, foot, 0.14, OAK)
	_rod(peak, foot - RIGHT * 3.8, 0.065, HEMP)
	_panel(cloth, foot - RIGHT * 3.8, foot, head, head - RIGHT * 2.1, CLAY)
	_finish_frame(site)
	repair = Node3D.new()
	repair.name = "MerlesSparePole"
	site.add_child(repair)
	var patch := _surface()
	_rod(foot, foot + RIGHT * 3.8, 0.14, HEMP)
	_rod(peak, foot + RIGHT * 3.8, 0.065, HEMP)
	_panel(patch, foot, foot + RIGHT * 3.8, head + RIGHT * 2.1, head, LAGOON)
	_finish(repair, patch)

func _mast(pin: Vector3, size: float) -> void:
	# The native tent cap peaks at 3.4 times the building scale.
	_rod(Vector3(pin.x, 3.15 * size, pin.z), pin + UP * 0.44, 0.22, OAK)
	for rise: float in [-0.20, 0.20, 0.43]:
		_box(pin + UP * rise, Vector3(0.29, 0.105, 0.29), BRASS if rise > 0.3 else HEMP)

func _load(pin: Vector3, dye: Color) -> void:
	# Yoked packs hung high to keep salt off the wraps.
	var centre := pin - UP * 1.7
	_box(centre, Vector3(1.45, 0.83, 0.85), dye)
	_box(centre + UP * 0.46, Vector3(1.53, 0.13, 0.89), SALT)
	for k: float in [-0.49, 0.49]:
		var strap := centre + RIGHT * k
		_box(strap, Vector3(0.096, 1.11, 0.94), OAK)
		_box(strap - UP * 0.12, Vector3(0.16, 0.15, 0.97), BRASS)
		_rod(strap + UP * 0.55, pin, 0.054, HEMP)

func _surface() -> SurfaceTool:
	var cloth := SurfaceTool.new()
	cloth.begin(Mesh.PRIMITIVE_TRIANGLES)
	return cloth

func _quad(cloth: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d: Vector3, dye: Color) -> void:
	cloth.set_color(dye)
	for corner in [a, b, c, a, c, d]:
		cloth.add_vertex(corner)

func _pleat(a: Vector3, b: Vector3, c: Vector3, d: Vector3, u: float, v: float) -> Vector3:
	var slack := sin(PI * v)
	var sag := 0.67 + 0.39 * sin(PI * u) + 0.066 * cos(TAU * 4 * u)
	return a.lerp(b, u).lerp(d.lerp(c, u), v) - UP * slack * sag

func _panel(cloth: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d: Vector3, dye: Color) -> void:
	# The salt-white warp at the selvedges breaks into pairs near the hem.
	for i in 16:
		var u := i / 16.0
		var next := (i + 1) / 16.0
		for j in 8:
			var v := j / 8.0
			var end := (j + 1) / 8.0
			var strip := dye.lightened(0.055 * (i % 2))
			if i in [1, 14] or (j == 0 and i in [6, 7, 9, 10]):
				strip = SALT
			elif i in [0, 15]:
				strip = BRASS
			_quad(cloth, _pleat(a,b,c,d,u,v), _pleat(a,b,c,d,next,v),
					_pleat(a,b,c,d,next,end), _pleat(a,b,c,d,u,end), strip)

func _box(p: Vector3, size: Vector3, dye: Color, axes := Basis.IDENTITY) -> void:
	_frame.append(Transform3D(axes.scaled_local(size), p))
	_dyes.append(dye)

func _rod(a: Vector3, b: Vector3, width: float, dye: Color) -> void:
	var offset := b - a
	_box(a.lerp(b, 0.5), Vector3(width, offset.length(), width), dye,
			Basis(Quaternion(UP, offset.normalized())))

func _batch(parent: Node3D, label: String, mesh: Mesh, count: int) -> MultiMeshInstance3D:
	var batch := MultiMesh.new()
	batch.transform_format = MultiMesh.TRANSFORM_3D
	batch.mesh = mesh
	batch.use_colors = true
	batch.instance_count = count
	var node := MultiMeshInstance3D.new()
	node.name = label
	node.multimesh = batch
	parent.add_child(node)
	return node

func _material() -> StandardMaterial3D:
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	mat.roughness = 0.92
	return mat

func _finish_frame(parent: Node3D) -> void:
	var shape := BoxMesh.new()
	shape.material = _material()
	var bars := _batch(parent, "Rigging", shape, _frame.size())
	for i in _frame.size():
		bars.multimesh.set_instance_transform(i, _frame[i])
		bars.multimesh.set_instance_color(i, _dyes[i])
	_frame.clear()
	_dyes.clear()

func _finish(parent: Node3D, cloth: SurfaceTool) -> void:
	if not _frame.is_empty():
		_finish_frame(parent)
	cloth.generate_normals()
	cloth.index()
	var sheet := MeshInstance3D.new()
	sheet.name = "Canvas"
	sheet.mesh = cloth.commit()
	sheet.material_override = _material()
	sheet.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
	parent.add_child(sheet)
