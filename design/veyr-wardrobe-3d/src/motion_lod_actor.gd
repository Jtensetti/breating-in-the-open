extends Node3D
## Standalone Veyr wardrobe preview actor. Call load_plate() after add_child().
## Call GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
## once before constructing actors. No game autoload, scene or input dependencies.
##
## The close motion export owns the only live AnimationPlayer, Skeleton3D,
## and face and hand shape tracks. The two distance files supply skinned
## geometry only. Their legacy animation libraries are discarded on load.

var actor: Node3D
var player: AnimationPlayer
var rig: Skeleton3D
var meshes := [[], [], []]
var active := 0
var action: String
var max_bind_offset_m := 0.0
var max_bind_basis_error := 0.0
var mapped_binds := 0
var file_sha256 := {}

func _import_glb(path: String) -> Node3D:
	var state := GLTFState.new()
	var doc := GLTFDocument.new()
	if doc.append_from_file(path, state) != OK:
		return null
	return doc.generate_scene(state)

# When meshes and joints share names, Godot suffixes joints. These
# collisions disappear after consolidating meshes. Keep the known list
# narrow and continue checking the full hierarchy and bind transforms.
func _canonical(bone: String) -> String:
	if bone == "Seat_2" or bone.match("Spoon cloth ??_2"):
		return bone.trim_suffix("_2")
	return bone

func _joint_map(source: Skeleton3D) -> PackedInt32Array:
	var indices := PackedInt32Array()
	if source.get_bone_count() != rig.get_bone_count():
		return indices
	var names := {}
	for i in rig.get_bone_count():
		names[_canonical(rig.get_bone_name(i))] = i
	for i in source.get_bone_count():
		var name := _canonical(source.get_bone_name(i))
		if not names.has(name):
			return PackedInt32Array()
		indices.append(names[name])
		names.erase(name)
	for i in indices.size():
		var p := source.get_bone_parent(i)
		if rig.get_bone_parent(indices[i]) != (-1 if p < 0 else indices[p]):
			return PackedInt32Array()
	return indices

func _skin(source: Skin, indices: PackedInt32Array) -> Skin:
	# Keep the vertex palette order. Only the mapping from palette slot to
	# skeleton bone changes. Reject incompatible rest frames before playback.
	var result := Skin.new()
	for i in source.get_bind_count():
		var old := source.get_bind_bone(i)
		if old < 0 or old >= indices.size():
			return null
		var bone := indices[old]
		var bind := source.get_bind_pose(i)
		var residual := rig.get_bone_global_rest(bone) * bind
		if not residual.is_finite():
			return null
		max_bind_offset_m = maxf(max_bind_offset_m, residual.origin.length())
		for axis in 3:
			max_bind_basis_error = maxf(max_bind_basis_error, residual.basis[axis].distance_to(Basis.IDENTITY[axis]))
		if max_bind_offset_m > 0.0001 or max_bind_basis_error > 0.0001:
			return null
		result.add_bind(bone, bind)
		mapped_binds += 1
	return result

func _attach(source: Node3D, tier: int) -> String:
	var armatures := source.find_children("*", "Skeleton3D", true, false)
	var players := source.find_children("*", "AnimationPlayer", true, false)
	if players.size() != 1 or not players[0].has_animation(action):
		return "Distance model belongs to another plate or lacks its plate action"
	if armatures.size() != 1:
		return "Expected a single distance skeleton"
	var other: Skeleton3D = armatures[0]
	var indices := _joint_map(other)
	if indices.is_empty():
		return "Joint names or hierarchy differ"
	var skins := {}
	for m: MeshInstance3D in source.find_children("*", "MeshInstance3D", true, false):
		if not m.mesh or not m.skin or m.get_node_or_null(m.skeleton) != other:
			return "Missing mesh or skin on " + m.name
		if not m.skin in skins:
			skins[m.skin] = _skin(m.skin, indices)
		if not skins[m.skin]:
			return "Incompatible bind pose on " + m.name
		# The donor scene is never added to the tree. Copy only its mesh
		# and the remapped skin; never retain its player, rig or GLB state.
		var part := MeshInstance3D.new()
		part.name = "LOD%d_%s" % [tier, m.name]
		part.mesh = m.mesh
		part.skin = skins[m.skin]
		part.skeleton = NodePath("..")
		part.transform = m.transform
		part.visible = false
		rig.add_child(part)
		meshes[tier].append(part)
	if meshes[tier].is_empty():
		return "Empty distance cut"
	return ""

func load_plate(wardrobe: String, motion: String, code: String, entry: Dictionary) -> String:
	if actor or not is_inside_tree():
		return "Use an empty actor attached to the tree"
	if entry.get("direction", {}).get("id", "") != code:
		return "No matching motion manifest entry"
	var file := code + ".glb"
	var close := motion.path_join("rigged").path_join(file)
	file_sha256["motion"] = FileAccess.get_sha256(close)
	if file_sha256.motion != entry.get("sha256", "") or file_sha256.motion.is_empty():
		return "Motion GLB differs from its manifest"
	actor = _import_glb(close)
	if not actor:
		return "Motion GLB import failed"
	add_child(actor)
	var skeletons := actor.find_children("*", "Skeleton3D", true, false)
	var players := actor.find_children("*", "AnimationPlayer", true, false)
	if skeletons.size() != 1 or players.size() != 1:
		return "Expected one skeleton and one animation player"
	rig = skeletons[0]
	player = players[0]
	for label in player.get_animation_list():
		if label.to_lower() == ("action_" + code + "_" + entry.direction.action).to_lower():
			action = label
	if action.is_empty():
		return "Missing plate action for " + code
	meshes[0] = actor.find_children("*", "MeshInstance3D", true, false)
	if meshes[0].is_empty():
		return "Empty close export"
	for m: MeshInstance3D in meshes[0]:
		if not m.mesh or not m.skin or m.get_node_or_null(m.skeleton) != rig:
			return "Unbound close mesh"
	for tier in [1, 2]:
		var key: String = ["10m", "40m", "120m"][tier]
		var path := wardrobe.path_join("lod").path_join(key).path_join(file)
		file_sha256[key] = FileAccess.get_sha256(path)
		if file_sha256[key].is_empty():
			return "Missing " + key + " GLB"
		var source := _import_glb(path)
		if not source:
			return key + " GLB import failed"
		var error := _attach(source, tier)
		source.free()
		if error:
			return key + " " + error
	return ""

func update_distance(metres: float) -> void:
	# Hysteresis follows lod/preview_lod.gd, including direct near/far jumps.
	var next := active
	if metres >= 124:
		next = 2
	elif metres <= 36:
		next = 0
	elif active == 0 and metres >= 42 or active == 2 and metres <= 114:
		next = 1
	if next == active:
		return
	for m: MeshInstance3D in meshes[active]:
		m.visible = false
	active = next
	for m: MeshInstance3D in meshes[active]:
		m.visible = true
