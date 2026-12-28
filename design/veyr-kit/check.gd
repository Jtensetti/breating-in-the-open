extends SceneTree
## Offline contract test. No import cache or Rust game required.
const People := preload("res://people/pose.gd")
const Fauna := preload("res://fauna/pose.gd")
var problems := 0
var triangles := 0
var sockets := 0
var moving := 0


func _initialize() -> void:
	call_deferred("_check")


func expect(ok: bool, path: String, detail: String) -> void:
	if ok:
		return
	problems += 1
	push_error(path + " · " + detail)


func transforms(parts: Array[Node]) -> Array[Transform3D]:
	var result: Array[Transform3D] = []
	for p: Node3D in parts:
		result.append(p.transform)
	return result


func check_model(entry: Dictionary) -> void:
	var path: String = "res://" + entry.path
	expect(FileAccess.get_sha256(path) == entry.sha256, path, "unexpected file version")
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if doc.append_from_file(path, state) != OK:
		expect(false, path, "GLTF read failed")
		return
	var model := doc.generate_scene(state) as Node3D
	if not model:
		expect(false, path, "missing scene")
		return
	root.add_child(model)
	var low := Vector3(INF, INF, INF)
	var high := -low
	var found: Array[String] = []
	var count := 0
	var parts := model.find_children("*", "Node3D", true, false)
	for node: Node3D in parts:
		if node.get_class() == "Node3D" and node.get_parent() != model:
			found.append(String(node.name))
		if not node is MeshInstance3D:
			continue
		var mesh: Mesh = node.mesh
		for i in mesh.get_surface_count():
			var data := mesh.surface_get_arrays(i)
			var points: PackedVector3Array = node.global_transform * data[Mesh.ARRAY_VERTEX]
			var colors: Variant = data[Mesh.ARRAY_COLOR]
			expect(colors != null and colors.size() == points.size(), path, "vertex colors")
			var n: int = data[Mesh.ARRAY_INDEX].size() if data[Mesh.ARRAY_INDEX] != null else points.size()
			expect(n > 0 and n % 3 == 0, path, "invalid triangle list")
			count += int(n / 3.0)
			for vertex in points:
				low = low.min(vertex)
				high = high.max(vertex)
	found.sort()
	expect(found == entry.sockets, path, "unexpected sockets " + str(found))
	expect(count > 0 and count == int(entry.triangles), path, "unexpected triangle count " + str(count))
	expect(low.is_finite() and high.is_finite() and absf(low.y) <= 0.002, path, "ground offset " + str(low.y))
	expect(high.x > low.x and high.y > low.y and high.z > low.z, path, "empty bounds")
	if not path.begins_with("res://props/"):
		var driver = People if path.begins_with("res://people/") else Fauna
		var rest := transforms(parts)
		driver.pose(model, 1.73)
		var sample := transforms(parts)
		expect(sample != rest, path, "static pose")
		driver.pose(model, 1.73)
		expect(transforms(parts) == sample, path, "pose drift")
		driver.pose(model, 0.0)
		var reset := transforms(parts)
		for i in reset.size():
			expect(reset[i].is_equal_approx(rest[i]), path, "rest pose " + String(parts[i].name))
		moving += 1
	triangles += count
	sockets += found.size()
	print("%s  %s tris  %s sockets  %s m" % [entry.name, count, found.size(), (high-low).snapped(Vector3.ONE * 0.001)])
	model.free()


func _check() -> void:
	var data: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://catalog.json"))
	if not data is Dictionary or not data.get("models") is Array:
		push_error("Missing or invalid catalog.json")
		quit(1)
		return
	var names := {}
	for entry in data.models:
		expect(not names.has(entry.path), entry.path, "duplicate entry")
		names[entry.path] = true
		check_model(entry)
	for group in ["people", "fauna", "props"]:
		for file in DirAccess.get_files_at("res://" + group):
			if file.ends_with(".glb"):
				expect(names.has(group + "/" + file), file, "missing catalog entry")
	expect(names.size() == 39 and moving == 27 and sockets == 90, "catalog", "incomplete kit")
	print("%d models · %d animated studies · %d sockets · %d triangles · %d errors" % [names.size(), moving, sockets, triangles, problems])
	quit(1 if problems else 0)
