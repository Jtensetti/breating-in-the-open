extends Node3D
## Headless streaming and mesh check, including vertical separation.
const Lines := preload("res://skript/rescue_lines.gd")
var checks := 0
var failures := 0
var lines := Lines.new()

func check(ok: bool, why: String) -> void:
	checks += 1
	if not ok:
		push_error(why)
		failures += 1

func _inspect(i: int, base: Vector3, front: Vector3) -> void:
	lines.step(0.016,true,base,false,7 ^ (1 << i),22.0)
	check(lines.get_child_count() == 1, "Expected one roadside mesh")
	if not lines.get_child_count(): return
	var sign := lines.get_child(0) as MeshInstance3D
	check(sign.global_position.is_equal_approx(base) and sign.global_basis.z.is_equal_approx(front)
			and is_equal_approx(sign.global_basis.determinant(),1.0), "Misplaced stop")
	var mesh := sign.mesh
	var bounds := mesh.get_aabb()
	check(absf(bounds.position.y) < 0.02 and bounds.end.y > 1.8 and bounds.end.y < 2.5
			and bounds.size.x > 1.1 and bounds.size.x < 2.0, "Sign scale or contact with ground")
	var triangles := mesh.get_faces()
	check(mesh.get_surface_count() == 1 and triangles.size() > 300 and triangles.size() < 3000, "Mesh budget")
	for j in range(0,triangles.size(),3):
		var n := (triangles[j+1]-triangles[j]).cross(triangles[j+2]-triangles[j])
		if not n.is_finite() or n.is_zero_approx():
			check(false,"Degenerate triangle in stop %d" % i)
			break
	var arrays := mesh.surface_get_arrays(0)
	var wool := 0
	var salt := 0
	var glass := 0
	var rings := [0,0,0]
	for k in arrays[Mesh.ARRAY_VERTEX].size():
		var vertex: Vector3 = arrays[Mesh.ARRAY_VERTEX][k]
		var tag: float = arrays[Mesh.ARRAY_COLOR][k].a
		if tag < 0.55: wool += 1
		if absf(tag-0.8) < 0.02: salt += 1
		if absf(tag-0.7) < 0.02: glass += 1
		if absf(vertex.z-0.16) > 0.001: continue
		for r in 3:
			var radius := vertex.distance_to(Vector3((r-1)*0.215,1.393,0.16))
			if absf(radius-0.096)<0.001 or absf(radius-0.068)<0.001: rings[r] += 1
	check(rings == [96,96,96], "Three matching copper rings")
	check(glass > 0 and wool == (96 if i == 1 else 32) and (salt > 0) == (i == 2), "Missing cloth, salt or lamp")
	var paint := mesh.surface_get_material(0) as ShaderMaterial
	check(paint.get_shader_parameter("motion") == 1.0 and paint.get_shader_parameter("wick") == 0.0, "Someone else's light")
	lines.step(0.016,true,base,true,1 << i,12.0)
	var noon: float = paint.get_shader_parameter("wick")
	check(paint.get_shader_parameter("motion") == 0.0 and noon > 0, "Reduced motion or discovery")
	lines.step(0.016,true,base,true,1 << i,0.0)
	check(paint.get_shader_parameter("wick") > noon, "No night light")
	lines.step(0.016,false,base,true,7,0.0)
	check(not sign.visible, "Visible indoors")
	lines.step(0.016,true,base+front*108.0,false,0,12.0)
	check(is_instance_valid(sign) and sign.visible and paint.get_shader_parameter("wick") == 0.0, "Hysteresis or stale lamp")
	print("Stop %d: %d triangles, %d wool vertices, %d salt vertices" % [i,triangles.size()/3,wool,salt])

func _ready() -> void:
	await get_tree().create_timer(0.55).timeout
	add_child(lines)
	var stops := [
		[Vector3(10,0,-12),Vector3.RIGHT],
		[Vector3(10,500,-12),Vector3(0.8,0,-0.6)],
		[Vector3(10,-250,-12),Vector3.BACK],
	]
	lines.setup({"rescue_lines":stops})
	lines.step(0.016,true,Vector3(10,0,90),true,0,12.0)
	check(lines.get_child_count() == 0, "Premature load")
	for i in 3: _inspect(i,stops[i][0],stops[i][1])
	lines.step(0.016,true,Vector3(10,-380,-12),false,7,12.0)
	check(lines.get_child_count() == 0, "Distant stop kept alive")
	lines.step(0.016,true,stops[0][0],false,7,12.0)
	lines.setup({})
	lines.step(0.016,true,stops[0][0],false,7,12.0)
	check(lines.get_child_count() == 0, "Stale atlas")
	# Read the actual world positions through the same native bridge as the game.
	var atlas: Dictionary = Varldsvy.tabeller().atlas
	var actual: Array = atlas.get("rescue_lines", [])
	check(actual.size() == 3, "Missing stops in game atlas")
	lines.setup(atlas)
	for i in actual.size():
		var base: Vector3 = actual[i][0]
		var front: Vector3 = actual[i][1]
		check(base.is_finite() and front.is_normalized() and is_zero_approx(front.y), "Invalid axis")
		check((i == 0 and absf(base.y) < 150.0) or (i == 1 and base.y > 150.0)
			or (i == 2 and base.y < -300.0), "Misplaced layer")
		_inspect(i,base,front)
	var speakers := ["neighbour_2_1", "white_fleece", "lid_salt"]
	for seen in 8:
		check(lines.reply("neighbour_2_0",seen) == "", "Unrelated voice overwritten")
		for i in 3:
			var voice: String = speakers[i]
			var key := lines.reply(voice,seen)
			if not seen:
				check(key.is_empty(), "Ordinary dialogue missing")
				continue
			var suffix := "_home" if seen == 7 else ("_wool" if (seen & (1 << i)) else "_trail")
			check(key == voice + suffix and Text.finns(key), "Wrong witness for this reader")
	print("Rescue lines: %d checks, %d failures" % [checks,failures])
	await Ljud.stoppa()
	await get_tree().create_timer(0.4).timeout
	get_tree().quit(1 if failures else 0)
