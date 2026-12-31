extends SceneTree
## Matched unguarded and guarded calibration-chain trials on close rigs.
## Godot supplies both skinned poses at identical animation times.
const Layer = preload("wardrobe_live_layer.gd")
const Patch = preload("contact_patch.gd")
var crosswind:=false
var alternate:=false
var patch_path:=""
var prepared: Dictionary
var rig: Skeleton3D
var player: AnimationPlayer
var data: Dictionary
var out: FileAccess
var boneids: Array[int] = []

func _initialize():
	call_deferred("run")

func run():
	var args := OS.get_cmdline_user_args()
	if args.size() < 4 or args[2] not in ["fit","challenge","crosswind"]:
		printerr("Usage: wardrobe-root output-directory fit|challenge|crosswind -|patch-directory [ID ...]")
		quit(2)
		return
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
	DirAccess.make_dir_recursive_absolute(args[1])
	var list_path:=args[0].path_join("response/live/calibration-roster.json")
	var roster: Dictionary=JSON.parse_string(FileAccess.get_file_as_string(list_path))
	crosswind=args[2]=="crosswind"
	alternate=args[2]=="challenge"
	patch_path=args[3]
	var done := 0
	for entry in roster.exports:
		var plate: String=entry.id
		# The original calibration exercises joints with zero skin influence
		# on these two actors. Use the actual plait and crest for this study.
		if plate=="921":entry.chain=["plait"]
		if plate=="V111":entry.chain=["crest"]
		if args.size()>4 and not plate in args.slice(4):
			continue
		if not capture(entry,args[0].path_join("rigged").path_join(plate+".glb"),args[1].path_join(plate)):
			printerr("Capture failed: ",plate)
			quit(1)
			return
		done+=1
	quit(0 if done==(213 if args.size()==4 else args.size()-4) else 1)

func capture(entry: Dictionary,path: String,prefix: String) -> bool:
	var plate: String=entry.id
	var document := GLTFDocument.new()
	var state := GLTFState.new()
	if document.append_from_file(path,state) != OK: return false
	var actor := document.generate_scene(state)
	root.add_child(actor)
	rig = actor.find_children("*","Skeleton3D",true,false)[0]
	player = actor.find_children("*","AnimationPlayer",true,false)[0]
	player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	var sha := FileAccess.get_sha256(path)
	if sha != entry.glb_sha256 or player.get_animation_list().size()!=5: return false
	boneids.clear()
	data={"id":plate,"sha":sha,"chain":entry.chain,"meshes":{},"bones":[],"samples":[],"shape_keys":[]}
	data.blocked_steps=0
	data.patch_rejections=0
	data.challenge=alternate
	data.limit_deg=angle_limit(entry.chain)
	data.guarded=patch_path!="-"
	if data.guarded:
		var file:=patch_path.path_join(plate+".json")
		if not FileAccess.file_exists(file):return false
		prepared=JSON.parse_string(FileAccess.get_file_as_string(file))
		if prepared.id!=plate or prepared.chain!=entry.chain:return false
	for mesh: MeshInstance3D in actor.find_children("*","MeshInstance3D",true,false):
		var n := String(mesh.name)
		if mesh.mesh.get_blend_shape_count()>0: data.shape_keys.append(n)
		if mesh.skin==null or data.meshes.has(n):return false
		var bones: Array[int] = []
		var binds: Array = []
		for i in mesh.skin.get_bind_count():
			var b := rig.find_bone(mesh.skin.get_bind_name(i))
			if b < 0: b = mesh.skin.get_bind_bone(i)
			if b < 0: return false
			bones.append(b)
			binds.append(m12(mesh.skin.get_bind_pose(i)))
		var surfaces := []
		for i in mesh.mesh.get_surface_count():
			var a := mesh.mesh.surface_get_arrays(i)
			var vertices: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
			var indices: PackedInt32Array = a[Mesh.ARRAY_INDEX]
			var joint = a[Mesh.ARRAY_BONES]
			var weight = a[Mesh.ARRAY_WEIGHTS]
			if vertices.is_empty() or joint == null or weight == null or joint.size() != weight.size(): return false
			var pts := PackedFloat32Array()
			for v in vertices:
				pts.append_array([v.x,v.y,v.z])
			for j in joint.size():
				if weight[j] > 0.0 and not bones[joint[j]] in boneids: boneids.append(bones[joint[j]])
			if indices.is_empty():
				for j in vertices.size(): indices.append(j)
			surfaces.append({"vertices":pts,"index":indices,"joint":joint,"weight":weight})
		data.meshes[n] = {"surfaces":surfaces,"binds":binds,"bones":bones}
	if data.meshes.is_empty(): return false
	for i in boneids:
		data.bones.append({"name":rig.get_bone_name(i),"index":i})
	out = FileAccess.open(prefix+".f32", FileAccess.WRITE)
	if not out: return false
	for direction in [1,-1]:
		for clip in player.get_animation_list():
			if not take(entry.chain,clip,direction): return false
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

