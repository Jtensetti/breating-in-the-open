extends SceneTree
const Models := preload("res://models.gd")

func _init() -> void:
	run.call_deferred()

func run() -> void:
	var failed := false
	for m in [Models.pibble(), Models.gate()]:
		root.add_child(m)
		var total := 0
		var bounds := AABB()
		for n: MeshInstance3D in m.find_children("*","MeshInstance3D",true,false):
			var a := n.mesh.surface_get_arrays(0)
			var points: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
			var normals: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
			total += floori(points.size()/3.0)
			for i in points.size():
				var p := n.global_transform * points[i]
				bounds = bounds.expand(p)
				if not p.is_finite() or not normals[i].is_normalized():
					failed = true
				if n.name == "Coat" and p.z > 0.135 and normals[i].z < 0:
					failed = true
		print(m.name, " ", total, " triangles ", bounds)
		var height := 0.33 if m.name == "Pibble" else 9.0
		if total == 0 or abs(bounds.size.y - height) > 0.001: failed = true
		var gltf := GLTFDocument.new()
		var path := "res://" + str(m.name) + ".glb"
		if "--export-models" in OS.get_cmdline_user_args():
			var state := GLTFState.new()
			if gltf.append_from_scene(m, state) != OK or gltf.write_to_filesystem(state, path) != OK:
				failed = true
		var imported := GLTFState.new()
		if gltf.append_from_file(path, imported) != OK or imported.get_meshes().is_empty():
			failed = true
		else:
			var scene := gltf.generate_scene(imported)
			if scene == null:
				failed = true
			else:
				root.add_child(scene)
				var triangles := 0
				var box := AABB()
				for n: MeshInstance3D in scene.find_children("*","MeshInstance3D",true,false):
					var faces := n.mesh.get_faces()
					triangles += floori(faces.size() / 3.0)
					for v in faces: box = box.expand(n.global_transform * v)
				print(path, " ", triangles, " triangles ", box)
				if triangles != total or box.position.distance_to(bounds.position) > 0.001 or box.end.distance_to(bounds.end) > 0.001:
					failed = true
				scene.free()
		m.free()
	quit(1 if failed else 0)
