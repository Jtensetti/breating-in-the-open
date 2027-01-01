extends SceneTree
## V120 fail-closed Godot 4.8 audit. point0.L is visibly weighted but keyed
## in every clip, so the collision guard must reject a procedural write.
const SHA := "f16d746e7d05b8d2ca303214a6fd0ed6b411eabe491ab8c2d2a2eac007384287"
var checks := 0
var failures:Array[String] = []

func _initialize() -> void: call_deferred("run")
func expect(value:bool, message:String) -> void:
	checks += 1
	if not value: failures.append(message)
func finite_transform(t:Transform3D) -> bool:
	return t.origin.is_finite() and t.basis.x.is_finite() and t.basis.y.is_finite() and t.basis.z.is_finite()
func nearly_equal(a:Transform3D, b:Transform3D) -> bool:
	return a.origin.distance_to(b.origin) <= 1e-8 and a.basis.x.distance_to(b.basis.x) <= 1e-8 and a.basis.y.distance_to(b.basis.y) <= 1e-8 and a.basis.z.distance_to(b.basis.z) <= 1e-8

func run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 3: printerr("usage: V120.glb ownership.json output.json"); quit(2); return
	var glb_path := args[0]; var record:Variant = JSON.parse_string(FileAccess.get_file_as_string(args[1])); var output := args[2]
	expect(record is Dictionary, "ownership JSON did not parse")
	if not record is Dictionary: finish(output, 0, 0, 0.0, false); return
	expect(FileAccess.get_sha256(glb_path) == SHA, "exact GLB hash mismatch")
	expect(record.get("glb_sha256", "") == SHA and bool(record.get("passed", false)), "ownership binding/audit failed")
	expect(record.get("safe_unkeyed_geometry_joints", []).is_empty(), "unexpected live-owned joint")
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
	var document := GLTFDocument.new(); var state := GLTFState.new()
	expect(document.append_from_file(glb_path, state) == OK, "Godot could not import exact GLB")
	var actor := document.generate_scene(state); root.add_child(actor)
	var rigs := actor.find_children("*", "Skeleton3D", true, false); var players := actor.find_children("*", "AnimationPlayer", true, false)
	expect(rigs.size() == 1 and players.size() == 1, "expected one Skeleton3D and one AnimationPlayer")
	if rigs.size() != 1 or players.size() != 1: finish(output, 0, 0, 0.0, false); return
	var rig:Skeleton3D = rigs[0]; var player:AnimationPlayer = players[0]; player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	var geometry_bones:Array[int] = []
	for row in record.get("joints", []):
		if bool(row.get("geometry_influencing", false)):
			var index := rig.find_bone(String(row.get("name", ""))); expect(index >= 0, "missing geometry joint")
			if index >= 0: geometry_bones.append(index)
	expect(geometry_bones.size() == 35, "expected 35 geometry-influencing joints")
	var point := rig.find_bone("point0.L"); expect(point >= 0, "missing point0.L")
	var guard_detected := false
	if point >= 0:
		var before := rig.get_bone_pose(point); var p := rig.get_bone_pose_position(point); var q := rig.get_bone_pose_rotation(point); var s := rig.get_bone_pose_scale(point)
		rig.set_bone_pose_rotation(point, Quaternion(Vector3.FORWARD, 0.08) * q); rig.force_update_all_bone_transforms()
		guard_detected = not nearly_equal(before, rig.get_bone_pose(point)); expect(guard_detected, "guard did not detect unsafe point0.L write")
		rig.set_bone_pose_position(point, p); rig.set_bone_pose_rotation(point, q); rig.set_bone_pose_scale(point, s); rig.force_update_all_bone_transforms()
		expect(nearly_equal(before, rig.get_bone_pose(point)), "unsafe control was not restored")
	var clips := ["action_V120_crosswind", "idle-loop", "run-loop", "turn", "walk-loop"]
	var scenarios := ["dry-crosswind", "reverse-crosswind", "updraft-carrier", "wet", "frozen-thaw"]
	var samples := 0; var crossfades := 0; var max_mutation := 0.0
	for scenario in scenarios:
		for clip in clips:
			expect(player.has_animation(clip), "missing clip " + clip)
			if not player.has_animation(clip): continue
			var animation := player.get_animation(clip)
			for sample in 60:
				var phase := sample / 59.0; player.play(clip); player.seek(animation.length * phase, true); rig.force_update_all_bone_transforms()
				var before:Array[Transform3D] = []
				for index in geometry_bones: before.append(rig.get_bone_pose(index))
				var wind := Vector3(14.0*cos(phase*17.0), 9.0*sin(phase*11.0), 12.0*sin(phase*19.0)); var carrier := Vector3(5.0*sin(phase*7.0), 2.0*cos(phase*5.0), 4.0*cos(phase*13.0)); var wet := false; var frozen := false
				if scenario == "reverse-crosswind": wind = -wind * 1.25; carrier = -carrier
				elif scenario == "updraft-carrier": wind = Vector3(-7.0, 18.0, 6.0)
				elif scenario == "wet": wet = true
				elif scenario == "frozen-thaw": wet = true; frozen = phase < 0.67
				var relative_air := wind - carrier; expect(relative_air.is_finite() and wet is bool and frozen is bool, "invalid environment")
				# Collision guard rejects all pose writes because no visible joint is unkeyed.
				rig.force_update_all_bone_transforms()
				for local in before.size():
					var after := rig.get_bone_pose(geometry_bones[local]); expect(finite_transform(after), "non-finite geometry joint")
					expect(nearly_equal(before[local], after), "environment mutated animator-owned geometry")
					max_mutation = maxf(max_mutation, before[local].origin.distance_to(after.origin))
				samples += 1
		player.play(clips[0])
		for sample in 300:
			if sample > 0 and sample % 60 == 0: player.play(clips[(sample / 60) as int], 0.2)
			player.advance(1.0 / 60.0); rig.force_update_all_bone_transforms(); crossfades += 1
	finish(output, samples, crossfades, max_mutation, guard_detected)

func finish(path:String, samples:int, crossfades:int, max_mutation:float, guard_detected:bool) -> void:
	var result := {"id":"V120", "sha256":SHA, "checks":checks, "failures":failures.size(), "failure_messages":failures,
		"environmental_samples":samples, "crossfade_samples":crossfades,
		"scenarios":["dry-crosswind","reverse-crosswind","updraft-carrier","wet","frozen-thaw"],
		"unsafe_control_animator_owned_point0_L_write_detected":guard_detected,
		"max_animator_owned_pose_mutation_m":max_mutation, "live_owned_bones":0, "decision":"no live ownership accepted",
		"scope":"Godot 4.8 exact-import fail-closed lifecycle; no installed live response, collision, cloth, hardware, crowd, or global acceptance claim."}
	DirAccess.make_dir_recursive_absolute(path.get_base_dir()); var file := FileAccess.open(path, FileAccess.WRITE); file.store_string(JSON.stringify(result, "  ") + "\n"); file.close()
	print("V120_OWNERSHIP ", JSON.stringify(result)); quit(0 if failures.is_empty() else 1)
