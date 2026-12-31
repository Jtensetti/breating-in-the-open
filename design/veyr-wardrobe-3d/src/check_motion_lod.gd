extends SceneTree
## Run from the design/veyr-wardrobe-3d directory:
## godot --headless --script "$PWD/src/check_motion_lod.gd" -- "$PWD" "$PWD/portrait/motion" /tmp/check [IDs ...]
## With no ID filter, test every motion manifest entry. Missing pairs fail.
## Reports live outside lod/evidence so the separate five-clip preview tests
## and their acceptance records remain reproducible.

const Actor = preload("motion_lod_actor.gd")
const D := [10, 41, 42, 37, 36, 44, 123, 124, 115, 114, 39, 10, 125, 10]
const EXPECT := [0, 0, 1, 1, 0, 1, 1, 2, 2, 1, 1, 0, 2, 0]
const ACTIVE := ["idle-loop", "walk-loop", "run-loop", "turn", "greeting"]
const EPS := 0.00001
var current: Dictionary

func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() < 3 or DirAccess.make_dir_recursive_absolute(args[2]) != OK:
		printerr("Usage: check_motion_lod.gd -- wardrobe-root motion-root output-root [IDs...]")
		quit(2)
		return
	var manifest := args[1].path_join("build.json")
	var entries = JSON.parse_string(FileAccess.get_file_as_string(manifest))
	if not entries is Dictionary or entries.is_empty():
		printerr("Expected nonempty build.json")
		quit(2)
		return
	var ids: Array = entries.keys() if args.size() == 3 else Array(args.slice(3))
	var report := {"version":Engine.get_version_info().string, "manifest_sha256":FileAccess.get_sha256(manifest),
		"distances_m":D, "expected_tiers":EXPECT, "actors":{}, "clips":0, "switches":0, "failed":[]}
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
	await process_frame
	for id: String in ids:
		if not id in entries or id.get_file() != id or id in report.actors:
			printerr("Unknown or duplicate ID: ", id)
			quit(2)
			return
		var model := Actor.new()
		root.add_child(model)
		current = {"id":id, "errors":[], "clips":{}, "switches":0, "max_time_error_s":0.0, "max_pose_jump":0.0}
		var err := model.load_plate(args[0], args[1], id, entries[id])
		current.sha256 = model.file_sha256
		if err:
			current.errors.append(err)
		else:
			probe(model)
		model.free()
		current.passed = current.errors.is_empty() and current.clips.size() == 6 and current.switches == 48
		if not current.passed:
			report.failed.append(id)
			printerr(id, " ", current.errors)
		report.clips += current.clips.size()
		report.switches += current.switches
		report.actors[id] = current
		if not write_file(args[2].path_join(id + "-switch.json"), current):
			quit(2)
			return
		if report.actors.size() % 10 == 0:
			print("Retained motion: ", report.actors.size(), "/", ids.size(), " failed=", report.failed.size())
			await process_frame
	report.passed = report.failed.is_empty() and report.actors.size() == ids.size()
	if not write_file(args[2].path_join("motion-lod.json"), report):
		quit(2)
		return
	print("Retained motion: ", report.actors.size(), " actors, ", report.clips, " clips, ",
		report.switches, " switches, failed=", report.failed)
	quit(0 if report.passed else 1)

func write_file(path: String, data: Dictionary) -> bool:
	var out := FileAccess.open(path, FileAccess.WRITE)
	if not out:
		printerr("Failed to open ", path)
		return false
	out.store_string(JSON.stringify(data, "\t") + "\n")
	out.flush()
	var ok := out.get_error() == OK
	out.close()
	return ok

func fail(reason: String) -> void:
	if reason not in current.errors:
		current.errors.append(reason)

# Keep a representative vertex for each weighted joint of each surface.
# Uniform samples miss local actions like 721's independent ear rotations.
# Prefer vertices with both a strong weight and a long lever arm.
func samples(meshes: Array) -> Array:
	var result := []
	for mesh: MeshInstance3D in meshes:
		for surface in mesh.mesh.get_surface_count():
			var a := mesh.mesh.surface_get_arrays(surface)
			var vertices: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
			var bones: PackedInt32Array = a[Mesh.ARRAY_BONES]
			var weights: PackedFloat32Array = a[Mesh.ARRAY_WEIGHTS]
			if vertices.is_empty() or bones.size() != weights.size() or bones.size() not in [4*vertices.size(), 8*vertices.size()]:
				fail("Invalid skin arrays")
				continue
			var stride := 8 if bones.size() == 8*vertices.size() else 4
			var best := {}
			var score := {}
			for j in weights.size():
				var weight := weights[j]
				if weight == 0:
					continue
				var k := bones[j]
				if k < 0 or k >= mesh.skin.get_bind_count() or not is_finite(weight) or weight < 0:
					fail("Invalid vertex influence")
					continue
				var index := j >> (3 if stride == 8 else 2)
				var leverage := weight * (0.001 + (mesh.skin.get_bind_pose(k) * vertices[index]).length())
				if leverage > score.get(k, 0.0):
					score[k] = leverage
					best[k] = index
			if best.is_empty():
				fail("Unweighted mesh surface")
			for i in best.values():
				var vertex := []
				var total := 0.0
				for j in range(i*stride, (i+1)*stride):
					var weight := weights[j]
					if weight <= 0:
						continue
					var k := bones[j]
					if k < 0 or k >= mesh.skin.get_bind_count():
						fail("Invalid bind index")
						continue
					total += weight
					vertex.append([mesh.skin.get_bind_bone(k), mesh.skin.get_bind_pose(k) * vertices[i], weight])
				if absf(total - 1.0) > 0.001:
					fail("Invalid sampled weight sum")
				result.append(vertex)
	if result.is_empty():
		fail("No vertices")
	return result

