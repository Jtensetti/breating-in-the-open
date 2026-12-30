extends SceneTree
## Actual imported 421: stale hash rejection, exact pose reset, material wet
## response, hold on freeze, thaw in reversed air, and forced guard rejection.
const Fit=preload("relay_fit_421.gd")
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
	player.play("action_421_mount")
	player.seek(12.0/30,true)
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
	for side in Fit.SIDES:
		for branch in ["panel","vent"]:
			chain_bones.append(rig.find_bone(branch+side))
			chain_bones.append(rig.find_bone(("drop" if branch=="panel" else "edge")+side))
	chain_bones.append(rig.find_bone("scarf"))
	check(chain_bones.size()==9 and not chain_bones.has(-1),"four original split panel chains and scarf")
	check(not fit.end_pose(.01,Vector3.ZERO,Vector3.ZERO,0),"end without begin rejected")
	check(fit.clearance(),"authored near opening action pose clear in measured guard")
	var flow:=Vector3(9,8,7)
	var dry:=0.0
	var dry_sections:=[]
	var wet_sections:=[]
	var wet:=0.0
	var frozen: Array[Quaternion]=[]
	var frost_drift:=0.0
	var thaw_delta:=0.0
	for stage in range(4):
		var state_flag:=0 if stage==0 or stage==3 else 2 if stage==1 else 6
		for i in range(120):
			check(fit.begin_pose(),"pose cycle")
			check(restored(),"all 44 original local rotations restored")
			check(not fit.begin_pose(),"duplicate begin rejected")
			check(fit.end_pose(1./60,flow if stage<2 else -flow,Vector3(0,0,1.2),state_flag),"environment step")
			check(not fit.end_pose(.01,Vector3.ZERO,Vector3.ZERO,0),"duplicate end rejected")
			var offsets:=offset()
			for bone in pose.size():
				if bone not in chain_bones:check(pose[bone].is_equal_approx(rig.get_bone_pose_rotation(bone)),"unowned bone")
			if stage==2:
				if i==0:frozen=offsets
				for j in frozen.size():frost_drift=maxf(frost_drift,rad_to_deg(frozen[j].angle_to(offsets[j])))
			if stage==3 and i==119:
				for j in frozen.size():thaw_delta=maxf(thaw_delta,rad_to_deg(frozen[j].angle_to(offsets[j])))
		if stage==0:
			dry=amount(offset())
			var off:=offset()
			dry_sections=[amount(off.slice(0,2)),amount(off.slice(2,4)),amount(off.slice(4,6)),amount(off.slice(6,8)),amount(off.slice(8,9))]
		if stage==1:
			wet=amount(offset())
			var off:=offset()
			wet_sections=[amount(off.slice(0,2)),amount(off.slice(2,4)),amount(off.slice(4,6)),amount(off.slice(6,8)),amount(off.slice(8,9))]
	for i in 5: check(dry_sections[i]>0.05 and wet_sections[i]>0.03 and wet_sections[i]<dry_sections[i],"dry to wet response of section "+str(i))
	check(dry>0.1 and wet>0.1 and wet<dry,"wet attenuates settled response")
	check(frost_drift<0.08,"frozen relative combined pose held on flow reversal")
	check(thaw_delta>0.1,"thaw permits reversed response")
	fit.reset()
	check(restored(),"restore on reset")
	# Deliberately move an original dynamic joint beyond its fitted budget to
	# demonstrate a rejected proxy configuration, not a representative pose.
	var rejected:=0
	for bone in chain_bones:
		for axis in [Vector3.RIGHT,Vector3.UP,Vector3.BACK]:
			for angle in [-90.0,-45.0,-20.0,20.0,45.0,90.0]:
				rig.set_bone_pose_rotation(bone,(pose[bone]*Quaternion(axis,deg_to_rad(angle))).normalized())
				if not fit.clearance():rejected+=1
				rig.set_bone_pose_rotation(bone,pose[bone])
	check(rejected>0,"real mesh-weighted guard rejects at least one forced dynamic pose")
	check(restored(),"forced probes restored")
	check(fit.begin_pose(),"hitch begin")
	check(not fit.end_pose(1.0,Vector3.ZERO,Vector3.ZERO,0),"hitch rejected")
	check(restored(),"hitch restoration")
	print("RELAY_FIT_TEST ",JSON.stringify({"id":"421","sha256":sha,"checks":checks,"failures":failures,"dry_sum_degrees":dry,"dry_sections_degrees":dry_sections,"wet_sections_degrees":wet_sections,"wet_sum_degrees":wet,"freeze_max_relative_drift_deg":frost_drift,"thaw_max_relative_change_deg":thaw_delta,"forced_guard_rejections":rejected,"patch_baseline_hits":fit.patch_baseline_hits,"patch_candidate_checks":fit.patch_candidate_checks,"patch_rejections":fit.patch_rejections,"forced_guard_cases":chain_bones.size()*3*6}))
	actor.free()
	quit(1 if failures else 0)

