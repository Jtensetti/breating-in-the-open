extends SceneTree
## Offline capture of actual CPU-skinned GLB triangles for the Pass Runner.
## Run with GLB, output directory, and calibration angle. No game files edited.
const Layer = preload("wardrobe_live_layer.gd")
const PARTS = ["Silver braid", "Top flap", "Canvas pack", "Harness Y", "Left long ear", "Right long ear"]
const WINDS = {"base":Vector3.ZERO, "east":Vector3(8,0,0), "west":Vector3(-8,0,0),
	"north":Vector3(0,0,-8), "south":Vector3(0,0,8), "updraft":Vector3(0,8,0)}
var rig: Skeleton3D
var player: AnimationPlayer
var data: Dictionary = {}
var rows: Array[Dictionary] = []
var out: FileAccess
var failure := false

func _initialize() -> void:
	await process_frame
	var args := OS.get_cmdline_user_args()
	if args.size() != 3 or not args[2].is_valid_float():
		printerr("Usage: 111.glb output-dir limit-degrees")
		quit(2)
		return
	var angle := args[2].to_float()
	if angle <= 0.0 or angle > 25.0:
		quit(2)
		return
	var document := GLTFDocument.new()
	var state := GLTFState.new()
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
	if document.append_from_file(args[0],state) != OK:
		quit(1)
		return
	var actor := document.generate_scene(state)
	root.add_child(actor)
	rig = actor.find_children("*","Skeleton3D",true,false)[0]
	player = actor.find_children("*","AnimationPlayer",true,false)[0]
	player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	if not prepare(actor) or DirAccess.make_dir_recursive_absolute(args[1]) != OK:
		actor.free()
		quit(1)
		return
	out = FileAccess.open(args[1].path_join("poses.f32"),FileAccess.WRITE)
	if out == null:
		actor.free()
		quit(1)
		return
	for clip in player.get_animation_list():
		for label in WINDS:
			if not capture_clip(clip, label, WINDS[label], angle):
				failure = true
				break
		if failure:
			break
	out.close()
	var manifest := {"id":"111", "glb_sha256":FileAccess.get_sha256(args[0]),
		"angle_limit_degrees":angle,"sample_hz":30,"wind_mps":8,"parts":{},
		"pose_records":rows}
	for n in PARTS:
		manifest.parts[n] = {"vertices":data[n].count, "triangles":data[n].triangles}
	var info := FileAccess.open(args[1].path_join("manifest.json"),FileAccess.WRITE)
	info.store_string(JSON.stringify(manifest))
	info.close()
	actor.free()
	print("Mesh capture: %d poses, %s" % [rows.size(),"FAIL" if failure else "complete"])
	quit(1 if failure or rows.size() == 0 else 0)

func prepare(actor: Node) -> bool:
	for mesh: MeshInstance3D in actor.find_children("*","MeshInstance3D",true,false):
		var n := str(mesh.name)
		if n not in PARTS:
			continue
		var binds: Array = []
		for i in mesh.skin.get_bind_count():
			var b := rig.find_bone(mesh.skin.get_bind_name(i))
			if b < 0:
				b = mesh.skin.get_bind_bone(i)
			if b < 0:
				return false
			binds.append([b,mesh.skin.get_bind_pose(i)])
		var triangles: Array[int] = []
		var surfaces: Array = []
		var count := 0
		for i in mesh.mesh.get_surface_count():
			var a := mesh.mesh.surface_get_arrays(i)
			var vertices: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
			var indices: PackedInt32Array = a[Mesh.ARRAY_INDEX]
			var joint = a[Mesh.ARRAY_BONES]
			var weight = a[Mesh.ARRAY_WEIGHTS]
			if vertices.is_empty() or joint == null or weight == null or joint.size() != weight.size():
				return false
			if indices.is_empty():
				for j in vertices.size():
					triangles.append(count+j)
			else:
				for j in indices:
					triangles.append(count+j)
			surfaces.append({"vertices":vertices,"bone":joint,"weight":weight,
				"span":int(joint.size()/vertices.size())})
			count += vertices.size()
		data[n] = {"count":count,"triangles":triangles,"surfaces":surfaces,"binds":binds}
	return data.size() == PARTS.size()

func capture_clip(clip: String, label: String, wind: Vector3, limit: float) -> bool:
	var layer := Layer.new(rig)
	if not layer.add_chain("head", ["hair0","hair1","hair2","hair3"],
			Vector3.DOWN,limit,2.0,Callable(),true):
		return false
	var duration := player.get_animation(clip).length
	var intervals := roundi(duration*30)
	if intervals < 1:
		return false
	var max_offset := 0.0
	for frame in range(-45, intervals+1):
		if not layer.begin_pose():
			return false
		if frame == -45:
			player.play(clip)
		player.seek(duration*maxi(0,frame)/intervals,true)
		var base := rig.get_bone_pose_rotation(rig.find_bone("hair0"))
		if not layer.end_pose(1.0/30,wind,Vector3.ZERO,0,0.0 if label=="base" else 1.0):
			return false
		max_offset = maxf(max_offset,rad_to_deg(base.angle_to(rig.get_bone_pose_rotation(rig.find_bone("hair0")))))
		if frame >= 0:
			if not write_pose():
				return false
			rows.append({"clip":clip,"wind":label,"frame":frame,"head_joint_offset_deg":snappedf(rad_to_deg(base.angle_to(rig.get_bone_pose_rotation(rig.find_bone("hair0")))),0.001)})
	layer.reset()
	print("CAPTURE ",clip," ",label," frames ",intervals+1," max joint ",max_offset)
	return true

func write_pose() -> bool:
	rig.force_update_all_bone_transforms()
	for n in PARTS:
		var record: Dictionary = data[n]
		var transforms: Array[Transform3D] = []
		for bind in record.binds:
			transforms.append(rig.get_bone_global_pose(bind[0])*bind[1])
		var floats := PackedFloat32Array()
		floats.resize(record.count*3)
		var offset := 0
		for surface in record.surfaces:
			for i in surface.vertices.size():
				var p := Vector3.ZERO
				for j in range(i*surface.span,(i+1)*surface.span):
					var w: float = surface.weight[j]
					if w > 0.0:
						p += (transforms[surface.bone[j]]*surface.vertices[i])*w
				if not p.is_finite():
					return false
				floats[offset] = p.x
				floats[offset+1] = p.y
				floats[offset+2] = p.z
				offset += 3
		out.store_buffer(floats.to_byte_array())
	return true
