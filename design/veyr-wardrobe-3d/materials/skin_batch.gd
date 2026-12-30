extends RefCounted
## Opt-in pre-spawn optimization for unmodified, material-bound Veyr close rigs.
## The source nodes stay available for fitting and an exact, reversible fallback.
## Use one batcher for a pool of actors instantiated from shared mesh resources.
const Library = preload("library.gd")
const CHANNELS := Mesh.ARRAY_FORMAT_VERTEX | Mesh.ARRAY_FORMAT_NORMAL | Mesh.ARRAY_FORMAT_TANGENT | Mesh.ARRAY_FORMAT_COLOR | Mesh.ARRAY_FORMAT_TEX_UV | Mesh.ARRAY_FORMAT_BONES | Mesh.ARRAY_FORMAT_WEIGHTS | Mesh.ARRAY_FORMAT_INDEX
const SETTINGS := [
	&"layers", &"cast_shadow", &"extra_cull_margin", &"gi_mode", &"ignore_occlusion_culling",
	&"lod_bias", &"visibility_range_begin", &"visibility_range_end",
	&"visibility_range_begin_margin", &"visibility_range_end_margin", &"visibility_range_fade_mode",
	&"sorting_offset", &"sorting_use_aabb_center", &"transparency"
]
# Keys contain instance IDs only. Entries do not keep source meshes or merged meshes alive.
var _cache: Dictionary = {}
var last_error := ""

## Drop compiled entries before reloading or editing shared mesh resources in place.
func clear_cache() -> void:
	_cache.clear()

func _settings(mi: MeshInstance3D) -> Array:
	var result := []
	for prop in SETTINGS:
		result.append(mi.get(prop))
	return result

func _eligible(mi: MeshInstance3D, rig: Skeleton3D) -> bool:
	if mi.get_parent() != rig or mi.skeleton != NodePath("..") or mi.skin == null:
		return false
	if mi.top_level or mi.transform != Transform3D.IDENTITY or not mi.visible or mi.get_child_count() != 0:
		return false
	if mi.material_override != null or mi.material_overlay != null or mi.get_script() != null:
		return false
	if mi.custom_aabb != AABB() or not mi.visibility_parent.is_empty() or mi.transparency != 0.0:
		return false
	var mesh := mi.mesh as ArrayMesh
	if mesh == null or mesh.get_blend_shape_count() != 0 or mesh.shadow_mesh != null or mesh.custom_aabb != AABB():
		return false
	for i in mesh.get_surface_count():
		var mat := mi.get_surface_override_material(i) as ShaderMaterial
		if mat == null or mat.shader != Library.SURFACE_SHADER or mat.next_pass != null:
			return false
		if mesh.surface_get_primitive_type(i) != Mesh.PRIMITIVE_TRIANGLES:
			return false
		var fmt := mesh.surface_get_format(i)
		if (fmt & ((1 << Mesh.ARRAY_MAX) - 1)) != CHANNELS:
			return false
		if (fmt & (Mesh.ARRAY_FLAG_USE_8_BONE_WEIGHTS | Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES | Mesh.ARRAY_FLAG_USE_DYNAMIC_UPDATE)) != 0:
			return false
		# Engine-generated index LODs must never silently disappear.
		if not RenderingServer.mesh_get_surface(mesh.get_rid(), i).get("lods", []).is_empty():
			return false
	return mesh.get_surface_count() > 0

func _skeleton_tracks_only(actor: Node, rig: Skeleton3D) -> bool:
	var players := actor.find_children("*", "AnimationPlayer", true, false)
	if players.size() != 1:
		return false
	var player := players[0] as AnimationPlayer
	var base := player.get_node_or_null(player.root_node)
	if base == null:
		return false
	for clip_name in player.get_animation_list():
		var clip := player.get_animation(clip_name)
		for track in clip.get_track_count():
			if clip.track_get_type(track) not in [Animation.TYPE_POSITION_3D, Animation.TYPE_ROTATION_3D, Animation.TYPE_SCALE_3D]:
				return false
			var path := clip.track_get_path(track)
			if base.get_node_or_null(NodePath(path.get_concatenated_names())) != rig or path.get_subname_count() != 1 or rig.find_bone(path.get_subname(0)) < 0:
				return false
	return true

