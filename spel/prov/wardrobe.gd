extends Node3D
## Every wardrobe character the client can dress somebody in: its mesh, joints,
## weights, colours, clips and distant copy. With a window, `sheet=<folder>`
## also saves pictures of all of them in every clip, and crossing a slope
## while they look aside.

const FOLDER := "res://residents/"
const CLIPS := ["idle", "walk", "craft", "sit", "talk", "turn", "eat", "carry"]
var ids := PackedStringArray()
var index: Array
var found: Array[PackedStringArray] = []
# Read on the main thread. A worker that loads would wait for this one for ever.
var models: Array[ResidentModel] = []
var surfaces := []

func _ready() -> void:
	index = JSON.parse_string(FileAccess.get_file_as_string(FOLDER + "index.json"))
	for m: Array in index: ids.append(m[0])
	for a in OS.get_cmdline_user_args():
		if a.begins_with("stairs="):
			await _stairs(a.trim_prefix("stairs="))
			get_tree().quit()
			return
		if a.begins_with("sheet="):
			await _sheets(a.trim_prefix("sheet="))
			get_tree().quit()
			return
	found.resize(ids.size())
	var kinds := {}
	for m: Array in index: kinds[Vector3i(m[1], m[2], m[4])] = true
	for id in ids:
		var m: ResidentModel = load(FOLDER + id + ".res")
		models.append(m)
		if m:
			m.face = index[models.size() - 1].slice(5)
			m.texture()   # also lets the arms hang
		surfaces.append([m.near.surface_get_arrays(0), m.far.surface_get_arrays(0)] if m else [])
	WorkerThreadPool.wait_for_group_task_completion(WorkerThreadPool.add_group_task(_inspect, ids.size()))
	var failures := 0
	if ids.size() != 213 or kinds.size() != 4 * 3 * 8:
		failures += 1
		printerr("FAIL %d characters in %d kinds" % [ids.size(), kinds.size()])
	for faults in found:
		for fault in faults:
			failures += 1
			printerr("FAIL ", fault)
	# The shader finds scars, beards and grey hair by these. V108 wears a sealed hood.
	var haired := 0
	for m: Array in index:
		if m.size() != 10 or m[0] != "V108" and (m[6] < 0.05 or m[6] > 0.45 or m[7] == "000000"):
			failures += 1
			printerr("FAIL %s has no face in index.json" % m[0])
		elif m[8] != "": haired += 1
	if haired < 80:
		failures += 1
		printerr("FAIL only %d characters have hair to dye" % haired)
	print("WARDROBE %s · %d characters · %d failures" % ["DONE" if failures == 0 else "FAILED", ids.size(), failures])
	get_tree().quit(mini(failures, 1))

