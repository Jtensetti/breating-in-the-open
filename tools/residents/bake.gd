extends SceneTree
## Bake the wardrobe characters into small client resources.
##
##   godot --headless --path spel --script ../tools/residents/bake.gd -- \
##     from=<design/veyr-wardrobe-3d> catalog=<design/veyr-wardrobe/catalog.json> [part=0/3] [only=111]
##
## Run it once more with `index` alone to list what has been baked.
##
## The sources are the skinned 40 m and 120 m meshes of the design branch.
## Textures become vertex colours. Each clip is sampled to a few rows of bone
## matrices, so a crowd needs neither skeletons nor animation players.

const REGIONS := ["Kharoven", "Merrowen", "Skeld", "Tavara"]
const ROWS := {"idle-loop": 16, "walk-loop": 16, "craft": 24, "sit": 16, "turn": 16, "talk": 32, "eat": 24, "carry": 16}
# In the order of karna::varld::towns::people.
const RACES := ["Elves", "Knytlings", "Wingfolk", "Shadowfolk", "Hornfolk", "Birdfolk", "Foxfolk", "Bearfolk"]
const BODIES := ["Woman", "Man", "Child"]
## Parts the shader moves on its own. Every character has these joints, and all
## that hangs from one follows it. The order is that of resident.gdshader.
const PARTS := ["thigh.L", "shin.L", "foot.L", "thigh.R", "shin.R", "foot.R", "neck", "head"]
## Height of the hip joint above the floor for somebody on a bench.
const SEAT := 0.56
const ARMS := ["upper_arm.L", "forearm.L", "hand.L", "upper_arm.R", "forearm.R", "hand.R"]
const FLAGS := Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES \
	| (Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT) \
	| (Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT)

# Animation needs a running tree, so work starts with the first frame.
func _process(_delta: float) -> bool:
	var arg := {}
	for a in OS.get_cmdline_user_args():
		var p := a.split("=", true, 1)
		arg[p[0]] = p[1] if p.size() > 1 else ""
	if arg.has("index"):
		_index()
		quit()
		return true
	var plates: Array = JSON.parse_string(FileAccess.get_file_as_string(arg.catalog)).plates
	var part: PackedStringArray = arg.get("part", "0/1").split("/")
	var failed := 0
	for i in plates.size():
		if i % int(part[1]) != int(part[0]) or arg.get("only", plates[i].id) != plates[i].id: continue
		if not _bake(plates[i], arg.from): failed += 1
	print("BAKED with %d failures" % failed)
	quit(mini(failed, 1))
	return true

func _open(path: String) -> Array:
	var state := GLTFState.new()
	var doc := GLTFDocument.new()
	if doc.append_from_file(path, state) != OK: return []
	var scene := doc.generate_scene(state, 30.0)
	root.add_child(scene)
	return [state, scene]

func _bake(plate: Dictionary, from: String) -> bool:
	var model := ResidentModel.new()
	model.id = plate.id
	model.title = plate.title
	model.people = plate.people
	model.region = REGIONS.find(plate.region)
	model.body = BODIES.find(plate.role)
	var body_colours := {}
	for tier in ["40m", "120m"]:
		var got := _open("%s/lod/%s/%s.glb" % [from, tier, plate.id])
		if got.is_empty():
			printerr(plate.id, " cannot be read")
			return false
		var scene: Node = got[1]
		var body: Node = scene.find_children("*", "MeshInstance3D", true, false)[0]
		var skeleton: Skeleton3D = scene.find_children("*", "Skeleton3D", true, false)[0]
		var mesh := _mesh((got[0] as GLTFState).meshes, _bare(skeleton, body.skin), body_colours)
		if tier == "40m":
			model.near = mesh
			model.height = mesh.get_aabb().end.y
			_clips(model, scene, skeleton, body.skin)
		else:
			model.far = mesh
		scene.free()
	var path := "res://residents/%s.res" % plate.id
	var error := ResourceSaver.save(model, path, ResourceSaver.FLAG_COMPRESS)
	print("%s %s · %s · %.2f m · %.2f m/s" % [model.id, model.people, model.title, model.height, model.pace])
	return error == OK

