extends SceneTree
## Actual imported V106 lifecycle and negative controls for feather fans/crest.
const Fit = preload("weather_fit_V106_feathers.gd")
const Library = preload("../../materials/library.gd")
var checks := 0
var failures := 0
var rig: Skeleton3D
var player: AnimationPlayer
var fit: Fit
var owned: Array[int] = []
var authored: Array[Quaternion] = []

func check(ok: bool, label: String):
	checks += 1
	if not ok: failures += 1; printerr("FAIL ", label)

func rotations() -> Array[Quaternion]:
	var values: Array[Quaternion] = []
	for i in rig.get_bone_count(): values.append(rig.get_bone_pose_rotation(i))
	return values

func restored() -> bool:
	for i in authored.size():
		if not authored[i].is_equal_approx(rig.get_bone_pose_rotation(i)): return false
	return true

func offsets() -> Array[Quaternion]:
	var values: Array[Quaternion] = []
	for i in owned: values.append(authored[i].inverse() * rig.get_bone_pose_rotation(i))
	return values

func centre(tri: PackedVector3Array) -> Vector3: return (tri[0] + tri[1] + tri[2]) / 3.0

func _initialize(): call_deferred("run")

func run():
	var args := OS.get_cmdline_user_args()
	if args.size() != 2: quit(2); return
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
	var doc := GLTFDocument.new(); var state := GLTFState.new()
	if doc.append_from_file(args[0], state) != OK: quit(1); return
	var actor := doc.generate_scene(state); root.add_child(actor)
	rig = actor.find_children("*", "Skeleton3D", true, false)[0]
	player = actor.find_children("*", "AnimationPlayer", true, false)[0]
	player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	player.play("action_V106_thermal_scan"); player.seek(25.0 / 60.0, true)
	authored = rotations()
	var lib := Library.new(); var sha := FileAccess.get_sha256(args[0])
	check(not Fit.new().install(rig, "stale", lib), "stale source rejected")
	fit = Fit.new()
	if not fit.install(rig, sha, lib): quit(1); return
	for name in Fit.CHAINS: owned.append(rig.find_bone(name))
	var unique := {}
	for index in owned: unique[index] = true
	check(owned.size() == 4 and not owned.has(-1) and unique.size() == 4, "three tail feathers and crest owned")
	var animator_names := ["root", "hips", "spine", "chest", "neck", "head", "camera", "shoulder.L", "shoulder.R", "hand.L", "hand.R", "thigh.L", "thigh.R"]
	for name in animator_names: check(rig.find_bone(name) not in owned, name + " remains animator owned")
	check(not fit.end_pose(.01, Vector3.ZERO, Vector3.ZERO, 0), "end without begin rejected")
	check(fit.clearance(), "authored action pose passes guards")
	var flow := Vector3(9,8,7)
	var dry_sections := [0.0,0.0,0.0,0.0]
	var wet_sections := dry_sections.duplicate()
	var frozen: Array[Quaternion] = []
	var frost_drift := 0.0; var thaw_delta := 0.0
	for stage in range(4):
		var flag := 0 if stage == 0 or stage == 3 else 2 if stage == 1 else 6
		for frame in range(120):
			check(fit.begin_pose(), "begin pose")
			check(restored(), "begin restores authored rotations")
			check(not fit.begin_pose(), "duplicate begin rejected")
			check(fit.end_pose(1.0/60.0, flow if stage < 2 else -flow, Vector3(0,0,1.2), flag), "environment step")
			check(not fit.end_pose(.01, Vector3.ZERO, Vector3.ZERO, 0), "duplicate end rejected")
			var value := offsets()
			if stage == 0:
				for j in value.size(): dry_sections[j] = maxf(dry_sections[j], rad_to_deg(Quaternion.IDENTITY.angle_to(value[j])))
			if stage == 1:
				for j in value.size(): wet_sections[j] = maxf(wet_sections[j], rad_to_deg(Quaternion.IDENTITY.angle_to(value[j])))
			for bone in authored.size():
				if bone not in owned: check(authored[bone].is_equal_approx(rig.get_bone_pose_rotation(bone)), "unowned bone unchanged")
			if stage == 2:
				if frame == 0: frozen = value
				for j in frozen.size(): frost_drift = maxf(frost_drift, rad_to_deg(frozen[j].angle_to(value[j])))
			if stage == 3 and frame == 119:
				for j in frozen.size(): thaw_delta = maxf(thaw_delta, rad_to_deg(frozen[j].angle_to(value[j])))
	var dry := 0.0; var wet := 0.0
	for value in dry_sections: dry += value
	for value in wet_sections: wet += value
	check(dry_sections.max() > .05 and wet_sections.max() > .03, "dry and wet movement detected")
	check(wet > .03 and wet < dry, "wet response attenuated")
	check(frost_drift < .08, "freeze holds relative response")
	check(thaw_delta > .05, "thaw resumes response")
	fit.reset(); check(restored(), "reset restores authored pose")
	# Exact baseline triangles: snapshot authored relations, then translate fan4.L
	# so each existing fan4.L/fan2.L pair coincides.
	fit.snapshot_patch()
	var triangle_cases := 0; var triangle_rejections := 0
	var root_bone := rig.find_bone("fan4.L")
	for patch in fit._patches:
		var a := fit.positions(patch.a); var b := fit.positions(patch.b)
		if a.is_empty() or b.is_empty(): continue
		var base := rig.get_bone_global_pose(root_bone)
		var moved := base; moved.origin += centre(b[0]) - centre(a[0])
		rig.set_bone_global_pose(root_bone, moved); rig.force_update_all_bone_transforms()
		triangle_cases += 1
		if not fit.patch_clear(): triangle_rejections += 1
		rig.set_bone_global_pose(root_bone, base); rig.force_update_all_bone_transforms()
	check(triangle_cases == 2 and triangle_rejections == 2, "both exact imported triangle collisions rejected")
	# Collapse one fitted point pair exactly by translating its owned bone. This is
	# an intentionally impossible control, not representative animation.
	var probe: Array = fit._probes[0]
	var moving_bone: int = probe[0][0][0]
	var chain_root := moving_bone
	var chain_base := rig.get_bone_global_pose(chain_root)
	var collapsed := chain_base; collapsed.origin += fit.skin(probe[1]) - fit.skin(probe[0])
	rig.set_bone_global_pose(chain_root, collapsed); rig.force_update_all_bone_transforms()
	var collapsed_rejected := not fit.point_clear()
	rig.set_bone_global_pose(chain_root, chain_base); rig.force_update_all_bone_transforms()
	check(collapsed_rejected, "collapsed fitted point pair rejected")
	check(restored(), "negative controls restored")
	check(fit.begin_pose(), "hitch begin")
	check(not fit.end_pose(1.0, Vector3.ZERO, Vector3.ZERO, 0), "one-second hitch rejected")
	check(restored(), "hitch restores authored pose")
	var report := {"id":"V106","sha256":sha,"checks":checks,"failures":failures,"dry_sum_degrees":dry,"wet_sum_degrees":wet,"dry_sections_degrees":dry_sections,"wet_sections_degrees":wet_sections,"freeze_max_relative_drift_deg":frost_drift,"thaw_max_relative_change_deg":thaw_delta,"exact_triangle_cases":triangle_cases,"exact_triangle_rejections":triangle_rejections,"collapsed_point_rejected":collapsed_rejected,"patch_baseline_hits":fit.patch_baseline_hits,"patch_candidate_checks":fit.patch_candidate_checks,"patch_rejections":fit.patch_rejections,"point_rejections":fit.point_rejections,"feather_bones_live_owned":4,"animator_owned_examples":animator_names.size()}
	var output := FileAccess.open(args[1], FileAccess.WRITE)
	output.store_string(JSON.stringify(report, "  ", false, true) + "\n"); output.close()
	print("WEATHER_FIT_TEST ", JSON.stringify(report))
	actor.free(); quit(1 if failures else 0)
