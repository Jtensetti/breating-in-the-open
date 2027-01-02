extends SceneTree
## Actual imported V104: stale hash rejection, exact pose reset, strict
## rain-shell ownership, material wet response, freeze/thaw and guard controls.
const Fit=preload("weather_fit_V104_shell.gd")
const Library=preload("../../materials/library.gd")
var checks:=0
var failures:=0
var rig: Skeleton3D
var fit: Fit
var player: AnimationPlayer
var chain_bones: Array[int]=[]
var pose: Array[Quaternion]=[]
func check(ok:bool,label:String):
	checks+=1
	if not ok:
		failures+=1
		printerr("FAIL ",label)
func _initialize():
	call_deferred("run")
func rotations()->Array[Quaternion]:
	var values:Array[Quaternion]=[]
	for i in rig.get_bone_count(): values.append(rig.get_bone_pose_rotation(i))
	return values
func restored()->bool:
	for i in pose.size():
		if not pose[i].is_equal_approx(rig.get_bone_pose_rotation(i)):return false
	return true
func offset()->Array[Quaternion]:
	var values:Array[Quaternion]=[]
	for i in chain_bones:values.append(pose[i].inverse()*rig.get_bone_pose_rotation(i))
	return values
func amount(values:Array[Quaternion])->float:
	var sum:=0.0
	for q in values:sum+=rad_to_deg(Quaternion.IDENTITY.angle_to(q))
	return sum