## Wings, hoods and coats can be meshes of their own. All follow one skin.
## `bare` marks the joints of head, hands, wings and tail. Colours found there
## are skin, fur, hair or a hat and keep their hue. All others are cloth. The far mesh reuses the
## `body` colours of the near one, so nobody changes clothes with distance.
func _mesh(sources: Array[GLTFMesh], bare: Array[bool], body: Dictionary) -> ArrayMesh:
	var out := []
	out.resize(Mesh.ARRAY_MAX)
	var at := PackedVector3Array()
	var normal := PackedVector3Array()
	var colour := PackedColorArray()
	var joints := PackedByteArray()
	var weights := PackedByteArray()
	var index := PackedInt32Array()
	for part in sources:
		var source := part.mesh
		for s in source.get_surface_count():
			var a := source.get_surface_arrays(s)
			var mat := source.get_surface_material(s) as BaseMaterial3D
			var base := at.size()
			var p: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
			at.append_array(p)
			normal.append_array(a[Mesh.ARRAY_NORMAL])
			for i: int in a[Mesh.ARRAY_INDEX]: index.append(base + i)
			var vertex_colour = a[Mesh.ARRAY_COLOR]
			var uv = a[Mesh.ARRAY_TEX_UV]
			var image: Image = null
			if mat and mat.albedo_texture:
				image = mat.albedo_texture.get_image()
				if image.is_compressed(): image.decompress()
				# A texel of a small mip stands for the cloth around the vertex.
				image.convert(Image.FORMAT_RGBA8)
				while image.get_width() > 256: image.shrink_x2()
			var shine := 0.0 if not mat else mat.metallic
			for i in p.size():
				# Vertex colours of glTF are linear, textures and factors are not.
				var c := Color.WHITE
				if vertex_colour: c = (vertex_colour[i] as Color).linear_to_srgb()
				if mat: c *= mat.albedo_color
				if image:
					var q := Vector2(fposmod(uv[i].x, 1.0), fposmod(uv[i].y, 1.0)) * Vector2(image.get_size() - Vector2i.ONE)
					c *= image.get_pixelv(q)
				c.a = shine
				colour.append(c)
			var b: PackedInt32Array = a[Mesh.ARRAY_BONES]
			var w: PackedFloat32Array = a[Mesh.ARRAY_WEIGHTS]
			var per := b.size() / p.size()
			for i in p.size():
				var left := 255
				for k in 4:
					joints.append(b[i * per + k])
					var v := clampi(roundi(w[i * per + k] * 255.0), 0, left)
					weights.append(v)
					left -= v
				weights[weights.size() - 4] += left
	for i in at.size():
		var lead := 0
		for k in 4:
			if weights[i * 4 + k] > weights[i * 4 + lead]: lead = k
		if bare[joints[i * 4 + lead]]: body[colour[i].to_rgba32() & 0xf8f8f800] = true
	for i in at.size():
		var c := colour[i]
		var cloth := c.a < 0.3 and not body.has(c.to_rgba32() & 0xf8f8f800)
		colour[i].a = c.a * 0.49 + (0.5 if cloth else 0.0)
	out[Mesh.ARRAY_VERTEX] = at
	out[Mesh.ARRAY_NORMAL] = normal
	out[Mesh.ARRAY_COLOR] = colour
	out[Mesh.ARRAY_CUSTOM0] = joints
	out[Mesh.ARRAY_CUSTOM1] = weights
	out[Mesh.ARRAY_INDEX] = index
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, out, [], {}, FLAGS)
	return mesh

func _bare(skeleton: Skeleton3D, skin: Skin) -> Array[bool]:
	var bare: Array[bool] = []
	for j in skin.get_bind_count():
		var bone := skin.get_bind_bone(j)
		var name := String(skin.get_bind_name(j)) if bone < 0 else skeleton.get_bone_name(bone)
		bare.append(["head", "hand", "ear", "crest", "feel", "fan", "fore_", "hind_", "tail"].any(func(p: String) -> bool: return name.begins_with(p)))
	return bare

