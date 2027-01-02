extends SceneTree
## Capture the actual imported 921 Stormkin forest-guardian topology once, followed by
## linear skin transforms for every authored/live sampled pose.
const Layer = preload("res://response/live/wardrobe_live_layer.gd")
const Library = preload("res://materials/library.gd")
const Fit = preload("weather_fit_921_guardian.gd")
const MOVING=["Gathered side knot and tails", "Left shoulder plait", "Rear plait and woven tendril", "Right shoulder plait"]
const OTHER=["Centre back facing", "Clavicles and abdomen", "Eyes and cheek markings", "Green shoots and buds", "Jaw and neck", "Left back embroidery", "Left climbing sleeve embroidery", "Left flared three quarter sleeve", "Left front embroidery", "Left hand and forearm", "Left living antler", "Left seasonal leaves", "Left split jacket", "Left suede thigh and saddle patch", "Left tall riding boot", "Lips and expression lines", "Overlapping rust wrap", "Right back embroidery", "Right climbing sleeve embroidery", "Right flared three quarter sleeve", "Right front embroidery", "Right hand and forearm", "Right living antler", "Right seasonal leaves", "Right split jacket", "Right suede thigh and saddle patch", "Right tall riding boot", "Round flower buckle", "Saddle breeches", "Swept dreadlocks", "Tooled leather belt"]
const CASES={"921":MOVING+OTHER}
var rig: Skeleton3D
var player: AnimationPlayer
var data: Dictionary
var out: FileAccess
var boneids: Array[int] = []
var scenario: String
var profile: Dictionary
var library := Library.new()
func _initialize():
	call_deferred("run")
func run():
	var args := OS.get_cmdline_user_args()
	if args.size() < 3 or args[2] not in ["gust","reverse","still","unguarded"]:
		printerr("Usage: rigged-dir capture-dir gust|reverse|still|unguarded [plate ...]")
		quit(2)
		return
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
	DirAccess.make_dir_recursive_absolute(args[1])
	scenario=args[2]
	for plate in CASES:
		if args.size()>3 and not plate in args.slice(3):
			continue
		if not capture(plate,args[0].path_join(plate+".glb"),args[1].path_join(plate)):
			printerr("Capture failed: ",plate)
			quit(1)
			return
	quit(0)

func capture(plate: String,path: String,prefix: String) -> bool:
	var document := GLTFDocument.new()
	var state := GLTFState.new()
	var append_error := document.append_from_file(path,state)
	if append_error != OK:
		printerr("GLTF append failed: ", append_error)
		return false
	var actor := document.generate_scene(state)
	root.add_child(actor)
	rig = actor.find_children("*","Skeleton3D",true,false)[0]
	player = actor.find_children("*","AnimationPlayer",true,false)[0]
	player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	var sha := FileAccess.get_sha256(path)
	var roster_hash = library.roster(plate, "close").get("sha256")
	if roster_hash != sha:
		printerr("Roster hash mismatch: expected=", roster_hash, " actual=", sha)
		return false
	profile = library.response_profile("hair")
	var parts: Array = CASES[plate]
	boneids.clear()
	data = {"scenario":scenario,"id":plate,"sha":sha,"parts":parts,"moving_count":MOVING.size(),"meshes":{},"bones":[],"samples":[],"patch":{},"profile":{"hair":profile,"foliage":library.response_profile("foliage"),"linen":library.response_profile("linen")},"hz":60}
	for mesh: MeshInstance3D in actor.find_children("*","MeshInstance3D",true,false):
		var n := String(mesh.name)
		if n not in parts: continue
		var bones: Array[int] = []
		var binds: Array = []
		for i in mesh.skin.get_bind_count():
			var b := rig.find_bone(mesh.skin.get_bind_name(i))
			if b < 0: b = mesh.skin.get_bind_bone(i)
			if b < 0:
				printerr("Unresolved skin bind: mesh=", n, " bind=", i, " name=", mesh.skin.get_bind_name(i))
				return false
			bones.append(b)
			binds.append(m12(mesh.skin.get_bind_pose(i)))
		var surfaces := []
		for i in mesh.mesh.get_surface_count():
			var a := mesh.mesh.surface_get_arrays(i)
			var vertices: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
			var indices: PackedInt32Array = a[Mesh.ARRAY_INDEX]
			var joint = a[Mesh.ARRAY_BONES]
			var weight = a[Mesh.ARRAY_WEIGHTS]
			if vertices.is_empty() or joint == null or weight == null or joint.size() != weight.size():
				printerr("Invalid mesh surface arrays: mesh=", n, " surface=", i)
				return false
			var pts := PackedFloat32Array()
			for v in vertices:
				pts.append_array([v.x,v.y,v.z])
			for j in joint.size():
				if weight[j] > 0.0 and not bones[joint[j]] in boneids: boneids.append(bones[joint[j]])
			if indices.is_empty():
				for j in vertices.size(): indices.append(j)
			var col := PackedFloat32Array()
			if a[Mesh.ARRAY_COLOR] != null:
				for c: Color in a[Mesh.ARRAY_COLOR]: col.append_array([c.r,c.g,c.b,c.a])
			var mat := mesh.mesh.surface_get_material(i) as StandardMaterial3D
			var props: Dictionary = {}
			if mat: props = {"albedo":[mat.albedo_color.r,mat.albedo_color.g,mat.albedo_color.b,mat.albedo_color.a],"roughness":mat.roughness,"metallic":mat.metallic}
			surfaces.append({"vertices":pts,"index":indices,"joint":joint,"weight":weight,"colors":col,"material":props})
		data.meshes[n] = {"surfaces":surfaces,"binds":binds,"bones":bones}
	if data.meshes.size() != parts.size():
		printerr("Missing: ",parts.filter(func(p):return not data.meshes.has(p)))
		return false
	for i in boneids:
		data.bones.append({"name":rig.get_bone_name(i),"index":i})
	out = FileAccess.open(prefix+".f32", FileAccess.WRITE)
	if not out:
		printerr("Cannot open capture output: ", prefix, ".f32")
		return false
	for clip in player.get_animation_list():
		if not run_take(plate,clip):
			printerr("Take failed: ", clip)
			return false
	if not run_take(plate,"crossfade"):
		printerr("Take failed: crossfade")
		return false
	out.close()
	var info := FileAccess.open(prefix+".json",FileAccess.WRITE)
	info.store_string(JSON.stringify(data,"",true,true))
	info.close()
	actor.free()
	print(plate,": ",data.samples.size()," paired poses")
	return true