func positions(rig: Skeleton3D, points: Array) -> PackedVector3Array:
	var out := PackedVector3Array()
	for vertex in points:
		var point := Vector3.ZERO
		for influence in vertex:
			point += (rig.get_bone_global_pose(influence[0]) * influence[1]) * influence[2]
		if not point.is_finite():
			fail("Non-finite deformed vertex")
		out.append(point)
	return out

func probe(model: Actor) -> void:
	var rig := model.rig
	var player := model.player
	if model.find_children("*", "Skeleton3D", true, false).size() != 1 or model.find_children("*", "AnimationPlayer", true, false).size() != 1:
		fail("Expected one retained skeleton and player")
		return
	player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	rig.modifier_callback_mode_process = Skeleton3D.MODIFIER_CALLBACK_MODE_PROCESS_MANUAL
	current.bones = rig.get_bone_count()
	current.remapped_binds = model.mapped_binds
	current.max_bind_offset_mm = model.max_bind_offset_m * 1000.0
	current.max_bind_basis_error = model.max_bind_basis_error
	current.mesh_counts = []
	current.vertex_samples = []
	var points := []
	for tier in 3:
		points.append(samples(model.meshes[tier]))
		current.mesh_counts.append(model.meshes[tier].size())
		current.vertex_samples.append(points[tier].size())
		for mesh: MeshInstance3D in model.meshes[tier]:
			if mesh.get_node_or_null(mesh.skeleton) != rig:
				fail("Mesh on another skeleton")
	if not current.errors.is_empty():
		return
	for label: String in ACTIVE + [model.action]:
		if not player.has_animation(label):
			fail("Missing " + label)
			continue
		var animation := player.get_animation(label)
		var loop := label.ends_with("-loop")
		if animation.length <= 0.0 or loop and animation.loop_mode != Animation.LOOP_LINEAR:
			fail("Invalid duration or loop on " + label)
			continue
		player.stop()
		rig.reset_bone_poses()
		player.play(label)
		player.advance(0)
		var baseline := []
		var peak := [0.0, 0.0, 0.0]
		for tier in 3:
			baseline.append(positions(rig, points[tier]))
		var dt := animation.length / (11.5 if loop else 15.0)
		for step in D.size():
			player.advance(dt)
			var expected := (step + 1) * dt
			if loop:
				expected = fposmod(expected, animation.length)
			var before_time := player.current_animation_position
			var before := []
			for bone in current.bones:
				before.append(rig.get_bone_global_pose(bone))
			var prev := model.active
			model.update_distance(D[step])
			var now := model.active
			if model.player != player or model.rig != rig or not player.is_playing() or player.current_animation != label:
				fail("Lost live player or rig during " + label)
			var error := maxf(absf(before_time - expected), absf(player.current_animation_position - before_time))
			current.max_time_error_s = maxf(error, current.max_time_error_s)
			if error > EPS:
				fail("Phase mismatch on " + label)
			if now != EXPECT[step]:
				fail("Unexpected tier at step " + str(step))
			for tier in 3:
				for mesh: MeshInstance3D in model.meshes[tier]:
					if mesh.is_visible_in_tree() != (tier == now):
						fail("Tier visibility mismatch")
			if now != prev:
				current.switches += 1
				for bone in current.bones:
					var pose := rig.get_bone_global_pose(bone)
					var jump := pose.origin.distance_to(before[bone].origin)
					for axis in 3:
						jump = maxf(jump, pose.basis[axis].distance_to(before[bone].basis[axis]))
					current.max_pose_jump = maxf(jump, current.max_pose_jump)
					if not pose.is_finite() or jump > EPS:
						fail("Pose changed during " + label + " switch")
			var values := positions(rig, points[now])
			for i in values.size():
				peak[now] = maxf(peak[now], 1000.0 * values[i].distance_to(baseline[now][i]))
		if peak.min() < 0.01:
			fail("Static sampled mesh during " + label)
		current.clips[label] = {"length_s":animation.length,"peak_skin_travel_mm":peak}
