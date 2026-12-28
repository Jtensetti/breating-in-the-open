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