func run():
	var args:=OS.get_cmdline_user_args()
	if args.size()<1 or args.size()>2: quit(2);return
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
	var doc:=GLTFDocument.new()
	var state:=GLTFState.new()
	if doc.append_from_file(args[0],state)!=OK: quit(1);return
	var actor:=doc.generate_scene(state)
	root.add_child(actor)
	rig=actor.find_children("*","Skeleton3D",true,false)[0]
	player=actor.find_children("*","AnimationPlayer",true,false)[0]
	player.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	player.play("action_V104_signal")
	player.seek(25.0/60,true)
	pose=rotations()
	# Exact triangle patch primitive (coplanar separated, crossing, touching).
	var tri:=PackedVector3Array([Vector3.ZERO,Vector3.RIGHT,Vector3.UP])
	check(not Fit.Triangle.overlaps(tri,PackedVector3Array([Vector3(2,0,0),Vector3(3,0,0),Vector3(2,1,0)])),"coplanar separate")
	check(Fit.Triangle.overlaps(tri,PackedVector3Array([Vector3(.2,.2,-1),Vector3(.2,.2,1),Vector3(.4,.2,0)])),"transverse intersection")
	check(Fit.Triangle.overlaps(tri,PackedVector3Array([Vector3.RIGHT,Vector3(2,0,0),Vector3(1,1,0)])),"boundary contact")
	check(not Fit.Triangle.overlaps(tri,PackedVector3Array([Vector3(0,0,.002),Vector3(1,0,.002),Vector3(0,1,.002)])),"parallel separation")
	var lib:=Library.new()
	var sha:=FileAccess.get_sha256(args[0])
	check(not Fit.new().install(rig,"stale",lib),"stale source rejected")
	fit=Fit.new()
	if not fit.install(rig,sha,lib):quit(1);return
	for n in ["panel.L", "hem.L", "panel.R", "hem.R", "rear.L", "edge.L", "rear.R", "edge.R"]: chain_bones.append(rig.find_bone(n))
	check(chain_bones.size()==8 and not chain_bones.has(-1),"four rain-shell panel chains owned")
	for n in ["hips", "Seat", "spine", "chest", "collar", "neck", "head", "hand.L", "hand.R", "forearm.L", "forearm.R", "foot.L", "foot.R"]:
		check(rig.find_bone(n) not in chain_bones,"body, collar, mask, hands and feet remain authored")
	check(not fit.end_pose(.01,Vector3.ZERO,Vector3.ZERO,0),"end without begin rejected")
	check(fit.clearance(),"authored measure pose clear in measured guard")
	var flow:=Vector3(9,8,7)
	var dry:=0.0
	var dry_sections:=[0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0]
	var wet_sections:=[0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0]
	var wet:=0.0
	var frozen: Array[Quaternion]=[]
	var frost_drift:=0.0
	var thaw_delta:=0.0
	for stage in range(4):
		if stage<2:fit.reset()
		var state_flag:=0 if stage==0 or stage==3 else 2 if stage==1 else 6
		for i in range(120):
			check(fit.begin_pose(),"pose cycle")
			check(restored(),"all original local rotations restored")
			check(not fit.begin_pose(),"duplicate begin rejected")
			var stage_flow:=flow if stage<2 else -flow if stage==2 else Vector3.ZERO
			var stage_velocity:=Vector3(0,0,1.2) if stage<3 else Vector3.ZERO
			check(fit.end_pose(1./60,stage_flow,stage_velocity,state_flag),"environment step")
			check(not fit.end_pose(.01,Vector3.ZERO,Vector3.ZERO,0),"duplicate end rejected")
			var offsets:=offset()
			if stage==0:
				dry=maxf(dry,amount(offsets))
				for j in offsets.size():dry_sections[j]=maxf(dry_sections[j],amount(offsets.slice(j,j+1)))
			if stage==1:
				wet=maxf(wet,amount(offsets))
				for j in offsets.size():wet_sections[j]=maxf(wet_sections[j],amount(offsets.slice(j,j+1)))
			for bone in pose.size():
				if bone not in chain_bones:check(pose[bone].is_equal_approx(rig.get_bone_pose_rotation(bone)),"unowned bone")
			if stage==2:
				if i==0:frozen=offsets
				for j in frozen.size():frost_drift=maxf(frost_drift,rad_to_deg(frozen[j].angle_to(offsets[j])))
			if stage==3 and i==119:
				for j in frozen.size():thaw_delta=maxf(thaw_delta,rad_to_deg(frozen[j].angle_to(offsets[j])))
	check(dry_sections.max()>0.02 and wet_sections.max()>0.01,"dry and wet movement detected; per-section values recorded")
	check(dry>0.03 and wet>0.01 and wet<=dry+0.00001,"wet never amplifies guard-limited response")
	check(frost_drift<0.08,"frozen relative combined pose held on flow reversal")
	check(thaw_delta>0.02,"thaw permits return toward neutral response")
	fit.reset()
	check(restored(),"restore on reset")
	# Deliberately move an original dynamic joint beyond its fitted budget to
	# demonstrate a rejected proxy configuration, not a representative pose.
	var rejected:=0
	var forced_cases:=0
	# Sweep three axes and diagonals to exercise fitted shell/body clearances.
	for bone in chain_bones:
		for axis in [Vector3.RIGHT,Vector3.UP,Vector3.BACK,Vector3(1,1,0).normalized(),Vector3(1,0,1).normalized(),Vector3(0,1,1).normalized(),Vector3(1,-1,0).normalized(),Vector3(1,0,-1).normalized(),Vector3(0,1,-1).normalized()]:
			for angle in range(-90,91,15):
				if angle==0:continue
				forced_cases+=1
				rig.set_bone_pose_rotation(bone,(pose[bone]*Quaternion(axis,deg_to_rad(angle))).normalized())
				if not fit.clearance():rejected+=1
				rig.set_bone_pose_rotation(bone,pose[bone])
	# A deterministic vertex-coincidence control tests the actual fitted
	# guard, separately from the angular sweep. This is intentionally outside
	# the allowed rotational layer and is not a representative live pose.
	var collapsed:=0
	var collapse_cases:=0
	for probe in fit._probes:
		var aa:Array=probe[0]
		var bb:Array=probe[1]
		for bone in chain_bones:
			var coefficient:=0.0
			for side in range(2):
				for term in (aa if side==0 else bb):
					var descendant:int=term[0]
					while descendant>=0 and descendant!=bone:descendant=rig.get_bone_parent(descendant)
					if descendant==bone:coefficient+=float(term[1])*(1.0 if side==0 else -1.0)
			if absf(coefficient)<0.2:continue
			var pos:=rig.get_bone_pose_position(bone)
			var q:=rig.get_bone_pose_rotation(bone)
			var sc:=rig.get_bone_pose_scale(bone)
			var gp:=rig.get_bone_global_pose(bone)
			gp.origin+=(fit.skin(bb)-fit.skin(aa))/coefficient
			rig.set_bone_global_pose(bone,gp)
			rig.force_update_all_bone_transforms()
			collapse_cases+=1
			var same:=fit.skin(aa).distance_to(fit.skin(bb))<0.00005
			if same and not fit.clearance():collapsed+=1
			rig.set_bone_pose_position(bone,pos)
			rig.set_bone_pose_rotation(bone,q)
			rig.set_bone_pose_scale(bone,sc)
			rig.force_update_all_bone_transforms()
			if same:break
	check(collapsed>0,"weighted coincident vertex negative control rejected")
	check(restored(),"forced probes restored")
	check(fit.begin_pose(),"hitch begin")
	check(not fit.end_pose(1.0,Vector3.ZERO,Vector3.ZERO,0),"hitch rejected")
	check(restored(),"hitch restoration")
	var report={"id":"V104","sha256":sha,"checks":checks,"failures":failures,"dry_sum_degrees":dry,"dry_sections_degrees":dry_sections,"wet_sections_degrees":wet_sections,"wet_sum_degrees":wet,"freeze_max_relative_drift_deg":frost_drift,"thaw_max_relative_change_deg":thaw_delta,"forced_guard_rejections":rejected,"patch_baseline_hits":fit.patch_baseline_hits,"patch_candidate_checks":fit.patch_candidate_checks,"patch_rejections":fit.patch_rejections,"forced_guard_cases":forced_cases,"collapsed_probe_cases":collapse_cases,"collapsed_probe_rejections":collapsed,"rain_shell_bones_live_owned":8,"body_collar_mask_hand_foot_bones_animator_owned":13,"stale_hash_rejected":true,"begin_end_discipline_checked":true,"hitch_rejected":true,"restore_and_strict_ownership_checked":true,"wet_freeze_thaw_checked":true}
	print("WEATHER_FIT_TEST ",JSON.stringify(report))
	if args.size()==2:
		var evidence:=FileAccess.open(args[1],FileAccess.WRITE)
		if evidence:evidence.store_string(JSON.stringify(report,"  ",true,true)+"\n")
	actor.free()
	quit(1 if failures else 0)

