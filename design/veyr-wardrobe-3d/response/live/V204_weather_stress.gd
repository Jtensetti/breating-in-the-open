extends SceneTree
## Exact imported topology plus paired authored/live transforms at 60 Hz.
const Layer=preload("wardrobe_live_layer.gd")
const Fit=preload("V204_weather_fit.gd")
const MOVING=["Left velvet","Left border","Left velvet blooms","Right velvet","Right border","Right velvet blooms","Setting sun"]
const OTHER=["Black cowl","Bow","Brim","Brim flowers","Brow ridges","Face lining","Fitted jacket","Freckles","Left belt tab","Left boot","Left buckle","Left crescent","Left hand","Left heel","Left leg","Left lens","Left pearl drops","Left shoe","Left sleeve","Left small ear","Nape","Night crown","Porcelain","Right belt tab","Right boot","Right buckle","Right crescent","Right hand","Right heel","Right leg","Right lens","Right pearl drops","Right shoe","Right sleeve","Right small ear","Third eye","Waist yoke"]
const PARTS=MOVING+OTHER
var rig:Skeleton3D;var player:AnimationPlayer;var data:Dictionary;var out:FileAccess
var boneids:Array[int]=[];var scenario:String
func _initialize():call_deferred("run")
func run():
	var args:=OS.get_cmdline_user_args()
	var accepted=["gust","reverse","still","unguarded","overdrive","control6","collision_x"]
	if args.size()!=3 or args[2] not in accepted:printerr("Usage: glb output-prefix scenario");quit(2);return
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new());scenario=args[2]
	if not capture(args[0],args[1]):quit(1);return
	quit()
func capture(path:String,prefix:String)->bool:
	var doc:=GLTFDocument.new();var state:=GLTFState.new();if doc.append_from_file(path,state)!=OK:return false
	var actor:=doc.generate_scene(state);root.add_child(actor);rig=actor.find_children("*","Skeleton3D",true,false)[0];player=actor.find_children("*","AnimationPlayer",true,false)[0]
	player.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	var sha:=FileAccess.get_sha256(path);if sha!=Fit.SHA:return false
	data={"id":"V204","scenario":scenario,"sha":sha,"hz":60,"parts":PARTS,"moving_count":MOVING.size(),"meshes":{},"bones":[],"samples":[],"profiles":{"velvet":Fit.VELVET},"ownership":{"live":["panel.L","hem.L","panel.R","hem.R","rear.L","edge.L","rear.R","edge.R"],"animator":["head","bow","pearls.L","pearls.R","hips","chest","hand.L","hand.R","foot.L","foot.R"]}}
	for mesh:MeshInstance3D in actor.find_children("*","MeshInstance3D",true,false):
		var n:=String(mesh.name);if n not in PARTS:continue
		var bones:Array[int]=[];var binds=[]
		for i in mesh.skin.get_bind_count():
			var b:=rig.find_bone(mesh.skin.get_bind_name(i));if b<0:b=mesh.skin.get_bind_bone(i)
			if b<0:return false
			bones.append(b);binds.append(m12(mesh.skin.get_bind_pose(i)))
		var surfaces=[]
		for i in mesh.mesh.get_surface_count():
			var a:=mesh.mesh.surface_get_arrays(i);var vertices:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var indices:PackedInt32Array=a[Mesh.ARRAY_INDEX];var joint=a[Mesh.ARRAY_BONES];var weight=a[Mesh.ARRAY_WEIGHTS]
			if vertices.is_empty() or joint==null or weight==null:return false
			var pts:=PackedFloat32Array();for v in vertices:pts.append_array([v.x,v.y,v.z])
			for j in joint.size():if weight[j]>0.0 and bones[joint[j]] not in boneids:boneids.append(bones[joint[j]])
			if indices.is_empty():for j in vertices.size():indices.append(j)
			var col:=PackedFloat32Array();if a[Mesh.ARRAY_COLOR]!=null:for c:Color in a[Mesh.ARRAY_COLOR]:col.append_array([c.r,c.g,c.b,c.a])
			var mat:=mesh.mesh.surface_get_material(i) as StandardMaterial3D;var props={}
			if mat:props={"albedo":[mat.albedo_color.r,mat.albedo_color.g,mat.albedo_color.b,mat.albedo_color.a],"roughness":mat.roughness,"metallic":mat.metallic}
			surfaces.append({"vertices":pts,"index":indices,"joint":joint,"weight":weight,"colors":col,"material":props})
		data.meshes[n]={"surfaces":surfaces,"binds":binds,"bones":bones}
	if data.meshes.size()!=PARTS.size():printerr("Missing ",PARTS.filter(func(p):return not data.meshes.has(p)));return false
	for i in boneids:data.bones.append({"name":rig.get_bone_name(i),"index":i})
	DirAccess.make_dir_recursive_absolute(prefix.get_base_dir());out=FileAccess.open(prefix+".f32",FileAccess.WRITE)
	for clip in ["action_V204_stride","idle-loop","run-loop","turn","walk-loop"]:if not run_take(clip):return false
	if not run_take("crossfade"):return false
	out.close();var info:=FileAccess.open(prefix+".json",FileAccess.WRITE);info.store_string(JSON.stringify(data,"",true,true));info.close();print("V204: ",data.samples.size()," paired poses");return true