func _clips(model: ResidentModel, scene: Node, skeleton: Skeleton3D, skin: Skin) -> void:
	var player: AnimationPlayer = scene.find_children("*", "AnimationPlayer", true, false)[0]
	var craft := ""
	for name in player.get_animation_list():
		if name.begins_with("action"): craft = name
	var width := skin.get_bind_count() * 3
	var rows := 0
	for n: int in ROWS.values(): rows += n
	model.bones = Image.create_empty(width, rows + 1, false, Image.FORMAT_RGBAH)
	_parts(model, skeleton, skin, rows)
	player.play("idle-loop")
	player.seek(0.0, true)
	var calm := {}
	for name: String in ARMS: calm[name] = skeleton.get_bone_pose_rotation(skeleton.find_bone(name))
	var row := 0
	for clip: String in ROWS:
		var name := craft if clip == "craft" else "idle-loop" if clip in ["sit", "talk", "eat"] else "walk-loop" if clip == "carry" else clip
		var n: int = ROWS[clip]
		var length := player.get_animation(name).length
		player.play(name)
		var low := INF
		var high := -INF
		for f in n:
			# A loop's last row leads back to its first.
			player.seek(length * f / n, true)
			if clip == "talk": _talking(skeleton, TAU * f / n)
			elif clip in ["eat", "carry"]:
				for bone: String in calm: skeleton.set_bone_pose_rotation(skeleton.find_bone(bone), calm[bone])
				if clip == "eat":
					_eating(skeleton, float(f) / n)
					var hand := skeleton.find_bone("hand.L")
					model.bowl += (skeleton.global_transform * _seated(skeleton, hand) * skeleton.get_bone_global_pose(hand)).origin / n
				else:
					_carrying(skeleton)
					model.hold += _hands(skeleton) / n
			# The game turns the body. Keep the steps of the clip, not its quarter turn.
			var ahead := skeleton.get_bone_global_pose(skeleton.find_bone("hips")).basis.z
			var facing := Basis(Vector3.UP, -atan2(ahead.x, ahead.z)) if clip == "turn" else Basis.IDENTITY
			for j in skin.get_bind_count():
				var bone := skin.get_bind_bone(j)
				if bone < 0: bone = skeleton.find_bone(skin.get_bind_name(j))
				var pose := skeleton.get_bone_global_pose(bone)
				if clip in ["sit", "eat"]: pose = _seated(skeleton, bone) * pose
				var m := Transform3D(facing) * skeleton.global_transform * pose * skin.get_bind_pose(j)
				for k in 3:
					model.bones.set_pixel(j * 3 + k, row, Color(m.basis.x[k], m.basis.y[k], m.basis.z[k], m.origin[k]))
			var foot := skeleton.find_bone("foot.L")
			if foot < 0: foot = skeleton.find_bone("shin.L")
			if foot >= 0:
				var z := (skeleton.global_transform * skeleton.get_bone_global_pose(foot)).origin.z
				low = minf(low, z)
				high = maxf(high, z)
			row += 1
		var span := Vector3(row - n, n, length)
		match clip:
			"idle-loop": model.idle = span
			"walk-loop":
				model.walk = span
				# Two steps carry the body twice the reach of one foot.
				model.pace = clampf(2.0 * (high - low) / length, 0.25, 1.9)
			"craft": model.craft = span
			"sit": model.sit = span
			"turn": model.turn = span
			"talk": model.talk = Vector3(span.x, span.y, 4.6)
			"eat": model.eat = Vector3(span.x, span.y, 4.2)
			"carry": model.carry = span

## The last row tells the part of each joint, counted from one, and where the
## part's own joint rests.
func _parts(model: ResidentModel, skeleton: Skeleton3D, skin: Skin, row: int) -> void:
	model.joints.resize(PARTS.size())
	for j in skin.get_bind_count():
		var bone := skin.get_bind_bone(j)
		if bone < 0: bone = skeleton.find_bone(skin.get_bind_name(j))
		var own := PARTS.find(skeleton.get_bone_name(bone))
		if own >= 0: model.joints[own] = j
		var rest := skin.get_bind_pose(j).affine_inverse().origin
		while bone >= 0 and PARTS.find(skeleton.get_bone_name(bone)) < 0: bone = skeleton.get_bone_parent(bone)
		var part := PARTS.find(skeleton.get_bone_name(bone)) if bone >= 0 else -1
		model.bones.set_pixel(j * 3, row, Color(part + 1, 0.0, 0.0, 0.0))
		model.bones.set_pixel(j * 3 + 1, row, Color(rest.x, rest.y, rest.z, 0.0))

func _bend(skeleton: Skeleton3D, bends: Array) -> void:
	for bend: Array in bends:
		var bone := skeleton.find_bone(bend[0])
		var pose := skeleton.get_bone_global_pose(bone)
		pose.basis = Basis(bend[1], bend[2]) * pose.basis
		skeleton.set_bone_global_pose(bone, pose)

