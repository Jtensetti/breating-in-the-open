extends Node3D
## A unit-radius limestone dial. Local +Z points toward the front diamond.


func _piece(shape: Mesh, tint: Color, level: float) -> StandardMaterial3D:
	var part := MeshInstance3D.new()
	part.mesh = shape
	part.position.y = level
	part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var finish := StandardMaterial3D.new()
	finish.albedo_color = tint
	finish.roughness = 0.87
	part.material_override = finish
	add_child(part)
	return finish


func _tier(top: float, base: float, thickness: float, y: float, tint: String) -> void:
	var shape := CylinderMesh.new()
	shape.top_radius = top
	shape.bottom_radius = base
	shape.radial_segments = 96
	shape.height = thickness
	_piece(shape, Color(tint), y - thickness * 0.5)


func _polar(angle: float, radius: float) -> Vector3:
	return Vector3(sin(angle) * radius, 0, cos(angle) * radius)


func _quad(face: ImmediateMesh, a: Vector3, b: Vector3, c: Vector3, d: Vector3) -> void:
	for point: Vector3 in [a, b, c, a, c, d]:
		face.surface_set_normal(Vector3.UP)
		face.surface_add_vertex(point)


func _ready() -> void:
	_tier(0.975, 1.0, 0.036, 0, "eddcba")
	_tier(1, 1, 0.017, -0.036, "c89247")
	_tier(0.994, 0.975, 0.048, -0.053, "33545a")
	_tier(0.975, 0.94, 0.016, -0.101, "896944")
	var dial := ImmediateMesh.new()
	dial.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in range(96):
		var angle := TAU * i / 96.0
		var next := TAU * (i + 1) / 96.0
		_quad(dial, _polar(angle, 0.937), _polar(angle, 0.948),
			_polar(next, 0.948), _polar(next, 0.937))
		if i % 24 == 0:
			_quad(dial, _polar(angle, 0.936), _polar(angle - 0.044, 0.86),
				_polar(angle, 0.74 if i == 0 else 0.79), _polar(angle + 0.044, 0.86))
		else:
			var length := 0.058 if i % 4 == 0 else 0.019
			_quad(dial, _polar(angle - 0.006, 0.922), _polar(angle + 0.006, 0.922),
				_polar(angle + 0.004, 0.922 - length), _polar(angle - 0.004, 0.922 - length))
	dial.surface_end()
	_piece(dial, Color("a4733a"), 0.001).cull_mode = BaseMaterial3D.CULL_DISABLED
	_haze(2.85, -0.12, Color("6b4525b0"), 0.66)
	_haze(1.7, 0.002, Color("7742235c"), 0.06)


func _haze(width: float, level: float, tint: Color, opaque: float) -> void:
	var gradient := Gradient.new()
	gradient.offsets = PackedFloat32Array([0.0, opaque, 0.5 + opaque * 0.5, 1.0])
	gradient.colors = PackedColorArray([tint, tint, Color(tint, tint.a * 0.2), Color(tint, 0)])
	var texture := GradientTexture2D.new()
	texture.gradient = gradient
	texture.fill = GradientTexture2D.FILL_RADIAL
	texture.fill_from = Vector2(0.5, 0.5)
	texture.fill_to = Vector2(1, 0.5)
	texture.width = 192
	texture.height = 192
	var disc := PlaneMesh.new()
	disc.size = Vector2.ONE * width
	var finish := _piece(disc, Color.WHITE, level)
	finish.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	finish.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	finish.albedo_texture = texture
