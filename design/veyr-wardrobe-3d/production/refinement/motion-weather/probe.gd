extends SceneTree
const Library = preload("painted.gd")
var checks := 0
var failures := []
var code := ""
var counts := {"actors":0,"bound":0,"other":0,"clips":0,"samples":0,"cutouts":0,"atlas":0}
var results := {}
var roster: Dictionary
var library
var partitions

func check(ok: bool, label: String) -> bool:
	checks += 1
	if not ok:
		failures.append(code + " " + label)
		printerr(failures.back())
	return ok

func _initialize() -> void:
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
	call_deferred("run")

func run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() not in [3, 4]:
		quit(2)
		return
	roster = JSON.parse_string(FileAccess.get_file_as_string(args[1]))
	library = Library.new(roster)
	if args.size() == 4:
		var folder := args[3].path_join("materials")
		partitions = load(folder.path_join("library.gd")).new(folder)
	counts.partitions = 0
	for id in roster.actors:
		code = id
		var path := args[0].path_join(code+".glb")
		if roster.actors[id].mixed:
			if not check(args.size() == 4, "missing partition folder"):
				continue
			path = args[3].path_join("rigged/" + code + ".glb")
		var hash := FileAccess.get_sha256(path)
		var d := GLTFDocument.new()
		var s := GLTFState.new()
		if not check(hash == roster.actors[code].sha256 and d.append_from_file(path, s) == OK, "model"):
			continue
		var actor := d.generate_scene(s)
		if not check(actor != null, "import"):
			continue
		root.add_child(actor)
		probe(actor, hash)
		actor.free()
		if counts.actors % 20 == 0:
			print(counts.actors, " tested, ", failures.size(), " failures")
			await process_frame
	check(counts.actors == 213 and counts.bound == 7331 and counts.clips == 2130, "coverage")
	check(counts.partitions == (159 if args.size() == 4 else 0), "optional partitions")
	check(counts.atlas == 1 and counts.cutouts == 5, "tailored actors")
	var report := {"engine":Engine.get_version_info().string,"checks":checks,"errors":failures,
		"counts":counts,"materials":library.material_count(),"actors":results,"roster_sha256":FileAccess.get_sha256(args[1])}
	var f := FileAccess.open(args[2], FileAccess.WRITE)
	f.store_string(JSON.stringify(report) + "\n")
	f.close()
	print("Result ", JSON.stringify(counts), " checks ", checks, " errors ", failures.size())
	quit(0 if failures.is_empty() else 1)

func probe(actor: Node, hash: String) -> void:
	var meshes := actor.find_children("*","MeshInstance3D",true,false)
	var extra := {}
	var existing := {}
	if roster.actors[code].mixed:
		extra = partitions.bind(actor,code,"close",hash)
		if not check(not extra.is_empty(), "partition bind"):
			return
		counts.partitions += int(extra.replaced)
		for mesh in meshes:
			for slot in mesh.mesh.get_surface_count():
				var saved = mesh.get_surface_override_material(slot)
				if saved != null:
					existing[[mesh,slot]] = saved
	check(library.bind(actor,code,"stale").is_empty(), "hash control")
	var binding: Dictionary = library.bind(actor,code,hash)
	if not check(not binding.is_empty(), "bind"):
		return
	check(library.bind(actor,code,hash).is_empty(), "repeat bind")
	var expected: Dictionary = roster.actors[code].meshes
	var n := 0
	var other := 0
	for mesh in meshes:
		for i in mesh.mesh.get_surface_count():
			var row = expected[mesh.name][i]
			var mat = mesh.get_surface_override_material(i)
			if row == null:
				check(mat == existing.get([mesh,i]), "unrelated surface")
				other += 1
				continue
			n += 1
			if not check(mat is ShaderMaterial and mat.shader == Library.Paint, "shader"):
				continue
			var src: StandardMaterial3D = mesh.mesh.surface_get_material(i)
			var dry: Vector4 = mat.get_shader_parameter("dry")
			var tex: Texture2D = mat.get_shader_parameter("pigment")
			check(tex.resource_name == src.albedo_texture.resource_name, "paint")
			check(dry.is_equal_approx(Vector4(src.roughness,src.metallic,row[4],src.normal_scale if src.normal_enabled else 0.0)), "dry basis")
			var p: Dictionary = roster.profiles[row[1]]
			check(mat.get_shader_parameter("response").is_equal_approx(Vector4(p.absorbency,p.water_film,p.frost_affinity,p.char_affinity)), "reaction")
			if dry.z > 0.0:
				counts.cutouts += 1
				check(is_equal_approx(dry.z,src.alpha_scissor_threshold), "fur mask")
			if dry.w > 0.0:
				counts.atlas += 1
				check(mat.get_shader_parameter("surface_normal") == src.normal_texture and mat.get_shader_parameter("surface_orm") == src.metallic_texture, "atlas maps")
				check(mesh.mesh.surface_get_arrays(i)[Mesh.ARRAY_TEX_UV2] != null, "missing fur channel")
	check(n == binding.ops.size(), "unexpected coverage")
	var player: AnimationPlayer = actor.find_children("*","AnimationPlayer",true,false)[0]
	var rig: Skeleton3D = actor.find_children("*","Skeleton3D",true,false)[0]
	player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	rig.modifier_callback_mode_process = Skeleton3D.MODIFIER_CALLBACK_MODE_PROCESS_MANUAL
	var clips := player.get_animation_list()
	check(clips.size() == 10, "clip list")
	for label in clips:
		player.play(label)
		player.advance(0.0)
		var step := player.current_animation_length * 0.18
		for state in [Vector4.ZERO, Vector4(1,0,0,0), Vector4(1,1,0.5,0), Vector4(0,0,0,0.7), Vector4.ZERO]:
			player.advance(step)
			var clock := player.current_animation_position
			var pose := rig.get_bone_pose(rig.find_bone("head"))
			if not extra.is_empty():
				check(partitions.set_state(extra,state,Vector2(0.2,0.3)), "partition weather")
			check(library.set_state(binding, state, Vector2(0.2,0.3)), "weather")
			check(binding.weather == state and binding.wear == Vector2(0.2,0.3), "state")
			check(clock == player.current_animation_position and pose == rig.get_bone_pose(rig.find_bone("head")) and pose.is_finite(), "motion")
			counts.samples += 1
		counts.clips += 1
	check(not library.set_state(binding,Vector4(NAN,0,0,0),Vector2.ZERO), "invalid state")
	if code in ["711","V108","V115"]:
		var second := actor.duplicate()
		root.add_child(second)
		for mesh in second.find_children("*","MeshInstance3D",true,false):
			for i in mesh.mesh.get_surface_count():
				mesh.set_surface_override_material(i,null)
		var b: Dictionary = library.bind(second,code,hash)
		if check(not b.is_empty(), "secondary"):
			library.set_state(b,Vector4.ONE,Vector2.ONE)
			check(b.weather != binding.weather and b.wear != binding.wear, "isolation")
			check(b.ops[0][2] == binding.ops[0][2], "sharing")
			library.detach(b)
		second.free()
	library.detach(binding)
	check(binding.is_empty(), "detach")
	for mesh in meshes:
		for i in mesh.mesh.get_surface_count():
			check(mesh.get_surface_override_material(i) == existing.get([mesh,i]), "restore")
	var rebound: Dictionary = library.bind(actor,code,hash)
	check(not rebound.is_empty(), "clean rebind")
	library.detach(rebound)
	results[code] = [n,other,clips.size()]
	counts.bound += n
	counts.other += other
	counts.actors += 1