## The left hand holds a bowl before the chest. The right goes down to it, up
## to the mouth and stays there for a bite.
func _eating(skeleton: Skeleton3D, at: float) -> void:
	var up := smoothstep(0.18, 0.42, at) * (1.0 - smoothstep(0.62, 0.86, at))
	_bend(skeleton, [
		["chest", Vector3.RIGHT, 0.10 + 0.06 * (1.0 - up)],
		["head", Vector3.RIGHT, 0.16 * (1.0 - up)],
		["upper_arm.L", Vector3.RIGHT, -0.35],
		["forearm.L", Vector3.RIGHT, -1.20],
		["forearm.L", Vector3.UP, -0.50],
		["upper_arm.R", Vector3.RIGHT, lerpf(-0.35, -0.75, up)],
		["forearm.R", Vector3.RIGHT, lerpf(-1.25, -1.60, up)],
		["forearm.R", Vector3.UP, lerpf(0.75, 0.45, up)],
	])

## Both forearms under a basket held against the belt.
func _carrying(skeleton: Skeleton3D) -> void:
	_bend(skeleton, [
		["chest", Vector3.RIGHT, -0.06],
		["upper_arm.L", Vector3.RIGHT, -0.25],
		["upper_arm.R", Vector3.RIGHT, -0.25],
		["forearm.L", Vector3.RIGHT, -1.15],
		["forearm.R", Vector3.RIGHT, -1.15],
	])

func _hands(skeleton: Skeleton3D) -> Vector3:
	var middle := Vector3.ZERO
	for name in ["hand.L", "hand.R"]:
		middle += (skeleton.global_transform * skeleton.get_bone_global_pose(skeleton.find_bone(name))).origin * 0.5
	return middle

## Somebody making a point. The right hand beats time and the left joins in.
func _talking(skeleton: Skeleton3D, at: float) -> void:
	var left := maxf(0.0, sin(at - 1.9))
	_bend(skeleton, [
		["chest", Vector3.UP, 0.07 * sin(at)],
		["head", Vector3.RIGHT, 0.07 * sin(at * 3.0)],
		["upper_arm.R", Vector3.RIGHT, -0.30 - 0.10 * sin(at)],
		["forearm.R", Vector3.RIGHT, -1.05 - 0.28 * sin(at * 3.0 + 0.6)],
		["hand.R", Vector3.RIGHT, 0.25 * sin(at * 3.0)],
		["upper_arm.L", Vector3.RIGHT, -0.22 * left],
		["forearm.L", Vector3.RIGHT, -0.95 * left - 0.16 * left * sin(at * 4.0)],
	])

## The idle clip with both knees bent and the hips on a bench. Skirts and
## aprons fold over the thighs.
func _seated(skeleton: Skeleton3D, bone: int) -> Transform3D:
	var hips := skeleton.get_bone_global_pose(skeleton.find_bone("thigh.L")).origin
	var down := Transform3D(Basis.IDENTITY, Vector3.DOWN * (hips.y - SEAT))
	var at := bone
	while at >= 0:
		var name := skeleton.get_bone_name(at)
		var side := name.right(2)
		if name.begins_with("shin."):
			var hip := skeleton.get_bone_global_pose(skeleton.find_bone("thigh" + side)).origin
			var knee := skeleton.get_bone_global_pose(at).origin
			var lifted := hip + Basis(Vector3.RIGHT, -PI * 0.5) * (knee - hip)
			return down * Transform3D(Basis.IDENTITY, lifted - knee)
		var bend := PI * 0.5 if name.begins_with("thigh.") else 1.12 if name in ["front", "fringe", "sash", "hem.L", "hem.R", "panel.L", "panel.R"] else 0.0
		if bend > 0.0:
			var joint := skeleton.get_bone_global_pose(at).origin
			var turn := Basis(Vector3.RIGHT, -bend)
			return down * Transform3D(turn, joint - turn * joint)
		at = skeleton.get_bone_parent(at)
	return down

## Region, body, pace and race let the client plan a street without loading anyone.
func _index() -> void:
	var rows := []
	for file in DirAccess.get_files_at("res://residents"):
		if file.get_extension() != "res": continue
		var m: ResidentModel = load("res://residents/" + file)
		rows.append([m.id, m.region, m.body, snappedf(m.pace, 0.001), RACES.find(m.people)])
	var out := FileAccess.open("res://residents/index.json", FileAccess.WRITE)
	out.store_string("[\n" + ",\n".join(rows.map(JSON.stringify)) + "\n]\n")
	print("INDEX of %d characters" % rows.size())
