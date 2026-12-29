extends Node3D
## The eight crossings of the sea-gate roads. wards::obstacles owns the
## deck and rails. All stays, braces and ornaments sit outside the lane.
const RANGE := 330.0
const RELEASE := 375.0
const UP := Vector3.UP
const ALONG := Vector3.BACK
const ACROSS := Vector3.RIGHT
const BRASS := Color("e6ad58")
const FLAX := Color("f6e1aa")
const MADDER := Color("bd5036")
const MOSS := Color("76954e")
const SNOW := Color("e4f3ef")

var _spans: Array[Array] = []
var _live: Dictionary[int, MultiMeshInstance3D] = {}
var _unit: BoxMesh
var _material: StandardMaterial3D
var _beams: Array[Transform3D] = []
var _colours: Array[Color] = []
var _detail: SurfaceTool

func setup(atlas: Dictionary) -> void:
	_clear()
	_spans.clear()
	for row: Array in atlas.get("crossings", []):
		if row.size() >= 5:
			_spans.append(row)
	_material = StandardMaterial3D.new()
	_material.vertex_color_use_as_albedo = true
	_material.vertex_color_is_srgb = true
	_material.roughness = 0.9
	_material.cull_mode = BaseMaterial3D.CULL_DISABLED
	_unit = BoxMesh.new()
	_unit.material = _material

func step(outdoors: bool, p: Vector3) -> void:
	if not outdoors:
		_clear()
		return
	for row in _spans:
		var ward: int = row[0]
		var centre: Vector3 = row[1]
		var distance := p.distance_squared_to(centre)
		if _live.has(ward):
			if distance > RELEASE * RELEASE:
				_remove(ward)
		elif distance <= RANGE * RANGE:
			_live[ward] = _build(ward, centre, row[2], row[3], row[4])

func _clear() -> void:
	if _live.is_empty():
		return
	for ward in _live.keys():
		_remove(ward)

func _remove(ward: int) -> void:
	var bridge := _live[ward]
	bridge.hide()
	bridge.queue_free()
	_live.erase(ward)

func _block(mid: Vector3, size: Vector3, dye: Color, axes := Basis.IDENTITY) -> void:
	_beams.append(Transform3D(axes.scaled_local(size), mid))
	_colours.append(dye)

# Members run in the side elevation. Keep the wide axis across the bridge
# so raking trusses and their joints meet cleanly without any torsion.
func _beam(a: Vector3, b: Vector3, width: float, depth: float, dye: Color) -> void:
	var d := b - a
	var along := d.normalized()
	_block(a.lerp(b, 0.5), Vector3(width, depth, d.length()), dye,
			Basis(ACROSS, along.cross(ACROSS), along))

func _facet(a: Vector3, b: Vector3, c: Vector3, dye: Color) -> void:
	_detail.set_color(dye)
	_detail.add_vertex(a)
	_detail.add_vertex(b)
	_detail.add_vertex(c)

