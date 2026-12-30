extends SceneTree
const Response = preload("wardrobe_response.gd")
## Imported action and moving bellows fixture envelope. The mesh intersections
## against the fixture are separately measured on fully skinned Blender meshes.
func _initialize() -> void:
	await process_frame
	var args := OS.get_cmdline_user_args()
	if args.is_empty():
		quit(2)
		return
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
	var state := GLTFState.new()
	var doc := GLTFDocument.new()
	if doc.append_from_file(args[0].path_join("V312.glb"), state) != OK:
		quit(1)
		return
	var model := doc.generate_scene(state)
	root.add_child(model)
	var rig: Skeleton3D = model.find_children("*", "Skeleton3D", true, false)[0]
	var player: AnimationPlayer = model.find_children("*", "AnimationPlayer", true, false)[0]
	var act := "action_V312_tread_bellows"
	var foot := rig.find_bone("Sole.R")
	var stance := rig.find_bone("Sole.L")
	player.play(act)
	var duration := player.get_animation(act).length
	var max_lift := -100.0
	var min_lift := 100.0
	var max_stance := -100.0
	var min_stance := 100.0
	var min_tip_clearance := 100.0
	for f in 65:
		player.seek(duration * float(f) / 64.0, true)
		rig.force_update_all_bone_transforms()
		var end := rig.get_bone_global_pose(foot).origin
		var support := rig.get_bone_global_pose(stance).origin
		max_lift = maxf(max_lift, end.y)
		min_lift = minf(min_lift, end.y)
		max_stance = maxf(max_stance, support.y)
		min_stance = minf(min_stance, support.y)
		for d in [".L", ".R"]:
			min_tip_clearance = minf(min_tip_clearance, rig.get_bone_global_pose(rig.find_bone("tail_tip" + d)).origin.y-end.y)
	var passed := max_lift-min_lift > 0.18 and max_stance-min_stance < 0.03 and min_tip_clearance > 0.30
	print("BELLOW ", JSON.stringify({"id":"V312","clip":act,"samples":65,"pedal_sole_excursion_m":max_lift-min_lift,"stance_sole_excursion_m":max_stance-min_stance,"tail_joint_clearance_above_sole_m":min_tip_clearance,"passed":passed}))
	var chain := PackedStringArray(["tail.L", "tail_tip.L"])
	var actor := Response.new("V312",rig)
	var response_ok := actor.add_chain("hips",chain,Vector3.BACK,Vector3.DOWN,18.0)
	var clips: Array[Animation] = []
	for name in player.get_animation_list():
		clips.append(player.get_animation(name))
	actor.select_clips(clips)
	var bone := rig.find_bone(chain[0])
	var rest := rig.get_bone_rest(bone).basis.get_rotation_quaternion()
	var keyed := 0
	for name in player.get_animation_list():
		player.play(name)
		player.seek(player.get_animation(name).length * .41,true)
		var before := rig.get_bone_pose_rotation(bone)
		response_ok = response_ok and actor.step(.1,Vector3(12,4,3),Vector3.ZERO,0) and rig.get_bone_pose_rotation(bone).is_equal_approx(before)
		keyed += 1
	player.stop()
	rig.reset_bone_poses()
	actor.select_clips([])
	var parent := rig.get_bone_parent(bone)
	var basis := (rig.global_basis * rig.get_bone_global_pose(parent).basis).orthonormalized()
	var wind := basis * Vector3.RIGHT * 5.0
	for i in 90:
		response_ok = actor.step(1./60.,wind,Vector3.ZERO,0) and response_ok
	var dry := rig.get_bone_pose_rotation(bone)
	var angle := rest.angle_to(dry)
	for i in 90:
		response_ok = actor.step(1./60.,-wind,Vector3.ZERO,Response.FRUSEN) and response_ok
	response_ok = response_ok and dry.is_equal_approx(rig.get_bone_pose_rotation(bone))
	for i in 90:
		response_ok = actor.step(1./60.,-wind,Vector3.ZERO,0) and response_ok
	var opposite := rig.get_bone_pose_rotation(bone)
	actor.reset()
	for i in 90:
		response_ok = actor.step(1./60.,wind,Vector3.ZERO,Response.BLOT) and response_ok
	var wet := rest.angle_to(rig.get_bone_pose_rotation(bone))
	response_ok = response_ok and angle > .01 and opposite.angle_to(dry) > 1.8*angle and wet > angle*.55 and wet < angle*.65 and keyed == 5
	print("RESPONSE ",JSON.stringify({"id":"V312","chain":chain,"dry_deg":rad_to_deg(angle),"wet_deg":rad_to_deg(wet),"clip_samples":keyed,"passed":response_ok}))
	model.free()
	quit(0 if passed and response_ok else 1)
