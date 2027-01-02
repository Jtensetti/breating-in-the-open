extends SceneTree
## Exact imported topology plus paired authored/live transforms at 60 Hz.
const Layer=preload("wardrobe_live_layer.gd")
const Fit=preload("V206_weather_fit.gd")
const MOVING=["Turquoise crown","Crescent","Left riding skirt","Left jacket vent","Right riding skirt","Right jacket vent","Left ruby drop","Right ruby drop"]
const OTHER=["Bill","Brow and gaze","Joined chest and wing roots","Joined legs and scaled ankles","Left coverts","Left fan 0","Left fan 1","Left fan 2","Left fan 3","Left fan 4","Left hallux","Left raised shoulder","Left standing collar","Left toe","Left toe_inner","Left toe_outer","Nape feathers","Night jacket","Right coverts","Right fan 0","Right fan 1","Right fan 2","Right fan 3","Right fan 4","Right hallux","Right raised shoulder","Right standing collar","Right toe","Right toe_inner","Right toe_outer","Signal yellow","Tail fan 0","Tail fan 1","Tail fan -1","Throat and head"]
const PARTS=MOVING+OTHER
var rig:Skeleton3D;var player:AnimationPlayer;var data:Dictionary;var out:FileAccess
var boneids:Array[int]=[];var scenario:String
func _initialize():call_deferred("run")
func run():
	var args:=OS.get_cmdline_user_args()
	var accepted=["gust","reverse","still","unguarded","bootstrap","overdrive","control20","control16","control8","control4","control2","control1","collision_x","collision_y","collision_z"]
	if args.size()!=3 or args[2] not in accepted:printerr("Usage: glb output-prefix scenario");quit(2);return
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new());scenario=args[2]
	if not capture(args[0],args[1]):quit(1);return
	quit()
func capture(path:String,prefix:String)->bool:
	var doc:=GLTFDocument.new();var state:=GLTFState.new();if doc.append_from_file(path,state)!=OK:return false
	var actor:=doc.generate_scene(state);root.add_child(actor);rig=actor.find_children("*","Skeleton3D",true,false)[0];player=actor.find_children("*","AnimationPlayer",true,false)[0]
	player.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	var sha:=FileAccess.get_sha256(path);if sha!=Fit.SHA:return false
	data={"id":"V206","scenario":scenario,"sha":sha,"hz":60,"parts":PARTS,"moving_count":MOVING.size(),"meshes":{},"bones":[],"samples":[],"profiles":{"crest":Fit.CREST,"brocade":Fit.BROCADE,"ruby":Fit.RUBY},"ownership":{"live":["crest","panel.L","hem.L","panel.R","hem.R","drop.L","drop.R"],"animator":["head","neck","chest","spine","hips","split.L","split.R","fan0.L","fan1.L","fan2.L","fan3.L","fan4.L","fan0.R","fan1.R","fan2.R","fan3.R","fan4.R","tail-1","tail0","tail1"]}}
	for mesh:MeshInstance3D in actor.find_children("*","MeshInstance3D",true,false):
		var n:=String(mesh.name);if n not in PARTS:continue
		var bones:Array[int]=[];var binds:=[]
		for i in mesh.skin.get_bind_count():
			var b:=rig.find_bone(mesh.skin.get_bind_name(i));if b<0:b=mesh.skin.get_bind_bone(i)
			if b<0:return false
			bones.append(b);binds.append(m12(mesh.skin.get_bind_pose(i)))
		var surfaces:=[]
		for i in mesh.mesh.get_surface_count():
			var a:=mesh.mesh.surface_get_arrays(i);var vertices:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var indices:PackedInt32Array=a[Mesh.ARRAY_INDEX];var joint=a[Mesh.ARRAY_BONES];var weight=a[Mesh.ARRAY_WEIGHTS]
			if vertices.is_empty() or joint==null or weight==null:return false
			var pts:=PackedFloat32Array();for v in vertices:pts.append_array([v.x,v.y,v.z])
			for j in joint.size():if weight[j]>0.0 and bones[joint[j]] not in boneids:boneids.append(bones[joint[j]])
			if indices.is_empty():for j in vertices.size():indices.append(j)
			var col:=PackedFloat32Array();if a[Mesh.ARRAY_COLOR]!=null:for c:Color in a[Mesh.ARRAY_COLOR]:col.append_array([c.r,c.g,c.b,c.a])
			var mat:=mesh.mesh.surface_get_material(i) as StandardMaterial3D;var props:={}
			if mat:props={"albedo":[mat.albedo_color.r,mat.albedo_color.g,mat.albedo_color.b,mat.albedo_color.a],"roughness":mat.roughness,"metallic":mat.metallic}
			surfaces.append({"vertices":pts,"index":indices,"joint":joint,"weight":weight,"colors":col,"material":props})
		data.meshes[n]={"surfaces":surfaces,"binds":binds,"bones":bones}
	if data.meshes.size()!=PARTS.size():printerr("Missing ",PARTS.filter(func(p):return not data.meshes.has(p)));return false
	for i in boneids:data.bones.append({"name":rig.get_bone_name(i),"index":i})
	DirAccess.make_dir_recursive_absolute(prefix.get_base_dir());out=FileAccess.open(prefix+".f32",FileAccess.WRITE)
	for clip in ["action_V206_rider_turn","idle-loop","run-loop","turn","walk-loop"]:if not run_take(clip):return false
	if not run_take("crossfade"):return false
	out.close();var info:=FileAccess.open(prefix+".json",FileAccess.WRITE);info.store_string(JSON.stringify(data,"",true,true));info.close();print("V206: ",data.samples.size()," paired poses");return true