func m12(t:Transform3D)->PackedFloat32Array:return [t.basis.x.x,t.basis.y.x,t.basis.z.x,t.origin.x,t.basis.x.y,t.basis.y.y,t.basis.z.y,t.origin.y,t.basis.x.z,t.basis.y.z,t.basis.z.z,t.origin.z]
func snapshot():
	var values:=PackedFloat32Array();rig.force_update_all_bone_transforms()
	for i in boneids:values.append_array(m12(rig.get_bone_global_pose(i)))
	out.store_buffer(values.to_byte_array())
func run_take(clip:String)->bool:
	var controls={"unguarded":1.0,"overdrive":25.0/2.0,"control6":3.0,"collision_x":1.0}
	var fit:=Fit.new();var control:=controls.has(scenario);var layer:=Layer.new(rig)
	if control:
		if not fit.register_chains(layer,rig,Callable(),true,float(controls[scenario])):return false
	else:
		if not fit.install(rig,data.sha):return false
		layer=fit.layer
	var blend:=clip=="crossfade";var count:=360 if blend else roundi(player.get_animation(clip).length*60)+1
	var sequence=["idle-loop","walk-loop","run-loop","turn","action_V204_stride","idle-loop"];var dt:=1.0/60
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
		var t:=i*dt;var f:=float(maxi(i,0))/count;var wind:=Vector3(14*cos(t*5.7),10*sin(t*4.1),12*sin(t*5.7));var carrier:=Vector3(5*sin(t*3),0,7*cos(t*3));if i%47<9:wind=Vector3(5,12,16)
		var flags:=0 if f<0.32 or f>=0.78 else 2 if f<0.56 else 6
		if scenario=="reverse":wind=-wind*1.25;carrier=-carrier
		if scenario=="still":wind=Vector3.ZERO;carrier=Vector3.ZERO;flags=0
		if not (layer.end_pose(dt,wind,carrier,flags) if control else fit.end_pose(dt,wind,carrier,flags)):return false
		if scenario=="collision_x":
			for n in ["panel.L","hem.L","panel.R","hem.R","rear.L","edge.L","rear.R","edge.R"]:
				var b:=rig.find_bone(n);rig.set_bone_pose_rotation(b,(rig.get_bone_pose_rotation(b)*Quaternion(Vector3.RIGHT,deg_to_rad(90.0))).normalized())
		if i>=0:snapshot();data.samples.append([clip,i,flags,layer.blocked_chains,layer.unsafe_baselines])
	if control:layer.reset()
	else:fit.reset()
	return true
