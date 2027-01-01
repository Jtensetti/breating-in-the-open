extends SceneTree
## Capture the actual imported V106 topology once, followed by linear skin
## transforms for authored and candidate poses at 60 Hz.
const Layer = preload("wardrobe_live_layer.gd")
const Library = preload("../../materials/library.gd")
const Fit = preload("weather_fit_V106_feathers.gd")
const MOVING = ["Tail fan -1", "Tail fan 0", "Tail fan 1", "Swept copper crest"]
var rig: Skeleton3D
var player: AnimationPlayer
var data: Dictionary
var out: FileAccess
var boneids: Array[int] = []
var scenario: String
var library := Library.new()

func _initialize(): call_deferred("run")

func run():
	var args := OS.get_cmdline_user_args()
	if args.size() != 3 or args[2] not in ["gust", "reverse", "still", "unguarded", "unguarded-large"]:
		printerr("Usage: glb capture-prefix gust|reverse|still|unguarded")
		quit(2); return
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
	scenario = args[2]
	if not capture(args[0], args[1]): quit(1); return
	quit(0)

func capture(path: String, prefix: String) -> bool:
	DirAccess.make_dir_recursive_absolute(prefix.get_base_dir())
	var document := GLTFDocument.new()
	var state := GLTFState.new()
	if document.append_from_file(path, state) != OK: return false
	var actor := document.generate_scene(state)
	root.add_child(actor)
	rig = actor.find_children("*", "Skeleton3D", true, false)[0]
	player = actor.find_children("*", "AnimationPlayer", true, false)[0]
	player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	var sha := FileAccess.get_sha256(path)
	if library.roster("V106", "close").get("sha256") != sha: return false
	var other: Array[String] = []
	for mesh: MeshInstance3D in actor.find_children("*", "MeshInstance3D", true, false):
		var mesh_name := String(mesh.name)
		if mesh_name not in MOVING: other.append(mesh_name)
	other.sort()
	var parts: Array = MOVING.duplicate(); parts.append_array(other)
	data = {"scenario": scenario, "id": "V106", "sha": sha, "parts": parts, "moving_count": MOVING.size(), "meshes": {}, "bones": [], "samples": [], "patch": {}, "profile": {"feather": library.response_profile("feather")}, "hz": 60}
	for mesh: MeshInstance3D in actor.find_children("*", "MeshInstance3D", true, false):
		var n := String(mesh.name)
		if n not in parts: continue
		var bones: Array[int] = []
		var binds: Array = []
		for i in mesh.skin.get_bind_count():
			var b := rig.find_bone(mesh.skin.get_bind_name(i))
			if b < 0: b = mesh.skin.get_bind_bone(i)
			if b < 0: return false
			bones.append(b); binds.append(m12(mesh.skin.get_bind_pose(i)))
		var surfaces := []
		for i in mesh.mesh.get_surface_count():
			var a := mesh.mesh.surface_get_arrays(i)
			var vertices: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
			var indices: PackedInt32Array = a[Mesh.ARRAY_INDEX]
			var joint = a[Mesh.ARRAY_BONES]
			var weight = a[Mesh.ARRAY_WEIGHTS]
			if vertices.is_empty() or joint == null or weight == null or joint.size() != weight.size(): return false
			var pts := PackedFloat32Array()
			for v in vertices: pts.append_array([v.x, v.y, v.z])
			for j in joint.size():
				if weight[j] > 0.0 and not bones[joint[j]] in boneids: boneids.append(bones[joint[j]])
			if indices.is_empty():
				for j in vertices.size(): indices.append(j)
			surfaces.append({"vertices": pts, "index": indices, "joint": joint, "weight": weight})
		data.meshes[n] = {"surfaces": surfaces, "binds": binds, "bones": bones}
	if data.meshes.size() != parts.size():
		printerr("Missing: ", parts.filter(func(p): return not data.meshes.has(p)))
		return false
	for i in boneids: data.bones.append({"name": rig.get_bone_name(i), "index": i})
	out = FileAccess.open(prefix + ".f32", FileAccess.WRITE)
	if not out: return false
	for clip in player.get_animation_list():
		if not run_take(clip): return false
	if not run_take("crossfade"): return false
	out.close()
	var info := FileAccess.open(prefix + ".json", FileAccess.WRITE)
	info.store_string(JSON.stringify(data, "", true, true) + "\n"); info.close()
	actor.free()
	print("V106 ", scenario, ": ", data.samples.size(), " paired poses")
	return true

func m12(t: Transform3D) -> PackedFloat32Array:
	return [t.basis.x.x,t.basis.y.x,t.basis.z.x,t.origin.x,t.basis.x.y,t.basis.y.y,t.basis.z.y,t.origin.y,t.basis.x.z,t.basis.y.z,t.basis.z.z,t.origin.z]

func snapshot():
	var values := PackedFloat32Array()
	rig.force_update_all_bone_transforms()
	for i in boneids: values.append_array(m12(rig.get_bone_global_pose(i)))
	out.store_buffer(values.to_byte_array())

func run_take(clip: String) -> bool:
	var fit := Fit.new()
	var control := scenario.begins_with("unguarded")
	var layer := Layer.new(rig)
	if control:
		if not fit.register_chains(layer, rig, library, Callable(), true, 12.0 if scenario == "unguarded-large" else Fit.LIMIT_DEG): return false
	else:
		if not fit.install(rig, data.sha, library): return false
		layer = fit.layer
	var blend := clip == "crossfade"
	var count := 360 if blend else roundi(player.get_animation(clip).length * 60) + 1
	var actions := Array(player.get_animation_list())
	var action_name: String = String(actions.filter(func(n): return String(n).begins_with("action_"))[0])
	var sequence := ["idle-loop", "walk-loop", "run-loop", "turn", action_name, "idle-loop"]
	var dt := 1.0 / 60.0
	player.stop(); rig.reset_bone_poses()
	for i in range(-60, count):
		if not (layer.begin_pose() if control else fit.begin_pose()): return false
		if blend:
			if i == -60: player.play(sequence[0])
			if i > 0 and i % 60 == 0: player.play(sequence[i / 60], 0.2)
			player.advance(dt if i >= 0 else 0.0)
		else:
			if i == -60: player.play(clip)
			player.seek(maxi(i, 0) * player.get_animation(clip).length / (count - 1), true)
		if i >= 0: snapshot()
		var t := i * dt
		var f := float(maxi(i, 0)) / count
		var wind := Vector3(12.0*cos(t*6.1), 9.0*sin(t*4.3), 12.0*sin(t*6.1))
		var carrier := Vector3(4.0*sin(t*3.0), 0.0, 6.0*cos(t*3.0))
		if i % 47 < 9: wind = Vector3(3, 10, 14)
		var flags := 0 if f < 0.32 or f >= 0.78 else 2 if f < 0.56 else 6
		if scenario == "reverse": wind = -wind * 1.25; carrier = -carrier
		if scenario == "still": wind = Vector3.ZERO; carrier = Vector3.ZERO; flags = 0
		if not (layer.end_pose(dt, wind, carrier, flags) if control else fit.end_pose(dt, wind, carrier, flags)): return false
		if i >= 0:
			snapshot()
			data.samples.append([clip, i, flags, layer.blocked_chains, layer.unsafe_baselines])
	if control: layer.reset()
	else:
		data.patch[clip] = {"candidate_checks": fit.patch_candidate_checks, "rejections": fit.patch_rejections, "baseline_hits": fit.patch_baseline_hits, "point_rejections": fit.point_rejections}
		fit.reset()
	return true
