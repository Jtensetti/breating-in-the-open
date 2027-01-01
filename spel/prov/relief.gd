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
		if mesh.layers & mask and mesh.get_parent() != game.varld and mesh.material_override in [game.varld.mark_mat, game.varld.mark_far]:
			if mesh.get_aabb().get_center().distance_to(mesh.to_local(game.kam.position)) < 680.:
				if mesh.mesh == null or mesh.mesh.get_surface_count() == 0: continue
				var arrays: Array = mesh.mesh.surface_get_arrays(0)
				if arrays.is_empty() or arrays[Mesh.ARRAY_COLOR] == null: continue
				if arrays[Mesh.ARRAY_TEX_UV] == null: continue
				var beds: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
				if beds.size() != arrays[Mesh.ARRAY_VERTEX].size(): continue
				var has_material := false
				for code in beds:
					if code.length_squared() > 0.96:
						has_material = true
						break
				if not has_material: continue
				for tint in arrays[Mesh.ARRAY_COLOR]:
					if tint.r != tint.g or tint.g != tint.b: return true
	return false

# Look for a rig's real local origin, rather than the terrain tile under it.
func shore_mesh(at: Vector2, bridge: bool) -> bool:
	for mesh in game.varld.find_children("*","MeshInstance3D",true,false):
		if (mesh.layers & (1 << 16)) == 0 or mesh.material_override != game.varld.mark_mat:
			continue
		var m: Vector3 = mesh.global_position
		if Vector2(m.x,m.z).distance_to(at) > 0.05: continue
		var size: Vector3 = mesh.get_aabb().size
		if bridge:
			return absf(size.x - 26.) < 0.05 and absf(size.z - 8.6) < 0.05
		return size.y > 1. and absf(m.y - game.varld.survey_floor(at.x,at.y)) < 0.05
	return false

func check_work_routes(view) -> void:
	var aims := [Vector2(-41,-151), Vector2(-80,107), Vector2(-8,209), Vector2(-74,-125)]
	for n in aims.size():
		view.travel(0,n)
		var pin: Vector2 = view.sheet.pins[n][1]
		var f := pin.normalized()
		var at: Vector2 = pin + f*aims[n].x + Vector2(-f.y,f.x)*aims[n].y
		var eye: float = view.eye_height(at)
		game.kam.position = Vector3(at.x,eye,at.y)
		var until := Time.get_ticks_msec()+16000
		while Time.get_ticks_msec()<until and not shore_mesh(at,n==3):
			await get_tree().create_timer(0.1).timeout
		check(shore_mesh(at,n==3), "Harbour geometry missing at %s"%at)
		if n==3:
			check(game.varld.hojd(at.x,at.y) < -2. and absf(eye-4.05)<0.02, "Survey lost the deck over the channel")
		print("Harbour stop ", n, " at ", at, " eye ",eye)

