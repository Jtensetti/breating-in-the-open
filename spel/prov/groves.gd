extends "res://prov/relief.gd"

# Only count roots in the camera frustum. Old streamed cells on the other
# side of the continent, empty batches and hidden instances cannot pass.
func roots_in_view(layer: int) -> int:
	var total := 0
	var camera: Camera3D = game.kam
	for node: MultiMeshInstance3D in game.varld.find_children("*","MultiMeshInstance3D",true,false):
		if node.layers != (1 | 1 << (10+layer)) or not node.is_visible_in_tree(): continue
		var batch := node.multimesh
		if not batch or not batch.mesh or batch.mesh.get_surface_count() == 0: continue
		var count := batch.visible_instance_count
		if count < 0: count = batch.instance_count
		# The headless driver returns an identity transform and a default
		# colour from the per-instance getters. Check the packed draw data.
		var data := batch.buffer
		if not batch.use_colors or not batch.use_custom_data or data.size() != batch.instance_count * 20:
			check(false, "Invalid grove buffer layout")
			return 0
		for i in count:
			var j := i * 20
			if data[j + 16] != 34.0 or data[j + 18] != 200.0:
				check(false, "Missing vegetation wind profile")
				return 0
			var p := node.to_global(Vector3(data[j + 3], data[j + 7], data[j + 11]))
			if p.distance_to(camera.position) < 450. and camera.is_position_in_frustum(p):
				total += 1
	return total

func _ready() -> void:
	add_child(game)
	await get_tree().process_frame
	var view = game.survey
	var camera: Camera3D = game.kam
	var mask := camera.cull_mask
	press(KEY_F8)
	press(KEY_V)
	check(not view.groves and camera.cull_mask == 1 << 16,"V changed the home relief")
	press(KEY_TAB)
	view.travel(0,11)
	var pose := camera.transform
	press(KEY_V)
	check(view.groves and camera.transform == pose,"V moved the camera")
	var counts := [0,0,0]
	# One column through Larkwood, Sky Larch and Larkwood's Roots.
	for layer in 3:
		if layer == 1: press(KEY_2)
		if layer == 2: press(KEY_3)
		var expected := 1 << (16+layer) | 1 << (13+layer) | 1 << (10+layer)
		check(view.index == 11 and camera.cull_mask == expected,"Growth leaked across layers")
		var until := Time.get_ticks_msec()+25000
		while Time.get_ticks_msec()<until and counts[layer] == 0:
			await get_tree().create_timer(0.1).timeout
			counts[layer] = roots_in_view(layer)
		check(counts[layer] > 0,"No vegetation in view at layer %d" % layer)
		press(KEY_G)
		check(view.walking and camera.cull_mask == expected,"Lost growth at eye level")
		press(KEY_G)
	press(KEY_1)
	press(KEY_R)
	check(view.sounding == 0 and camera.cull_mask == (1 << 16 | 1 << 13 | 1 << 10),"Lost growth at source")
	pose = camera.transform
	press(KEY_V)
	check(camera.transform == pose and camera.cull_mask == (1 << 16 | 1 << 13),"V lost the waterline")
	press(KEY_V)
	press(KEY_HOME)
	check(not view.groves and view.sounding == -1 and camera.cull_mask == 1 << 16,"Home kept overlays")
	press(KEY_V)
	press(KEY_TAB)
	press(KEY_TAB)
	check(not view.groves and camera.cull_mask == 1 << 16,"Tab kept overlays")
	press(KEY_V)
	press(KEY_F8)
	check(not view.active and not view.groves and camera.cull_mask == mask and not game.inne,"Survey changed play")
	print("Vegetation survey ", counts," · failures ",failures)
	await get_tree().process_frame
	game.avsluta(1 if failures else 0)