func _build(ward: int, centre: Vector3, back: Vector2, w: float, l: float) -> MultiMeshInstance3D:
	_detail = SurfaceTool.new()
	_detail.begin(Mesh.PRIMITIVE_TRIANGLES)
	# Footings, wearing surface, rail, trim.
	var palette: Array
	match ward:
		1: palette = ["45382c", "a48054", "536548", "d5ae63"] # Pennyreed
		2: palette = ["56392b", "b78350", "793b32", "3e8783"] # Wind Court
		4: palette = ["322f32", "9c6647", "533935", "ca763c"] # High Trestle
		5: palette = ["454564", "edd9b9", "f7ebd8", "375fa4"] # Cracklewick
		8: palette = ["663d2c", "c7925c", "a33c2c", "ffe5a0"] # Pearwood
		9: palette = ["805040", "d69b58", "b6643e", "288480"] # Reed Exchange
		10: palette = ["224652", "709a96", "356a76", "8cd9c8"] # Needle House
		_: palette = ["31465b", "85a5b8", "567b9b", "ecf8f6"] # Blue Moraine
	var base := Color(palette[0])
	var road := Color(palette[1])
	var rail := Color(palette[2])
	var trim := Color(palette[3])
	_deck(ward, w, l, base, road, trim)
	for sign_x: float in [-1.0, 1.0]:
		var x := sign_x * (w - 0.1)
		_parapet(ward, x, l, rail, trim)
		match ward:
			1: _rushes(x, l)
			2: _suspension(x, l, base, trim)
			4: _trestle(x, l, base, trim)
			5, 9, 11:
				# The shelf runs 4.1 m below low crossings. Keep even the
				# final voussoirs above a swimmer's head on the two low arches.
				_masonry(ward, x, l, 5.5 if ward == 11 else 2.45, base, road, trim)
			8: _orchard(x, l, base, rail)
			10: _needle(x, l, base, trim)

	# One instanced draw for all structural members. A single cut sheet
	# carries the small pennants, moss, glass and other close details.
	var batch := MultiMesh.new()
	batch.transform_format = MultiMesh.TRANSFORM_3D
	batch.use_colors = true
	batch.mesh = _unit
	batch.instance_count = _beams.size()
	for i in _beams.size():
		batch.set_instance_transform(i, _beams[i])
		batch.set_instance_color(i, _colours[i])
	var bridge := MultiMeshInstance3D.new()
	bridge.name = "Crossing%d" % ward
	bridge.multimesh = batch
	bridge.transform = Transform3D(Basis(Vector3(back.y, 0, -back.x), UP, Vector3(back.x, 0, back.y)), centre)
	add_child(bridge)
	_detail.generate_normals()
	_detail.index()
	_detail.set_material(_material)
	var dressing := MeshInstance3D.new()
	dressing.name = "Handwork"
	dressing.mesh = _detail.commit()
	dressing.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	dressing.visibility_range_end = 145.0
	dressing.visibility_range_end_margin = 15.0
	bridge.add_child(dressing)
	_detail = null
	_beams.clear()
	_colours.clear()
	return bridge

func _deck(ward: int, w: float, l: float, base: Color, road: Color, trim: Color) -> void:
	# Joints show the dark bed, never the river. Top is at zero and the
	# underside is exactly 48 cm below it, even on the two low fen roads.
	_block(Vector3(0, -0.28, 0), Vector3(w * 2.0, 0.40, l * 2.0), base)
	var paved := ward in [5, 9, 11]
	var bays := ceili(2.0 * l / (1.24 if paved else 0.47))
	var pitch := 2.0 * l / bays
	for i in bays:
		var z := (i + 0.5) * pitch - l
		var dye := road.darkened(0.035 * ((i * 13 + ward) % 5))
		if paved:
			var joint := (-0.17 if i % 2 == 0 else 0.17) * w
			for s: float in [-1.0, 1.0]:
				var edge := s * (w - 0.58)
				_block(Vector3((joint + edge) * 0.5, -0.04, z),
						Vector3(absf(edge - joint) - 0.018, 0.08, pitch - 0.018), dye)
				_block(Vector3(s * (w - 0.29), -0.04, z), Vector3(0.56, 0.08, pitch - 0.018),
						trim if i % 3 == 1 else road)
		else:
			_block(Vector3(0, -0.04, z), Vector3(w * 2.0, 0.08, pitch - 0.014), dye)
	for s: float in [-1.0, 1.0]:
		_block(Vector3(s * (w - 0.15), -0.26, 0), Vector3(0.34, 0.12, l * 2.0), trim)

