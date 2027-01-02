extends SceneTree
## Drive the real 841 bell through calibrated contacts without changing the saved animation.
const Response = preload("wardrobe_response.gd")
# Dimensions from m841.foundry. All positions below use the bell's local frame.
const U := 2.12 / 906.0
const STEP := 1.0 / 120.0
const EYE := 13.0 * U
const TIP := 39.0 * U
const RIM := 16.0 * U
const DROP := 45.0 * U
const BEAD := 5.4 * U
var bell: int
var hammer: int
var rig: Skeleton3D
var actor: Response
var last := Vector3.ZERO
var minimum := INF
var events: Array[Dictionary] = []


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 1:
		printerr("Supply the path to rigged/841.glb")
		quit(2)
		return
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
	await process_frame
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if doc.append_from_file(args[0], state) != OK:
		quit(2)
		return
	var scene := doc.generate_scene(state)
	root.add_child(scene)
	rig = scene.find_children("*", "Skeleton3D", true, false)[0]
	var player: AnimationPlayer = scene.find_children("*", "AnimationPlayer", true, false)[0]
	bell = rig.find_bone("bell")
	hammer = rig.find_bone("clapper")
	if bell < 0 or hammer < 0 or rig.get_bone_parent(hammer) != bell:
		printerr("The clapper must pivot inside the bell.")
		quit(1)
		return
	actor = Response.new("841", rig)
	if not actor.add_pair("lip", "metal", "metal", 0.06, 0.12):
		quit(1)
		return
	var clean := player.get_animation_list().size() == 5
	var rest := rig.get_bone_rest(hammer)
	if rest.origin.distance_to(Vector3.UP * EYE) > 0.0001:
		printerr("Pivot does not match the model.")
		quit(1)
		return
	for clip in player.get_animation_list():
		actor.reset()
		minimum = INF
		events.clear()
		player.play(clip)
		var frames := roundi(player.get_animation(clip).length / STEP)
		for index in range(frames + 1):
			player.seek(index * STEP, true)
			sample(index)
		print("BAKED ", clip, " samples ", frames+1, " nearest rim mm ", snappedf(minimum*1000,.001), " strikes ", events.size())
		clean = clean and events.is_empty() and minimum > 0
	player.stop()
	rig.reset_bone_poses()
	# The independent fixture approaches one lip, dwells, crosses the centre
	# and hits the opposite lip. Stop driving the clip before applying this test.
	for blocked in [true, false]:
		actor.reset()
		minimum = INF
		events.clear()
		for index in 145:
			var degrees := clampf((index-12) / 30.0,0,1)*21.0 - clampf((index-76)/48.0,0,1)*42.0
			var spin := Quaternion(Vector3.BACK, deg_to_rad(degrees))
			rig.set_bone_pose_rotation(bell, rig.get_bone_rest(bell).basis.get_rotation_quaternion() * spin)
			var free := Quaternion.IDENTITY if blocked else spin
			rig.set_bone_pose_rotation(hammer, rest.basis.get_rotation_quaternion() * free)
			sample(index)
		print("BENCH blocked ", blocked, " strikes ", events.size(), " nearest rim mm ", snappedf(minimum*1000,.001))
		clean = clean and events.size() == (0 if blocked else 2)
		for event in events:
			print("STRIKE ",event.cue," at ",event.time," s, speed ",event.speed_mps," m/s")
			clean = clean and event.cue == "metal_clink" and event.gain > 0 and event.speed_mps >= .05
	scene.free()
	quit(0 if clean else 1)


func sample(index: int) -> void:
	var frame := rig.get_bone_global_pose(bell)
	var pose := frame.affine_inverse() * rig.get_bone_global_pose(hammer)
	var tip := pose * (Vector3.UP * TIP)
	var radial := Vector3(tip.x, 0, tip.z)
	var along := radial.normalized() if radial.length_squared() > 0.00000001 else Vector3.RIGHT
	var lip := along * RIM + Vector3.UP * DROP
	var normal := (tip - lip).normalized()
	var gap := tip.distance_to(lip) - BEAD
	minimum = minf(minimum, gap)
	var velocity := (tip - last) / STEP if index > 0 else Vector3.ZERO
	last = tip
	var world := rig.global_transform * frame
	var event := actor.contact("lip",index*STEP,gap,world.basis*normal,world.basis*velocity,world*lip)
	if not event.is_empty():
		events.append(event)
