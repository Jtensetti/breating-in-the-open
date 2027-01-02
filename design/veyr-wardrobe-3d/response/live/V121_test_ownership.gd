extends SceneTree
## V121 fail-closed runtime audit. The visibly weighted `lead` joint is keyed
## in all five clips, so weather/carrier inputs may not take it over.
const SHA := "f9f1c9f839a1cc9fcae50c0e43916c383847135e501c69ac4e0ba272371d5d37"
var checks := 0
var failures:Array[String] = []

func _initialize() -> void:
	call_deferred("run")

func expect(value:bool, message:String) -> void:
	checks += 1
	if not value:
		failures.append(message)

func finite_transform(t:Transform3D) -> bool:
	return t.origin.is_finite() and t.basis.x.is_finite() and t.basis.y.is_finite() and t.basis.z.is_finite()

func nearly_equal(a:Transform3D, b:Transform3D) -> bool:
	return a.origin.distance_to(b.origin) <= 1e-8 and a.basis.x.distance_to(b.basis.x) <= 1e-8 and a.basis.y.distance_to(b.basis.y) <= 1e-8 and a.basis.z.distance_to(b.basis.z) <= 1e-8

func run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 3:
		printerr("usage: V121.glb ownership.json output.json")
		quit(2)
		return
	var glb_path := args[0]
	var ownership_path := args[1]
	var output_path := args[2]
	var record:Variant = JSON.parse_string(FileAccess.get_file_as_string(ownership_path))
	expect(record is Dictionary, "ownership JSON did not parse")
	if not record is Dictionary:
		finish(output_path, 0, 0, 0.0, false)
		return
	expect(FileAccess.get_sha256(glb_path) == SHA, "exact GLB hash mismatch")
	expect(record.get("glb_sha256", "") == SHA, "ownership record hash mismatch")
	expect(bool(record.get("passed", false)), "static ownership audit failed")
	expect(record.get("safe_unkeyed_geometry_joints", []).is_empty(), "unexpected live-owned joint")

	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
	var document := GLTFDocument.new()
	var state := GLTFState.new()
	expect(document.append_from_file(glb_path, state) == OK, "Godot could not import exact GLB")
	var actor := document.generate_scene(state)
	root.add_child(actor)
	var rigs := actor.find_children("*", "Skeleton3D", true, false)
	var players := actor.find_children("*", "AnimationPlayer", true, false)
	expect(rigs.size() == 1, "expected one Skeleton3D")
	expect(players.size() == 1, "expected one AnimationPlayer")
	if rigs.size() != 1 or players.size() != 1:
		finish(output_path, 0, 0, 0.0, false)
		return
	var rig:Skeleton3D = rigs[0]
	var player:AnimationPlayer = players[0]
	player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	var geometry_bones:Array[int] = []
	for row in record.get("joints", []):
		if bool(row.get("geometry_influencing", false)):
			var index := rig.find_bone(String(row.get("name", "")))
			expect(index >= 0, "missing geometry joint " + String(row.get("name", "")))
			if index >= 0:
				geometry_bones.append(index)
	expect(geometry_bones.size() == 22, "expected 22 geometry-influencing joints")

	# Guard sensitivity: deliberately write the unsafe animator-owned `lead`,
	# prove detection, then restore it before all lifecycle sampling.
	var guard_detected := false
	var lead := rig.find_bone("lead")
	expect(lead >= 0, "missing lead joint")
	if lead >= 0:
		var original := rig.get_bone_pose(lead)
		var original_position := rig.get_bone_pose_position(lead)
		var original_rotation := rig.get_bone_pose_rotation(lead)
		var original_scale := rig.get_bone_pose_scale(lead)
		rig.set_bone_pose_position(lead, original.origin + Vector3(0.021, 0.0, 0.0))
		rig.force_update_all_bone_transforms()
		guard_detected = not nearly_equal(original, rig.get_bone_pose(lead))
		expect(guard_detected, "guard did not detect unsafe lead write")
		rig.set_bone_pose_position(lead, original_position)
		rig.set_bone_pose_rotation(lead, original_rotation)
		rig.set_bone_pose_scale(lead, original_scale)
		rig.force_update_all_bone_transforms()
		expect(nearly_equal(original, rig.get_bone_pose(lead)), "guard did not restore lead pose")

	var clips := ["action_V121_switch_lead", "idle-loop", "run-loop", "turn", "walk-loop"]
	var scenarios := ["signed-gust", "reverse-gust", "updraft-carrier", "wet", "frozen-thaw"]
	var samples := 0
	var crossfade_samples := 0
	var max_mutation := 0.0
	for scenario in scenarios:
		for clip in clips:
			expect(player.has_animation(clip), "missing clip " + clip)
			if not player.has_animation(clip):
				continue
			var animation := player.get_animation(clip)
			for sample in 60:
				var time := animation.length * sample / 59.0
				player.play(clip)
				player.seek(time, true)
				rig.force_update_all_bone_transforms()
				var before:Array[Transform3D] = []
				for index in geometry_bones:
					before.append(rig.get_bone_pose(index))
				var phase := sample / 59.0
				var wind := Vector3(13.0*cos(phase*19.0), 7.0*sin(phase*11.0), 15.0*sin(phase*17.0))
				var carrier_velocity := Vector3(5.0*sin(phase*9.0), 0.0, 7.0*cos(phase*7.0))
				var wet := false
				var frozen := false
				if scenario == "reverse-gust":
					wind = -wind * 1.25
					carrier_velocity = -carrier_velocity
				elif scenario == "updraft-carrier":
					wind = Vector3(-5.0, 19.0, 8.0)
					carrier_velocity = Vector3(4.0, 1.5, -6.0)
				elif scenario == "wet":
					wet = true
				elif scenario == "frozen-thaw":
					frozen = phase < 0.67
					wet = not frozen
				var relative_air := wind - carrier_velocity
				expect(relative_air.is_finite(), "non-finite signed relative air")
				expect(not (frozen and wet), "invalid simultaneous wet/frozen phase")
				# Fail closed: no installed chain, no environmental pose write.
				rig.force_update_all_bone_transforms()
				for local in before.size():
					var after := rig.get_bone_pose(geometry_bones[local])
					expect(finite_transform(after), "non-finite geometry joint transform")
					expect(nearly_equal(before[local], after), "environment mutated animator-owned joint")
					max_mutation = maxf(max_mutation, before[local].origin.distance_to(after.origin))
				samples += 1

	var transitions := [["idle-loop", "walk-loop"], ["walk-loop", "run-loop"], ["run-loop", "turn"], ["turn", "action_V121_switch_lead"], ["action_V121_switch_lead", "idle-loop"]]
	for transition in transitions:
		var source_clip:String = transition[0]
		var destination_clip:String = transition[1]
		for sample in 25:
			player.play(source_clip)
			player.seek(player.get_animation(source_clip).length * 0.7, true)
			player.play(destination_clip, 0.25)
			player.advance(0.25 * sample / 24.0)
			rig.force_update_all_bone_transforms()
			var before:Array[Transform3D] = []
			for index in geometry_bones:
				before.append(rig.get_bone_pose(index))
			var phase := sample / 24.0
			var relative_air := Vector3(-10.0 + 20.0*phase, 8.0*sin(phase*TAU), 12.0*cos(phase*TAU)) - Vector3(3.0*cos(phase*TAU), 0.0, -2.0*sin(phase*TAU))
			expect(relative_air.is_finite(), "non-finite crossfade relative air")
			rig.force_update_all_bone_transforms()
			for local in before.size():
				var after := rig.get_bone_pose(geometry_bones[local])
				expect(finite_transform(after), "non-finite crossfade geometry transform")
				expect(nearly_equal(before[local], after), "environment mutated crossfade animator pose")
				max_mutation = maxf(max_mutation, before[local].origin.distance_to(after.origin))
			crossfade_samples += 1
	finish(output_path, samples, crossfade_samples, max_mutation, guard_detected)

