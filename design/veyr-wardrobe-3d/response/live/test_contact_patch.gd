extends SceneTree
## godot --headless --script "$PWD/test_contact_patch.gd" -- /abs/rigged /abs/fit [IDs...]
const Guard = preload("contact_patch.gd")
func _initialize():
	await process_frame
	if not synthetic():
		printerr("Contact patch fixture failed")
		quit(1)
		return
	print("Contact patch fixture passed")
	var args := OS.get_cmdline_user_args()
	if not args.is_empty():
		if args.size() < 3:
			quit(2)
			return
		GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
		for code in args.slice(2):
			if not real_actor(code,args[0].path_join(code+".glb"),args[1].path_join(code+".json")):
				printerr(code," guard failed")
				quit(1)
				return
	quit(0)

func synthetic() -> bool:
	var rig := Skeleton3D.new()
	rig.add_bone("root")
	rig.add_bone("strand")
	rig.add_bone("tip")
	rig.set_bone_parent(1,0)
	rig.set_bone_parent(2,1)
	root.add_child(rig)
	var sha := "a".repeat(64)
	var data := {"id":"test","sha256":sha,"chain":["strand"],
		"points":[[["tip",1,0,-0.8,-0.1]],[["tip",1,0,-1.2,-0.1]],[["tip",1,0,-1,0.1]],
		[["root",1,0.05,-1.3,0]],[["root",1,0.20,-1.3,0]],[["root",1,0.05,-0.7,0]]],
		"pairs":[[0,1,2,3,4,5]]}
	var guard := Guard.new()
	if guard.install(rig,"b".repeat(64),data):
		return false
	var bad := data.duplicate(true)
	bad.pairs[0][2] = 999
	if guard.install(rig,sha,bad):
		return false
	bad = data.duplicate(true)
	bad.points[0][0][1] = 0.1
	if guard.install(rig,sha,bad):
		return false
	if not guard.install(rig,sha,data) or guard.install(rig,sha,data):
		return false
	guard.reset()
	if guard.end_pose(0.1,Vector3.ZERO,Vector3.ZERO,0):
		return false
	if not guard.begin_pose() or guard.begin_pose() or guard.end_pose(NAN,Vector3.ZERO,Vector3.ZERO,0):
		return false
	if guard.input_failures != 3:
		return false
	guard.reset()
	# Authored placement intersects. Returning the strand to rest on the next
	# frame must remove that exact exemption and stop the lateral gust.
	if not guard.begin_pose():
		return false
	rig.set_bone_pose_position(1, Vector3(0.075,0,0))
	if not guard.end_pose(0,Vector3.ZERO,Vector3.ZERO,0) or guard.patch_baseline_hits != 1:
		return false
	for i in 12:
		if not guard.begin_pose():
			return false
		rig.set_bone_pose_position(1,Vector3.ZERO)
		if not guard.end_pose(1.0/60,Vector3(10,0,0),Vector3.ZERO,0):
			return false
		if rig.get_bone_pose_rotation(1).get_angle() > 0.055:
			return false
	if guard.patch_baseline_hits != 1 or guard.blocked_steps == 0 or guard.patch_rejections == 0:
		return false
	guard.reset()
	if guard.blocked_steps != 0 or guard.input_failures != 0 or not rig.get_bone_pose_rotation(1).is_equal_approx(Quaternion.IDENTITY):
		return false
	rig.free()
	return true

func real_actor(code:String, glb:String, fit:String) -> bool:
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if doc.append_from_file(glb,state) != OK:
		return false
	var actor := doc.generate_scene(state)
	root.add_child(actor)
	var rig:Skeleton3D = actor.find_children("*","Skeleton3D",true,false)[0]
	var player:AnimationPlayer = actor.find_children("*","AnimationPlayer",true,false)[0]
	player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	var data = JSON.parse_string(FileAccess.get_file_as_string(fit))
	var guard := Guard.new()
	if not guard.install(rig,FileAccess.get_sha256(glb),data):
		return false
	var blocked := 0
	var tested := 0
	var rejected := 0
	var frames := 0
	for direction in [1,-1]:
		for clip in player.get_animation_list():
			guard.reset()
			player.stop()
			rig.reset_bone_poses()
			var duration := player.get_animation(clip).length
			var last := roundi(duration*60)
			for i in range(-30,last+1):
				if not guard.begin_pose():
					return false
				if i == -30:
					player.play(clip)
				player.seek(maxi(i,0)*duration/last,true)
				var t := i/60.0
				var phase := float(i)/last
				var wind:Vector3 = Vector3(10*cos(t*6.1),7*sin(t*4.3),9*sin(t*6.1))*direction
				var carrier:Vector3 = Vector3(3*sin(t*3),0,4*cos(t*3))*direction
				var flags := 0 if phase<0.3 or phase>=0.8 else 2 if phase<0.6 else 6
				if not guard.end_pose(1.0/60,wind,carrier,flags) or guard.layer.unsafe_baselines:
					return false
				frames += 1
			blocked += guard.blocked_steps
			tested += guard.patch_candidate_checks
			rejected += guard.patch_rejections
	guard.reset()
	actor.free()
	print(code," frames=",frames," blocked=",blocked," checked=",tested," rejected=",rejected)
	return tested>0 and blocked>0