func _parapet(ward: int, x: float, l: float, rail: Color, trim: Color) -> void:
	_block(Vector3(x, 0.97, 0), Vector3(0.2, 0.14, 2.0 * l), SNOW if ward == 11 else rail)
	_block(Vector3(x, 0.14, 0), Vector3(0.16, 0.12, 2.0 * l), rail)
	var bays := ceili(l * (1.35 if ward in [5, 9] else 0.85))
	var pitch := (2.0 * l - 0.2) / bays
	for i in bays + 1:
		var z := -l + 0.1 + i * pitch
		_block(Vector3(x, 0.45, z), Vector3(0.19, 0.9, 0.2), rail)
		_block(Vector3(x, 0.79, z), Vector3(0.2, 0.095, 0.215), trim)
		if i == bays:
			break
		var a := Vector3(x, 0.2, z)
		var b := a + ALONG * pitch
		var mid := a.lerp(b, 0.5)
		match ward:
			1, 4, 11:
				_beam(a, b + UP * 0.7, 0.095, 0.10, trim)
				if ward != 11:
					_beam(b, a + UP * 0.7, 0.10, 0.10, rail)
			5:
				var tile := mid + UP * 0.35
				_block(tile, Vector3(0.14, 0.54, 0.54), trim, Basis(ACROSS, PI * 0.25))
				_block(tile, Vector3(0.16, 0.23, 0.23), rail, Basis(ACROSS, PI * 0.25))
			8:
				for root: Vector3 in [a, b]:
					_beam(mid, root + UP * 0.7, 0.09, 0.09, trim)
				_beam(mid, mid + UP * 0.7, 0.09, 0.09, trim)
			9:
				_block(mid + UP * 0.18, Vector3(0.18, 0.43, pitch - 0.18), rail)
			_:
				_beam(a + UP * 0.33, b + UP * 0.33, 0.06, 0.06, trim)

func _rushes(x: float, l: float) -> void:
	# Moss catches on the woven edge in uneven clumps.
	for i in 16:
		var z := lerpf(-l + 0.6, l - 0.6, i / 15.0)
		var root := Vector3(x + signf(x) * 0.12, -0.08, z)
		for j in 5:
			var p := root + ALONG * (0.18 * j - 0.36)
			var drop := 0.35 + 0.75 * absf(sin(i * 2.73 + j * 0.83))
			var tip := p - UP * drop + Vector3(signf(x) * 0.14, 0, 0.18)
			_facet(p - ALONG * 0.16, p + ALONG * 0.16, tip, MOSS.darkened(0.07 * j))

func _suspension(x: float, l: float, base: Color, trim: Color) -> void:
	var outside := x + signf(x) * 0.28
	for s: float in [-1.0, 1.0]:
		var foot := Vector3(outside, -0.32, s * l * 0.84)
		var crown := foot + UP * 6.7
		_block(foot + UP * 3.5, Vector3(0.36, 7.0, 0.39), base)
		_block(foot - ACROSS * signf(x) * 0.25, Vector3(0.68, 0.31, 0.58), base)
		_block(crown, Vector3(0.4, 0.28, 0.46), BRASS)
		_beam(crown, Vector3(outside, 0, s * l), 0.1, 0.1, FLAX)
	var last := Vector3(outside, 6.38, -l * 0.84)
	for i in range(1, 25):
		var t := i / 12.0 - 1.0
		var point := Vector3(outside, 1.45 + 4.93 * t * t, l * 0.84 * t)
		_beam(last, point, 0.11, 0.11, FLAX)
		_beam(point, Vector3(outside, -0.29, point.z), 0.05, 0.05, base)
		_block(Vector3(x, -0.31, point.z), Vector3(0.74, 0.16, 0.16), base)
		if i % 2 == 0:
			_facet(last, point, last.lerp(point, 0.37) + Vector3(0.17, -0.74, 0.22),
					trim if i % 4 == 0 else MADDER)
		last = point

func _trestle(x: float, l: float, base: Color, trim: Color) -> void:
	var line := Vector3(x, -3.7, 0)
	_block(line, Vector3(0.38, 0.44, 2.0 * l), base)
	var pitch := 2.0 * l / 10.0
	for i in 10:
		var a := line + ALONG * (-l + i * pitch)
		var b := a + ALONG * pitch
		var peak := a.lerp(b, 0.5) + UP * 3.34
		_beam(a, peak, 0.24, 0.31, trim)
		_beam(b, peak, 0.24, 0.31, trim)
		_block(peak, Vector3(0.51, 0.44, 0.56), base)
		if x > 0.0:
			_block(Vector3(0, a.y, a.z), Vector3(x * 2.0, 0.28, 0.29), base)
		var pin := peak + ACROSS * signf(x) * 0.26
		_facet(pin - ALONG * 0.2, pin + ALONG * 0.2, pin - UP * 0.18, BRASS)