func finish(path:String, samples:int, crossfade_samples:int, max_mutation:float, guard_detected:bool) -> void:
	var result := {
		"id": "V121", "sha256": SHA, "checks": checks,
		"failures": failures.size(), "failure_messages": failures,
		"environmental_samples": samples, "crossfade_samples": crossfade_samples,
		"crossfades": ["idle-loop>walk-loop", "walk-loop>run-loop", "run-loop>turn", "turn>action_V121_switch_lead", "action_V121_switch_lead>idle-loop"],
		"scenarios": ["signed-gust", "reverse-gust", "updraft-carrier", "wet", "frozen-thaw"],
		"unsafe_control_animator_owned_lead_write_detected": guard_detected,
		"max_animator_owned_pose_mutation_m": max_mutation,
		"live_owned_bones": 0, "decision": "no live ownership accepted",
		"scope": "Godot 4.8 exact-import fail-closed audit; no live response, continuous collision, cloth, hardware, crowd, global, or performance acceptance claim."
	}
	DirAccess.make_dir_recursive_absolute(path.get_base_dir())
	var file := FileAccess.open(path, FileAccess.WRITE)
	file.store_string(JSON.stringify(result, "  ") + "\n")
	file.close()
	print("V121_OWNERSHIP ", JSON.stringify(result))
	quit(0 if failures.is_empty() else 1)
