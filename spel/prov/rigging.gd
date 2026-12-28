extends Node3D
# Check the actual workshop, using the native lane and heights. The rays
# below only test terrain clearance. A rendered frame is a separate check.
const District := preload("res://skript/sodra.gd")
# The dummy renderer returns identity for every MultiMesh transform. Record
# the exact transforms submitted by the district before the upload instead.
class Surveyed extends District:
	var placements := {}
	func _ut(distance: float) -> void:
		if _plats.name in ["CallBeam", "WholeClapper", "ClayPattern", "NellasPan", "PanMallet"]:
			var records := {}
			for key: String in _hog:
				records[key.get_slice(":", 0)] = _hog[key][0].duplicate()
			placements[_plats.name] = records
		super._ut(distance)

var failed := false

func check(condition: bool, message: String) -> void:
	if not condition:
		push_error(message)
		failed = true

func eye_at(map: Varldsvy, station: float) -> Vector3:
	var p := District.KETTLE
	for q in map.foundry_lane():
		var length := p.distance_to(q)
		if station <= length:
			p = p.lerp(q, station / length)
			break
		station -= length
		p = q
	return Vector3(p.x, map.hojd(p.x, p.y) + 1.6, p.y)

func clearance(map: Varldsvy, eye: Vector3, target: Vector3) -> float:
	var steps := ceili(eye.distance_to(target) * 2.0)
	var margin := INF
	for i in range(1, steps):
		var p := eye.lerp(target, float(i) / steps)
		margin = minf(margin, p.y - map.hojd(p.x, p.z))
	return margin

# Measure against the chord between the actual rope vertices. Even at
# minimum flutter, pressure must reverse the side on which a panel fills.
# The idle weave matters most when motion is reduced to 35 percent.
func check_fill(points: PackedVector3Array, uv: PackedVector2Array, colour: PackedColorArray, key: String) -> void:
	var minimum := INF
	for u: float in [0.25, 0.5, 0.75]:
		var inner := points[uv.find(Vector2(0.0, u))]
		var outer := points[uv.find(Vector2(1.0, u))]
		var centre := uv.find(Vector2(0.5, u))
		check(centre >= 0, "missing centre of canvas")
		var p := points[centre]
		var radial := Vector3(p.x, 0.0, p.z).normalized()
		for motion: float in [1.0, 0.35]:
			for pressure: float in [-1.0, 1.0]:
				var wind := radial * pressure
				var filled := p + wind * (1.65 - 0.22) * colour[centre].a * motion
				var offset := filled - inner.lerp(outer, 0.5)
				var across := District.CASTING_FACE.dot(offset) * signf(District.CASTING_FACE.dot(wind))
				minimum = minf(minimum, across)
				check(across > 0.1, "%s inverted at %.2f, motion %.2f, pressure %+.1f, offset %.3f" % [key, u, motion, pressure, across])
	print("%s minimum downwind depth %.3f m" % [key, minimum])

# Distance from the centre of the clapper to the nearest bell triangle.
# Include open edges at the mouth, where a plane projection alone can miss.
func wall_distance(point: Vector3, faces: PackedVector3Array) -> float:
	var nearest := INF
	for k in range(0, faces.size(), 3):
		var a := faces[k]
		var b := faces[k+1]
		var c := faces[k+2]
		var n := (b - a).cross(c - a).normalized()
		var projected := point - n * n.dot(point - a)
		if (b-a).cross(projected-a).dot(n) >= 0.0 and (c-b).cross(projected-b).dot(n) >= 0.0 and (a-c).cross(projected-c).dot(n) >= 0.0:
			nearest = minf(nearest, projected.distance_to(point))
		else:
			nearest = minf(nearest, Geometry3D.get_closest_point_to_segment(point, a, b).distance_to(point))
			nearest = minf(nearest, Geometry3D.get_closest_point_to_segment(point, b, c).distance_to(point))
			nearest = minf(nearest, Geometry3D.get_closest_point_to_segment(point, c, a).distance_to(point))
	return nearest

