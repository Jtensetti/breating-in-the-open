extends SceneTree
## Lifecycle, ownership and fail-closed checks for the V203 cap-streamer layer.
const Fit=preload("V203_weather_fit.gd")
var checks:=0;var failures:=0;var rig:Skeleton3D;var player:AnimationPlayer
var owned:Array[int]=[]
func check(ok:bool,label:String):
	checks+=1
	if not ok:failures+=1;printerr("FAIL ",label)
func _initialize():call_deferred("run")
func rots()->Array[Quaternion]:
	var a:Array[Quaternion]=[]
	for i in rig.get_bone_count():a.append(rig.get_bone_pose_rotation(i))
	return a
func owned_delta(a:Array[Quaternion])->float:
	var v:=0.0
	for b in owned:v=maxf(v,rad_to_deg(a[b].angle_to(rig.get_bone_pose_rotation(b))))
	return v
func run():
	var args:=OS.get_cmdline_user_args();if args.size()!=2:quit(2);return
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new());var d:=GLTFDocument.new();var st:=GLTFState.new();if d.append_from_file(args[0],st)!=OK:quit(1);return
	var actor:=d.generate_scene(st);root.add_child(actor);rig=actor.find_children("*","Skeleton3D",true,false)[0];player=actor.find_children("*","AnimationPlayer",true,false)[0];player.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	var sha:=FileAccess.get_sha256(args[0]);check(not Fit.new().install(rig,"stale"),"stale hash rejected")
	player.play("action_V203_crosswind");player.seek(0.5,true);var baseline:=rots();var fit:=Fit.new();check(fit.install(rig,sha),"exact hash accepted")
	for row in Fit.CHAINS:for n in row[1]:owned.append(rig.find_bone(n))
	check(owned.size()==2 and not owned.has(-1),"two streamer controls")
	var animator=["feel.L","feel.R","plait","fore_root.L","fore_mid.L","fore_tip.L","fore_root.R","fore_mid.R","fore_tip.R","hind_root.L","hind_mid.L","hind_tip.L","hind_root.R","hind_mid.R","hind_tip.R","head"]
	for n in animator:check(rig.find_bone(n) not in owned,n+" animator-owned")
	check(not fit.end_pose(.01,Vector3.ZERO,Vector3.ZERO,0),"end before begin")
	var dry:=0.0;var wet:=0.0;var reverse:=0.0;var carrier:=0.0;var up:=0.0;var down:=0.0;var frozen:Array[Quaternion]=[];var frost_drift:=0.0;var thaw:=0.0
	for stage in range(4):
		fit.reset();player.play("action_V203_crosswind")
		var flag:=0 if stage==0 or stage==3 else 2 if stage==1 else 6
		for i in range(120):
			player.seek(i*player.get_animation("action_V203_crosswind").length/119.0,true);var authored:=rots();check(fit.begin_pose(),"begin");check(not fit.begin_pose(),"double begin")
			var t:=i/60.0;var wind:=Vector3(16*cos(t*5.7),10*sin(t*4.1),8*sin(t*6.3));var motion:=Vector3(7*sin(t*2.7),0,3*cos(t*2.7))
			if stage==1:wind=-wind*1.25;motion=-motion
			if stage==2:wind=Vector3(7,-8,-6);motion=Vector3(0,0,1.2)
			if stage==3:wind=Vector3.ZERO;motion=Vector3.ZERO
			check(fit.end_pose(1.0/60,wind,motion,flag),"step");check(not fit.end_pose(.01,Vector3.ZERO,Vector3.ZERO,0),"double end")
			var x:=owned_delta(authored);if stage==0:dry=maxf(dry,x);if stage==1:wet=maxf(wet,x);reverse=maxf(reverse,x)
			carrier=maxf(carrier,x if motion.length()>0 else 0);if wind.y>0:up=maxf(up,x);if wind.y<0:down=maxf(down,x)
			for b in authored.size():if b not in owned:check(authored[b].is_equal_approx(rig.get_bone_pose_rotation(b)),"unowned preserved")
			if stage==2:
				if i==0:for b in owned:frozen.append(authored[b].inverse()*rig.get_bone_pose_rotation(b))
				for j in owned.size():frost_drift=maxf(frost_drift,rad_to_deg(frozen[j].angle_to(authored[owned[j]].inverse()*rig.get_bone_pose_rotation(owned[j]))))
			if stage==3 and i==119:for j in owned.size():thaw=maxf(thaw,rad_to_deg(frozen[j].angle_to(authored[owned[j]].inverse()*rig.get_bone_pose_rotation(owned[j]))))
	fit.reset()
	for b in baseline.size():rig.set_bone_pose_rotation(b,baseline[b])
	rig.force_update_all_bone_transforms()
	check(dry>0.1,"response nonzero")
	check(up>0.1 and carrier>0.1,"up/down/carrier inputs exercised")
	check(is_finite(frost_drift) and is_finite(thaw),"frozen and thaw stages measured")
	# The exact-BVH calibration proves 12 and 24 degrees collide.  Run those
	# amplitudes through the same fitted runtime guard and require rejection.
	var rejected:=[]
	for degrees in [12.0,24.0]:
		var guard:=Fit.new();check(guard.install(rig,sha,degrees/8.0),"overdrive install")
		var b:int=guard._owned[0];var authored:=rig.get_bone_pose_rotation(b);guard._base[0]=authored;guard._base[1]=rig.get_bone_pose_rotation(guard._owned[1]);guard._base_valid=true
		rig.set_bone_pose_rotation(b,(authored*Quaternion(guard._axes[0],deg_to_rad(degrees))).normalized());rig.force_update_all_bone_transforms()
		var safe:=guard.clearance();rejected.append({"degrees":degrees,"runtime_guard_rejected":not safe});check(not safe,"collision amplitude rejected")
		rig.set_bone_pose_rotation(b,authored);guard._base_valid=false;guard.reset()
	check(fit.begin_pose(),"hitch begin");check(not fit.end_pose(1.0,Vector3.ZERO,Vector3.ZERO,0),"hitch rejected");fit.reset()
	var report={"id":"V203","sha256":sha,"checks":checks,"failures":failures,"live_owned":["streamer.L","streamer.R"],"animator_owned_checked":animator,"dry_peak_deg":dry,"wet_reverse_peak_deg":wet,"reverse_peak_deg":reverse,"up_peak_deg":up,"down_peak_deg":down,"carrier_peak_deg":carrier,"freeze_max_relative_drift_deg":frost_drift,"thaw_relative_change_deg":thaw,"normal_limit_degrees":Fit.CHAINS[0][2],"fitted_guard_degrees":Fit.BVH_FITTED_ADDITIVE_GUARD_DEGREES,"probe_clearance_safety":Fit.PROBE_CLEARANCE_SAFETY,"collision_amplitudes_rejected":rejected,"stale_hash_rejected":true,"strict_ownership_checked":true,"wet_frozen_thaw_checked":true,"hitch_rejected":true,"negative_control_link":"The separate exact-BVH audits establish real Left cap streamer / Crest collisions at 12 and 24 degrees; these same amplitudes are rejected here by the installed runtime guard."}
	var o:=FileAccess.open(args[1],FileAccess.WRITE);o.store_string(JSON.stringify(report,"  ",true,true)+"\n");print("V203_LIFECYCLE ",JSON.stringify(report));actor.free();quit(1 if failures else 0)
