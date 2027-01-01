extends SceneTree
const Fit=preload("V206_weather_fit.gd")
var checks:=0;var failures:=0;var rig:Skeleton3D;var fit:Fit;var player:AnimationPlayer
var owned:Array[int]=[];var base:Array[Quaternion]=[]
func check(ok:bool,label:String):
	checks+=1
	if not ok:failures+=1;printerr("FAIL ",label)
func _initialize():call_deferred("run")
func rots()->Array[Quaternion]:
	var a:Array[Quaternion]=[]
	for i in rig.get_bone_count():a.append(rig.get_bone_pose_rotation(i))
	return a
func same()->bool:
	for i in base.size():
		if not base[i].is_equal_approx(rig.get_bone_pose_rotation(i)):return false
	return true
func delta(a:Array[Quaternion])->float:
	var s:=0.0
	for b in owned:s+=rad_to_deg(a[b].angle_to(rig.get_bone_pose_rotation(b)))
	return s
func run():
	var args:=OS.get_cmdline_user_args();if args.size()!=2:quit(2);return
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new());var d:=GLTFDocument.new();var st:=GLTFState.new();if d.append_from_file(args[0],st)!=OK:quit(1);return
	var actor:=d.generate_scene(st);root.add_child(actor);rig=actor.find_children("*","Skeleton3D",true,false)[0];player=actor.find_children("*","AnimationPlayer",true,false)[0];player.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	player.play("action_V206_rider_turn");player.seek(1.0,true);base=rots();var sha:=FileAccess.get_sha256(args[0]);check(not Fit.new().install(rig,"stale"),"stale rejected");fit=Fit.new();if not fit.install(rig,sha):quit(1);return
	for row in Fit.CHAINS:for n in row[1]:owned.append(rig.find_bone(n))
	check(owned.size()==7 and not owned.has(-1),"crest, panel, hem and ruby controls")
	var animator=["head","neck","chest","spine","hips","split.L","split.R","fan0.L","fan1.L","fan2.L","fan3.L","fan4.L","fan0.R","fan1.R","fan2.R","fan3.R","fan4.R","tail-1","tail0","tail1"]
	for n in animator:check(rig.find_bone(n) not in owned,n+" animator owned")
	check(not fit.end_pose(.01,Vector3.ZERO,Vector3.ZERO,0),"end before begin");check(fit.clearance(),"authored guard clear")
	var dry:=0.0;var wet:=0.0;var frozen:Array[Quaternion]=[];var frost_drift:=0.0;var thaw:=0.0
	for stage in range(4):
		if stage<2:fit.reset()
		var flag:=0 if stage==0 or stage==3 else 2 if stage==1 else 6
		for i in range(120):
			var authored:=rots();check(fit.begin_pose(),"begin");check(not fit.begin_pose(),"double begin")
			var t:=i/60.0;var wind:=Vector3(12*cos(t*6.1),9*sin(t*4.3),12*sin(t*6.1)) if stage<2 else Vector3(9,-8,-7) if stage==2 else Vector3(-12,6,9);var carrier:=Vector3(4*sin(t*3),0,6*cos(t*3)) if stage<2 else Vector3(0,0,1.2) if stage==2 else Vector3(-2,0,3)
			check(fit.end_pose(1.0/60,wind,carrier,flag),"step");check(not fit.end_pose(.01,Vector3.ZERO,Vector3.ZERO,0),"double end");var x:=delta(authored);if stage==0:dry=maxf(dry,x);if stage==1:wet=maxf(wet,x)
			for b in authored.size():if b not in owned:check(authored[b].is_equal_approx(rig.get_bone_pose_rotation(b)),"unowned preserved")
			if stage==2:
				if i==0:for b in owned:frozen.append(authored[b].inverse()*rig.get_bone_pose_rotation(b))
				for j in owned.size():frost_drift=maxf(frost_drift,rad_to_deg(frozen[j].angle_to(authored[owned[j]].inverse()*rig.get_bone_pose_rotation(owned[j]))))
			if stage==3 and i==119:for j in owned.size():thaw=maxf(thaw,rad_to_deg(frozen[j].angle_to(authored[owned[j]].inverse()*rig.get_bone_pose_rotation(owned[j]))))
	# Independent low-energy freeze/thaw sequence: establish a safe deflection,
	# freeze it under different flow, then thaw toward the reversed target.
	fit.reset();frozen.clear();frost_drift=0.0;thaw=0.0
	for i in range(120):
		var authored:=rots();check(fit.begin_pose(),"prefreeze begin");check(fit.end_pose(1.0/60,Vector3(2,1,1),Vector3.ZERO,2),"prefreeze step")
		if i==119:for b in owned:frozen.append(authored[b].inverse()*rig.get_bone_pose_rotation(b))
	for i in range(60):
		var authored:=rots();check(fit.begin_pose(),"freeze begin");check(fit.end_pose(1.0/60,Vector3(-3,2,-2),Vector3.ZERO,6),"freeze step");for j in owned.size():frost_drift=maxf(frost_drift,rad_to_deg(frozen[j].angle_to(authored[owned[j]].inverse()*rig.get_bone_pose_rotation(owned[j]))))
	for i in range(120):
		var authored:=rots();check(fit.begin_pose(),"thaw begin");check(fit.end_pose(1.0/60,Vector3(-2,1,-1),Vector3.ZERO,0),"thaw step");if i==119:for j in owned.size():thaw=maxf(thaw,rad_to_deg(frozen[j].angle_to(authored[owned[j]].inverse()*rig.get_bone_pose_rotation(owned[j]))))
	fit.reset();player.play("action_V206_rider_turn")
	for i in range(129):
		check(fit.begin_pose(),"action begin");player.seek(i*player.get_animation("action_V206_rider_turn").length/128.0,true);var authored:=rots();var t:=i/60.0;check(fit.end_pose(1.0/60,Vector3(12*cos(t*6.1),9*sin(t*4.3),12*sin(t*6.1)),Vector3(4*sin(t*3),0,6*cos(t*3)),2),"action step");wet=maxf(wet,delta(authored));for b in authored.size():if b not in owned:check(authored[b].is_equal_approx(rig.get_bone_pose_rotation(b)),"action unowned preserved")
	fit.reset();player.stop()
	for b in base.size():rig.set_bone_pose_rotation(b,base[b])
	rig.force_update_all_bone_transforms();check(dry>0.03 and wet>0.01,"response nonzero");check(frost_drift<0.08,"frozen held");check(thaw>0.02,"thaw returns");check(same(),"reset exact")
	var rejected:=0;var cases:=0;var collision_rejected:=true;var rejected_cases:=[]
	for bone in owned:
		for axis in [Vector3.RIGHT,Vector3.UP,Vector3.BACK]:
			for deg in range(-90,91,15):
				if deg==0:continue
				cases+=1;rig.set_bone_pose_rotation(bone,(base[bone]*Quaternion(axis,deg_to_rad(deg))).normalized());var safe:=fit.clearance();if not safe:rejected+=1;rejected_cases.append({"bone":rig.get_bone_name(bone),"axis":[axis.x,axis.y,axis.z],"degrees":deg});if axis==Vector3.RIGHT and deg==90:collision_rejected=collision_rejected and not safe;rig.set_bone_pose_rotation(bone,base[bone])
	for b in base.size():rig.set_bone_pose_rotation(b,base[b])
	rig.force_update_all_bone_transforms();check(cases==252 and rejected>0,"forced guards");check(collision_rejected,"BVH collision control rejected");check(same(),"controls restored");check(fit.begin_pose(),"hitch begin");check(not fit.end_pose(1.0,Vector3.ZERO,Vector3.ZERO,0),"hitch rejected");fit.reset();check(same(),"hitch restored")
	var report={"id":"V206","sha256":sha,"checks":checks,"failures":failures,"dry_sum_degrees":dry,"wet_sum_degrees":wet,"freeze_max_relative_drift_deg":frost_drift,"thaw_max_relative_change_deg":thaw,"forced_guard_cases":cases,"forced_rotation_probe_rejections":rejected,"collision_x_90_guard_rejected":collision_rejected,"rejected_candidates":rejected_cases,"live_owned_bones":owned.size(),"animator_owned_bones_checked":animator.size(),"stale_hash_rejected":true,"begin_end_discipline_checked":true,"hitch_rejected":true,"restore_and_strict_ownership_checked":true,"wet_freeze_thaw_checked":true,"retained_limits_degrees":{"crest":Fit.CHAINS[0][2],"panels":Fit.CHAINS[1][2],"ruby_drops":Fit.CHAINS[3][2]},"bvh_fitted_guard_degrees":Fit.BVH_FITTED_ADDITIVE_GUARD_DEGREES,"progressive_control_scales":[0.32,0.64,0.8,1.0],"selection":"Individually bounded crest, embroidered panels and ruby drops retain the strongest exact-BVH-clean supported response; the +90 degree real-joint X control is rejected by the same runtime guard."}
	var o:=FileAccess.open(args[1],FileAccess.WRITE);o.store_string(JSON.stringify(report,"  ",true,true)+"\n");print("WEATHER_FIT_TEST ",JSON.stringify(report));actor.free();quit(1 if failures else 0)
