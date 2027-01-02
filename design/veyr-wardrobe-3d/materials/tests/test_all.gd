extends SceneTree
const Library = preload("../library.gd")
var library := Library.new()
var checks := 0
var failures := 0
var imported := 0
var replaced := 0
var preserved := 0
var reviews := 0
var totals := {}
func check(ok: bool, message: String) -> bool:
	checks += 1
	if not ok:
		failures += 1
		printerr("FAIL ", message)
	return ok
func _initialize() -> void:
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
	call_deferred("run")
func import_scene(file: String) -> Node:
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if doc.append_from_file(file, state) != OK:
		return null
	return doc.generate_scene(state)
func run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.is_empty():
		quit(2)
		return
	var wardrobe := args[0]
	var folders := {"close": "rigged", "40m": "lod/40m", "120m": "lod/120m"}
	for tier in folders:
		var folder: String = wardrobe.path_join(folders[tier])
		totals[tier] = 0
		for file in DirAccess.get_files_at(folder):
			if file.get_extension() != "glb": continue
			var plate := file.get_basename()
			if args.size() > 1 and not plate in args.slice(1): continue
			var path := folder.path_join(file)
			var actor := import_scene(path)
			if not check(actor != null, tier + "/" + plate + " import"):
				continue
			root.add_child(actor)
			var result := library.bind(actor, plate, tier, FileAccess.get_sha256(path))
			if not check(not result.is_empty(), tier + "/" + plate + ": " + library.last_error):
				actor.free()
				continue
			imported += 1
			totals[tier] += 1
			replaced += int(result.replaced)
			preserved += int(result.preserved)
			reviews += int(result.review)
			check(library.set_kemi_flags(result, 2 | 4, .45, .2, .5, .15), "weather update")
			for mi in result.meshes:
				for i in mi.mesh.get_surface_count():
					var override: Material = mi.get_surface_override_material(i)
					if override != null:
						check(override is ShaderMaterial and override.shader == Library.SURFACE_SHADER, "%s/%s/%d shader" % [plate,mi.name,i])
				# Dummy rendering backend may not implement parameter readback; test actor values separately.
			check(result.weather.x == 1.0 and result.weather.y == 1.0 and absf(result.weather.z-.45)<.004, "kemi visual state")
			check(library.set_state(result, Vector4.ZERO, Vector2.ZERO), "reset")
			check(result.weather == Vector4.ZERO, "reset state")
			check(not library.set_state(result, Vector4(NAN,0,0,0), Vector2.ZERO), "reject NaN")
			actor.free()
	# Two actual instances, same physical materials, independent actor state; reject stale SHA transactionally.
	var file := wardrobe.path_join("rigged/111.glb")
	var a := import_scene(file)
	var b := import_scene(file)
	root.add_child(a)
	root.add_child(b)
	var sha := FileAccess.get_sha256(file)
	check(library.bind(a,"111","close","stale").is_empty(), "stale hash rejected")
	for mi in a.find_children("*","MeshInstance3D",true,false):
		for i in mi.mesh.get_surface_count():
			check(mi.get_surface_override_material(i)==null,"no mutation on reject")
	var ra := library.bind(a,"111","close",sha)
	var rb := library.bind(b,"111","close",sha)
	check(not ra.is_empty() and not rb.is_empty(),"two actor bind")
	if not ra.is_empty() and not rb.is_empty():
		for i in ra.meshes.size():
			var ma: MeshInstance3D = ra.meshes[i]
			var mb: MeshInstance3D = rb.meshes[i]
			for j in ma.mesh.get_surface_count():
				check(ma.get_surface_override_material(j)==mb.get_surface_override_material(j),"shared material identity")
		check(library.set_state(ra, Vector4(1,1,1,1),Vector2.ONE),"actor A")
		check(library.set_state(rb, Vector4.ZERO,Vector2.ZERO),"actor B")
		check(ra.weather != rb.weather and ra.wear != rb.wear,"isolated actor state")
	a.free(); b.free()
	print("MATERIAL_RESULT ",JSON.stringify({"models":imported,"tiers":totals,"replaced":replaced,"preserved":preserved,"review":reviews,"checks":checks,"failures":failures,"cache":library.cache_metrics()}))
	quit(1 if failures else 0)
