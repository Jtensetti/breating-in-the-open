extends SceneTree
## Fitted hair must never accumulate a root fit or an additive layer.
const Fit = preload("fitted_hair.gd")
const Library = preload("../../materials/library.gd")
var library := Library.new()
var checks := 0
var failures := 0
func check(ok: bool, label: String) -> void:
	checks+=1
	if not ok:
		failures+=1
		printerr("FAIL ",label)
func _initialize():
	call_deferred("run")
func run():
	var args := OS.get_cmdline_user_args()
	if args.is_empty(): quit(2); return
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
	for plate in ["111","112","131","132","141","142"]:
		var path:=args[0].path_join(plate+".glb")
		var doc:=GLTFDocument.new()
		var state:=GLTFState.new()
		if doc.append_from_file(path,state)!=OK: quit(1);return
		var actor:=doc.generate_scene(state)
		root.add_child(actor)
		var rig: Skeleton3D=actor.find_children("*","Skeleton3D",true,false)[0]
		var player: AnimationPlayer=actor.find_children("*","AnimationPlayer",true,false)[0]
		player.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
		player.play("walk-loop")
		player.seek(.31,true)
		var fit:=Fit.new()
		check(not fit.install(rig,plate,"stale",library),plate+" stale bytes")
		check(fit.install(rig,plate,FileAccess.get_sha256(path),library),plate+" install")
		var old:=rotations(rig)
		check(not fit.end_pose(.01,Vector3.ZERO,Vector3.ZERO,0),"missing begin")
		for i in 90:
			check(fit.begin_pose(),"new cycle")
			check(not fit.begin_pose(),"double begin")
			check(restored(rig,old),"pose restored %s/%d"%[plate,i])
			check(fit.end_pose(1./60,Vector3(10,0,4),Vector3.ZERO,0),"wind")
			check(not fit.end_pose(.01,Vector3.ZERO,Vector3.ZERO,0),"double end")
		fit.reset()
		check(restored(rig,old),plate+" reset")
		check(fit.begin_pose(),"hitch begin")
		check(not fit.end_pose(1.,Vector3.ZERO,Vector3.ZERO,0),"hitch")
		check(restored(rig,old),plate+" hitch recovery")
		actor.free()
	print("FITTED_HAIR_TEST ",JSON.stringify({"checks":checks,"failures":failures}))
	quit(1 if failures else 0)
func rotations(rig: Skeleton3D) -> Array:
	var result := []
	for i in rig.get_bone_count(): result.append(rig.get_bone_pose_rotation(i))
	return result
func restored(rig: Skeleton3D, old: Array) -> bool:
	for i in rig.get_bone_count():
		if not rig.get_bone_pose_rotation(i).is_equal_approx(old[i]): return false
	return true
