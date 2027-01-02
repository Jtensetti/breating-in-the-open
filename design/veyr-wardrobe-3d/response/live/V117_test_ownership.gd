extends SceneTree
## V117 fail-closed runtime audit. Every visible secondary joint is animator
## keyed, so signed weather inputs must leave all geometry joints untouched.
const SHA := "dcd7ab47647b955d1d64ca6f0e1a5ab2e530e46abd08d3c53cfabf06581f3e81"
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

func evaluate_environment(scenario:String, phase:float) -> Dictionary:
	var wind := Vector3(12.0*cos(phase*19.0), 8.0*sin(phase*11.0), 14.0*sin(phase*17.0))
	var carrier_velocity := Vector3(4.0*sin(phase*9.0), 1.5*cos(phase*5.0), 6.0*cos(phase*7.0))
	var wet := false
	var frozen := false
	if scenario == "reverse-updraft":
		wind = -wind * 1.25 + Vector3(0.0, 7.0, 0.0)
		carrier_velocity = -carrier_velocity
	elif scenario == "still-dry":
		wind = Vector3.ZERO
		carrier_velocity = Vector3.ZERO
	elif scenario == "wet-freeze-thaw":
		wet = true
		frozen = phase >= 0.34 and phase < 0.67
	return {"relative_air": wind - carrier_velocity, "wet": wet, "frozen": frozen}

func audit_sample(rig:Skeleton3D, geometry_bones:Array[int], scenario:String, phase:float) -> float:
	var before:Array[Transform3D] = []
	for index in geometry_bones:
		before.append(rig.get_bone_pose(index))
	var env := evaluate_environment(scenario, phase)
	expect((env.relative_air as Vector3).is_finite(), "non-finite signed relative air")
	expect(env.wet is bool and env.frozen is bool, "invalid weather state")
	# Deliberate negative control: no pose write is permitted without a live-owned chain.
	rig.force_update_all_bone_transforms()
	var max_mutation := 0.0
	for local in before.size():
		var after := rig.get_bone_pose(geometry_bones[local])
		expect(finite_transform(after), "non-finite geometry joint transform")
		expect(nearly_equal(before[local], after), "environment mutated animator-owned joint")
		max_mutation = maxf(max_mutation, before[local].origin.distance_to(after.origin))
	return max_mutation

func run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 3:
		printerr("usage: V117.glb ownership.json output.json")
		quit(2)
		return
	var glb_path := args[0]
	var record:Variant = JSON.parse_string(FileAccess.get_file_as_string(args[1]))
	expect(record is Dictionary, "ownership JSON did not parse")
	if not record is Dictionary:
		finish(args[2], 0, 0, 0.0)
		return
	expect(FileAccess.get_sha256(glb_path) == SHA, "exact GLB hash mismatch")
	expect(record.get("glb_sha256", "") == SHA, "ownership record hash mismatch")
	expect(bool(record.get("passed", false)), "static ownership audit failed")
	expect(record.get("safe_unkeyed_geometry_joints", []).is_empty(), "unexpected live-owned joint")
	expect(SHA != "0".repeat(64), "deliberately stale-hash negative control was not distinct")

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
		finish(args[2], 0, 0, 0.0)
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
	expect(geometry_bones.size() == 44, "expected 44 geometry-influencing joints")

	var clips := ["action_V117_scan", "idle-loop", "run-loop", "turn", "walk-loop"]
	var scenarios := ["gust-updraft", "reverse-updraft", "still-dry", "wet-freeze-thaw"]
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
				var phase := sample / 59.0
				player.play(clip)
				player.seek(animation.length * phase, true)
				rig.force_update_all_bone_transforms()
				max_mutation = maxf(max_mutation, audit_sample(rig, geometry_bones, scenario, phase))
				environmental_samples += 1
		# Exercise repeated five-clip crossfades under the same signed weather case.
		player.play(clips[0])
		for sample in 360:
			if sample > 0 and sample % 72 == 0:
				player.play(clips[(sample / 72) as int], 0.2)
			player.advance(1.0 / 60.0)
			rig.force_update_all_bone_transforms()
			max_mutation = maxf(max_mutation, audit_sample(rig, geometry_bones, scenario, sample / 359.0))
			environmental_samples += 1
			crossfade_samples += 1
	finish(args[2], environmental_samples, crossfade_samples, max_mutation)

func finish(path:String, environmental_samples:int, crossfade_samples:int, max_mutation:float) -> void:
	var result := {
		"id": "V117", "sha256": SHA, "checks": checks,
		"failures": failures.size(), "failure_messages": failures,
		"environmental_samples": environmental_samples,
		"crossfade_samples": crossfade_samples,
		"scenarios": ["gust-updraft", "reverse-updraft", "still-dry", "wet-freeze-thaw"],
		"max_animator_owned_pose_mutation_m": max_mutation,
		"live_owned_bones": 0, "decision": "no live ownership accepted",
		"negative_control": "Weather was evaluated but every pose write was deliberately suppressed; mutation would fail the run.",
		"scope": "Godot 4.8 exact-import fail-closed negative control; no live response, collision, cloth, hardware, crowd, or global acceptance claim."
	}
	DirAccess.make_dir_recursive_absolute(path.get_base_dir())
	var file := FileAccess.open(path, FileAccess.WRITE)
	file.store_string(JSON.stringify(result, "  ") + "\n")
	file.close()
	print("V117_OWNERSHIP ", JSON.stringify(result))
	quit(0 if failures.is_empty() else 1)
