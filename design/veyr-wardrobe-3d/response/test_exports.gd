extends SceneTree
## Exercise real imported joints without writing back to the GLB or changing the client.
const Response = preload("wardrobe_response.gd")
# On these skeletons the ears stay rigid with the head. Pick the actual
# driven pieces so this exercises both ownership and the released joint.
const GARMENTS = {
	"312": ["scarf"],
	"313": ["hem_0","edge_hem_0"],
	"322": ["hem_0","edge_hem_0"],
	"323": ["hem_0","edge_hem_0"],
	"332": ["hem_0","edge_hem_0"],
	"333": ["hem_0","edge_hem_0"],
	"342": ["sash","fringe"],
	"343": ["hem_0","edge_hem_0"],
	"412": ["nape"],
	"413": ["lap.L"],
	"422": ["face.L","tip.L"],
	"423": ["vent.L"],
	"432": ["tuck","fringe"],
	"433": ["vent.L"],
	"442": ["mantle"],
	"443": ["cape"],
	"V104": ["panel.L","hem.L"],
	"V204": ["panel.L","hem.L"],
	"V404": ["layer0"],
	"V111": ["front"],
	"V211": ["lock"],
	"V311": ["cuff.L"],
	"V411": ["chain.L","pendant.L"],
	"V119": ["plait","tress"],
	"V219": ["knot","tie"],
	"V319": ["cascade.L","silk.L"],
	"V419": ["fold.L","selvedge.L"],
	"V421": ["silk_mid","silk_edge"],
	"V121": ["lead"],
	"V212": ["beads.L","drop.L"],
	"V112": ["side.L","sidehem.L"],
	"V312": ["tail.L","tail_tip.L"],
	"V412": ["lily.L","lily_tip.L"],


	"513": ["flap.L"],
	"523": ["vent.L"],
	"533": ["plait.L", "tie.L"],
	"543": ["cape", "cape_tip"],
	"411": ["panel.L"],
	"421": ["vent.L", "edge.L"],
	"431": ["sash", "fringe"],
	"441": ["mantle"],
	"V105": ["crest"],
	"V205": ["shaft", "barbs"],
	"V305": ["apron"],
	"S304": ["chain", "coin"],
	"S404": ["silk", "pearls"],
	"S402": ["plume", "plume_mid", "plume_tip"],
	"S202": ["ribbon.L", "ribbon_tip.L"],
	"V120": ["point0.L"],
	"V220": ["skirt.L"],
	"V320": ["opening"],
	"V420": ["train.L", "ruffle.L"],
	"V221": ["tent"],
	"V321": ["front.L", "front_tip.L"]
}
const CANDIDATES = [
	["fore_root.L", "fore_mid.L", "fore_tip.L"],
	["hood.L", "fold.L"], ["point.L"], ["earflap.L", "tassel.L"], ["earflap.L"],
	["flag_0_0", "flag_0_1", "flag_0_2", "flag_0_3"],
	["temple.L", "tip.L"], ["kerchief", "fringe"], ["nape"],
	["silk", "silk_tip", "fringe"],
	["apron", "border"], ["lock0.L", "lock1.L", "lock2.L", "lock3.L"],
	["tail_0", "tail_1", "tail_2", "tail_3", "tail_4", "tail_5", "tail_6", "tail_7", "tail_8", "tail_9", "tail_10"],
	["tail_0", "tail_1", "tail_2", "tail_3", "tail_4", "tail_5", "tail_6", "tail_7", "tail_8", "tail_9"],
	["plume", "plume_mid", "plume_tip"],
	["brush_00", "brush_01", "brush_02", "brush_03", "brush_04", "brush_05", "brush_06"],
	["braid0.L", "braid1.L", "braid2.L", "braid3.L", "braid4.L"],
	["apron0", "apron1", "apron2", "apron3"],
	["cape_a", "cape_b"], ["fur.L", "tip.L"], ["veil"], ["Spoon cloth 01"],
	["locks", "ends"], ["ribbon.L", "fringe.L"], ["plait", "plait_tip"],
	["plait", "beard_tip"], ["mane", "curl"], ["apron", "apron_tip"],
	["hair0", "hair1", "hair2", "hair3"], ["ribbon", "tail"], ["storm", "point"],
	["plait", "tip"], ["curls"], ["beard"], ["fall", "fold"], ["train"],
	["tail", "curl", "curl_02", "curl_03", "curl_04", "curl_05", "curl_06", "curl_07", "curl_08"],
	["tail", "curl", "curl_02", "curl_03", "curl_04", "curl_05", "curl_06", "curl_07"],
	["leaf_outer0.L"], ["fan4.L"], ["tail", "curl"], ["tail"], ["ear.L", "ear_tip.L"], ["ear.L"]
]
var failures := 0
var count := 0


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.is_empty():
		printerr("Supply the rigged directory followed by optional plate IDs.")
		quit(2)
		return
	var folder := args[0]
	var ids := args.slice(1)
	if ids.is_empty():
		for filename in DirAccess.get_files_at(folder):
			if filename.ends_with(".glb"):
				ids.append(filename.get_basename())
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
	await process_frame
	for plate in ids:
		var document := GLTFDocument.new()
		var state := GLTFState.new()
		if document.append_from_file(folder.path_join(plate + ".glb"), state) != OK:
			fail(plate, "GLB import")
			continue
		var scene := document.generate_scene(state)
		if scene == null:
			fail(plate, "GLB scene")
			continue
		root.add_child(scene)
		var rigs := scene.find_children("*", "Skeleton3D", true, false)
		var players := scene.find_children("*", "AnimationPlayer", true, false)
		if rigs.size() == 1 and players.size() == 1:
			exercise(plate, rigs[0], players[0])
		else:
			fail(plate, "expected one skeleton and one player")
		scene.free()
	print("Export response checks %d, failures %d" % [count, failures])
	quit(1 if failures or count == 0 else 0)


