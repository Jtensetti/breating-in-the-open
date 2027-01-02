extends RefCounted
## Shared library (one for a world). Keep original GLBs immutable.
## Bind BEFORE gameplay. Source hash and surface identity checked before changes.
const SURFACE_SHADER = preload("wardrobe_material.gdshader")
const TIERS := {"close": 0, "40m": 1, "120m": 2}
const FLAGS := {"brand": 1, "blot": 2, "frusen": 4, "kyla": 8, "stel": 16, "skor": 32}
var directory: String
var profiles: Dictionary = {}
var _rosters: Dictionary = {}
var _maps: Dictionary = {}
var _cache: Dictionary = {}
var last_error := ""

func _init(path: String = "") -> void:
	directory = path if not path.is_empty() else get_script().resource_path.get_base_dir()
	var doc := _read(directory.path_join("profiles.json"))
	if doc.get("schema") == 1:
		profiles = doc.get("profiles", {})

func _read(path: String) -> Dictionary:
	if not FileAccess.file_exists(path):
		return {}
	var v: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	return v if v is Dictionary else {}

func roster(plate: String, tier: String) -> Dictionary:
	if plate.is_empty() or not TIERS.has(tier) or not plate.is_valid_identifier() and not plate.is_valid_int():
		return {}
	var slot := tier + "-" + plate.left(1)
	if not _rosters.has(slot):
		var doc := _read(directory.path_join("bindings").path_join(slot + ".json"))
		if doc.get("schema") != 1 or doc.get("tier") != tier:
			return {}
		_rosters[slot] = doc.get("assets", {})
	return _rosters[slot].get(plate, {})

func _texture(name: String) -> Texture2D:
	if _maps.has(name):
		return _maps[name]
	var path := directory.path_join("maps").path_join(name + ".png")
	# Exported projects should package imported PNG resources or raw source data.
	var t: Texture2D
	if ResourceLoader.exists(path):
		t = load(path) as Texture2D
	else:
		var img := Image.load_from_file(path)
		if img == null or img.is_empty():
			return null
		img.generate_mipmaps()
		t = ImageTexture.create_from_image(img)
	if t != null:
		_maps[name] = t
	return t

func _material(family: String, repeats: int, tier: int) -> ShaderMaterial:
	var p: Dictionary = profiles.get(family, {})
	if p.is_empty():
		return null
	var level := tier if repeats > 0 else 2
	var key := "%s/%d/%d" % [family, repeats if level < 2 else 0, level]
	if _cache.has(key):
		return _cache[key]
	var tex := _texture(p.map if level < 2 else "neutral")
	if tex == null:
		return null
	var mat := ShaderMaterial.new()
	mat.resource_name = "Veyr/" + key
	mat.shader = SURFACE_SHADER
	mat.set_shader_parameter("microstructure", tex)
	mat.set_shader_parameter("tile_repeats", float(maxi(1, repeats)))
	mat.set_shader_parameter("base_roughness", float(p.roughness))
	mat.set_shader_parameter("base_metallic", float(p.metallic))
	mat.set_shader_parameter("relief", float(p.normal_strength))
	mat.set_shader_parameter("dye_variation", float(p.dye_variation))
	mat.set_shader_parameter("reaction_a", Vector4(p.absorbency, p.water_film, p.frost_affinity, p.char_affinity))
	mat.set_shader_parameter("corrosion_affinity", float(p.corrosion_affinity))
	mat.set_shader_parameter("detail_tier", level)
	_cache[key] = mat
	return mat

