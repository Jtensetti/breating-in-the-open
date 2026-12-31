extends "res://prov/relief.gd"

func blocks_in_view(layer: int, near: Vector3) -> int:
	var total := 0
	for node: MeshInstance3D in game.varld.find_children("*","MeshInstance3D",true,false):
		if node.layers != (1 | 1 << (7+layer)) or not node.is_visible_in_tree(): continue
		if not node.mesh or node.mesh.get_surface_count() == 0: continue
		var bounds := node.get_aabb()
		if bounds.size.y < 2. or not bounds.grow(18.).has_point(node.to_local(near)): continue
		if node.mesh.surface_get_array_len(0) >= 300: total += 1
	return total

func _ready() -> void:
	add_child(game)
	await get_tree().process_frame
	var view = game.survey
	var camera: Camera3D = game.kam
	var mask := camera.cull_mask
	var places := 0
	var sites := 0
	press(KEY_F8)
	press(KEY_B)
	check(view.town == 0 and not view.walking,"Missing street index")
	for layer in 3:
		press([KEY_1,KEY_2,KEY_3][layer])
		var entries: Array = game.varld.town_visits(layer)
		check(entries.size()>0,"Empty layer")
		for row in entries:
			places += 1
			sites += row[3]
			check(row[4].size()>0 and row[1].is_finite(),"Invalid visit")
		press(KEY_G)
		check(view.walking and view.house==0,"Street height")
		var pose := camera.position
		var until := Time.get_ticks_msec()+40000
		while Time.get_ticks_msec()<until and blocks_in_view(layer,pose)==0:
			await get_tree().create_timer(0.10).timeout
		check(blocks_in_view(layer,pose)>0,"Missing rendered block at %s" % entries[0][0])
		press(KEY_V)
		check(not view.groves and pose==camera.position and camera.cull_mask & (1 << (7+layer)),"Lost streets when hiding vegetation")
		press(KEY_V)
		press(KEY_SPACE)
		check(view.level==0 and camera.position.distance_to(pose)>2.0,"Missing interior")
		if entries[0][4][0][5]>1:
			var first := camera.position
			press(KEY_SPACE)
			check(view.level==1 and camera.position.y-first.y>3.0,"Missing upper storey")
		press(KEY_DOWN)
		check(view.walking and view.level==-1,"Building cycle")
		press(KEY_RIGHT)
		check(view.town==1 and not view.walking,"Settlement cycle")
		press(KEY_LEFT)
	press(KEY_B)
	check(view.town==-1 and not view.groves and camera.cull_mask==1<<18,"Survey layers")
	var energy: float = game.sol.light_energy
	var source: Color = game.sol.light_color
	press(KEY_B)
	var tour: Array = game.varld.town_tour()
	check(tour.size()==18,"Missing architectural stop")
	if tour.size() >= 18:
		check(tour[0][2]=="Lantern Cut" and tour[8][2]=="The Azure Drum","Moved the original tour")
		check(tour[11][0]>=20 and tour[14][0]>=20,"Missing settlements beyond the ports")
		check(tour[15][2]=="Winter Grain" and tour[16][2]=="Water Above the Stalls","Missing joined plots")
	for i in tour.size():
		var entry: Array = tour[i]
		press(KEY_J)
		check(view.stratum==0 and view.town==entry[0] and view.house==entry[1],"Mismatched street")
		check(camera.position.distance_to(entry[3])<1. and camera.position.is_finite(),"Invalid eye")
		check(view.twilight==entry[6] and view.walking==entry[5],"Incorrect view mode")
		press(KEY_N)
		check(view.twilight!=entry[6],"No light change")
		press(KEY_SPACE)
		check(view.level==0 and view.walking,"Inaccessible featured entrance")
		if i==2:
			for floor_index in 12: press(KEY_SPACE)
			check(view.level==12,"Missing top of the exchange")
	press(KEY_J)
	check(view.twilight and view.lookout==0,"Lost the night street")
	press(KEY_F8)
	check(game.sol.light_color.is_equal_approx(source) and is_equal_approx(game.sol.light_energy,energy),"Sun changed")
	check(not view.active and camera.cull_mask==mask and not game.inne,"Town survey joined a world")
	print("Settlement survey · ",places," places · ",sites," structures · failures ",failures)
	await get_tree().process_frame
	game.avsluta(1 if failures else 0)