func m12(t: Transform3D) -> PackedFloat32Array:
	return [t.basis.x.x,t.basis.y.x,t.basis.z.x,t.origin.x,
		t.basis.x.y,t.basis.y.y,t.basis.z.y,t.origin.y,
		t.basis.x.z,t.basis.y.z,t.basis.z.z,t.origin.z]

func snapshot():
	var values := PackedFloat32Array()
	rig.force_update_all_bone_transforms()
	for i in boneids: values.append_array(m12(rig.get_bone_global_pose(i)))
	out.store_buffer(values.to_byte_array())

func run_take(plate: String,clip: String) -> bool:
	var fit:=Fit.new()
	var control:=scenario=="unguarded"
	var layer:=Layer.new(rig)
	if control:
		if not fit.register_chains(layer,rig,library,Callable(),true):
			printerr("Chain registration failed: ", clip)
			return false
	else:
		if not fit.install(rig,data.sha,library):
			printerr("Live fit installation failed: ", clip)
			return false
		layer=fit.layer
	var blend := clip == "crossfade"
	var count := 360 if blend else roundi(player.get_animation(clip).length*60)+1
	var sequence := ["idle-loop","walk-loop","run-loop","turn",String(player.get_animation_list()[0]),"idle-loop"]
	var dt := 1.0/60
	player.stop()
	rig.reset_bone_poses()
	for i in range(-60,count):
		if not (layer.begin_pose() if control else fit.begin_pose()):
			printerr("begin_pose failed: clip=", clip, " sample=", i)
			return false
		if blend:
			if i==-60: player.play(sequence[0])
			if i>0 and i%60==0: player.play(sequence[i/60],0.2)
			player.advance(dt if i>=0 else 0)
		else:
			if i==-60: player.play(clip)
			player.seek(maxi(i,0)*player.get_animation(clip).length/(count-1),true)
		if i >= 0: snapshot()
		var t := i*dt
		var f := float(maxi(i,0))/count
		var wind := Vector3(12*cos(t*6.1),9*sin(t*4.3),12*sin(t*6.1))
		var carrier := Vector3(4*sin(t*3),0,6*cos(t*3))
		if i % 47 < 9: wind = Vector3(3,10,14)
		var flags := 0 if f<0.32 or f>=0.78 else 2 if f<0.56 else 6
		if scenario=="reverse":
			wind=-wind*1.25
			carrier=-carrier
		if scenario=="still":
			wind=Vector3.ZERO
			carrier=Vector3.ZERO
			flags=0
		if not (layer.end_pose(dt,wind,carrier,flags) if control else fit.end_pose(dt,wind,carrier,flags)):
			printerr("end_pose failed: clip=", clip, " sample=", i)
			return false
		if i>=0:
			snapshot()
			data.samples.append([clip,i,flags,layer.blocked_chains,layer.unsafe_baselines])
	if control: layer.reset()
	else:
		data.patch[clip]={"local_triangle_patch_required":false}
		fit.reset()
	return true

