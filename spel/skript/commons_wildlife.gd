extends Node3D
## A single reusable flock. No remote simulation, collision or drops.
enum Kind { MOTH, DARTER, SWIFT, CAVE, SNOW, COPPER }
const WING := [Color("ffb748"), Color("47d7ac"), Color("3b344a"), Color("a1ece5"), Color("d9f3ff"), Color("ed8541")]
const BELLY := [Color("612939"), Color("175962"), Color("fff4db"), Color("7d6ac6"), Color("54609b"), Color("596229")]
const SCALE := [0.105, 0.13, 0.32, 0.155, 0.125, 0.095]
const RATE := [1.35, 1.8, 3.2, 0.95, 0.7, 2.2]
const LIMIT := 8
const HOME := [Kind.MOTH, Kind.DARTER, Kind.SNOW, Kind.COPPER]
var _centres := PackedVector3Array()
var _kinds := PackedInt32Array()
var _last := Vector3.INF
var _active := -1
var _time := 0.0
var _alarm := 0.0
var _flock := MultiMesh.new()
var _paint := StandardMaterial3D.new()

func _ready() -> void:
	var shape := SphereMesh.new()
	shape.radial_segments = 8
	shape.rings = 3
	_paint.vertex_color_use_as_albedo = true
	_paint.roughness = 0.85
	shape.material = _paint
	_flock.transform_format = MultiMesh.TRANSFORM_3D
	_flock.use_colors = true
	_flock.mesh = shape
	_flock.instance_count = LIMIT * 3
	_flock.visible_instance_count = 0
	var batch := MultiMeshInstance3D.new()
	batch.multimesh = _flock
	batch.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(batch)

func _place(p: Vector3, kind: int) -> void:
	_centres.append(p)
	_kinds.append(kind)

func _index(game: Node3D) -> void:
	var atlas: Dictionary = game.tabeller.atlas
	for i in game.tabeller.byar.size():
		var v: Vector2 = game.tabeller.byar[i]
		_place(Vector3(v.x + 7.0, game.varld.hojd(v.x + 7.0, v.y), v.y), HOME[i])
	for i in atlas.kust.size():
		var port: Array = atlas.kust[i]
		var harbour: Vector2 = port[1]
		var bend: Vector2 = harbour.lerp(port[4], 0.32)
		var yard: Dictionary = atlas.yards[i]
		var kind: int = Kind[yard.flock.to_upper()]
		# The lee of the load, at least one full wing span off its edge.
		var back := Vector3(yard.back.x,0,yard.back.y)
		_place(yard.site + back * 5.2, kind)
		_place(Vector3(bend.x, game.varld.hojd(bend.x, bend.y), bend.y), kind)
		if i < atlas.get("ward_centres", []).size():
			var centre: Vector3 = atlas.ward_centres[i]
			# The pass at High Trestle enters from a different bearing.
			# Stay in the central square instead of extrapolating a road.
			_place(centre, kind)
	# Swifts dip over the flat landing, avoiding steep unsurveyed rims.
	for i in atlas.oar.size():
		var island: Array = atlas.oar[i]
		if i > 0 and (island[3] < 18.0 or i % 3 != 0):
			continue
		var land: Vector2 = island[1]
		_place(Vector3(land.x, island[2], land.y), Kind.SWIFT)
	# At the end of the cleft, over the sorting ledge on the Crooked Loom.
	_place(atlas.loom_shelf, Kind.SWIFT)
	for i in atlas.deep_sites.size():
		var entry: Vector2 = atlas.deep_sites[i][1]
		var quay: Vector2 = atlas.regional_lifts[i][1]
		var lane := entry.move_toward(quay, 16.0)
		_place(Vector3(lane.x, atlas.deep_sites[i][2], lane.y), Kind.CAVE)

func _select(game: Node3D, p: Vector3) -> void:
	var closest := -1
	var best := 42.0 * 42.0
	for i in _centres.size():
		var d := p.distance_squared_to(_centres[i])
		if d < best:
			closest = i
			best = d
	if _active == closest:
		return
	_active = closest
	_alarm = 0.0
	if _active < 0:
		_flock.visible_instance_count = 0
		return
	var kind := _kinds[_active]
	var anchor := _centres[_active]
	# Query collision terrain only in the cave the traveller has entered.
	if kind == Kind.CAVE:
		anchor.y = game.varld.cave_floor(anchor.x, anchor.z)
	position = anchor
	_paint.emission_enabled = kind == Kind.CAVE
	_paint.emission = Color("285e6f")
	_flock.visible_instance_count = 3 * (3 + _active % (LIMIT - 2))
	for i in _flock.visible_instance_count:
		_flock.set_instance_color(i, BELLY[kind] if i % 3 == 0 else WING[kind])

func update(game: Node3D, p: Vector3, dt: float) -> void:
	if not game.inne or not game.gard.visible:
		_flock.visible_instance_count = 0
		_active = -1
		_last = Vector3.INF
		return
	if _centres.is_empty():
		_index(game)
	if p.distance_squared_to(_last) > 4.0:
		_last = p
		_select(game, p)
	if _active < 0:
		return
	var quiet: bool = Val.v.mindre_rorelse
	_time += dt * (0.32 if quiet else 1.0)
	var startled := not quiet and p.distance_squared_to(position) < 4.0 * 4.0
	_alarm = move_toward(_alarm, 1.0 if startled else 0.0, dt * (2.8 if startled else 0.45))
	var kind := _kinds[_active]
	for i: int in range(0, _flock.visible_instance_count, 3):
		var phase := i * 2.031 + _active
		var radius := 1.15 + 0.33 * (i % 7)
		var angle: float = phase + _time * RATE[kind] / radius
		var height := (3.5 if kind == Kind.SWIFT else 1.25) + 0.42 * sin(angle * 2.0 + phase)
		if kind == Kind.DARTER:
			# Short dashes over the verge alternate with hovering.
			angle += 0.48 * sin(angle * 2.0)
			height = 0.78 + 0.16 * sin(phase + _time * 1.8)
		elif kind == Kind.SNOW:
			height = 1.35 + 0.84 * sin(_time + phase)
		elif kind == Kind.COPPER:
			height += 0.9 * pow(maxf(0.0, sin(phase + _time * 1.7)), 4.0)
		var centre := Vector3(cos(angle) * radius, height + 1.7 * _alarm, sin(angle) * radius)
		var body := Basis(Vector3.UP, -angle)
		var size: float = SCALE[kind] * (1.0 + 0.07 * (i % 4))
		var length := 1.95 if kind == Kind.DARTER else 1.15
		_flock.set_instance_transform(i, Transform3D(body.scaled_local(Vector3(0.39, 0.42, length) * size), centre))
		var flap := 0.18 + 0.83 * sin(_time * (12.0 if kind == Kind.SWIFT else 31.0) + phase)
		if kind == Kind.SWIFT and cos(angle) < 0.3:
			flap = 0.19
		for side in [-1, 1]:
			var wing := body * Basis(Vector3.FORWARD, float(side) * flap)
			var tip := centre + wing.x * (float(side) * size * 0.61)
			var width := 0.31 if kind == Kind.DARTER else 0.76
			_flock.set_instance_transform(i + (1 if side < 0 else 2), Transform3D(wing.scaled_local(Vector3(1.34, 0.095, width) * size), tip))