func _masonry(ward: int, x: float, l: float, drop: float, base: Color, road: Color, trim: Color) -> void:
	# A shallow segmental arch, bearing on the banks only. Leave the low
	# river under the market clear even at the outermost voussoirs.
	var last := Vector3(x, -drop, -l)
	for i in range(1, 25):
		var t := i / 12.0 - 1.0
		var edge := Vector3(x, -0.64 - (drop - 0.64) * t * t, l * t)
		var dye := trim if i % 4 == 0 else road
		_beam(last, edge, 0.57, 0.52, dye)
		var depth := -edge.y - 0.47
		_block(Vector3(x, -0.47 - depth * 0.5, edge.z), Vector3(0.38, depth, 0.34), base)
		var face := (last + edge) * 0.5 + ACROSS * signf(x) * 0.30
		if ward == 11:
			for k in 3:
				var icicle := face + ALONG * (0.23 * k - 0.23)
				var tip := icicle - UP * (0.6 + 0.47 * cos(i * 3.2 + k * 5.2))
				_facet(icicle - ALONG * 0.12, icicle, tip, SNOW)
				_facet(icicle, icicle + ALONG * 0.12, tip, Color("8ed5ec"))
		elif ward == 9:
			var hem := Vector3(face.x, -0.12, face.z)
			_facet(hem - ALONG * 0.7, hem + ALONG * 0.7, hem - UP * 0.86,
					MADDER if i % 2 == 0 else trim)
		else:
			_facet(face + UP * 0.18, face + ALONG * 0.29, face - UP * 0.18, base)
			_facet(face + UP * 0.18, face - ALONG * 0.29, face - UP * 0.18, base)
		last = edge

func _orchard(x: float, l: float, base: Color, rail: Color) -> void:
	for s: float in [-1.0, 1.0]:
		var foot := Vector3(x, -2.45, s * (l - 0.6))
		for j in 3:
			_beam(foot, Vector3(x, -0.35, s * (l - 2.2 - j * 2.7)), 0.24, 0.25, base)
	for i in 11:
		var stem := Vector3(x + signf(x) * 0.11, 0.96, (i - 5) * 2.3)
		var fruit := stem - UP * 0.28
		_block(fruit, Vector3(0.12, 0.21, 0.21), rail, Basis(ACROSS, PI * 0.25))
		_facet(stem, stem + ALONG * 0.35 - UP * 0.09, fruit, MOSS)
		_facet(stem, fruit, stem - ALONG * 0.32 - UP * 0.14, MOSS.darkened(0.26))

func _needle(x: float, l: float, base: Color, trim: Color) -> void:
	var outside := x + signf(x) * 0.28
	var crown := Vector3(outside, 8.6, 0)
	_block(Vector3(outside, 3.95, 0), Vector3(0.32, 8.8, 0.36), base)
	_block(Vector3(x, -0.25, 0), Vector3(0.95, 0.41, 1.2), base)
	for s: float in [-1.0, 1.0]:
		_beam(Vector3(outside, 0, 2.2 * s), crown, 0.21, 0.23, base)
		for i in 6:
			var foot := Vector3(outside, -0.27, s * l * (0.12 + i * 0.17))
			_beam(foot, crown - UP * (3.4 - i * 0.66), 0.07, 0.07, trim)
			_block(Vector3(x, -0.27, foot.z), Vector3(0.78, 0.18, 0.24), BRASS)
		var face := crown + ACROSS * signf(x) * 0.19
		_facet(face + UP * 1.6, face + ALONG * s * 0.59, face - UP * 2.8,
				trim if s > 0 else Color("539aa9"))