func m12(t:Transform3D)->PackedFloat32Array:return [t.basis.x.x,t.basis.y.x,t.basis.z.x,t.origin.x,t.basis.x.y,t.basis.y.y,t.basis.z.y,t.origin.y,t.basis.x.z,t.basis.y.z,t.basis.z.z,t.origin.z]
func snapshot():
	var values:=PackedFloat32Array()
	rig.force_update_all_bone_transforms()
	for i in boneids:values.append_array(m12(rig.get_bone_global_pose(i)))
	out.store_buffer(values.to_byte_array())
func run_take(clip:String)->bool:
	# Progressive real geometry controls stay inside the shared live layer's
	# supported input domain. Negative controls are applied to the real owned
	# panel, hem and drop joints after capture of the guarded candidate.
	var controls={"bootstrap":0.32,"overdrive":1.0,"control20":0.8,"control16":0.64,"control8":0.32,"control4":0.16,"control2":0.08,"control1":0.04,"unguarded":1.0,"collision_x":0.32,"collision_y":0.32,"collision_z":0.32}
	var fit:=Fit.new();var control:=controls.has(scenario);var layer:=Layer.new(rig)
	if control:
		var scale:float=controls[scenario]
		if not fit.register_chains(layer,rig,Callable(),true,scale):return false
	else:
		if not fit.install(rig,data.sha):return false
		layer=fit.layer
	var blend:=clip=="crossfade";var count:=360 if blend else roundi(player.get_animation(clip).length*60)+1
	var sequence=["idle-loop","walk-loop","run-loop","turn","action_V206_rider_turn","idle-loop"];var dt:=1.0/60
	player.stop();rig.reset_bone_poses()
	for i in range(-60,count):
		if not (layer.begin_pose() if control else fit.begin_pose()):return false
		if blend:
			if i==-60:player.play(sequence[0])
			if i>0 and i%60==0:player.play(sequence[i/60],0.2)
			player.advance(dt if i>=0 else 0)
		else:
			if i==-60:player.play(clip)
			player.seek(maxi(i,0)*player.get_animation(clip).length/(count-1),true)
		if i>=0:snapshot()
		var t:=i*dt;var f:=float(maxi(i,0))/count;var wind:=Vector3(12*cos(t*6.1),9*sin(t*4.3),12*sin(t*6.1));var carrier:=Vector3(4*sin(t*3),0,6*cos(t*3));if i%47<9:wind=Vector3(3,10,14)
		var flags:=0 if f<0.32 or f>=0.78 else 2 if f<0.56 else 6
		if scenario=="reverse":wind=-wind*1.25;carrier=-carrier
		if scenario=="still":wind=Vector3.ZERO;carrier=Vector3.ZERO;flags=0
		if not (layer.end_pose(dt,wind,carrier,flags) if control else fit.end_pose(dt,wind,carrier,flags)):return false
		# Exact-geometry negative controls: force the six real owned joints past
		# the runtime guard, without touching crown, wings, tail or rigid shoulders.
		if scenario.begins_with("collision_"):
			var axis:=Vector3.RIGHT if scenario=="collision_x" else Vector3.UP if scenario=="collision_y" else Vector3.BACK
			for n in ["crest","panel.L","hem.L","panel.R","hem.R","drop.L","drop.R"]:
				var b:=rig.find_bone(n);rig.set_bone_pose_rotation(b,rig.get_bone_pose_rotation(b)*Quaternion(axis,deg_to_rad(90.0)))
		if i>=0:snapshot();data.samples.append([clip,i,flags,layer.blocked_chains,layer.unsafe_baselines])
	if control:layer.reset()
	else:fit.reset()
	return true
