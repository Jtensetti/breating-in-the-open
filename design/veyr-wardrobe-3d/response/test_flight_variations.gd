extends SceneTree
## Observe the same exported action endpoints and support measurements in Godot 4.8.
var failed := 0
func _initialize() -> void:
	await process_frame
	var args := OS.get_cmdline_user_args()
	if args.is_empty():
		quit(2)
		return
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
	for id in args.slice(1):
		var state := GLTFState.new()
		var doc := GLTFDocument.new()
		if doc.append_from_file(args[0].path_join(id + ".glb"), state) != OK:
			failed += 1
			continue
		var model := doc.generate_scene(state)
		root.add_child(model)
		var rig: Skeleton3D = model.find_children("*", "Skeleton3D", true, false)[0]
		var player: AnimationPlayer = model.find_children("*", "AnimationPlayer", true, false)[0]
		var act := ""
		for k in player.get_animation_list():
			if k.begins_with("action_"):
				act = k
		var count := 0
		var angles := {}
		var start := {}
		var joints := ["head", "fore_root.L", "fore_root.R", "hind_root.L", "hind_root.R"]
		if id == "V203":
			joints += ["streamer.L", "streamer.R"]
		if id == "V403":
			joints += ["hand.L", "lace.L", "lace.R"]
		player.play(act)
		player.seek(0.0, true)
		for n in joints:
			var b := rig.find_bone(n)
			angles[n] = 0.0
			start[n] = rig.get_bone_pose_rotation(b)
		var min_gap := 100.0
		var min_drop := 100.0
		var length := player.get_animation(act).length
		for f in 65:
			player.seek(length * float(f) / 64.0, true)
			rig.force_update_all_bone_transforms()
			for n in joints:
				angles[n] = maxf(angles[n], rad_to_deg(start[n].angle_to(rig.get_bone_pose_rotation(rig.find_bone(n)))))
			if id == "V403":
				min_gap = minf(min_gap, rig.get_bone_global_pose(rig.find_bone("hand.R")).origin.distance_to(rig.get_bone_global_pose(rig.find_bone("forearm.L")).origin))
				for d in [".L", ".R"]:
					min_drop = minf(min_drop, rig.get_bone_global_pose(rig.find_bone("lace" + d)).origin.y - rig.get_bone_global_pose(rig.find_bone("lace_tip" + d)).origin.y)
			count += 1
		var ok: bool = angles["fore_root.L"] > 25.0 and angles["fore_root.R"] > 25.0 and angles["hind_root.L"] > 18.0 and angles["hind_root.R"] > 18.0
		if id == "V103":
			ok = ok and angles["head"] > 22.0
		if id == "V203":
			ok = ok and angles["streamer.L"] > 10.0 and angles["streamer.R"] > 10.0
		if id == "V403":
			ok = ok and min_gap < 0.10 and min_drop > 0.35 and angles["hand.L"] > 25.0
		var report := {"id": id, "clip": act, "samples": count, "joint_max_degrees": angles, "passed": ok}
		if id == "V403":
			report["min_support_gap_m"] = min_gap
			report["min_lace_drop_m"] = min_drop
		print("FLIGHT_MOTION ", JSON.stringify(report))
		if not ok:
			failed += 1
		model.free()
	quit(1 if failed else 0)