func fail(plate: String, why: String) -> void:
	printerr("FAIL ", plate, " ", why)
	failures += 1


func sample(actor: Response, wind: Vector3, flags: int) -> bool:
	for i in 90:
		if not actor.step(1.0 / 60.0, wind, Vector3.ZERO, flags):
			return false
	return true


func exercise(plate: String, rig: Skeleton3D, player: AnimationPlayer) -> void:
	var actor := Response.new(plate, rig)
	var chain := PackedStringArray()
	var parent := -1
	for names in [GARMENTS[plate]] if GARMENTS.has(plate) else CANDIDATES:
		var i := rig.find_bone(names[0])
		if i < 0:
			continue
		parent = rig.get_bone_parent(i)
		if parent >= 0 and actor.add_chain(rig.get_bone_name(parent), PackedStringArray(names),
				Vector3.BACK, Vector3.DOWN, 2.2 if plate=="V221" else 18.0):
			chain = PackedStringArray(names)
			break
	if chain.is_empty():
		fail(plate, "no recognised test joint")
		return
	var i := rig.find_bone(chain[0])
	var q := rig.get_bone_rest(i).basis.get_rotation_quaternion()
	var keyed := 0
	# Keyed tracks own their joints, including when a second clip is incoming.
	var clips: Array[Animation] = []
	for name in player.get_animation_list():
		clips.append(player.get_animation(name))
	actor.select_clips(clips)
	for name in player.get_animation_list():
		player.play(name)
		player.seek(player.get_animation(name).length * 0.41, true)
		var before := rig.get_bone_pose_rotation(i)
		if not actor.step(0.1, Vector3(12, 4, 3), Vector3.ZERO, 0):
			fail(plate, "step rejected")
			return
		if not rig.get_bone_pose_rotation(i).is_equal_approx(before):
			fail(plate, "overrode the clip on " + chain[0])
			return
		keyed += 1
	player.stop()
	rig.reset_bone_poses()
	actor.select_clips([])
	# A calibration axis in the anchor frame. This is a joint test without a garment solver.
	var basis := (rig.global_basis * rig.get_bone_global_pose(parent).basis).orthonormalized()
	var wind := basis * Vector3.RIGHT * 5.0
	if not sample(actor, wind, 0):
		fail(plate, "wind rejected")
		return
	var dry := rig.get_bone_pose_rotation(i)
	var angle := q.angle_to(dry)
	if not sample(actor, -wind, Response.FRUSEN) or not dry.is_equal_approx(rig.get_bone_pose_rotation(i)):
		fail(plate, "freeze failed")
		return
	if not sample(actor, -wind, 0):
		fail(plate, "reversal rejected")
		return
	var opposite := rig.get_bone_pose_rotation(i)
	actor.reset()
	if not sample(actor, wind, Response.BLOT):
		fail(plate, "wet step rejected")
		return
	var wet := q.angle_to(rig.get_bone_pose_rotation(i))
	if angle <= 0.01 or opposite.angle_to(dry) < 1.8 * angle or wet < angle * 0.55 or wet > angle * 0.65:
		fail(plate, "expected reversal and wet damping on " + chain[0])
		return
	actor.reset()
	if not rig.get_bone_pose_rotation(i).is_equal_approx(q):
		fail(plate, "reset failed")
		return
	if keyed != 5:
		fail(plate, "expected five clip samples")
		return
	print("RESPONSE ", JSON.stringify({"id":plate,"chain":chain,"clip_samples":keyed,
			"dry_deg":snappedf(rad_to_deg(angle),.001),"wet_deg":snappedf(rad_to_deg(wet),.001)}))
	count += 1
