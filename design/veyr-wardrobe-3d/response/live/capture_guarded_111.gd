extends "capture_live_111.gd"
## Same sampling, settling, winds, skinning and meshes as the unguarded control.
const Guard = preload("pass_runner_guard.gd")
var proof := {}

func capture_clip(clip: String, label: String, wind: Vector3, limit: float) -> bool:
	var layer := Layer.new(rig)
	var guard := Guard.new()
	if limit != Guard.LIMIT or not guard.install(layer, rig, FileAccess.get_sha256(OS.get_cmdline_user_args()[0])):
		return false
	var minimum := INF
	var moving := 0
	var blocked := 0
	var duration := player.get_animation(clip).length
	var intervals := roundi(duration*30)
	if intervals < 1:
		return false
	var max_offset := 0.0
	for frame in range(-45, intervals+1):
		if not layer.begin_pose():
			return false
		if frame == -45:
			player.play(clip)
		player.seek(duration*maxi(0,frame)/intervals,true)
		var base := rig.get_bone_pose_rotation(rig.find_bone("hair0"))
		if not layer.end_pose(1.0/30,wind,Vector3.ZERO,0,0.0 if label=="base" else 1.0):
			return false
		max_offset = maxf(max_offset,rad_to_deg(base.angle_to(rig.get_bone_pose_rotation(rig.find_bone("hair0")))))
		if frame >= 0:
			if layer.unsafe_baselines != 0 or guard.gap_m < 0.0:
				printerr("Guard failed on ", clip, " ", label, " ", frame, " ", guard.gap_m)
				return false
			minimum = minf(minimum, guard.gap_m)
			blocked += layer.blocked_chains
			if base.angle_to(rig.get_bone_pose_rotation(rig.find_bone("hair0"))) > deg_to_rad(0.1):
				moving += 1
			if not write_pose():
				return false
			rows.append({"clip":clip,"wind":label,"frame":frame,"head_joint_offset_deg":snappedf(rad_to_deg(base.angle_to(rig.get_bone_pose_rotation(rig.find_bone("hair0")))),0.001)})
	layer.reset()
	proof[clip + "/" + label] = {"min_proxy_gap_mm":snappedf(1000*minimum,0.001),
		"backoffs":blocked, "moved_over_0_1_deg":moving, "poses":intervals+1}
	if label != "base" and moving == 0:
		return false
	if proof.size() == player.get_animation_list().size() * WINDS.size():
		print("GUARDED ", JSON.stringify(proof))
	return true
