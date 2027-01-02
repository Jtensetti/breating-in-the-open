extends SceneTree
## Exercise the same shared material library as approved assets in an isolated root.
var checks := 0
var errors := []
var code := ""
var rows := {}
var totals := {"actors":0,"bound":0,"retained":0,"mapped":0,"families":{}}

func check(condition: bool, why: String) -> bool:
	checks += 1
	if not condition:
		errors.append(code + " " + why)
		printerr(errors.back())
	return condition

func _initialize() -> void:
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
	call_deferred("run")

func run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 1 or not args[0].is_absolute_path():
		quit(2)
		return
	var out := args[0]
	var library = load(out.path_join("materials/library.gd")).new(out.path_join("materials"))
	var build: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(out.path_join("build.json")))
	for id in build.actors:
		code = id
		var path := out.path_join("rigged/" + code + ".glb")
		var sha := FileAccess.get_sha256(path)
		var d := GLTFDocument.new()
		var s := GLTFState.new()
		if not check(sha == build.actors[id].output_sha256 and d.append_from_file(path, s) == OK, "source or import"):
			continue
		var actor := d.generate_scene(s)
		if not check(actor != null, "scene"):
			continue
		root.add_child(actor)
		verify(actor, library, sha, build.actors[id])
		actor.free()
	check(rows.size() == 42 and totals.bound == 159, "coverage")
	var report := {"engine":Engine.get_version_info().string, "checks":checks, "errors":errors,
		"models":rows, "counts":totals, "cache":library.cache_metrics()}
	var f := FileAccess.open(out.path_join("bindings.json"),FileAccess.WRITE)
	f.store_string(JSON.stringify(report, "  ") + "\n")
	f.close()
	print("Material checks ", checks, ", failures ", errors.size(), ", ", JSON.stringify(totals))
	quit(0 if errors.is_empty() else 1)

func verify(actor: Node, library, sha: String, record: Dictionary) -> void:
	var meshes := actor.find_children("*", "MeshInstance3D", true, false)
	check(library.bind(actor,code,"close",record.motion_sha256).is_empty(), "accepted unpartitioned GLB")
	for mesh in meshes:
		for slot in mesh.mesh.get_surface_count():
			check(mesh.get_surface_override_material(slot) == null, "mutation after stale input")
	var state: Dictionary = library.bind(actor,code,"close",sha)
	if not check(not state.is_empty(), library.last_error):
		return
	var roster: Dictionary = library.roster(code, "close")
	var result := {"bound":0,"retained":0,"mapped":0,"families":{}}
	for mesh in meshes:
		var name := String(mesh.name)
		for slot in mesh.mesh.get_surface_count():
			var override: Material = mesh.get_surface_override_material(slot)
			var row: Array = roster.meshes[name][slot]
			if not record.sections.has(name) or not record.sections[name].slots.has(float(slot)):
				check(override == null, "other painted surface changed")
				result.retained += 1
				continue
			if not check(override is ShaderMaterial and override.shader == library.SURFACE_SHADER, "wrong surface program"):
				continue
			result.bound += 1
			var family := String(row[1])
			var p: Dictionary = library.response_profile(family)
			var mat := override as ShaderMaterial
			var src: StandardMaterial3D = mesh.mesh.surface_get_material(slot)
			check(row[3] == "source-reviewed" and not p.is_empty(), "unknown source profile")
			check(is_equal_approx(src.roughness, p.roughness) and is_equal_approx(src.metallic, p.metallic), "packed material")
			check(is_equal_approx(mat.get_shader_parameter("base_roughness"),p.roughness), "bound roughness")
			check(is_equal_approx(mat.get_shader_parameter("base_metallic"),p.metallic), "bound metallic")
			check(mat.get_shader_parameter("reaction_a").is_equal_approx(Vector4(p.absorbency,p.water_film,p.frost_affinity,p.char_affinity)), "reaction profile")
			if int(row[2]) > 0:
				check(mat.get_shader_parameter("microstructure") != null and mat.get_shader_parameter("detail_tier") == 0, "detail map")
				result.mapped += 1
			result.families[family] = result.families.get(family,0)+1
			totals.families[family] = totals.families.get(family,0)+1
	check(result.bound == state.replaced and result.retained == state.preserved, "surface counts")
	for family in record.families:
		check(result.families.get(family,0) == int(record.families[family]), "family count")
	for flags in [0,2,6,4,0]:
		check(library.set_kemi_flags(state,flags,0.2,0.1,0.3,0.4), "weather update")
		check(state.weather.x == float(bool(flags & 2)) and state.weather.y == float(bool(flags & 4)), "wet and frozen state")
	check(not library.set_state(state,Vector4(NAN,0,0,0),Vector2.ZERO), "accepted NaN")
	totals.actors += 1
	for key in ["bound","retained","mapped"]:
		totals[key] += result[key]
	rows[code] = result