# Exploratory presentation limits. Apply the same cap to the control and
# patch. The stress tests continue to use the original ten-degree budget.
func angle_limit(names:Array)->float:
	if not crosswind:return 10.0
	var first:String=names[0]
	if first in ["brush_00","hair0","lock0.L","braid0.L","locks","plait","plait.L","mane"]:return 3.0
	if first in ["fan4.L","fore_root.L","apron","apron0","scarf","sash","hem_0","panel.L","mantle","side.L","silk","skirt.L","train","train.L","layer0","tail.L"]:return 1.25
	return 1.0

func take(names: Array,clip: String,direction: int) -> bool:
	var layer:=Layer.new(rig)
	var guard:=Patch.new()
	var first:=rig.find_bone(names[0])
	if first<0: return false
	var parent:=rig.get_bone_parent(first)
	if parent<0: return false
	if data.guarded:
		if not guard.install(rig,data.sha,prepared,data.limit_deg):return false
	elif not layer.add_chain(rig.get_bone_name(parent),PackedStringArray(names),Vector3.DOWN,data.limit_deg,2.0,Callable(),true):return false
	player.stop()
	rig.reset_bone_poses()
	var length:=player.get_animation(clip).length
	var last:=roundi(length*60)
	var frames:Dictionary={}
	for j in 10:frames[roundi(last*(j+0.5)/10.0)]=true
	if frames.size()!=10: return false
	for i in range(-30,last+1):
		if not (guard.begin_pose() if data.guarded else layer.begin_pose()):return false
		if i==-30:player.play(clip)
		player.seek(maxi(i,0)*length/last,true)
		var t:=float(i)/60
		var phase:=float(i)/last
		var wind:=Vector3(10*cos(t*6.1),7*sin(t*4.3),9*sin(t*6.1))*direction
		var carrier:=Vector3(3*sin(t*3),0,4*cos(t*3))*direction
		if alternate:
			wind=Vector3(9*sin(t*7.7+0.6),9*cos(t*5.7),13*cos(t*5.9))*direction
			carrier=Vector3(4*cos(t*2.7),0,3*sin(t*4.5))*direction
		if crosswind:
			wind=Vector3(10.5+3*sin(t*4.8),6.5*cos(t*3.1),5.0*sin(t*9.2))*direction
			carrier=Vector3(-1.5*cos(t),0,4.0*sin(t*3.5))*direction
		var flags:=0 if phase<0.3 or phase>=0.8 else 2 if phase<0.6 else 6
		if i in frames:snapshot()
		if data.guarded:
			if not guard.end_pose(1.0/60,wind,carrier,flags):return false
		elif not layer.end_pose(1.0/60,wind,carrier,flags):return false
		if i in frames:
			snapshot()
			data.samples.append([clip,i,direction,flags])
	if data.guarded:
		data.blocked_steps+=guard.blocked_steps
		data.patch_rejections+=guard.patch_rejections
		if guard.input_failures:return false
		guard.reset()
	else:layer.reset()
	return true
