extends SceneTree
## Actual imported S404: stale hash rejection, exact pose reset, strict
## sash/pearls/coat-tail ownership, wet response, freeze/thaw and guard controls.
const Fit=preload("weather_fit_S404_court.gd")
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
func centre(tri:PackedVector3Array)->Vector3:
	return (tri[0]+tri[1]+tri[2])/3.0
func run():
	var args:=OS.get_cmdline_user_args()
	if args.size()!=1: quit(2);return
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
	var doc:=GLTFDocument.new()
	var state:=GLTFState.new()
	if doc.append_from_file(args[0],state)!=OK: quit(1);return
	var actor:=doc.generate_scene(state)
	root.add_child(actor)
	rig=actor.find_children("*","Skeleton3D",true,false)[0]
	player=actor.find_children("*","AnimationPlayer",true,false)[0]
	player.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	player.play("action_S404_approach_bench")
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
	for n in ["silk", "pearls", "tail.L", "edge.L", "tail.R", "edge.R"]: chain_bones.append(rig.find_bone(n))
	check(chain_bones.size()==6 and not chain_bones.has(-1),"sash, pearl border and paired two-link coat tails owned")
	for n in ["hips", "panel.L", "hem.L", "panel.R", "hem.R", "spine", "chest", "foot.L", "foot.R", "toe.L", "toe.R"]:
		check(rig.find_bone(n) not in chain_bones,"body, base panels and shoes remain authored")
	check(not fit.end_pose(.01,Vector3.ZERO,Vector3.ZERO,0),"end without begin rejected")
	check(fit.clearance(),"authored approach-bench pose clear in exact fitted guard")
	var flow:=Vector3(9,8,7)
	var dry:=0.0
	var dry_sections:=[]
	var wet_sections:=[]
	for _bone in chain_bones:
		dry_sections.append(0.0)
		wet_sections.append(0.0)
	var wet:=0.0
	var frozen: Array[Quaternion]=[]
	var frost_drift:=0.0
	var thaw_delta:=0.0
	for stage in range(4):
		var state_flag:=0 if stage==0 or stage==3 else 2 if stage==1 else 6
		for i in range(120):
			check(fit.begin_pose(),"pose cycle")
			check(restored(),"all original local rotations restored")
			check(not fit.begin_pose(),"duplicate begin rejected")
			check(fit.end_pose(1./60,flow if stage<2 else -flow,Vector3(0,0,1.2),state_flag),"environment step")
			check(not fit.end_pose(.01,Vector3.ZERO,Vector3.ZERO,0),"duplicate end rejected")
			var offsets:=offset()
			if stage==0:
				for j in offsets.size(): dry_sections[j]=maxf(dry_sections[j],rad_to_deg(Quaternion.IDENTITY.angle_to(offsets[j])))
			if stage==1:
				for j in offsets.size(): wet_sections[j]=maxf(wet_sections[j],rad_to_deg(Quaternion.IDENTITY.angle_to(offsets[j])))
			for bone in pose.size():
				if bone not in chain_bones:check(pose[bone].is_equal_approx(rig.get_bone_pose_rotation(bone)),"unowned bone")
			if stage==2:
				if i==0:frozen=offsets
				for j in frozen.size():frost_drift=maxf(frost_drift,rad_to_deg(frozen[j].angle_to(offsets[j])))
			if stage==3 and i==119:
				for j in frozen.size():thaw_delta=maxf(thaw_delta,rad_to_deg(frozen[j].angle_to(offsets[j])))
		if stage==0:
			for v in dry_sections: dry+=v
		if stage==1:
			for v in wet_sections: wet+=v
	check(dry_sections.max()>0.05 and wet_sections.max()>0.03,"dry and wet movement detected; per-section values recorded")
	check(dry>0.1 and wet>0.03 and wet<dry,"wet attenuates active response")
	check(frost_drift<0.08,"frozen relative combined pose held on flow reversal")
	check(thaw_delta>0.05,"thaw permits reversed response")
	fit.reset()
	check(restored(),"restore on reset")
	# Deliberately move an original dynamic joint beyond its fitted budget to
	# demonstrate a rejected proxy configuration, not a representative pose.
	var angular_rejected:=0
	var angular_cases:=0
	# Sweep three axes and diagonals to exercise fitted sleeve/body clearances.
	for bone in chain_bones:
		for axis in [Vector3.RIGHT,Vector3.UP,Vector3.BACK,Vector3(1,1,0).normalized(),Vector3(1,0,1).normalized(),Vector3(0,1,1).normalized(),Vector3(1,-1,0).normalized(),Vector3(1,0,-1).normalized(),Vector3(0,1,-1).normalized()]:
			for angle in range(-90,91,15):
				if angle==0:continue
				angular_cases+=1
				rig.set_bone_pose_rotation(bone,(pose[bone]*Quaternion(axis,deg_to_rad(angle))).normalized())
				if not fit.clearance():angular_rejected+=1
				rig.set_bone_pose_rotation(bone,pose[bone])
	# Translate the owned pearl child so an imported fitted triangle is centred
	# on its paired coat-tail triangle. The baseline is recorded first, so the
	# exact triangle guard must reject a newly introduced contact. This is an
	# intentionally impossible pose, not representative runtime motion.
	var collision_cases:=0
	var collision_rejections:=0
	var pearl:=rig.find_bone("pearls")
	for patch in fit._patches:
		fit.snapshot_patch()
		var a:Array[PackedVector3Array]=fit.positions(patch.a)
		var b:Array[PackedVector3Array]=fit.positions(patch.b)
		if a.is_empty() or b.is_empty():continue
		var pos:=rig.get_bone_pose_position(pearl)
		var q:=rig.get_bone_pose_rotation(pearl)
		var sc:=rig.get_bone_pose_scale(pearl)
		var gp:=rig.get_bone_global_pose(pearl)
		gp.origin+=centre(b[0])-centre(a[0])
		rig.set_bone_global_pose(pearl,gp)
		rig.force_update_all_bone_transforms()
		collision_cases+=1
		if not fit.patch_clear():collision_rejections+=1
		rig.set_bone_pose_position(pearl,pos)
		rig.set_bone_pose_rotation(pearl,q)
		rig.set_bone_pose_scale(pearl,sc)
		rig.force_update_all_bone_transforms()
		if collision_rejections>0:break
	check(collision_cases>0 and collision_rejections>0,"introduced fitted triangle collision rejected")
	check(restored(),"forced probes restored")
	check(fit.begin_pose(),"hitch begin")
	check(not fit.end_pose(1.0,Vector3.ZERO,Vector3.ZERO,0),"hitch rejected")
	check(restored(),"hitch restoration")
	print("WEATHER_FIT_TEST ",JSON.stringify({"id":"S404","sha256":sha,"checks":checks,"failures":failures,"dry_sum_degrees":dry,"dry_sections_degrees":dry_sections,"wet_sections_degrees":wet_sections,"wet_sum_degrees":wet,"freeze_max_relative_drift_deg":frost_drift,"thaw_max_relative_change_deg":thaw_delta,"angular_stress_rejections":angular_rejected,"angular_stress_cases":angular_cases,"introduced_triangle_collision_cases":collision_cases,"introduced_triangle_collision_rejections":collision_rejections,"patch_baseline_hits":fit.patch_baseline_hits,"patch_candidate_checks":fit.patch_candidate_checks,"patch_rejections":fit.patch_rejections,"sash_pearl_tail_bones_live_owned":6,"body_panel_shoe_bones_animator_owned":11}))
	actor.free()
	quit(1 if failures else 0)

