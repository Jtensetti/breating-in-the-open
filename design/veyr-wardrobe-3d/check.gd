extends SceneTree
## Standalone GLB smoke test. No Godot project or editor imports required.
## godot --headless --script "$PWD/studio/check.gd" -- "$PWD/studio"

# Heights in the catalogue are rounded to the nearest 0.0001 metre.
const TOLERANCE := 0.0001
var failures := 0


func _initialize() -> void:
    var args := OS.get_cmdline_user_args()
    if args.size() < 1:
        printerr("Usage: godot --headless --script check.gd -- /absolute/path/to/studio")
        quit(2)
        return
    var folder := args[0]
    var catalog := FileAccess.open(folder.path_join("catalog.json"), FileAccess.READ)
    if catalog == null:
        printerr("Cannot open catalog.json in ", folder, " (", error_string(FileAccess.get_open_error()), ")")
        quit(2)
        return
    var records = JSON.parse_string(catalog.get_as_text())
    catalog.close()
    if not records is Array or records.is_empty():
        printerr("catalog.json must be a non-empty array of model records")
        quit(2)
        return
    # Headless scripts can otherwise receive editor-only ImporterMeshInstance3D nodes.
    if args.size() > 1:
        var subset: Array = []
        for record in records:
            if record is Dictionary and record.get("code") in args.slice(1):
                subset.append(record)
        if subset.size() != args.size()-1:
            printerr("Missing or repeated plate in selection")
            quit(2)
            return
        records = subset
    var converter := GLTFDocumentExtensionConvertImporterMesh.new()
    GLTFDocument.register_gltf_document_extension(converter)
    # Let the rendering server initialise before importing packed RGBA maps.
    await process_frame
    var seen := {}
    for entry in records:
        if not entry is Dictionary or not _valid_entry(entry):
            _fail("catalog.json", "Invalid model record %s" % str(entry))
            continue
        var code := str(entry.code)
        if seen.has(code):
            _fail(code, "Duplicate catalogue code")
            continue
        seen[code] = true
        _check_model(folder.path_join("glb").path_join(code + ".glb"), entry)
    GLTFDocument.unregister_gltf_document_extension(converter)
    print("Checked %d catalogue entries. Failures: %d" % [records.size(), failures])
    quit(1 if failures else 0)


func _valid_entry(entry: Dictionary) -> bool:
    if not entry.has_all(["code", "title", "sections", "triangles", "height_m", "materials"]):
        return false
    if not entry.code is String or not entry.code.is_valid_filename() or entry.code.is_empty():
        return false
    if not entry.title is String or entry.title.is_empty():
        return false
    if not entry.sections is Array or entry.sections.is_empty():
        return false
    for part in entry.sections:
        if not part is String or part.is_empty():
            return false
    for key in ["triangles", "height_m", "materials"]:
        if typeof(entry[key]) not in [TYPE_FLOAT, TYPE_INT] or entry[key] <= 0:
            return false
    return true


func _fail(code: String, message: String) -> void:
    failures += 1
    printerr("FAIL ", code, "  ", message)


func _check_model(path: String, entry: Dictionary) -> void:
    var code := str(entry.code)
    var initial_failures := failures
    var document := GLTFDocument.new()
    var state := GLTFState.new()
    # Keep packed membrane maps in memory, including in read-only exports.
    state.handle_binary_image = GLTFState.HANDLE_BINARY_EMBED_AS_UNCOMPRESSED
    var error := document.append_from_file(path, state)
    if error != OK:
        _fail(code, "Cannot load %s (%s)" % [path, error_string(error)])
        return
    var scene := document.generate_scene(state)
    if scene == null:
        _fail(code, "GLTFDocument could not generate a scene")
        return
    if not state.get_animations().is_empty() or not state.json.get("animations", []).is_empty():
        _fail(code, "Expected a static model without animations")
    var expected_assignments := 0
    for source_mesh in state.json.get("meshes", []):
        for primitive in source_mesh.get("primitives", []):
            if primitive.has("material"):
                expected_assignments += 1
            else:
                _fail(code, "Missing source material assignment")
    var stats := {
        "parts": PackedStringArray(), "materials": {}, "assignments": 0,
        "triangles": 0, "min_y": INF, "max_y": -INF
    }
    _inspect(scene, Transform3D.IDENTITY, code, stats)
    scene.free()
    var expected := PackedStringArray(entry.sections)
    expected.sort()
    stats.parts.sort()
    if stats.parts != expected:
        _fail(code, "MeshInstance3D sections differ. Found %s, expected %s" % [stats.parts, expected])
    if stats.assignments != expected_assignments:
        _fail(code, "Found %d material assignments, expected %d" % [stats.assignments, expected_assignments])
    if stats.materials.size() != entry.materials:
        _fail(code, "Found %d assigned materials, expected %d" % [stats.materials.size(), entry.materials])
    if stats.triangles != entry.triangles:
        _fail(code, "Found %d triangles, expected %d" % [stats.triangles, entry.triangles])
    var height := float(stats.max_y - stats.min_y)
    if not is_finite(height) or absf(height - float(entry.height_m)) > TOLERANCE:
        _fail(code, "Height %.6f m, expected %.6f m" % [height, entry.height_m])
    if absf(stats.min_y) > TOLERANCE:
        _fail(code, "Lowest vertex at Y = %.6f m, expected 0 m" % stats.min_y)
    print("%s %s  %d meshes  %d assignments  %d materials  %d triangles  Ymin %.6f m  H %.6f m" % [
        "PASS" if failures == initial_failures else "FAIL", code, stats.parts.size(),
        stats.assignments, stats.materials.size(), stats.triangles, stats.min_y, height])


func _inspect(node: Node, parent_transform: Transform3D, code: String, stats: Dictionary) -> void:
    # Accumulate transforms explicitly so the scene never needs to enter the tree.
    var world := parent_transform
    if node is Node3D:
        world = parent_transform * node.transform
    if node is AnimationPlayer and not node.get_animation_list().is_empty():
        _fail(code, "AnimationPlayer contains animation tracks")
    if node is MeshInstance3D:
        stats.parts.append(str(node.name))
        var mesh: Mesh = node.mesh
        if mesh == null or mesh.get_surface_count() == 0:
            _fail(code, "Empty mesh on %s" % node.name)
        else:
            for i in mesh.get_surface_count():
                var material: Material = node.get_active_material(i)
                if material == null:
                    _fail(code, "Missing material on %s, surface %d" % [node.name, i])
                else:
                    stats.assignments += 1
                    stats.materials[material.get_instance_id()] = true
                var arrays := mesh.surface_get_arrays(i)
                var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
                var indices = arrays[Mesh.ARRAY_INDEX]
                var count := vertices.size() if indices == null else int(indices.size())
                if mesh.surface_get_primitive_type(i) != Mesh.PRIMITIVE_TRIANGLES or count == 0 or count % 3 != 0:
                    _fail(code, "Invalid triangle surface on %s, surface %d" % [node.name, i])
                    continue
                stats.triangles += count / 3
                var low := float(stats.min_y)
                var high := float(stats.max_y)
                for vertex in world * vertices:
                    low = minf(low, vertex.y)
                    high = maxf(high, vertex.y)
                stats.min_y = low
                stats.max_y = high
    for child in node.get_children():
        _inspect(child, world, code, stats)
