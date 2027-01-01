extends SceneTree
## Lifecycle, exact restoration, strict ownership, material response,
## freeze/thaw, fitted negative controls and hitch rejection on the exact
## imported V109 cable-step pose.
const Fit=preload("weather_fit_V109_cable.gd")
var checks:=0;var failures:=0;var rig:Skeleton3D;var fit:Fit;var player:AnimationPlayer
var owned:Array[int]=[];var pose:Array[Quaternion]=[]
func check(ok:bool,label:String):checks+=1;if not ok:failures+=1;printerr("FAIL ",label)
func _initialize():call_deferred("run")
func rotations()->Array[Quaternion]:
	var a:Array[Quaternion]=[]
	for i in rig.get_bone_count():a.append(rig.get_bone_pose_rotation(i))
	return a
func restored()->bool:
	for i in pose.size():if not pose[i].is_equal_approx(rig.get_bone_pose_rotation(i)):return false
	return true
func offsets()->Array[Quaternion]:
	var a:Array[Quaternion]=[]
	for i in owned:a.append(pose[i].inverse()*rig.get_bone_pose_rotation(i))
	return a
func amount(a:Array[Quaternion])->float:
	var sum:=0.0
	for q in a:sum+=rad_to_deg(Quaternion.IDENTITY.angle_to(q))
	return sum
func run():
	var args:=OS.get_cmdline_user_args();if args.size()!=2:quit(2);return
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
	var doc:=GLTFDocument.new();var state:=GLTFState.new();if doc.append_from_file(args[0],state)!=OK:quit(1);return
	var actor:=doc.generate_scene(state);root.add_child(actor);rig=actor.find_children("*","Skeleton3D",true,false)[0];player=actor.find_children("*","AnimationPlayer",true,false)[0]
	player.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL;player.play("action_V109_cable_step");player.seek(64.0/60.0,true);pose=rotations()
	check(not Fit.new().install(rig,"stale"),"stale hash rejected")
	fit=Fit.new();if not fit.install(rig,FileAccess.get_sha256(args[0])):quit(1);return
	for row in Fit.CHAINS:for n in row[1]:owned.append(rig.find_bone(n))
	check(owned.size()==4 and not owned.has(-1),"locks, ends and two drawstring helpers owned")
	for n in ["spine","chest","harness","shoulder_shell","waist_leather","thigh.L","shin.L","foot.L","claw.L","Sole.L","toe.L","thigh.R","shin.R","foot.R","claw.R","Sole.R","toe.R","ear.L","ear_tip.L","ear.R","ear_tip.R"]:check(rig.find_bone(n) not in owned,n+" animator owned")
	check(not fit.end_pose(.01,Vector3.ZERO,Vector3.ZERO,0),"end without begin rejected");check(fit.clearance(),"authored banked support pose guard-clear")
	var flow:=Vector3(9,8,7);var dry:=0.0;var wet:=0.0;var frozen:Array[Quaternion]=[];var frost_drift:=0.0;var thaw_delta:=0.0
	for stage in range(4):
		if stage<2:fit.reset()
		var flag:=0 if stage==0 or stage==3 else 2 if stage==1 else 6
		for i in range(120):
			check(fit.begin_pose(),"pose cycle");check(restored(),"authored pose restored");check(not fit.begin_pose(),"duplicate begin rejected")
			var stage_flow:=flow if stage<2 else -flow if stage==2 else Vector3.ZERO;var velocity:=Vector3(0,0,1.2) if stage<3 else Vector3.ZERO
			check(fit.end_pose(1.0/60,stage_flow,velocity,flag),"environment step");check(not fit.end_pose(.01,Vector3.ZERO,Vector3.ZERO,0),"duplicate end rejected")
			var os:=offsets()
			if stage==0:dry=maxf(dry,amount(os))
			if stage==1:wet=maxf(wet,amount(os))
			for bone in pose.size():if bone not in owned:check(pose[bone].is_equal_approx(rig.get_bone_pose_rotation(bone)),"unowned bone preserved")
			if stage==2:
				if i==0:frozen=os
				for j in frozen.size():frost_drift=maxf(frost_drift,rad_to_deg(frozen[j].angle_to(os[j])))
			if stage==3 and i==119:for j in frozen.size():thaw_delta=maxf(thaw_delta,rad_to_deg(frozen[j].angle_to(os[j])))
	check(dry>0.03 and wet>0.01 and wet<=dry+0.00001,"dry/wet response bounded");check(frost_drift<0.08,"frozen pose held");check(thaw_delta>0.02,"thaw returns")
	fit.reset();check(restored(),"reset restores exact authored pose")
	var rejected:=0;var cases:=0
	for bone in owned:
		for axis in [Vector3.RIGHT,Vector3.UP,Vector3.BACK]:
			for deg in range(-90,91,15):
				if deg==0:continue
				cases+=1;rig.set_bone_pose_rotation(bone,(pose[bone]*Quaternion(axis,deg_to_rad(deg))).normalized())
				if not fit.clearance():rejected+=1
				rig.set_bone_pose_rotation(bone,pose[bone])
		var base_position:=rig.get_bone_pose_position(bone)
		for axis in [Vector3.RIGHT,Vector3.UP,Vector3.BACK]:
			for mm in [-100,-60,-30,30,60,100]:
				cases+=1;rig.set_bone_pose_position(bone,base_position+axis*float(mm)/1000.0)
				if not fit.clearance():rejected+=1
				rig.set_bone_pose_position(bone,base_position)
	check(rejected>0,"out-of-budget rotation/translation negative controls rejected");check(restored(),"negative controls restored")
	check(fit.begin_pose(),"hitch begin");check(not fit.end_pose(1.0,Vector3.ZERO,Vector3.ZERO,0),"hitch rejected");check(restored(),"hitch restores")
	var report={"id":"V109","sha256":FileAccess.get_sha256(args[0]),"checks":checks,"failures":failures,"dry_sum_degrees":dry,"wet_sum_degrees":wet,"freeze_max_relative_drift_deg":frost_drift,"thaw_max_relative_change_deg":thaw_delta,"forced_guard_cases":cases,"forced_guard_rejections":rejected,"live_owned_bones":owned.size(),"animator_owned_tattoo_harness_claw_and_support_bones_checked":21,"stale_hash_rejected":true,"begin_end_discipline_checked":true,"hitch_rejected":true,"restore_and_strict_ownership_checked":true,"wet_freeze_thaw_checked":true}
	print("WEATHER_FIT_TEST ",JSON.stringify(report));var out:=FileAccess.open(args[1],FileAccess.WRITE);out.store_string(JSON.stringify(report,"  ",true,true)+"\n")
	actor.free();quit(1 if failures else 0)
