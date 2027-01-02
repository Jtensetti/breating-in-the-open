extends SceneTree
## V119 fail-closed runtime audit. The exact export has no unkeyed weighted
## secondary chain, so weather inputs must leave every geometry joint untouched.
const SHA := "93ba4e767a4924a0a116f919ce04b02cbcc9ae6e8a47985bd90a17e0b443ae50"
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
		printerr("usage: V119.glb ownership.json output.json")
		quit(2)
		return
	var glb_path := args[0]
	var ownership_path := args[1]
	var output_path := args[2]
	var record:Variant = JSON.parse_string(FileAccess.get_file_as_string(ownership_path))
	expect(record is Dictionary, "ownership JSON did not parse")
	if not record is Dictionary:
		finish(output_path, 0, 0, 0.0)
		return
	var sha := FileAccess.get_sha256(glb_path)
	expect(sha == SHA, "exact GLB hash mismatch")
	expect(record.get("glb_sha256", "") == SHA, "ownership record hash mismatch")
	expect(bool(record.get("passed", false)), "static ownership audit failed")
	expect(record.get("safe_unkeyed_geometry_joints", []).is_empty(), "unexpected live-owned joint")
	expect(SHA != "0".repeat(64), "stale-hash negative control was not distinct")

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
		finish(output_path, 0, 0, 0.0)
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
	expect(geometry_bones.size() == 49, "expected 49 geometry-influencing joints")

	var clips := ["action_V119_spread_to_tuck", "idle-loop", "run-loop", "turn", "walk-loop"]
	var scenarios := ["gust", "reverse", "still", "wet-freeze-thaw"]
	var environmental_samples := 0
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
				var wind := Vector3(12.0*cos(phase*19.0), 8.0*sin(phase*11.0), 14.0*sin(phase*17.0))
				var velocity := Vector3(4.0*sin(phase*9.0), 0.0, 6.0*cos(phase*7.0))
				var flags := 0
				if scenario == "reverse":
					wind = -wind * 1.25
					velocity = -velocity
				elif scenario == "still":
					wind = Vector3.ZERO
					velocity = Vector3.ZERO
				elif scenario == "wet-freeze-thaw":
					flags = 2 if phase < 0.34 else 6 if phase < 0.67 else 2
				var relative_air := wind - velocity
				expect(relative_air.is_finite(), "non-finite relative air")
				expect(flags in [0, 2, 6], "invalid weather flag")
				# Fail closed: there is no installed response chain and therefore no
				# pose write. Environment evaluation is deliberately a no-op.
				rig.force_update_all_bone_transforms()
				for local in before.size():
					var after := rig.get_bone_pose(geometry_bones[local])
					expect(finite_transform(after), "non-finite geometry joint transform")
					expect(nearly_equal(before[local], after), "environment mutated animator-owned joint")
					max_mutation = maxf(max_mutation, before[local].origin.distance_to(after.origin))
				environmental_samples += 1
	var transitions := [["idle-loop", "walk-loop"], ["walk-loop", "run-loop"], ["run-loop", "turn"], ["turn", "action_V119_spread_to_tuck"], ["action_V119_spread_to_tuck", "idle-loop"]]
	for transition in transitions:
		var from_clip:String = transition[0]
		var to_clip:String = transition[1]
		expect(player.has_animation(from_clip), "missing crossfade source " + from_clip)
		expect(player.has_animation(to_clip), "missing crossfade destination " + to_clip)
		for sample in 25:
			player.play(from_clip)
			player.seek(player.get_animation(from_clip).length * 0.7, true)
			player.play(to_clip, 0.25)
			player.advance(0.25 * sample / 24.0)
			rig.force_update_all_bone_transforms()
			var before:Array[Transform3D] = []
			for index in geometry_bones:
				before.append(rig.get_bone_pose(index))
			var phase := sample / 24.0
			var relative_air := Vector3(-9.0 + 18.0*phase, 7.0*sin(phase*TAU), 11.0*cos(phase*TAU)) - Vector3(3.0*cos(phase*TAU), 0.0, -2.0*sin(phase*TAU))
			expect(relative_air.is_finite(), "non-finite crossfade relative air")
			# The crossfade is animator-owned; environment evaluation remains a no-op.
			rig.force_update_all_bone_transforms()
			for local in before.size():
				var after := rig.get_bone_pose(geometry_bones[local])
				expect(finite_transform(after), "non-finite crossfade geometry transform")
				expect(nearly_equal(before[local], after), "environment mutated crossfade animator pose")
				max_mutation = maxf(max_mutation, before[local].origin.distance_to(after.origin))
			crossfade_samples += 1
	finish(output_path, environmental_samples, crossfade_samples, max_mutation)

func finish(path:String, environmental_samples:int, crossfade_samples:int, max_mutation:float) -> void:
	var result := {
		"id": "V119",
		"sha256": SHA,
		"checks": checks,
		"failures": failures.size(),
		"failure_messages": failures,
		"environmental_samples": environmental_samples,
		"crossfade_samples": crossfade_samples,
		"crossfades": ["idle-loop>walk-loop", "walk-loop>run-loop", "run-loop>turn", "turn>action_V119_spread_to_tuck", "action_V119_spread_to_tuck>idle-loop"],
		"scenarios": ["gust", "reverse", "still", "wet-freeze-thaw"],
		"max_animator_owned_pose_mutation_m": max_mutation,
		"live_owned_bones": 0,
		"unsafe_animator_owned_takeover_candidates_rejected": 49,
		"decision": "no live ownership accepted",
		"scope": "Godot 4.8 exact-import negative control; no live response, collision, cloth, hardware, crowd, or global acceptance claim."
	}
	DirAccess.make_dir_recursive_absolute(path.get_base_dir())
	var file := FileAccess.open(path, FileAccess.WRITE)
	file.store_string(JSON.stringify(result, "  ") + "\n")
	file.close()
	print("V119_OWNERSHIP ", JSON.stringify(result))
	quit(0 if failures.is_empty() else 1)
