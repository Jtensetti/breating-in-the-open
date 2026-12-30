extends SceneTree
## godot --headless --script /path/check_godot.gd -- /path/glbs [report.json]
## Samples imported scenes, including real AnimationPlayer transitions. No rendering.
const FACE := ["Blink", "LookLeft", "LookRight", "Lift", "HalfSmile"]
const IDLE := "idle-loop"
const SAMPLES := 25
const EPS := 0.0001

var totals := {"models":0, "clips":0, "poses":0, "meshes":0, "bones":0,
	"face_models":0, "face_shapes":0, "idle_tracks":0, "reset_tracks":0,
	"blink_shapes":0, "blink_models":0, "reset_transitions":0, "other_shapes":0}
var records := {}
var failures := {}


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() < 1 or args.size() > 2 or not DirAccess.dir_exists_absolute(args[0]):
		printerr("Usage: check_godot.gd -- <glb-folder> [report.json]")
		quit(2)
		return
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
	await process_frame
	for file in DirAccess.get_files_at(args[0]):
		if file.get_extension().to_lower() != "glb":
			continue
		var code := file.get_basename()
		totals.models += 1
		var detail := {}
		var error := _load_actor(args[0].path_join(file), detail)
		records[code] = detail
		if not error.is_empty():
			failures[code] = error
			printerr("FAIL ", code, "  ", error)
	if totals.models == 0:
		printerr("No GLB files found")
		quit(2)
		return
	if args.size() == 2:
		var report := FileAccess.open(args[1], FileAccess.WRITE)
		if report == null:
			printerr("Cannot open report ", args[1])
			quit(2)
			return
		report.store_string(JSON.stringify({"engine":Engine.get_version_info().string,
			"samples_per_clip":SAMPLES, "counts":totals, "failures":failures, "actors":records}, "\t")+"\n")
		report.close()
	print("Godot GLB audit ", JSON.stringify(totals), " failures=", failures.size())
	quit(0 if failures.is_empty() else 1)


func _load_actor(path: String, detail: Dictionary) -> String:
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if doc.append_from_file(path, state) != OK:
		return "GLB load failed"
	var scene := doc.generate_scene(state)
	if scene == null:
		return "Scene generation failed"
	root.add_child(scene)
	var error := _check(scene, state.get_json(), detail)
	scene.free()
	return error


func _check(scene: Node, src: Dictionary, detail: Dictionary) -> String:
	var skeletons := scene.find_children("*", "Skeleton3D", true, false)
	var players := scene.find_children("*", "AnimationPlayer", true, false)
	var meshes := scene.find_children("*", "MeshInstance3D", true, false)
	if skeletons.size()!=1 or players.size()!=1 or meshes.is_empty() or src.skins.size()!=1:
		return "Expected one skeleton, one player, one skin and visible meshes"
	var rig: Skeleton3D = skeletons[0]
	var player: AnimationPlayer = players[0]
	var clips := player.get_animation_list()
	if clips.size()!=5 or src.animations.size()!=5:
		return "Expected five clips"
	for key in [IDLE, "walk-loop", "run-loop", "turn"]:
		if key not in clips:
			return "Missing "+key
	var expected := {}
	var count := 0
	for node in src.nodes:
		if node.has("mesh"):
			count += 1
			for shape in src.meshes[node.mesh].get("extras", {}).get("targetNames", []):
				expected[shape] = expected.get(shape,0)+1
	if count != meshes.size() or rig.get_bone_count()!=src.skins[0].joints.size():
		return "Missing meshes or bones"
	var face := {}
	var actual := {}
	for m: MeshInstance3D in meshes:
		if m.mesh == null or m.mesh.get_surface_count()==0 or not m.get_aabb().is_finite():
			return "Invalid mesh "+m.name
		if not m.get_parent() is BoneAttachment3D and (m.skin==null or m.get_node_or_null(m.skeleton)!=rig):
			return "Unbound mesh "+m.name
		for i in m.get_blend_shape_count():
			var name := String(m.mesh.get_blend_shape_name(i))
			actual[name] = actual.get(name,0)+1
			if name not in FACE:
				totals.other_shapes += 1
				continue
			var key := str(m.get_path())+":"+name
			if not _has_delta(m.mesh,i):
				return "Empty or invalid face shape "+key
			face[key] = [m, i, name]
	if actual != expected:
		return "Imported shape names differ from source"
	if not face.is_empty() and not actual.has("Blink"):
		return "No eyelid shape on an animated face"
	totals.bones += rig.get_bone_count()
	totals.meshes += meshes.size()
	totals.face_shapes += face.size()
	if not face.is_empty():
		totals.face_models += 1
	detail.merge({"meshes":meshes.size(), "bones":rig.get_bone_count(), "shapes":actual})
	var face_case := {"blink_time":0.0, "blink_peak":0.0, "gaze_time":0.0, "gaze_peak":0.0}
	var action := false
	for clip in clips:
		if clip.begins_with("action_"):
			action = true
		var error := _tracks(player, clip, face, face_case)
		if not error.is_empty():
			return clip+" "+error
	if not action:
		return "Missing plate action"
	if not face.is_empty():
		detail.blink_peak = face_case.blink_peak
		detail.gaze_peak = face_case.gaze_peak
		totals.blink_models += 1
	for clip in clips:
		if clip!=IDLE and not face.is_empty():
			# Switching from a closed lid or a held glance must not freeze it.
			for t in [face_case.blink_time, face_case.gaze_time]:
				player.play(IDLE)
				player.seek(t,true)
				player.play(clip)
				player.seek(0.0,true)
				if not _neutral(face):
					return clip+" inherits the previous expression"
				totals.reset_transitions += 1
		var error := _motion(player,rig,meshes,face,clip)
		if not error.is_empty():
			return clip+" "+error
		totals.clips += 1
	return ""


