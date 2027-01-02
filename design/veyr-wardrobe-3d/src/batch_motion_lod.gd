extends "preview_motion_lod.gd"
## Render one numbered cast, or check all 27 casts headlessly.
## The inherited scene, hysteresis, lights, camera and benchmark are unchanged.
const CASTS := 9
var groups := []
var assignment := {}
var pool := {}

func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() < 4 or args[2] not in ["--smoke", "--benchmark"]:
		printerr("Usage: batch_motion_lod.gd -- wardrobe-root motion-root --smoke report.json | --benchmark report.json index")
		quit(2)
		return
	var smoke := args[2] == "--smoke"
	if FileAccess.file_exists(args[3]) or (not smoke and (args.size() != 5 or not args[4].is_valid_int() or int(args[4]) not in range(27))):
		printerr("Use a fresh output file and a benchmark index from 0 to 26.")
		quit(2)
		return
	if not smoke and DisplayServer.get_name() == "headless":
		printerr("A rendered display is required for measurement.")
		quit(3)
		return
	wardrobe = args[0]
	motion = args[1]
	var file := motion.path_join("build.json")
	var records = JSON.parse_string(FileAccess.get_file_as_string(file))
	if not records is Dictionary or records.size() != 213:
		printerr("Expected the complete 213-entry motion manifest.")
		quit(2)
		return
	manifest = records
	var ids := manifest.keys()
	ids.sort_custom(func(a,b):
		var x: String = manifest[a].direction.people
		var y: String = manifest[b].direction.people
		return a < b if x == y else x < y)
	for i in CASTS:
		groups.append([])
	for i in ids.size():
		groups[i % CASTS].append(ids[i])
	# 213 actors fill 8 full groups plus 21 slots. Spread the shortfall over
	# three groups, then repeat one distinct guest per short group.
	for i in CASTS:
		if groups[i].size() == 23:
			groups[i].append(groups[i-6][i])
	if not smoke:
		Engine.max_fps = 0
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
	await process_frame
	stage()
	var coverage := {}
	var rounds := []
	for index in range(27) if smoke else [int(args[4])]:
		if index % 3 == 0:
			for a in pool.values():
				a.free()
			pool.clear()
		roster.clear()
		sources.clear()
		assignment.clear()
		var cast: Array = groups[floori(index / 3.0)]
		for row in 3:
			for col in 8:
				var slot := "%d%d1" % [col+1,row+1]
				assignment[slot] = cast[((row+index)%3)*8+col]
		if not populate() or roster.size()!=24 or pool.size()!=24:
			printerr("Failed to populate cast ", index)
			quit(1)
			return
		for i in 3:
			await process_frame
		var round_ids := []
		for row in roster:
			var id: String = assignment[row.id]
			row.id = id
			var a: Actor = pool[id]
			if id in round_ids or a.active != row.tier or absf(row.distance_m-DISTANCES[row.tier]) > 0.001 or not camera.is_position_in_frustum(Vector3(row.x,1,row.z)):
				printerr("Placement mismatch ", id)
				quit(1)
				return
			if a.player.current_animation != row.clip or not a.player.is_playing() or row.active_surfaces <= 0:
				printerr("Playback or geometry mismatch ", id)
				quit(1)
				return
			for tier in 3:
				for part: MeshInstance3D in a.meshes[tier]:
					if part.is_visible_in_tree() != (tier == row.tier):
						printerr("Wrong visible tier ", id)
						quit(1)
						return
			if id not in coverage:
				coverage[id] = {"sha256":a.file_sha256, "at_distance":[0,0,0]}
			coverage[id].at_distance[row.tier] += 1
			round_ids.append(id)
		if not smoke:
			root.title = "Veyr · Crowd %d / 27" % (index+1)
			await measure(args[3])
			return
		rounds.append(round_ids)
		if index%3 == 2:
			print("Smoke group ",floori(index / 3.0)+1,"/9 · ",coverage.size()," unique actors")
	for id in ids:
		if not coverage.has(id) or coverage[id].at_distance.min() < 1:
			printerr("Missing tier for ", id)
			quit(1)
			return
	var out := FileAccess.open(args[3],FileAccess.WRITE)
	if not out:
		quit(2)
		return
	out.store_string(JSON.stringify({"engine":Engine.get_version_info().string,"mode":"scene smoke only",
		"manifest_sha256":FileAccess.get_sha256(file),"casts":rounds,"slots_m":[10,40,120],
		"actors":coverage,"placements":rounds.size()*24,"distinct_actor_tiers":coverage.size()*3},"	")+"\n")
	out.flush()
	var ok := out.get_error()==OK
	out.close()
	print("Checked 27 casts. No graphics measurements.")
	quit(0 if ok else 2)

func create_actor(slot: String) -> Actor:
	var id: String = assignment[slot]
	if not pool.has(id):
		pool[id] = super.create_actor(id)
	return pool[id]