func check_mallet(district: Surveyed, pan: Node3D, mallet: Node3D, origin: Vector3) -> void:
	var rim: Transform3D = district.placements.NellasPan.ring[0]
	var bowl: Transform3D = district.placements.NellasPan.skal[0]
	var tip: Transform3D = district.placements.PanMallet.klot[0]
	var ring: ArrayMesh = district._former["ring"]
	var shell: ArrayMesh = district._former["skal"]
	var lip := (pan.transform * rim) * ring.get_faces()
	var surface := (pan.transform * bowl) * shell.get_faces()
	var radius := tip.basis.x.length()
	var minimum := INF
	var shell_gap := INF
	var at_impact := INF
	var resting := INF
	for step in range(-16, 97):
		var now := 43.0 + step / 24.0
		district._alarm_tick(origin, now, false, false)
		var head := mallet.transform * tip.origin
		var gap := wall_distance(head, lip) - radius
		minimum = minf(minimum, gap)
		shell_gap = minf(shell_gap, wall_distance(head, surface) - radius)
		if step == 0: at_impact = gap
		if step == 96: resting = gap
	check(minimum >= -0.001 and absf(at_impact) < 0.001 and resting > 0.2, "mallet misses or penetrates the rim")
	check(shell_gap >= -0.001, "mallet passes through the bowl")
	print("Pan rim gap at contact %.5f m, minimum %.5f m, bowl %.5f m, rest %.4f m" % [at_impact, minimum, shell_gap, resting])
	district._alarm_tick(origin, 85.99, false, true)
	check(mallet.basis.is_equal_approx(pan.basis), "mallet moving with reduced motion")

func check_alarm(district: Surveyed) -> void:
	var mallet := district.get_node("PanMallet") as Node3D
	var pan := district.get_node("NellasPan") as Node3D
	var pattern := district.get_node("ClayPattern") as Node3D
	var clapper := district.get_node("WholeClapper") as Node3D
	var frame := district.get_node("CallBeam") as Node3D
	var origin: Vector3 = district._resonans
	var far := origin + Vector3.RIGHT * 220.0
	var count := district.get_child_count()
	check(pan.visible and not pattern.visible and not clapper.visible and not mallet.visible, "alarm already delivered")
	check(not district._alarm_tick(origin, 42.8, false, false), "pattern rings before the stroke")
	check(pan.visible and pattern.visible and not clapper.visible and mallet.visible, "pattern or mallet hidden")
	check(district._alarm_tick(origin, 43.0, false, false), "no cracked stroke")
	check(not district._alarm_tick(far, 43.2, false, false), "audible too far away")
	check(not district._alarm_tick(origin, 43.3, false, false), "walking into range repeats the stroke")
	check_mallet(district, pan, mallet, origin)
	check(not district._alarm_tick(far, 86.0, true, false), "delivery heard from another island")
	check(not pan.visible and not pattern.visible and clapper.visible and not mallet.visible, "intact clapper did not replace the pan")
	check(not district._alarm_tick(origin, 86.5, true, false), "return after delivery rings again")
	check(district._alarm_tick(origin, 129.0, true, false), "no clear stroke")
	check(not district._alarm_tick(origin, 129.0, true, false), "duplicate clear stroke")
	var body: ArrayMesh = district._former["klocka"]
	var faces := PackedVector3Array()
	for child: MultiMeshInstance3D in frame.get_children():
		if child.multimesh.mesh == body:
			var local: Transform3D = district.placements.CallBeam.klocka[0]
			faces = (frame.transform * local) * body.get_faces()
	check(not faces.is_empty(), "bell absent")
	var ball: Transform3D = district.placements.WholeClapper.klot[0]
	var radius := ball.basis.x.length()
	check(absf(ball.origin.length() - District.STRIKER_LENGTH) < 0.0001, "wrong suspension length")
	check(absf(radius - District.STRIKER_RADIUS) < 0.0001, "wrong clapper radius")
	var low := INF
	var at_impact := INF
	var resting := INF
	for step in range(-16, 97):
		var clock := 129.0 + step / 24.0
		district._alarm_tick(origin, clock, true, false)
		var head := clapper.transform * ball.origin
		var gap := wall_distance(head, faces) - radius
		low = minf(low, gap)
		if step == 0: at_impact = gap
		if step == 96: resting = gap
	check(low >= -0.001 and absf(at_impact) < 0.001 and resting > 0.4, "clapper misses the lip or passes through bronze")
	print("Alarm lip gap at contact %.5f m, minimum %.5f m, rest %.4f m" % [at_impact, low, resting])
	check(district._alarm_tick(origin, 172.0, true, true), "reduced motion silences the village")
	check(clapper.basis.is_equal_approx(frame.basis), "clapper moving with reduced motion")
	district._alarm_tick(origin, 0.0, null, false)
	check(pan.visible and not pattern.visible and not clapper.visible and not mallet.visible, "old cycle left a second delivery")
	check(district.get_child_count() == count, "return duplicates alarm meshes")
	var cracked := int(Ljud.spelade.get("sprucken", 0))
	var clear := int(Ljud.spelade.get("gjuten", 0))
	district.steg(origin, 42.8, false)
	district.steg(origin, 43.1, false)
	district.steg(far, 43.2, false)
	district.steg(origin, 43.3, false)
	district.steg(far, 86.0, false)
	district.steg(origin, 86.1, false)
	district.steg(origin, 86.2, true)
	district.steg(origin, 129.0, true)
	district.steg(origin, 129.1, true)
	district.steg(origin, 172.0, null)
	check(int(Ljud.spelade.get("sprucken", 0)) == cracked + 1, "wrong pan sound count")
	check(int(Ljud.spelade.get("gjuten", 0)) == clear + 1, "wrong bell sound count")
	print("Alarm audio requests · pan %d · bell %d" % [int(Ljud.spelade.get("sprucken", 0)) - cracked, int(Ljud.spelade.get("gjuten", 0)) - clear])

