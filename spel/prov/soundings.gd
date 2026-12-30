extends "res://prov/relief.gd"

# Exercise the real key events, atlas values and mesh layer assignments.
func _ready() -> void:
	add_child(game)
	await get_tree().process_frame
	var view = game.survey
	var mask: int = game.kam.cull_mask
	press(KEY_F8)
	press(KEY_TAB)
	var counts := [0,0,0]
	var names := {}
	for i in 20:
		var pin: Array = view.sheet.pins[i]
		var layers: Array = pin[9]
		names[layers[3]] = true
		for layer in 3:
			view.travel(layer,i)
			var points: Array = layers[layer]
			if points.is_empty():
				press(KEY_R)
				check(view.sounding == -1,"Unexpected stop on dry flank")
				continue
			for k in points.size():
				press(KEY_R)
				var target: Vector3 = points[k][1]
				var camera: Camera3D = game.kam
				var heading := camera.position.direction_to(target)
				check(view.sounding == k and view.index == i,"Incorrect water stop")
				check(camera.transform.is_finite() and heading.dot(-camera.basis.z) > 0.999,"Lost the waterline")
				check(camera.cull_mask == (1 << (16+layer) | 1 << (13+layer)),"Wrong layer pair")
				if layer == 0:
					check(Text.plats(game.tabeller,target,-1,1,-1)[0] == layers[3],"River name missing in play")
				counts[layer] += 1
			press(KEY_R)
			check(view.sounding == 0,"Return to source")
			press(KEY_HOME)
			check(view.sounding == -1 and game.kam.cull_mask == 1 << (16+layer),"Home did not reset")
	check(names.size() == 20 and counts[0] == 65 and counts[2] == 32 and counts[1] > 0,"Incomplete water atlas")
	# Inspect a hot spring, a perched pool and the Cold Kiln after streaming.
	for layer in 3:
		view.travel(layer,2)
		if view.sheet.pins[2][9][layer].is_empty(): continue
		press(KEY_R)
		var target: Vector3 = view.sheet.pins[2][9][layer][0][1]
		var found := false
		var until := Time.get_ticks_msec()+25000
		while Time.get_ticks_msec()<until and not found:
			await get_tree().create_timer(0.1).timeout
			for mesh in game.varld.find_children("*","MeshInstance3D",true,false):
				if mesh.layers & (1 << (13+layer)) and mesh.get_aabb().grow(0.3).has_point(mesh.to_local(target)):
					found = true
					break
		check(found,"No water mesh at layer %d" % layer)
	press(KEY_F8)
	check(not view.active and game.kam.cull_mask == mask and not game.inne,"Water survey changed play")
	print("Water survey ", counts," · failures ",failures)
	await get_tree().process_frame
	game.avsluta(1 if failures else 0)
