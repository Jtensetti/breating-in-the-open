extends Node
## Exercise the real title screen, streamed geometry and the way back.
var game := preload("res://huvud.tscn").instantiate()
var failures := 0

func check(ok: bool, message: String) -> void:
	if not ok:
		push_error(message)
		failures += 1

func press(key: Key) -> void:
	var event := InputEventKey.new()
	event.keycode = key
	event.pressed = true
	get_viewport().push_input(event)
	event.pressed = false
	get_viewport().push_input(event)

func streamed(mask: int) -> bool:
	for mesh in game.varld.find_children("*","MeshInstance3D",true,false):
		if mesh.layers & mask and mesh.get_parent() != game.varld and mesh.material_override == game.varld.mark_mat:
			if mesh.get_aabb().get_center().distance_to(mesh.to_local(game.kam.position)) < 680.:
				return true
	return false

func _ready() -> void:
	add_child(game)
	await get_tree().process_frame
	var view = game.survey
	var mask: int = game.kam.cull_mask
	var original: Shader = game.varld.mark_mat.shader
	var frame: Vector4 = game.varld.mark_mat.get_shader_parameter("pour_frame")
	var button := game.menyer.find_child("TerrainSurvey",true,false) as Button
	check(button != null, "Title button missing")
	if button == null:
		game.avsluta(1)
		return
	button.pressed.emit()
	check(view.active and not game.menyer.visible, "Menu stayed visible")
	check(view.stops[0].size()==21 and view.stops[1].size()==180 and view.stops[2].size()==18,"Missing region")
	for level in 3:
		press([KEY_1,KEY_2,KEY_3][level])
		check(game.kam.cull_mask == 1 << (16+level),"Wrong layer")
		press(KEY_LEFT)
		check(view.index==view.stops[level].size()-1,"Previous place")
		press(KEY_RIGHT)
		check(view.index==0,"Next place")
		var until := Time.get_ticks_msec()+16000
		while Time.get_ticks_msec() < until and not streamed(game.kam.cull_mask):
			await get_tree().create_timer(0.1).timeout
		check(streamed(game.kam.cull_mask),"No terrain on layer %d"%level)
		print("Survey layer ", level, "  ", view.stops[level].size()," places")
		if DisplayServer.get_name() != "headless":
			await get_tree().create_timer(3.0).timeout
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png("user://terrain-%d.png"%level)
		for n in view.stops[level].size():
			view.jump(level,n)
			check(game.kam.transform.is_finite(),"Invalid survey position")
	press(KEY_ESCAPE)
	check(not view.active and game.menyer.visible and game.kam.cull_mask==mask, "Camera or UI leaked")
	check(game.varld.mark_mat.shader == original and game.varld.mark_mat.get_shader_parameter("pour_frame")==frame, "Ground changed")
	press(KEY_F8)
	check(view.active, "F8 did not reopen")
	press(KEY_F8)
	check(not view.active and not game.inne and game.hjalpserver.is_empty() and game.anslutning.is_empty(),"Unexpected session")
	print("Geography survey failures: ", failures)
	game.avsluta(int(failures > 0))
