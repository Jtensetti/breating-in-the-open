extends SceneTree
## Compare the additive actor with a second, animation-only imported instance
## through real AnimationPlayer blends and consecutive frames.
const Layer = preload("wardrobe_live_layer.gd")
var fails := 0
var checks := 0
func check(ok: bool, label: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		printerr("FAIL ", label)
func _initialize() -> void:
	await process_frame
	if not run_test():
		fails += 1
	print("Live blend: %d checks, %d failed" % [checks, fails])
	quit(1 if fails else 0)
func load_actor(filename: String) -> Dictionary:
	var d := GLTFDocument.new()
	var state := GLTFState.new()
	if d.append_from_file(filename,state) != OK:
		return {}
	var fig := d.generate_scene(state)
	root.add_child(fig)
	var sk: Skeleton3D = fig.find_children("*","Skeleton3D",true,false)[0]
	var player: AnimationPlayer = fig.find_children("*","AnimationPlayer",true,false)[0]
	player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	return {"figure":fig,"sk":sk,"player":player}
func run_test() -> bool:
	var args := OS.get_cmdline_user_args()
	if args.is_empty():
		return false
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
	var a := load_actor(args[0])
	var b := load_actor(args[0])
	if a.is_empty() or b.is_empty():
		return false
	var sk: Skeleton3D = a.sk
	var control: Skeleton3D = b.sk
	var p: AnimationPlayer = a.player
	var ref: AnimationPlayer = b.player
	var layer := Layer.new(sk)
	var chain := PackedStringArray(["hair0","hair1","hair2","hair3"])
	check(layer.add_chain("head", chain, Vector3.DOWN, 10.0, 2.0, Callable(), true), "111 calibration")
	var owned: Array[int] = []
	for n in chain:
		owned.append(sk.find_bone(n))
	var max_offset := 0.0
	for i in 180:
		check(layer.begin_pose(), "begin %d" % i)
		if i in [0, 45, 90, 135]:
			var clip: String = {0:"idle-loop",45:"walk-loop",90:"run-loop",135:"turn"}[i]
			p.play(clip, 0.2)
			ref.play(clip, 0.2)
		p.advance(1.0/60)
		ref.advance(1.0/60)
		var matches := true
		for bone in sk.get_bone_count():
			matches = matches and sk.get_bone_pose_rotation(bone).is_equal_approx(control.get_bone_pose_rotation(bone))
			matches = matches and sk.get_bone_pose_position(bone).is_equal_approx(control.get_bone_pose_position(bone))
		check(matches, "animation restored against independent actor %d" % i)
		check(layer.end_pose(1.0/60, Vector3(5, 2, 1), Vector3.ZERO, 0), "apply %d" % i)
		var unchanged := true
		for bone in sk.get_bone_count():
			if bone in owned:
				max_offset = maxf(max_offset, sk.get_bone_pose_rotation(bone).angle_to(control.get_bone_pose_rotation(bone)))
			else:
				unchanged = unchanged and sk.get_bone_pose_rotation(bone).is_equal_approx(control.get_bone_pose_rotation(bone))
		check(unchanged, "unowned blend pose %d" % i)
	layer.reset()
	var restored := true
	for bone in sk.get_bone_count():
		restored = restored and sk.get_bone_pose_rotation(bone).is_equal_approx(control.get_bone_pose_rotation(bone))
	check(restored, "final restoration")
	check(max_offset > 0.03, "additive response survived actual blend")
	print("BLEND_METRICS ", JSON.stringify({"glb_sha256":FileAccess.get_sha256(args[0]),"frames":180,"transitions":3,"max_joint_offset_deg":rad_to_deg(max_offset)}))
	a.figure.free()
	b.figure.free()
	return true