func _inspect(i: int) -> void:
	var bad := PackedStringArray()
	var m := models[i]
	var say := func(text: String) -> void: bad.append(ids[i] + " " + text)
	if m == null:
		found[i] = PackedStringArray([ids[i] + " cannot be read"])
		return
	if m.region != index[i][1] or m.body != index[i][2]: say.call("is listed as somebody else")
	var tall := Vector2(0.75, 1.65) if m.body == 2 else Vector2(1.0 if m.people == "Knytlings" else 1.35, 2.6)
	if m.height < tall.x or m.height > tall.y: say.call("stands %.2f m" % m.height)
	var count := m.bones.get_width() / 3
	# Thigh, shin and foot twice, neck and head: each is there and leads its own part.
	for part in 8:
		if m.joints.size() != 8 or roundi(m.bones.get_pixel(m.joints[part] * 3, m.bones.get_height() - 1).r) != part + 1: say.call("lacks part %d of legs and neck" % part)
	var tris := []
	var cloth := []
	for a: Array in surfaces[i]:
		var at: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		var joints: PackedByteArray = a[Mesh.ARRAY_CUSTOM0]
		var weights: PackedByteArray = a[Mesh.ARRAY_CUSTOM1]
		var tri: PackedInt32Array = a[Mesh.ARRAY_INDEX]
		tris.append(tri.size() / 3)
		var hues := {}
		var dyed := 0.0
		for c: Color in a[Mesh.ARRAY_COLOR]:
			hues[c.to_rgba32() & 0xf0f0f000] = true
			if c.a > 0.497: dyed += 1.0
		if hues.size() < 4: say.call("has only %d colours" % hues.size())
		# Heads wear no cloth and come from a finer model, so they do not count.
		var body := 0
		for v in at.size():
			var sum := 0
			var lead := 0
			for k in 4:
				sum += weights[v * 4 + k]
				if weights[v * 4 + k] > weights[v * 4 + lead]: lead = k
				if weights[v * 4 + k] > 0 and joints[v * 4 + k] >= count: say.call("follows a missing joint"); break
			if sum != 255: say.call("has weights that add up to %d" % sum); break
			if joints[v * 4 + lead] != m.joints[7]: body += 1
		cloth.append(dyed / maxi(body, 1))
		if tris.size() == 2: continue
		# Every fifth triangle, spread over the whole body, is enough to find a
		# torn sleeve or a foot in the floor.
		var edges := PackedInt32Array()
		var used := {}
		for t in range(0, tri.size(), 15):
			for e in 3: used[tri[t + e]] = true
			for e in 3:
				var p := tri[t + e]
				var q := tri[t + (e + 1) % 3]
				if at[p].distance_to(at[q]) > 0.012: edges.append_array([p, q])
		for clip: String in CLIPS:
			var span: Vector3 = m.get(clip)
			var worst := 0.0
			var low := INF
			var high := -INF
			for f in ([0, 4, 8, 12] if clip != "sit" else [0]):
				var pose := _posed(m, at, joints, weights, int(span.x) + f * int(span.y) / 16, used)
				var lowest := INF
				for v: int in used:
					lowest = minf(lowest, pose[v].y)
					high = maxf(high, pose[v].y)
				low = minf(low, lowest)
				# How far the body rises or sinks at any moment.
				# Some trades hop. Nobody sinks.
				if clip in ["idle", "talk"] and absf(lowest) > 0.04 or clip in ["walk", "carry", "craft", "turn"] and (lowest < -0.09 or lowest > (0.6 if clip == "craft" else 0.09)): say.call("%s has its feet at %.2f m" % [clip, lowest]); break
				var stretch := PackedFloat32Array()
				for e in range(0, edges.size(), 2):
					stretch.append(pose[edges[e]].distance_to(pose[edges[e + 1]]) / at[edges[e]].distance_to(at[edges[e + 1]]))
				stretch.sort()
				worst = maxf(worst, stretch[int(stretch.size() * 0.995)])
			if not is_finite(high): say.call(clip + " has a broken pose")
			# A swirling skirt reaches four times its length without a tear in sight.
			if worst > 6.0: say.call("%s stretches cloth %.1f times" % [clip, worst])
			# The shader lays trains and long cloaks on the floor. V416 has the
			# longest, 0.49 m. Anything beyond that is a broken pose.
			if clip in ["sit", "eat"] and low < -0.5: say.call("sits %.2f m through the floor" % -low)
	# V108 wears one sealed suit whose colours all reach its hood and gloves.
	if minf(cloth[0], cloth[1]) < 0.05 and m.id != "V108": say.call("has no cloth marked for dye")
	if tris[1] >= tris[0]: say.call("is no lighter from afar")
	var near := m.near.get_aabb()
	var far := m.far.get_aabb()
	if near.position.distance_to(far.position) > 0.12 or near.end.distance_to(far.end) > 0.12: say.call("changes outline with distance")
	found[i] = bad

func _posed(m: ResidentModel, at: PackedVector3Array, joints: PackedByteArray, weights: PackedByteArray, row: int, used: Dictionary) -> PackedVector3Array:
	var bones: Array[Transform3D] = []
	for j in m.bones.get_width() / 3:
		var x := m.bones.get_pixel(j * 3, row)
		var y := m.bones.get_pixel(j * 3 + 1, row)
		var z := m.bones.get_pixel(j * 3 + 2, row)
		bones.append(Transform3D(Vector3(x.r, y.r, z.r), Vector3(x.g, y.g, z.g), Vector3(x.b, y.b, z.b), Vector3(x.a, y.a, z.a)))
	var out := PackedVector3Array()
	out.resize(at.size())
	for v: int in used:
		var p := Vector3.ZERO
		for k in 4:
			var w := weights[v * 4 + k]
			if w > 0: p += bones[joints[v * 4 + k]] * at[v] * (w / 255.0)
		out[v] = p
	return out

