extends RefCounted
## One library per painted wardrobe. Bind after importing the verified GLB.
const Paint = preload("painted.gdshader")
var _roster: Dictionary
var _cache := {}

func _init(roster: Dictionary) -> void:
	_roster = roster

func _material(source: StandardMaterial3D, row: Array) -> ShaderMaterial:
	var key := String(row[0]) + "/" + String(row[1])
	if _cache.has(key):
		return _cache[key]
	var p: Dictionary = _roster.profiles[row[1]]
	var mat := ShaderMaterial.new()
	mat.resource_name = "Veyr/weather/" + key
	mat.shader = Paint
	mat.set_shader_parameter("pigment", source.albedo_texture)
	var scale := 0.0
	if source.normal_enabled:
		mat.set_shader_parameter("surface_orm", source.roughness_texture)
		mat.set_shader_parameter("surface_normal", source.normal_texture)
		scale = source.normal_scale
	mat.set_shader_parameter("dry", Vector4(source.roughness, source.metallic, row[4], scale))
	mat.set_shader_parameter("response", Vector4(p.absorbency, p.water_film, p.frost_affinity, p.char_affinity))
	mat.set_shader_parameter("rust", float(p.corrosion_affinity))
	_cache[key] = mat
	return mat

func _valid(src: StandardMaterial3D, row: Array) -> bool:
	if not src or src.resource_name != row[0] or src.albedo_texture == null:
		return false
	if not src.vertex_color_use_as_albedo or src.vertex_color_is_srgb or src.albedo_color != Color.WHITE:
		return false
	if src.cull_mode != BaseMaterial3D.CULL_DISABLED or src.emission_enabled:
		return false
	if not is_equal_approx(src.roughness, row[2]) or not is_equal_approx(src.metallic, row[3]):
		return false
	if row[4] > 0:
		if src.transparency != BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR or not is_equal_approx(src.alpha_scissor_threshold, row[4]):
			return false
	elif src.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED:
		return false
	if row[0] == "V108 cold store":
		return src.normal_enabled and src.normal_texture != null and src.roughness_texture != null \
			and src.roughness_texture == src.metallic_texture and src.roughness_texture_channel == 1 and src.metallic_texture_channel == 2
	return not src.normal_enabled and src.roughness_texture == null and src.metallic_texture == null

func bind(actor: Node, code: String, sha256: String) -> Dictionary:
	var record: Dictionary = _roster.actors.get(code, {})
	if record.get("sha256") != sha256 or not is_instance_valid(actor):
		return {}
	var ops := []
	var changed := []
	var seen := {}
	for mesh: MeshInstance3D in actor.find_children("*", "MeshInstance3D", true, false):
		var label := String(mesh.name)
		if seen.has(label) or not record.meshes.has(label) or mesh.mesh == null:
			return {}
		seen[label] = true
		var rows: Array = record.meshes[label]
		if mesh.material_override != null or rows.size() != mesh.mesh.get_surface_count():
			return {}
		var affected := false
		for slot in rows.size():
			if rows[slot] == null:
				continue
			var src := mesh.mesh.surface_get_material(slot) as StandardMaterial3D
			if mesh.get_surface_override_material(slot) != null or not _valid(src, rows[slot]):
				return {}
			ops.append([mesh, slot, _material(src, rows[slot])])
			affected = true
		if affected:
			changed.append(mesh)
	if seen.size() != record.meshes.size() or ops.is_empty():
		return {}
	for op in ops:
		op[0].set_surface_override_material(op[1], op[2])
	var state := {"ops":ops,"meshes":changed,"weather":Vector4(-1,-1,-1,-1),"wear":Vector2(-1,-1)}
	set_state(state,Vector4.ZERO,Vector2.ZERO)
	return state

func set_state(binding: Dictionary, weather: Vector4, wear: Vector2) -> bool:
	if binding.is_empty() or not weather.is_finite() or not wear.is_finite():
		return false
	var w := weather.clampf(0.0, 1.0)
	var v := wear.clampf(0.0, 1.0)
	for mesh in binding.meshes:
		if not is_instance_valid(mesh):
			return false
	if binding.weather == w and binding.wear == v:
		return true
	for mesh: MeshInstance3D in binding.meshes:
		mesh.set_instance_shader_parameter("paint_weather", w)
		mesh.set_instance_shader_parameter("paint_wear", v)
	binding.weather = w
	binding.wear = v
	return true

func detach(binding: Dictionary) -> void:
	for op in binding.get("ops", []):
		if is_instance_valid(op[0]) and op[0].get_surface_override_material(op[1]) == op[2]:
			op[0].set_surface_override_material(op[1], null)
	for mesh in binding.get("meshes", []):
		if is_instance_valid(mesh):
			mesh.set_instance_shader_parameter("paint_weather", null)
			mesh.set_instance_shader_parameter("paint_wear", null)
	binding.clear()

func material_count() -> int:
	return _cache.size()