func _build(groups: Dictionary, ranges: Array) -> ArrayMesh:
	var result := ArrayMesh.new()
	result.resource_name = "Veyr consolidated skin"
	for material in groups:
		var merged: Array = []
		var first_vertex := 0
		var first_index := 0
		for source in groups[material]:
			var node: MeshInstance3D = source[0]
			var slot: int = source[1]
			var a := node.mesh.surface_get_arrays(slot)
			var vertices: int = a[Mesh.ARRAY_VERTEX].size()
			var indices: PackedInt32Array = a[Mesh.ARRAY_INDEX]
			if vertices == 0 or indices.is_empty() or indices.size() % 3 != 0:
				return null
			for i in indices.size():
				if indices[i] < 0 or indices[i] >= vertices:
					return null
				indices[i] += first_vertex
			a[Mesh.ARRAY_INDEX] = indices
			if merged.is_empty():
				merged = a
			else:
				for channel in Mesh.ARRAY_MAX:
					if a[channel] != null:
						merged[channel].append_array(a[channel])
			ranges.append([node.name, slot, result.get_surface_count(), first_vertex, first_index])
			first_vertex += vertices
			first_index += indices.size()
		var target := result.get_surface_count()
		result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, merged)
		if result.get_surface_count() != target + 1 or result.surface_get_array_len(target) != first_vertex or result.surface_get_array_index_len(target) != first_index:
			return null
		result.surface_set_material(target, material)
	return result

func _sync_state(binding: Dictionary) -> void:
	for node: MeshInstance3D in binding.meshes:
		if binding.weather.x >= 0.0:
			node.set_instance_shader_parameter(&"veyr_weather", binding.weather)
		if binding.wear.x >= 0.0:
			node.set_instance_shader_parameter(&"veyr_wear", binding.wear)

## Call after Library.bind, before any manual wardrobe edits or visibility animation.
## An empty result leaves the source actor and binding untouched.
func attach(actor: Node, binding: Dictionary) -> Dictionary:
	last_error = ""
	if binding.has("_veyr_batch") or not binding.has("meshes") or binding.meshes.is_empty():
		last_error = "inactive binding or already attached"
		return {}
	var rigs := actor.find_children("*", "Skeleton3D", true, false)
	if rigs.size() != 1 or not _skeleton_tracks_only(actor, rigs[0]):
		last_error = "unsupported animation or skeleton"
		return {}
	var rig := rigs[0] as Skeleton3D
	var selected: Array[MeshInstance3D] = []
	var active: Array[MeshInstance3D] = []
	var groups := {}
	var signature := []
	var settings := []
	var before := 0
	for mi: MeshInstance3D in binding.meshes:
		if not is_instance_valid(mi) or not actor.is_ancestor_of(mi):
			last_error = "stale binding"
			return {}
		if not _eligible(mi, rig) or (not selected.is_empty() and (mi.skin != selected[0].skin or _settings(mi) != settings)):
			active.append(mi)
			continue
		if selected.is_empty():
			settings = _settings(mi)
		selected.append(mi)
		signature.append([mi.name, mi.mesh.get_instance_id(), mi.mesh.get_surface_count()])
		for slot in mi.mesh.get_surface_count():
			var material := mi.get_surface_override_material(slot)
			if not groups.has(material):
				groups[material] = []
			groups[material].append([mi, slot])
			signature.append(material.get_instance_id())
			before += 1
	if before <= groups.size() or groups.size() > 128:
		last_error = "no compatible surface savings"
		return {}
	var ranges := []
	var mesh: ArrayMesh
	var hit := false
	if _cache.has(signature):
		mesh = _cache[signature].ref.get_ref()
		if mesh != null:
			ranges = _cache[signature].ranges
			hit = true
	if mesh == null:
		mesh = _build(groups, ranges)
		if mesh == null:
			last_error = "invalid source arrays"
			return {}
		if _cache.size() >= 256:
			_cache.clear()
		_cache[signature] = {"ref": weakref(mesh), "ranges": ranges}
	var combined := MeshInstance3D.new()
	combined.name = "VeyrConsolidatedSkin"
	combined.mesh = mesh
	combined.skin = selected[0].skin
	combined.skeleton = NodePath("..")
	for i in SETTINGS.size():
		combined.set(SETTINGS[i], settings[i])
	rig.add_child(combined, true)
	if combined.get_node_or_null(combined.skeleton) != rig:
		combined.free()
		last_error = "skeleton binding"
		return {}
	for mi in selected:
		mi.visible = false
	active.append(combined)
	var result := {"mesh": combined, "selected": selected, "original": binding.meshes,
		"ranges": ranges.duplicate(true), "before": before, "after": groups.size(), "cache_hit": hit}
	binding.meshes = active
	binding["_veyr_batch"] = result
	_sync_state(binding)
	return result

## Re-enable authored nodes before changing individual parts, skins or attachments.
func detach(binding: Dictionary) -> bool:
	if not binding.has("_veyr_batch"):
		return false
	var batch: Dictionary = binding["_veyr_batch"]
	for mi in batch.original:
		if not is_instance_valid(mi):
			return false
	for mi in batch.selected:
		mi.visible = true
	binding.meshes = batch.original
	binding.erase("_veyr_batch")
	_sync_state(binding)
	if is_instance_valid(batch.mesh):
		batch.mesh.free()
	return true
