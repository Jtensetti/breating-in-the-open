extends SceneTree
## S102 lifecycle, ownership, weather-state and forced-clearance controls.
const Fit=preload("weather_fit_S102_charge.gd")
const Library=preload("res://materials/library.gd")
var checks:=0
var failures:=0
var rig:Skeleton3D
var fit:Fit
var player:AnimationPlayer
var battery:=-1
var tails:Array[int]=[]
var pose:Array[Quaternion]=[]
func check(ok:bool,label:String):
	checks+=1
	if not ok:failures+=1;printerr("FAIL ",label)
func _initialize():call_deferred("run")
func rotations()->Array[Quaternion]:
	var values:Array[Quaternion]=[]
	for i in rig.get_bone_count():values.append(rig.get_bone_pose_rotation(i))
	return values
func restored()->bool:
	for i in pose.size():
		if not pose[i].is_equal_approx(rig.get_bone_pose_rotation(i)):return false
	return true
func battery_offset()->Quaternion:return pose[battery].inverse()*rig.get_bone_pose_rotation(battery)
func tail_authored()->bool:
	for i in tails:
		if not pose[i].is_equal_approx(rig.get_bone_pose_rotation(i)):return false
	return true
func run():
	var args:=OS.get_cmdline_user_args()
	if args.size()!=1:quit(2);return
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
	var doc:=GLTFDocument.new();var state:=GLTFState.new()
	if doc.append_from_file(args[0],state)!=OK:quit(1);return
	var actor:=doc.generate_scene(state);root.add_child(actor)
	rig=actor.find_children("*","Skeleton3D",true,false)[0]
	player=actor.find_children("*","AnimationPlayer",true,false)[0]
	player.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	player.play("action_S102_charge_coil");player.seek(1.55,true)
	pose=rotations();battery=rig.find_bone("battery")
	for i in range(10):tails.append(rig.find_bone("tail_"+str(i)))
	check(battery>=0 and not tails.has(-1) and tails.size()==10,"battery and full tail chain present")
	var tri:=PackedVector3Array([Vector3.ZERO,Vector3.RIGHT,Vector3.UP])
	check(not Fit.Triangle.overlaps(tri,PackedVector3Array([Vector3(2,0,0),Vector3(3,0,0),Vector3(2,1,0)])),"coplanar separate")
	check(Fit.Triangle.overlaps(tri,PackedVector3Array([Vector3(.2,.2,-1),Vector3(.2,.2,1),Vector3(.4,.2,0)])),"transverse intersection")
	check(Fit.Triangle.overlaps(tri,PackedVector3Array([Vector3.RIGHT,Vector3(2,0,0),Vector3(1,1,0)])),"boundary contact")
	check(not Fit.Triangle.overlaps(tri,PackedVector3Array([Vector3(0,0,.002),Vector3(1,0,.002),Vector3(0,1,.002)])),"parallel separation")
	var lib:=Library.new();var sha:=FileAccess.get_sha256(args[0])
	check(not Fit.new().install(rig,"stale",lib),"stale source rejected")
	fit=Fit.new();if not fit.install(rig,sha,lib):quit(1);return
	check(not fit.end_pose(.01,Vector3.ZERO,Vector3.ZERO,0),"end without begin rejected")
	check(fit.clearance(),"authored charge-coil pose clear")
	var flow:=Vector3(10,7,9)
	var dry:=0.0;var wet:=0.0;var frozen:=Quaternion.IDENTITY
	var frost_drift:=0.0;var thaw_delta:=0.0
	for stage in range(4):
		var flags:=0 if stage==0 or stage==3 else 2 if stage==1 else 6
		for i in range(120):
			check(fit.begin_pose(),"pose cycle")
			check(restored(),"authored pose restored")
			check(not fit.begin_pose(),"duplicate begin rejected")
			check(fit.end_pose(1./60,flow if stage<2 else -flow,Vector3(0,0,1.3),flags),"environment step")
			check(not fit.end_pose(.01,Vector3.ZERO,Vector3.ZERO,0),"duplicate end rejected")
			check(tail_authored(),"tail chain remains animator-owned")
			for bone in pose.size():
				if bone!=battery:check(pose[bone].is_equal_approx(rig.get_bone_pose_rotation(bone)),"unowned bone unchanged")
			if stage==2:
				if i==0:frozen=battery_offset()
				frost_drift=maxf(frost_drift,rad_to_deg(frozen.angle_to(battery_offset())))
			if stage==3 and i==119:thaw_delta=rad_to_deg(frozen.angle_to(battery_offset()))
		if stage==0:dry=rad_to_deg(Quaternion.IDENTITY.angle_to(battery_offset()))
		if stage==1:wet=rad_to_deg(Quaternion.IDENTITY.angle_to(battery_offset()))
	check(dry>0.02 and wet>0.01 and wet<dry,"wet harness attenuates pack response")
	check(frost_drift<0.08,"frozen pack offset held")
	check(thaw_delta>0.05,"thaw permits reversed response")
	fit.reset();check(restored(),"restore on reset");check(tail_authored(),"tail authored after reset")
	var rejected:=0;var forced_cases:=0
	for axis in [Vector3.RIGHT,Vector3.UP,Vector3.BACK,Vector3(1,1,0).normalized(),Vector3(1,0,1).normalized(),Vector3(0,1,1).normalized()]:
		for angle in range(-90,91,10):
			if angle==0:continue
			forced_cases+=1
			rig.set_bone_pose_rotation(battery,(pose[battery]*Quaternion(axis,deg_to_rad(angle))).normalized())
			if not fit.clearance():rejected+=1
			rig.set_bone_pose_rotation(battery,pose[battery])
	var collapsed:=0;var collapse_cases:=0
	for probe in fit._probes:
		var aa:Array=probe[0];var bb:Array=probe[1];var coefficient:=0.0
		for side in range(2):
			for term in (aa if side==0 else bb):
				var descendant:int=term[0]
				while descendant>=0 and descendant!=battery:descendant=rig.get_bone_parent(descendant)
				if descendant==battery:coefficient+=float(term[1])*(1.0 if side==0 else -1.0)
		if absf(coefficient)<0.2:continue
		var pos:=rig.get_bone_pose_position(battery);var q:=rig.get_bone_pose_rotation(battery);var sc:=rig.get_bone_pose_scale(battery)
		var gp:=rig.get_bone_global_pose(battery);gp.origin+=(fit.skin(bb)-fit.skin(aa))/coefficient
		rig.set_bone_global_pose(battery,gp);rig.force_update_all_bone_transforms();collapse_cases+=1
		var same:=fit.skin(aa).distance_to(fit.skin(bb))<.00005
		if same and not fit.clearance():collapsed+=1
		rig.set_bone_pose_position(battery,pos);rig.set_bone_pose_rotation(battery,q);rig.set_bone_pose_scale(battery,sc);rig.force_update_all_bone_transforms()
	check(rejected>0,"forced battery rotations rejected")
	check(collapsed>0,"coincident fitted point rejected")
	check(restored(),"forced controls restored")
	check(fit.begin_pose(),"hitch begin");check(not fit.end_pose(1.0,Vector3.ZERO,Vector3.ZERO,0),"hitch rejected");check(restored(),"hitch restoration")
	print("WEATHER_FIT_TEST ",JSON.stringify({"id":"S102","sha256":sha,"checks":checks,"failures":failures,"dry_degrees":dry,"wet_degrees":wet,"freeze_max_relative_drift_deg":frost_drift,"thaw_change_deg":thaw_delta,"forced_guard_cases":forced_cases,"forced_guard_rejections":rejected,"collapsed_probe_cases":collapse_cases,"collapsed_probe_rejections":collapsed,"patch_baseline_hits":fit.patch_baseline_hits,"patch_candidate_checks":fit.patch_candidate_checks,"patch_rejections":fit.patch_rejections,"tail_bones_animator_owned":tails.size()}))
	actor.free();quit(1 if failures else 0)
