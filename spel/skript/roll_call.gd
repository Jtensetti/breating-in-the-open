extends MultiMeshInstance3D
## Mara's offcuts on the old school rail. A pair of glints for each child,
## a longer wait, then a single glint for the ferryman.
const JOB := 37
const CHILDREN := 28
const SLOT := 1.4
const PERIOD := (CHILDREN + 4) * SLOT
const RANGE := 42.0
const RELEASE := RANGE + 6.0
const STEP := 1.0 / 24.0
var _frame := -1
var _still := false

static func _flag() -> ArrayMesh:
	# Two tails, a linen band and an inset brass eye. Both faces are sewn.
	var cloth := SurfaceTool.new()
	cloth.begin(Mesh.PRIMITIVE_TRIANGLES)
	var a := Vector3(-0.5, 0, 0)
	var b := Vector3(0.5, 0, 0)
	var c := Vector3(-0.5, -0.75, 0)
	var d := Vector3(0.5, -0.75, 0)
	cloth.set_normal(Vector3.BACK)
	cloth.set_color(Color.WHITE)
	for p in [a, b, d, d, c, a, c, c.lerp(d, 0.5), Vector3(-0.43, -1, 0),
			d, Vector3(0.45, -1, 0), c.lerp(d, 0.5)]:
		cloth.add_vertex(p)
	for face in [-0.008, 0.008]:
		cloth.set_color(Color("fff3cf"))
		for i in [0, 1, 2, 2, 1, 3]:
			cloth.add_vertex(Vector3((i & 1)-0.5, -0.62-0.058*(i >> 1), face))
		cloth.set_color(Color("ffbe6b"))
		var top := Vector3(0, -0.12, face)
		var base := Vector3(0, -0.37, face)
		for p in [top, Vector3(0.25, -0.24, face), base, base, Vector3(-0.25, -0.24, face), top]:
			cloth.add_vertex(p)
	cloth.index()
	var material := StandardMaterial3D.new()
	material.cull_mode = BaseMaterial3D.CULL_DISABLED
	material.vertex_color_use_as_albedo = true
	material.roughness = 0.63
	cloth.set_material(material)
	return cloth.commit()

static func pose(i: int, t: float, wind: Vector2, still: bool) -> Transform3D:
	var last := i == CHILDREN
	# Leave the four screw pairs above the cloth readable from both sides.
	var x := 0.0
	if not last:
		x = -0.18 - (13-i)*0.095 if i < 14 else 0.18 + (i-14)*0.095
	var pin := Vector3(x, 0.898 if last else 0.839, 0.119 if last else 0.103)
	var length := 0.435 if last else 0.204 + (i % 7) * 0.006
	var motion := 0.0 if still else clampf(wind.y * 0.7 + wind.length() * 0.3 * sin(3.0*t - 4.0*x), -1.0, 1.0)
	# The long tail passes in front of the thicker middle post.
	var tilt := (0.122 + motion * 0.009) if last else (0.07 + motion * 0.208)
	return Transform3D(Basis(Vector3.RIGHT, -tilt) * Basis.from_scale(Vector3(0.138 if last else 0.076, length, 1)), pin)

static func glint(i: int, t: float) -> float:
	var slot := i if i != CHILDREN else CHILDREN + 1
	var delta := fposmod(t, PERIOD) - slot * SLOT
	var distance := absf(delta - 0.32)
	if i < CHILDREN:
		distance = minf(distance, absf(delta - 0.88))
	return 1.0 - smoothstep(0.0, 0.27, distance)

func _init() -> void:
	name = "RollCall"
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	visibility_range_end = RANGE
	var batch := MultiMesh.new()
	batch.transform_format = MultiMesh.TRANSFORM_3D
	batch.use_colors = true
	batch.mesh = _flag()
	batch.instance_count = CHILDREN + 1
	batch.custom_aabb = AABB(Vector3(-1.5, 0.42, 0.04), Vector3(3, 0.5, 0.15))
	multimesh = batch

func update_cloth(t: float, wind: Vector2, still: bool) -> void:
	var frame := floori(t / STEP)
	if _frame >= 0 and still == _still and (still or _frame == frame):
		return
	_frame = frame
	_still = still
	for i in CHILDREN + 1:
		var dye := Color("bd6645") if i == CHILDREN else (Color("3c8582") if i % 14 < 7 else Color("be963f"))
		var light := 0.0 if still else glint(i, t)
		multimesh.set_instance_transform(i, pose(i, t, wind, still))
		multimesh.set_instance_color(i, dye.lerp(Color("ffedac"), light))
