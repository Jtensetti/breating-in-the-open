extends Node3D
## Ruffled sieve fans shelter the lantern fry below the broken pump race.
## Contact and payment belong to the simulation. The fish only show the pool.
const CORK := preload("res://verkstad/Sounder.glb")
const JOB := 38
const COUNT := 32
const RANGE := 92.0
const RELEASE := 112.0
const GOLD := Color("ffad30")
const RUST := Color("cf4820")
const ICE := Color("9bf3df")

var centre := Vector3.INF
var roots: Array = []
var marks: Array = []
var reef: MeshInstance3D
var shoal: MultiMeshInstance3D
var line: Node3D
var _clock := 0.0
var _elapsed := 0.0
var _spread := 0.0
var _still := false

func setup(atlas: Dictionary) -> void:
	clear()
	centre = atlas.shoal
	position = centre
	roots = atlas.reef_roots
	marks = atlas.ford_marks

func clear() -> void:
	for child: Node3D in get_children():
		child.hide()
		child.queue_free()
	reef = null
	shoal = null
	line = null
	_clock = 0.0
	_elapsed = 0.0
	_spread = 0.0

func step(dt: float, active: bool, p: Vector3, reduced: bool, marked: bool, world: Node) -> void:
	var d := centre.distance_squared_to(p)
	if not active or d > RELEASE * RELEASE:
		if reef: clear()
		return
	var fresh := reef == null
	if fresh:
		if d > RANGE * RANGE: return
		_build()
	if marked and not line:
		line = Node3D.new()
		add_child(line)
		for point: Vector3 in marks:
			var cork: Node3D = CORK.instantiate()
			cork.position = point - centre
			line.add_child(cork)
	if line:
		line.visible = marked
	if not reduced: _elapsed += dt
	if not fresh and reduced == _still and (reduced or _elapsed < 1.0 / 24.0):
		return
	_still = reduced
	if not reduced:
		_clock += _elapsed
		var split: bool = d < 48.0 * 48.0 and world.shoal_disturbed()
		_spread = move_toward(_spread, 1.0 if split else 0.0, _elapsed * (2.6 if split else 0.48))
	_elapsed = 0.0
	for i in COUNT:
		shoal.multimesh.set_instance_transform(i, pose(i, _clock, _spread))
	if line and marked:
		for i in line.get_child_count():
			var cork: Node3D = line.get_child(i)
			cork.position.y = 0.0 if reduced else 0.022 * sin(_clock * 1.1 + marks[i].x * 0.35)

# Two ribbons turn in opposite directions and part at the sound of a swimmer.
# The path tangent gives each fish its heading, even at a tight turn.
static func pose(i: int, t: float, spread: float) -> Transform3D:
	var side := 1.0 if i % 2 else -1.0
	var a := i * 2.4 + t * side * (0.50 + 0.025 * (i % 5))
	var rx := 2.4 + 0.44 * (i % 6) + 1.55 * spread
	var rz := 0.78 + (i % 7) * 0.16
	var y := -0.62 - 0.21 * (i % 4) + 0.17 * sin(a * 2.0) - 0.58 * spread
	var pos := Vector3(cos(a) * rx, y, sin(a) * rz + side * (0.34 + 1.20 * spread))
	var tangent := side * Vector3(-sin(a) * rx, 0.34 * cos(a * 2.0), cos(a) * rz)
	var face := Basis.looking_at(tangent, Vector3.UP).rotated(Vector3.UP, 0.09 * sin(t * 7.0 + i))
	return Transform3D(face.scaled(Vector3.ONE * (0.7 + 0.12 * (i % 5))), pos)

static func _tri(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, dye: Color) -> void:
	st.set_color(dye)
	st.add_vertex(a)
	st.add_vertex(b)
	st.add_vertex(c)

static func _mesh(st: SurfaceTool) -> ArrayMesh:
	# Two-sided, faceted luminous tissue. No extra light sources in the cave.
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.vertex_color_is_srgb = true
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	st.set_material(mat)
	return st.commit()

static func _fry() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var nose := Vector3(0, 0, -0.31)
	var tail := Vector3(0, 0, 0.23)
	var top := Vector3(0, 0.16, -0.065)
	var keel := Vector3(0, -0.13, -0.08)
	for side in [-1.0, 1.0]:
		var shoulder := Vector3(side * 0.085, 0, -0.10)
		_tri(st, nose, top, shoulder, GOLD)
		_tri(st, nose, shoulder, keel, Color("fff498"))
		_tri(st, shoulder, top, tail, Color("ff781c"))
		_tri(st, shoulder, tail, keel, RUST)
		_tri(st, shoulder, Vector3(0, 0.03, 0.1), Vector3(side * 0.17, -0.08, 0.14), GOLD)
		var eye := Vector3(side * 0.056, 0.029, -0.185)
		_tri(st, eye + Vector3.UP * 0.026, eye + Vector3(0, -0.019, 0.028), eye + Vector3(0, -0.017, -0.02), Color("301e3e"))
		_tri(st, tail, Vector3(0, side * 0.147, 0.41), Vector3(0, 0, 0.34), GOLD)
	_tri(st, top, Vector3(0, 0.205, 0.12), tail, RUST)
	return _mesh(st)

# A folded rim above a dark throat. Each tier flares out from the same
# holdfast. Reserve the top two metres for the shoal.
static func _lip(root: Vector3, r: float, h: float, a: float, t: float) -> Vector3:
	var w := t * t * (1.0 + 0.13 * cos(7.0 * a)) * r
	return root + Vector3(w * cos(a), h * t + w * (0.13 * sin(7.0 * a) + 0.16 * sin(a)), w * sin(a))

static func _garden(st: SurfaceTool, root: Vector3, seed: int) -> void:
	var dye: Color = [Color("c94184"), Color("d57725"), Color("278e95")][seed]
	for j in 9:
		var az := j * 2.4 + seed
		var axis := root + Vector3(cos(az), 0, sin(az)) * (0.16 * j) - Vector3.UP * 0.27
		var h := 2.3 - 0.16 * j
		var r := 0.97 - 0.06 * j
		for i in 28:
			var a := i * TAU / 28.0
			var b := (i + 1) * TAU / 28.0
			var low := _lip(axis, r, h, a, 0.68)
			var high := _lip(axis, r, h, b, 0.68)
			var lip := _lip(axis, r, h, a, 1.0)
			var end := _lip(axis, r, h, b, 1.0)
			var base := dye.darkened(0.12 * (i % 4))
			_tri(st, axis, low, high, base.darkened(0.48))
			_tri(st, low, high, end, base.darkened(0.23))
			_tri(st, low, end, lip, base)
			var inner := lip.lerp(axis + Vector3.UP * h, 0.13)
			var next := end.lerp(axis + Vector3.UP * h, 0.13)
			var rim := base.lerp(ICE if seed == 2 else GOLD, 0.57)
			_tri(st, lip, end, inner, rim)
			_tri(st, inner, end, next, rim)

func _build() -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in roots.size():
		_garden(st, roots[i] - centre, i)
	reef = MeshInstance3D.new()
	reef.mesh = _mesh(st)
	reef.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(reef)
	shoal = MultiMeshInstance3D.new()
	var school := MultiMesh.new()
	school.transform_format = MultiMesh.TRANSFORM_3D
	school.mesh = _fry()
	school.instance_count = COUNT
	school.custom_aabb = AABB(Vector3(-7, -2.5, -4), Vector3(14, 2.5, 8))
	shoal.multimesh = school
	shoal.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(shoal)
