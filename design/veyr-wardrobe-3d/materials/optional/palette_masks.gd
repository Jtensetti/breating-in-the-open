extends RefCounted
## Opt in after library.bind and before SkinBatch.attach. Never edit source meshes.
## The batcher excludes these nodes because their shader differs from SURFACE_SHADER.
const MASK_SHADER = preload("masked.gdshader")
const Library = preload("../library.gd")
var plates: Dictionary
var _cache := {}

func _init() -> void:
	var path: String = get_script().resource_path.get_base_dir().path_join("palettes.json")
	plates = JSON.parse_string(FileAccess.get_file_as_string(path))

static func _rgb(v: Array) -> Vector3:
	return Vector3(v[0], v[1], v[2])

static func _match(c: Color, d: Vector3) -> bool:
	return maxf(maxf(absf(c.r - d.x), absf(c.g - d.y)), absf(c.b - d.z)) < 0.008

## Verify the actual Godot importer preserved the triangle mask, including precision.
static func valid_mask(mi: MeshInstance3D, spec: Dictionary) -> bool:
	var a := mi.mesh.surface_get_arrays(0)
	if a[Mesh.ARRAY_COLOR] == null or a[Mesh.ARRAY_INDEX] == null or a[Mesh.ARRAY_TANGENT] == null or a[Mesh.ARRAY_TEX_UV] == null:
		return false
	var colors: PackedColorArray = a[Mesh.ARRAY_COLOR]
	var ids: PackedInt32Array = a[Mesh.ARRAY_INDEX]
	if ids.size() != int(spec.triangles) * 3:
		return false
	var d0 := _rgb(spec.test_linear.front())
	var d1 := _rgb(spec.test_linear.back())
	var has_third := spec.has("third")
	var d2:=Vector3.ZERO
	var d3:=Vector3.ZERO
	if has_third:
		d2=_rgb(spec.third_linear.front())
		d3=_rgb(spec.third_linear.back())
	var mask := PackedByteArray()
	for col in colors:
		var accent:=_match(col,d0) or _match(col,d1)
		var third:=has_third and (_match(col,d2) or _match(col,d3))
		if accent and third:return false
		mask.append(2 if third else 1 if accent else 0)
	var total := 0
	var total_third:=0
	for i in range(0, ids.size(), 3):
		var bit := mask[ids[i]]
		if bit != mask[ids[i+1]] or bit != mask[ids[i+2]]:
			return false
		total += int(bit==1)
		total_third += int(bit==2)
	return total == int(spec.accent_triangles) and total_third==int(spec.get('third_triangles',0))

func _material(lib: Library, spec: Dictionary) -> ShaderMaterial:
	var key := JSON.stringify(spec)
	if _cache.has(key):
		return _cache[key]
	var mat := ShaderMaterial.new()
	mat.shader = MASK_SHADER
	var layers:=["main", "accent", "third"] if spec.has("third") else ["main", "accent"]
	for layer in layers:
		var p := lib.response_profile(spec[layer])
		if p.is_empty():
			return null
		var tex := lib._texture(p.map)
		if tex == null:
			return null
		mat.set_shader_parameter(layer+"_map", tex)
		mat.set_shader_parameter(layer+"_surface", Vector4(p.roughness, p.metallic, p.normal_strength, p.dye_variation))
		mat.set_shader_parameter(layer+"_reaction", Vector4(p.absorbency, p.water_film, p.frost_affinity, p.char_affinity))
	mat.set_shader_parameter("repeats_corrosion", Vector4(spec.main_tiles, lib.profiles[spec.main].corrosion_affinity, spec.accent_tiles, lib.profiles[spec.accent].corrosion_affinity))
	mat.set_shader_parameter("dye_a", _rgb(spec.test_linear.front()))
	mat.set_shader_parameter("dye_b", _rgb(spec.test_linear.back()))
	mat.set_shader_parameter("has_third",spec.has("third"))
	if spec.has("third"):
		mat.set_shader_parameter("dye_c",_rgb(spec.third_linear.front()))
		mat.set_shader_parameter("dye_d",_rgb(spec.third_linear.back()))
		mat.set_shader_parameter("third_repeats_corrosion",Vector2(spec.third_tiles,lib.profiles[spec.third].corrosion_affinity))
	_cache[key] = mat
	return mat

func attach(lib: Library, binding: Dictionary, plate: String, sha: String) -> int:
	if not plates.has(plate) or binding.has("_veyr_batch") or binding.has("_palette_masks"):
		return 0
	var entry: Dictionary = plates[plate]
	if entry.sha256 != sha or lib.roster(plate, "close").get("sha256") != sha:
		return 0
	var planned := {}
	for mi: MeshInstance3D in binding.meshes:
		var name := String(mi.name)
		if not entry.slots.has(name):
			continue
		var old := mi.get_surface_override_material(0) as ShaderMaterial
		if old == null or old.shader != Library.SURFACE_SHADER or not old.resource_name.begins_with("Veyr/composite/"):
			return 0
		var spec: Dictionary = entry.slots[name]
		if not valid_mask(mi,spec):
			return 0
		var mat := _material(lib,spec)
		if mat == null:
			return 0
		planned[mi] = [old,mat]
	if planned.size() != entry.slots.size():
		return 0
	for mi in planned:
		mi.set_surface_override_material(0, planned[mi][1])
	binding["_palette_masks"] = planned
	return planned.size()

func detach(binding: Dictionary) -> bool:
	if binding.has("_veyr_batch") or not binding.has("_palette_masks"):
		return false
	var planned: Dictionary = binding["_palette_masks"]
	for mi in planned:
		if not is_instance_valid(mi) or mi.get_surface_override_material(0) != planned[mi][1]:
			return false
	for mi in planned:
		mi.set_surface_override_material(0, planned[mi][0])
	binding.erase("_palette_masks")
	return true