func _has_delta(mesh: Mesh, index: int) -> bool:
	var changed := false
	for i in mesh.get_surface_count():
		var base: PackedVector3Array = mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]
		var shapes := mesh.surface_get_blend_shape_arrays(i)
		if index>=shapes.size():
			return false
		var points: PackedVector3Array = shapes[index][Mesh.ARRAY_VERTEX]
		if points.size()!=base.size():
			return false
		for j in points.size():
			if not points[j].is_finite() or not base[j].is_finite():
				return false
			changed = changed or points[j].distance_squared_to(base[j])>1e-12
	return changed


func _neutral(face: Dictionary) -> bool:
	for item in face.values():
		var value: float = item[0].get_blend_shape_value(item[1])
		if not is_finite(value) or absf(value)>EPS:
			return false
	return true


func _tracks(player: AnimationPlayer, clip: String, face: Dictionary, report: Dictionary) -> String:
	var anim := player.get_animation(clip)
	if anim==null or not is_finite(anim.length) or anim.length<=0:
		return "Invalid animation"
	var seen := {}
	var origin := player.get_node(player.root_node)
	for i in anim.get_track_count():
		if anim.track_get_type(i)!=Animation.TYPE_BLEND_SHAPE:
			continue
		var path := anim.track_get_path(i)
		var shape := String(path.get_concatenated_subnames())
		if shape not in FACE:
			continue
		var target := origin.get_node_or_null(NodePath(path.get_concatenated_names()))
		if target==null or not anim.track_is_enabled(i) or anim.track_get_key_count(i)==0:
			return "Broken shape track "+str(path)
		var key := str(target.get_path())+":"+shape
		if not face.has(key) or seen.has(key):
			return "Unexpected shape track "+key
		seen[key]=true
		var high := -INF
		var low := INF
		var peak_time := 0.0
		for j in anim.track_get_key_count(i):
			var value: float = anim.track_get_key_value(i,j)
			if not is_finite(value) or value < -EPS or value > 1+EPS:
				return "Invalid weight "+key
			if value>high:
				high=value
				peak_time=anim.track_get_key_time(i,j)
			low=minf(low,value)
		if clip!=IDLE:
			if high>EPS:
				return "Non-neutral base shape "+key
			totals.reset_tracks+=1
			continue
		if high-low<0.01:
			return "Inactive expression "+key
		player.play(clip)
		player.seek(peak_time,true)
		var weight: float = target.get_blend_shape_value(face[key][1])
		if not is_finite(weight) or absf(weight-high)>.001:
			return "AnimationPlayer did not drive "+key
		if shape=="Blink":
			if weight<.95 or low>EPS:
				return "Incomplete blink "+key
			report.blink_time=peak_time
			report.blink_peak=weight
			totals.blink_shapes+=1
		if (shape=="LookLeft" or shape=="LookRight") and weight>report.gaze_peak:
			report.gaze_peak=weight
			report.gaze_time=peak_time
		totals.idle_tracks+=1
	if seen.size()!=face.size():
		return "Expected %d facial tracks, found %d" % [face.size(),seen.size()]
	return ""


func _motion(player: AnimationPlayer, rig: Skeleton3D, meshes: Array, face: Dictionary, clip: String) -> String:
	var length := player.get_animation(clip).length
	var initial: Array[Transform3D]=[]
	var moved := false
	player.play(clip)
	for k in SAMPLES:
		player.seek(length*k/(SAMPLES-1.0),true)
		if clip!=IDLE and not _neutral(face):
			return "Facial weight left base during playback"
		for m: MeshInstance3D in meshes:
			if not m.global_transform.is_finite():
				return "Nonfinite mesh transform "+m.name
		for i in rig.get_bone_count():
			var pose := rig.get_bone_pose(i)
			if not pose.is_finite() or not rig.get_bone_global_pose(i).is_finite():
				return "Nonfinite bone pose "+rig.get_bone_name(i)
			if k==0:
				initial.append(pose)
			elif not moved and not pose.is_equal_approx(initial[i]):
				moved=true
		totals.poses+=1
	if not moved:
		return "Skeleton never moved"
	return ""
