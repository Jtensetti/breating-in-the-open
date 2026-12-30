extends SceneTree
## Actual trial GLB import, original/trial pose equality, active animation + material state transitions.
## Arguments: original.glb trial_stage absolute_output.json
var errors: Array[String] = []
func check(ok: bool, message: String) -> void:
	if not ok:
		errors.append(message)
func _initialize() -> void:
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
	call_deferred("run")
func actor_from(path: String) -> Node:
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if doc.append_from_file(path,state)!=OK: return null
	var a := doc.generate_scene(state)
	root.add_child(a)
	return a
func run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size()!=3: quit(2); return
	var original: String=args[0]
	var stage: String=args[1]
	var trial := stage.path_join("rigged/V406.glb")
	var lib: RefCounted=load(stage.path_join("materials/library.gd")).new()
	var a := actor_from(original)
	var b := actor_from(trial)
	if a==null or b==null: quit(1);return
	var sa: Skeleton3D=a.find_children("*","Skeleton3D",true,false)[0]
	var sb: Skeleton3D=b.find_children("*","Skeleton3D",true,false)[0]
	var pa: AnimationPlayer=a.find_children("*","AnimationPlayer",true,false)[0]
	var pb: AnimationPlayer=b.find_children("*","AnimationPlayer",true,false)[0]
	pa.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	pb.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	var m: MeshInstance3D=b.find_children("Brow and gaze","MeshInstance3D",true,false)[0]
	var ma: MeshInstance3D=a.find_children("Brow and gaze","MeshInstance3D",true,false)[0]
	var va: PackedVector3Array=ma.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	var vb: PackedVector3Array=m.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	check(va.size()==vb.size(),"Vertex inventory")
	var peak:=0.0
	var changed:=0
	for i in va.size():
		var delta:=va[i].distance_to(vb[i])
		peak=maxf(peak,delta)
		if delta>0.000001:changed+=1
	check(changed>0 and peak<0.015,"Actual imported geometry changed within local bound")
	var digest := FileAccess.get_sha256(trial)
	check(lib.bind(b,"V406","close",FileAccess.get_sha256(original)).is_empty(),"Reject original hash with candidate binding")
	check(m.get_surface_override_material(0)==null,"No mutation on stale rejection")
	var binding: Dictionary=lib.bind(b,"V406","close",digest)
	if binding.is_empty(): printerr(lib.last_error);quit(1);return
	var counts: Array[int]=[]
	var profiles: Array[String]=[]
	for i in m.mesh.get_surface_count():
		var arr: Array=m.mesh.surface_get_arrays(i)
		counts.append(arr[Mesh.ARRAY_INDEX].size()/3)
		profiles.append(m.get_surface_override_material(i).resource_name)
	check(counts==[888],"Actual imported orbital triangle count")
	check(profiles==["Veyr/eye/0/2"],"Exact eye profile assignment")
	check(sa.get_bone_count()==52 and sb.get_bone_count()==52,"Joint inventory")
	check(pa.get_animation_list()==pb.get_animation_list(),"Clip inventory")
	var states: Array[Vector4]=[Vector4.ZERO,Vector4(0.7,0,0,0),Vector4(0.7,1,0.2,0),Vector4(0.2,0,0,0),Vector4.ZERO]
	var poses:=0
	var max_origin:=0.0
	var max_basis:=0.0
	var stages: Dictionary={}
	for clip in pa.get_animation_list():
		pa.play(clip);pb.play(clip)
		var frames:=roundi(pa.get_animation(clip).length*30)+1
		check(is_equal_approx(pa.get_animation(clip).length,pb.get_animation(clip).length),"Clip length "+clip)
		stages[clip]=frames
		for i in frames:
			var t:=minf(float(i)/30.0,pa.get_animation(clip).length)
			pa.seek(t,true);pb.seek(t,true)
			sa.force_update_all_bone_transforms();sb.force_update_all_bone_transforms()
			var w: Vector4=states[i%states.size()]
			check(lib.set_state(binding,w,Vector2.ZERO),"Weather state "+clip)
			check(binding.weather.distance_to(w)<0.004,"Quantized state "+clip)
			for j in 52:
				check(sa.get_bone_name(j)==sb.get_bone_name(j),"Joint order")
				var x:=sa.get_bone_global_pose(j)
				var y:=sb.get_bone_global_pose(j)
				max_origin=maxf(max_origin,x.origin.distance_to(y.origin))
				max_basis=maxf(max_basis,maxf(x.basis.x.distance_to(y.basis.x),maxf(x.basis.y.distance_to(y.basis.y),x.basis.z.distance_to(y.basis.z))))
			poses+=1
	check(max_origin<0.000001 and max_basis<0.000001,"Skeleton pose parity")
	check(lib.set_state(binding,Vector4.ZERO,Vector2.ZERO) and binding.weather==Vector4.ZERO,"Thaw/dry reset")
	var report={"source_sha256":FileAccess.get_sha256(original),"trial_sha256":digest,"imported_eye_vertices":va.size(),"changed_eye_vertices":changed,"peak_delta_m":peak,"imported_surface_triangles":counts,"actual_profile_resources":profiles,"poses":poses,"poses_by_clip":stages,"joint_pose_comparisons":poses*52,"max_translation_error_m":max_origin,"max_basis_error":max_basis,"weather_updates":poses,"scope":"Godot 4.8 headless actual GLB animation and normalized material state. No GPU readback, wind dynamics or rendered appearance approval.","errors":errors}
	FileAccess.open(args[2],FileAccess.WRITE).store_string(JSON.stringify(report,"  ")+"\n")
	print(JSON.stringify(report))
	a.free();b.free()
	quit(0 if errors.is_empty() else 1)