func _ready() -> void:
	add_child(game)
	await get_tree().process_frame
	var view = game.survey
	var mask: int = game.kam.cull_mask
	var original: Shader = game.varld.mark_mat.shader
	var original_far: Shader = game.varld.mark_far.shader
	check(game.varld.rain_cover() == null, "Offline survey sampled live weather")
	check(game.varld.mark_mat.get_shader_parameter("rain_frame") == Vector3.ZERO, "Rain mask is not idle")
	check(game.varld.ground_film(false) == Vector4.ZERO and game.varld.ground_film(true) == Vector4.ZERO, "Weather persisted into the offline survey")
	check(game.varld.mark_mat.get_shader_parameter("film_axes") == Vector4.ZERO, "Missing ground film")
	var frame: Vector4 = game.varld.mark_mat.get_shader_parameter("pour_frame")
	var button := game.menyer.find_child("TerrainSurvey",true,false) as Button
	check(button != null, "Title button missing")
	if button == null:
		game.avsluta(1)
		return
	button.pressed.emit()
	check(view.active and not game.menyer.visible, "Menu stayed visible")
	check(game.varld.mark_mat.get_shader_parameter("survey_colours") == false, "Expected grey relief by default")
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
		check(streamed(game.kam.cull_mask),"No coloured terrain mesh on layer %d"%level)
		print("Survey layer ", level, "  ", view.stops[level].size()," places")
		if DisplayServer.get_name() != "headless":
			await get_tree().create_timer(3.0).timeout
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png("user://terrain-%d.png"%level)
		var pose: Transform3D = game.kam.transform
		press(KEY_C)
		check(game.varld.mark_mat.get_shader_parameter("survey_colours") == true, "Missing terrain colours on layer %d"%level)
		check(game.kam.transform == pose, "Colour switch moved the camera")
		if DisplayServer.get_name() != "headless":
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png("user://terrain-colour-%d.png"%level)
		press(KEY_C)
		check(game.varld.mark_mat.get_shader_parameter("survey_colours") == false, "Grey relief did not return")
		for n in view.stops[level].size():
			view.jump(level,n)
			check(game.kam.transform.is_finite(),"Invalid survey position")
	press(KEY_TAB)
	check(view.distant and view.sheet.pins.size()==20, "Outer stops missing")
	press(KEY_G)
	check(view.walking, "Eye level did not open")
	press(KEY_C)
	check(view.walking and game.varld.mark_mat.get_shader_parameter("survey_colours") == true, "Eye-level colour switch")
	await check_work_routes(view)
	for n in 20:
		for level in 3:
			view.travel(level,n)
			var place: Array = view.sheet.pins[n]
			var here: Vector2 = place[8] if level == 1 else place[1]
			var pos: Vector3 = game.kam.position
			var heading: Vector3 = -game.kam.basis.z
			check(Vector2(pos.x,pos.z).distance_to(here)<0.05, "Approach moved")
			check(absf(pos.y-view.eye_height(here))<0.02 and (level!=1 or pos.y>150.), "Eye above wrong floor")
			check(Vector2(heading.x,heading.z).normalized().dot(place[7][level])>0.999,"Wrong bearing")
	press(KEY_G)
	check(not view.walking,"Fly mode did not return")
	for n in [0,16,17,18,19]:
		view.travel(0,n)
		var pin: Vector2 = view.sheet.pins[n][1]
		for level in 3:
			press([KEY_1,KEY_2,KEY_3][level])
			check(view.focus==pin and game.kam.cull_mask==1 << (16+level), "Stack shifted")
			check(game.kam.transform.is_finite(),"Invalid world transform")
			if n==19:
				var until := Time.get_ticks_msec()+20000
				while Time.get_ticks_msec()<until and not streamed(game.kam.cull_mask):
					await get_tree().create_timer(0.1).timeout
				check(streamed(game.kam.cull_mask),"No distant coloured terrain mesh on layer %d"%level)
				print("Outer survey layer ",level," at ",pin)
	press(KEY_RIGHT)
	check(view.index==0, "Outer stop wrapping")
	press(KEY_M)
	await get_tree().process_frame
	check(view.sheet.visible and view.sheet.relief.get_width()==512, "World view did not open")
	press(KEY_C)
	check(game.varld.mark_mat.get_shader_parameter("survey_colours") == true, "Map swallowed the active colour mode")
	var q := Vector2(-335000,392000)
	view.sheet.point(view.sheet.pixel(q),true)
	check(not view.sheet.visible and view.index==-1 and view.focus.distance_to(q)<0.2,"Free positioning")
	press(KEY_1)
	check(view.focus.distance_to(q)<0.2,"Free vertical navigation")
	press(KEY_M)
	var corner: Vector2 = view.sheet.pins[16][1]
	view.sheet.point(view.sheet.pixel(corner),true)
	check(view.focus==corner and view.index==16,"Landmark selection")
	game.kam.position = Vector3(404000.,120.,-401000.)
	view.fly(0.01)
	check(game.kam.position.x==400000. and game.kam.position.z==-400000.,"Square limits")
	press(KEY_TAB)
	check(not view.distant, "Home chart did not return")
	check(game.varld.mark_mat.get_shader_parameter("survey_colours") == true, "Navigation lost terrain colours")
	press(KEY_ESCAPE)
	check(not view.active and game.menyer.visible and game.kam.cull_mask==mask, "Camera or UI leaked")
	check(game.varld.mark_far.shader == original_far, "Far ground kept the relief")
	check(game.varld.mark_mat.shader == original and game.varld.mark_mat.get_shader_parameter("pour_frame")==frame, "Ground changed")
	press(KEY_F8)
	check(view.active, "F8 did not reopen")
	check(game.varld.mark_mat.get_shader_parameter("survey_colours") == false, "Terrain colours leaked across sessions")
	press(KEY_F8)
	check(not view.active and not game.inne and game.hjalpserver.is_empty() and game.anslutning.is_empty(),"Unexpected session")
	print("Geography survey failures: ", failures)
	# Let the final menu transition and its audio reach the mixer before teardown.
	await get_tree().process_frame
	await get_tree().process_frame
	game.avsluta(int(failures > 0))
