extends SceneTree
const Fit=preload("V125_weather_fit.gd")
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
func amount_from(base:Array[Quaternion])->float:
	var sum:=0.0
	for bone in owned:sum+=rad_to_deg(base[bone].angle_to(rig.get_bone_pose_rotation(bone)))
	return sum
func run():
	var args:=OS.get_cmdline_user_args();if args.size()!=2:quit(2);return
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new());var doc:=GLTFDocument.new();var state:=GLTFState.new();if doc.append_from_file(args[0],state)!=OK:quit(1);return
	var actor:=doc.generate_scene(state);root.add_child(actor);rig=actor.find_children("*","Skeleton3D",true,false)[0];player=actor.find_children("*","AnimationPlayer",true,false)[0]
	player.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL;player.play("action_V125_launch");player.seek(1.0,true);pose=rotations()
	check(not Fit.new().install(rig,"stale"),"stale hash rejected");fit=Fit.new();if not fit.install(rig,FileAccess.get_sha256(args[0])):quit(1);return
	for row in Fit.CHAINS:for n in row[1]:owned.append(rig.find_bone(n))
	check(owned.size()==1 and not owned.has(-1),"one saffron veil control owned")
	var animator=["forearm.L","upper_arm.L","hand.L","chest","spine","hips","head","spring_base","spring_bow","shin.L","foot.L","foot.R","panel.L","flap.L"]
	for n in animator:check(rig.find_bone(n) not in owned,n+" animator owned")
	check(not fit.end_pose(.01,Vector3.ZERO,Vector3.ZERO,0),"end without begin rejected");check(fit.clearance(),"authored launch pose guard-clear")
	var dry:=0.0;var wet:=0.0;var frozen:Array[Quaternion]=[];var frost_drift:=0.0;var thaw_delta:=0.0
	for stage in range(4):
		if stage<2:fit.reset()
		var flag:=0 if stage==0 or stage==3 else 2 if stage==1 else 6
		for i in range(120):
			check(fit.begin_pose(),"pose cycle");check(restored(),"authored pose restored");check(not fit.begin_pose(),"duplicate begin rejected")
			var t:=i/60.0;var stage_flow:=Vector3(12*cos(t*6.1),9*sin(t*4.3),12*sin(t*6.1)) if stage<2 else Vector3(9,-8,-7) if stage==2 else Vector3.ZERO;var velocity:=Vector3(4*sin(t*3),0,6*cos(t*3)) if stage<2 else Vector3(0,0,1.2) if stage==2 else Vector3.ZERO
			check(fit.end_pose(1.0/60,stage_flow,velocity,flag),"environment step");check(not fit.end_pose(.01,Vector3.ZERO,Vector3.ZERO,0),"duplicate end rejected")
			var os:=offsets();if stage==0:dry=maxf(dry,amount(os));if stage==1:wet=maxf(wet,amount(os))
			for bone in pose.size():if bone not in owned:check(pose[bone].is_equal_approx(rig.get_bone_pose_rotation(bone)),"unowned bone preserved")
			if stage==2:
				if i==0:frozen=os
				for j in frozen.size():frost_drift=maxf(frost_drift,rad_to_deg(frozen[j].angle_to(os[j])))
			if stage==3 and i==119:for j in frozen.size():thaw_delta=maxf(thaw_delta,rad_to_deg(frozen[j].angle_to(os[j])))
	# The launch action changes sleeve/torso/vest clearance. Exercise wet response
	# on evaluated action poses instead of treating one static pose as universal.
	fit.reset();player.play("action_V125_launch")
	for i in range(120):
		check(fit.begin_pose(),"wet action pose cycle");player.seek(i*player.get_animation("action_V125_launch").length/119.0,true);var authored:=rotations();var t:=i/60.0;var wind:=Vector3(12*cos(t*6.1),9*sin(t*4.3),12*sin(t*6.1));var carrier:=Vector3(4*sin(t*3),0,6*cos(t*3));check(fit.end_pose(1.0/60,wind,carrier,2),"wet action environment step");wet=maxf(wet,amount_from(authored));for bone in authored.size():if bone not in owned:check(authored[bone].is_equal_approx(rig.get_bone_pose_rotation(bone)),"wet action unowned bone preserved")
	fit.begin_pose();fit.reset();player.stop();for bone in pose.size():rig.set_bone_pose_rotation(bone,pose[bone]);rig.force_update_all_bone_transforms()
	check(dry>0.03 and wet>0.01 and wet<dry*1.10,"dry/wet response bounded");check(frost_drift<0.08,"frozen pose held");check(thaw_delta>0.02,"thaw returns")
	fit.reset();check(restored(),"reset restores exact authored pose")
	var rejected:=0;var cases:=0;var rejected_candidates:=[]
	for bone in owned:
		for axis in [Vector3.RIGHT,Vector3.UP,Vector3.BACK]:
			for deg in range(-90,91,15):
				if deg==0:continue
				cases+=1;rig.set_bone_pose_rotation(bone,(pose[bone]*Quaternion(axis,deg_to_rad(deg))).normalized());if not fit.clearance():rejected+=1;rejected_candidates.append({"bone":rig.get_bone_name(bone),"axis":[axis.x,axis.y,axis.z],"degrees":deg,"reason":"discrete fitted-probe clearance failed"});rig.set_bone_pose_rotation(bone,pose[bone])
	for bone in pose.size():rig.set_bone_pose_rotation(bone,pose[bone])
	rig.force_update_all_bone_transforms()
	check(cases==36,"forced rotation controls exercised");check(restored(),"forced controls restored")
	# Real negative control: the same layer and fitted collision callback at 25
	# degrees, which the exact Blender BVH audit shows crossing the inner arm.
	var overdrive:=Fit.new();check(overdrive.install(rig,FileAccess.get_sha256(args[0]),2.0),"overdrive installed")
	var overdrive_blocks:=0
	for i in range(240):
		check(overdrive.begin_pose(),"overdrive pose cycle")
		var t:=i/60.0
		check(overdrive.end_pose(1.0/60,Vector3(24*cos(t*5.7),18*sin(t*4.1),24*sin(t*5.7)),Vector3(-8,3,7),0),"overdrive environment step")
		overdrive_blocks+=overdrive.layer.blocked_chains
	overdrive.reset();check(overdrive_blocks>0,"collision-producing 25 degree overdrive rejected")
	check(fit.begin_pose(),"hitch begin");check(not fit.end_pose(1.0,Vector3.ZERO,Vector3.ZERO,0),"hitch rejected");fit.reset();check(restored(),"hitch reset restores")
	var report={"id":"V125","sha256":FileAccess.get_sha256(args[0]),"checks":checks,"failures":failures,"dry_sum_degrees":dry,"wet_sum_degrees":wet,"freeze_max_relative_drift_deg":frost_drift,"thaw_max_relative_change_deg":thaw_delta,"forced_guard_cases":cases,"forced_rotation_probe_rejections":rejected,"collision_overdrive_guard_rejections":overdrive_blocks,"rejected_candidates":rejected_candidates,"live_owned_bones":owned.size(),"animator_owned_action_bones_checked":animator.size(),"stale_hash_rejected":true,"begin_end_discipline_checked":true,"hitch_rejected":true,"restore_and_strict_ownership_checked":true,"wet_freeze_thaw_checked":true,"retained_limit_degrees":Fit.CHAINS[0][2],"bvh_fitted_guard_degrees":Fit.BVH_FITTED_ADDITIVE_GUARD_DEGREES,"progressive_attempt_degrees":[25.0,12.5,6.0,3.0,1.5,0.75,0.5],"selection":"25 degree exact-BVH overdrive failed; 12.5 degree was the first smaller nonzero exact-BVH pass and is retained."}
	print("WEATHER_FIT_TEST ",JSON.stringify(report));var out:=FileAccess.open(args[1],FileAccess.WRITE);out.store_string(JSON.stringify(report,"  ",true,true)+"\n");actor.free();quit(1 if failures else 0)