## Transactional binding: zero scene mutations if a stale/unknown surface is found.
## source_sha is the verified SHA256 of the actual GLB bytes (not a caller guess).
## Result includes an actor-scoped controller stored by the caller, not by the library.
func bind(actor: Node, plate: String, tier: String, source_sha: String) -> Dictionary:
	last_error = ""
	var entry := roster(plate, tier)
	if entry.is_empty() or entry.get("sha256") != source_sha or profiles.is_empty():
		last_error = "missing/stale binding: " + plate + "/" + tier
		return {}
	var planned: Array[Dictionary] = []
	var affected: Array[MeshInstance3D] = []
	var seen: Dictionary = {}
	var preserved := 0
	var reviews := 0
	for node in actor.find_children("*", "MeshInstance3D", true, false):
		var mi := node as MeshInstance3D
		var rows: Array = entry.meshes.get(String(mi.name), [])
		if rows.is_empty() or mi.mesh == null or rows.size() != mi.mesh.get_surface_count() or seen.has(String(mi.name)):
			last_error = "mesh identity/count: " + String(mi.name)
			return {}
		if mi.material_override != null:
			last_error = "whole mesh override: " + String(mi.name)
			return {}
		seen[String(mi.name)] = true
		var changed := false
		for i in rows.size():
			var row: Array = rows[i]
			var source := mi.mesh.surface_get_material(i) as StandardMaterial3D
			if source == null or source.resource_name != String(row[0]) or mi.get_surface_override_material(i) != null:
				last_error = "source material/order: %s/%d" % [mi.name, i]
				return {}
			if row[3] not in ["semantic", "standard-metal", "source-reviewed"]:
				reviews += 1
			if row[3] == "preserve-authored":
				preserved += 1
				continue
			# Check the actual importer contract before replacing.
			if not source.vertex_color_use_as_albedo or source.vertex_color_is_srgb or source.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED or source.albedo_texture != null or source.cull_mode != BaseMaterial3D.CULL_DISABLED:
				last_error = "unsupported source rendering: %s/%d" % [mi.name, i]
				return {}
			if int(row[2]) > 0 and tier == "close":
				var a: Array = mi.mesh.surface_get_arrays(i)
				if a[Mesh.ARRAY_TANGENT] == null or a[Mesh.ARRAY_TEX_UV] == null:
					last_error = "missing imported tangent/UV: %s/%d" % [mi.name, i]
					return {}
			var mat := _material(String(row[1]), int(row[2]), TIERS[tier])
			if mat == null:
				last_error = "material load: " + String(row[1])
				return {}
			planned.append({"mesh": mi, "slot": i, "material": mat})
			changed = true
		if changed:
			affected.append(mi)
	if seen.size() != entry.meshes.size():
		last_error = "incomplete mesh roster: " + plate
		return {}
	for op in planned:
		op.mesh.set_surface_override_material(op.slot, op.material)
	return {"meshes": affected, "replaced": planned.size(), "preserved": preserved, "review": reviews,
		"weather": Vector4(-1,-1,-1,-1), "wear": Vector2(-1,-1)}

## Caller supplies authoritative normalized presentation state; no chemistry/gameplay mutation.
## State changes are quantized and transmitted only when changed. No per-actor material clone.
func set_state(actor_binding: Dictionary, weather: Vector4, wear: Vector2) -> bool:
	if not actor_binding.has("meshes") or not weather.is_finite() or not wear.is_finite():
		return false
	var w := Vector4(_unit(weather.x), _unit(weather.y), _unit(weather.z), _unit(weather.w))
	var v := Vector2(_unit(wear.x), _unit(wear.y))
	if actor_binding.weather == w and actor_binding.wear == v:
		return true
	for mesh in actor_binding.meshes:
		if not is_instance_valid(mesh):
			return false
	for mesh: MeshInstance3D in actor_binding.meshes:
		if actor_binding.weather != w:
			mesh.set_instance_shader_parameter("veyr_weather", w)
		if actor_binding.wear != v:
			mesh.set_instance_shader_parameter("veyr_wear", v)
	actor_binding.weather = w
	actor_binding.wear = v
	return true

static func _unit(v: float) -> float:
	return roundf(clampf(v, 0.0, 1.0) * 255.0) / 255.0

## Existing Kärna bit flags. BRAND is active burning, NOT accumulated char.
## Surface snow, water films, permanent wear, corrosion come from explicit trusted state.
func set_kemi_flags(binding: Dictionary, flags: int, snow: float, char_amount: float, dirt: float, corrosion: float) -> bool:
	return set_state(binding, Vector4(float(bool(flags & FLAGS.blot)), float(bool(flags & FLAGS.frusen)), snow, char_amount), Vector2(dirt, corrosion))

## Presentation/contact coefficients. These are not authoritative gameplay mass,
## electric conductivity, heat transfer or damage values and do not register a bone chain.
func response_profile(family: String) -> Dictionary:
	return profiles.get(family, {}).duplicate(true)

func cache_metrics() -> Dictionary:
	return {"shared_materials": _cache.size(), "shared_maps": _maps.size()}
