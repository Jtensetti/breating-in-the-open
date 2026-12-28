extends Node3D
# Check the actual workshop, using the native lane and heights. The rays
# below only test terrain clearance. A rendered frame is a separate check.
const District := preload("res://skript/sodra.gd")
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

func _ready() -> void:
	# Let the autoloads finish starting their streams before shutdown.
	await get_tree().create_timer(0.55).timeout
	var map := Varldsvy.new()
	add_child(map)
	var district := District.new()
	add_child(district)
	district.bygg(map)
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