func _sheets(folder: String) -> void:
	_studio()
	var camera := Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = 7.6
	camera.position = Vector3(0, 0, 12)
	add_child(camera)
	for page in ceili(ids.size() / 27.0):
		var figures: Array[ResidentFigure] = []
		var labels: Array[Label3D] = []
		for i in range(page * 27, mini(ids.size(), page * 27 + 27)):
			var m: ResidentModel = load(FOLDER + ids[i] + ".res")
			m.face = index[i].slice(5)
			var figure := ResidentFigure.new()
			add_child(figure)
			figure.dress(m, m.texture(), 0.0)
			figure.position = Vector3((i % 9 - 4) * 1.48, 1.35 - (i / 9 % 3) * 2.5, 0)
			figures.append(figure)
			var label := Label3D.new()
			label.text = ids[i]
			label.font_size = 28
			label.position = figure.position + Vector3(0, -0.14, 0.5)
			add_child(label)
			labels.append(label)
		for shot in CLIPS.size() + 1:
			var clip: int = shot if shot < CLIPS.size() else ResidentFigure.Clip.WALK
			for figure in figures:
				figure.rotation.y = 0.5 if clip not in [ResidentFigure.Clip.WALK, ResidentFigure.Clip.CARRY] else 1.2
				if shot == CLIPS.size():
					figure.material_override.set_shader_parameter("slope", Vector2(0.0, 0.45))
					figure.material_override.set_shader_parameter("look", Vector2(0.9, -0.2))
				for k in 8: figure.step(0.09 if k else 0.3, clip, 1.0, true, false)
			for k in 3: await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_jpg("%s/%s_%d.jpg" % [folder, (CLIPS + ["slope"])[shot], page], 0.86)
		for n in figures: n.queue_free()
		for n in labels: n.queue_free()
	print("SHEETS saved")

## stairs=<folder>: four people climb the flight that every house has, seen from
## the side. The body follows the slope of the route and the feet find the treads.
func _stairs(folder: String) -> void:
	_studio()
	const TREAD := 6.0 / 22.0
	for n in 22:
		var block := MeshInstance3D.new()
		var box := BoxMesh.new()
		box.size = Vector3(TREAD, ResidentFigure.RISE, 1.4)
		block.mesh = box
		block.position = Vector3((n + 0.5) * TREAD, (n + 0.5) * ResidentFigure.RISE, 0)
		add_child(block)
	var camera := Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = 3.4
	camera.position = Vector3(3, 1.9, 12)
	add_child(camera)
	var folk: Array[ResidentFigure] = []
	for id in [ids[3], ids[40], ids[85], ids[130]]:
		var m: ResidentModel = load(FOLDER + id + ".res")
		m.face = index[ids.find(id)].slice(5)
		var figure := ResidentFigure.new()
		add_child(figure)
		figure.dress(m, m.texture(), 0.0)
		folk.append(figure)
	for frame in 150:
		for n in 4:
			var x := 0.2 + n * 1.35 + frame / 60.0 * 0.62
			folk[n].stand(Vector3(x, x / TREAD * ResidentFigure.RISE, 0.45 if n % 2 else 0.0), PI / 2, Vector2.ZERO, Vector3(0, 99, 0), 1.0 / 60.0)
			folk[n].step(1.0 / 60.0, ResidentFigure.Clip.WALK, 1.0, true, false)
		await RenderingServer.frame_post_draw
		if frame > 60 and frame % 15 == 0: get_viewport().get_texture().get_image().save_jpg("%s/stairs_%03d.jpg" % [folder, frame], 0.86)
	print("STAIRS saved")

func _studio() -> void:
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-42, 28, 0)
	add_child(sun)
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.background_mode = Environment.BG_COLOR
	world.environment.background_color = Color("8d9aa3")
	world.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	world.environment.ambient_light_color = Color.WHITE
	world.environment.ambient_light_energy = 0.5
	add_child(world)
	RenderingServer.global_shader_parameter_set("himmelsken", Vector3(0.13, 0.11, 0.18))