func _ready() -> void:
	# Let the autoloads finish starting their streams before shutdown.
	await get_tree().create_timer(0.55).timeout
	var map := Varldsvy.new()
	add_child(map)
	var district := Surveyed.new()
	add_child(district)
	district.bygg(map)
	check_alarm(district)
	var m := district._mark(District.FOUNDRY)
	var sides := {"MendedYard": -1.0, "MasterYard": 1.0}
	for key: String in sides:
		var cloth := district.get_node("Bellfoundry/" + key) as MeshInstance3D
		var side: float = sides[key]
		var material := cloth.material_override as ShaderMaterial
		check(material.shader == District.CASTING_CANVAS and material.get_shader_parameter("yard_side") == side, "wrong panel")
		check(is_zero_approx(cloth.visibility_range_end) and cloth.extra_cull_margin >= 1.87, "wind clips the canvas")
		var mesh := cloth.mesh.surface_get_arrays(0)
		var points: PackedVector3Array = mesh[Mesh.ARRAY_VERTEX]
		var uv: PackedVector2Array = mesh[Mesh.ARRAY_TEX_UV]
		var colour: PackedColorArray = mesh[Mesh.ARRAY_COLOR]
		check_fill(points, uv, colour, key)
		var peak := 0.0
		var halfway := 0.0
		check(points.size() == 24 * 18 * 6, "incomplete canvas")
		for i in points.size():
			var p := points[i] - m
			check(p.is_finite() and p.y > 16.9, "loose canvas below the yard")
			check(p.dot(District.CASTING_AXIS) * side > 1.17, "closed central seam")
			peak = maxf(peak, p.y)
			halfway = maxf(halfway, colour[i].a)
			if uv[i].x == 0.0 or uv[i].x == 1.0 or uv[i].y == 0.0 or uv[i].y == 1.0:
				check(is_zero_approx(colour[i].a), "a tied rope moves")
			if i % 3 == 0:
				check((points[i+1]-points[i]).cross(points[i+2]-points[i]).length() > 0.001, "collapsed triangle")
		check(absf(peak - (29.0 if side < 0.0 else 32.5)) < 0.01 and halfway > 0.99, "canvas height or pressure weight")
		for station in [70, 130, 170]:
			var eye := eye_at(map, station)
			var margin := clearance(map, eye, District._sail_point(m, side, 0.0, 0.0))
			print("%s at %d m, %d triangles, crest %.1f m, minimum ground clearance %.3f m" % [key, station, points.size()/3, peak, margin])
			check(margin > 0.0, "terrain masks the high bearing")
	await Ljud.stoppa()
	await get_tree().create_timer(0.40).timeout
	get_tree().quit(1 if failed else 0)
