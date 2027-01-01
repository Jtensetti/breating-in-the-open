extends RefCounted
## A single traveller walks from Old Kettle to another port, reopens
## the same world and finds the way back. No spawning at a waypoint.
const HOME := Vector2(0,570)
const HARBOUR := Vector2(0,2688)
const LADLES := Vector2(-1344,2328)
# The west street goes under the aqueduct and meets the cart road there.
# The north street is the nearest way to a long straight road.
const STREET := [Vector2(-3,574),Vector2(-14,578.5),Vector2(-27,587.5),Vector2(-44,598)]
const NORTH := [Vector2(5,567),Vector2(-1,556),Vector2(-7,541),Vector2(-5,524),Vector2(0,504)]
const VERGE := Vector2(-56.,613.)
const TURN := [Vector2(-300,760),Vector2(-354,696),
	Vector2(-430,788),Vector2(-426,991),Vector2(-373,1178),Vector2(-242,1281),
	Vector2(-92,1338),Vector2(0,1360),Vector2(0,1560),Vector2(0,2090),
	Vector2(0,2470),HARBOUR]
const PROFILE := "Northglass"
var pilot: Node
var game: Node
var trace: String
var previous := HOME
var length := 0.
var ground_metres := 0.
var travel_seconds := 0.
var wall_ms := 0
var legs := 0
var sprinting := false
var largest := Vector3i.ZERO
var loaded := {}
var sid := 0
var views := [70.,104.,130.,170.,208.,235.,256.,300.,360.,372.]
var view_index := 0

# "coast foundry rolling" keeps ordinary presentation running throughout.
# Carry the last timestamp across station boundaries. Sort and print only
# after disconnecting so the report itself never contributes to a hitch.
class Intervals:
	var previous_us := 0
	var samples: Array[float] = []
	var ends: Array[int] = []
	var gaps: Array[String] = []

	func tick() -> void:
		var now := Time.get_ticks_usec()
		if previous_us:
			var ms := (now - previous_us) / 1000.
			samples.append(ms)
			if ms > 100.:
				gaps.append("leg %d at %.3f s · %.1f ms · focused=%s" % [
					ends.size()+1,now/1000000.,ms,DisplayServer.window_is_focused()])
		previous_us = now

	func report(label: String, stations: Array) -> void:
		var first := 0
		for i in ends.size():
			var group := samples.slice(first,ends[i])
			first = ends[i]
			var tag := "ROLLING %s leg %d to %d m" % [label,i+1,stations[i]]
			var n := group.size()
			if n == 0:
				print(tag," · unavailable (no intervals)")
				continue
			group.sort()
			print(tag," · %d intervals · median %.1f ms · p95 %.1f ms · p99 %.1f ms · worst %.1f ms" % [
				n,group[n/2],group[ceili(0.95*n)-1],group[ceili(0.99*n)-1],group[-1]])
		for gap in gaps: print("ROLLING GAP ",label," ",gap)

var rolling := false
var process := Intervals.new()
var draws := Intervals.new()
var reverse := false
var turn_metres := 0.
var centre_line := PackedVector2Array()
var poses: FileAccess
var last_pose := {}

# Project onto the unmodified survey line from village centre to gate.
# The pilot skirts a cottage and brakes after each trigger, so file numbers
# alone are not world stations. Both directions use Old Kettle as zero.
func _station(p: Vector2) -> Vector2:
	var best := Vector2(0., INF)
	var distance := 0.
	for i in range(1,centre_line.size()):
		var a := centre_line[i-1]
		var b := centre_line[i]
		var q := Geometry2D.get_closest_point_to_segment(p,a,b)
		var offset := p.distance_to(q)
		if offset < best.y: best = Vector2(distance+a.distance_to(q),offset)
		distance += a.distance_to(b)
	return best

func _xyz(v: Vector3) -> Array:
	return [v.x,v.y,v.z]

# Keep only the last completed draw. The ordinary screenshot helper waits
# for four draws and saves that viewport, including any camera correction.
func _pose() -> void:
	if not game.inne: return
	var camera: Camera3D = game.kam
	var t := camera.get_camera_transform()
	var view := camera.get_viewport()
	var size := view.get_visible_rect().size
	var player: Vector3 = game.varld.pos()
	var velocity: Vector3 = game.forut.fart
	var wind: Vector2 = game.varld.vind_vid(player)
	var station := _station(Vector2(player.x,player.z))
	var drawn := DisplayServer.get_name() != "headless"
	var pixels := view.get_texture().get_size() if drawn else Vector2.ZERO
	last_pose = {
		"rendered":drawn, "elapsed_us":Time.get_ticks_usec(), "world_s":game.varld.tid(),
		"build":pilot.val.get("build",ProjectSettings.get_setting("application/config/version")),
		"engine":Engine.get_version_info().string, "platform":OS.get_name(), "arch":Engine.get_architecture_name(),
		"direction":"return" if reverse else "outbound", "station_m":station.x, "offset_m":station.y,
		"player_m":_xyz(player), "height_above_terrain_m":player.y-game.varld.hojd(player.x,player.z),
		"velocity_mps":_xyz(velocity), "speed_mps":velocity.length(), "camera_m":_xyz(t.origin),
		"camera_above_feet_m":t.origin.y-player.y,
		"camera_above_terrain_m":t.origin.y-game.varld.hojd(t.origin.x,t.origin.z),
		"basis_columns":[_xyz(t.basis.x),_xyz(t.basis.y),_xyz(t.basis.z)],
		"pitch_deg":rad_to_deg(asin(clampf(-t.basis.z.y,-1.,1.))),
		"fov_deg":camera.fov, "keep_aspect":camera.keep_aspect, "projection":camera.projection,
		"near_m":camera.near, "far_m":camera.far, "viewport":[size.x,size.y], "pixels":[pixels.x,pixels.y],
		"wind_xz":[wind.x,wind.y], "pressure":game.varld.andning(), "clock_override":game.klocka,
		"fog_density":game.miljo.fog_density, "sun_energy":game.sol.light_energy,
		"settings":{"quality":Val.v.grafik, "view_distance":Val.v.sikt, "follow_m":game.avstand,
			"reduced_motion":Val.v.mindre_rorelse, "motion_blur":Val.v.rorelseoskarpa,
			"scale_3d":view.scaling_3d_scale, "tempo":pilot.tempo}
	}

func _still(stem: String, tag: int, approach: Vector3) -> void:
	var name := ("reverse_" if reverse else "") + stem + "_%03d" % tag
	last_pose = {}
	if DisplayServer.get_name() == "headless":
		_pose()
	else:
		RenderingServer.frame_post_draw.connect(_pose)
		await pilot.bild(name)
		RenderingServer.frame_post_draw.disconnect(_pose)
	if last_pose.is_empty(): await pilot.fel("no camera pose for " + name)
	last_pose.merge({"name":name, "trigger_m":tag, "approach_velocity_mps":_xyz(approach)})
	poses.store_line(JSON.stringify(last_pose,"",true,true))
	poses.flush()
	if poses.get_error() != OK: await pilot.fel("could not write camera pose for " + name)

# Optional visual survey. Turn the ordinary follow camera by mouse input.
# Stop to look across the verge without moving the observer or the world.
func _look(metres: float, onward: Vector3) -> void:
	if view_index >= views.size(): return
	if reverse:
		if metres > views[view_index]: return
	elif metres < views[view_index]: return
	var tag := int(views[view_index])
	view_index += 1
	if rolling:
		process.ends.append(process.samples.size())
		draws.ends.append(draws.samples.size())
		if view_index == views.size():
			pilot.get_tree().process_frame.disconnect(process.tick)
			if RenderingServer.frame_post_draw.is_connected(draws.tick):
				RenderingServer.frame_post_draw.disconnect(draws.tick)
			process.report("process_frame",views)
			draws.report("post_draw",views)
		return
	pilot._mat_slut(("Return to %d m" if reverse else "Old Kettle to %d m") % tag)
	var approach: Vector3 = game.forut.fart
	pilot.slapp()
	await pilot.vanta(0.35)
	# Keep the arrival view as evidence before any inspection turn.
	await _still("road",tag,approach)
	var eye: Vector3 = game.varld.pos() + Vector3.UP*1.6
	var site := [104,208,256].find(tag)
	var place: Vector2 = game.varld.foundry_spill()[site] if site >= 0 else TURN[0]
	var aim := Vector3(place.x,game.varld.hojd(place.x,place.y)+(0.9 if site >= 0 else 5.3),place.y)-eye
	if tag >= 360: aim = onward
	pilot.styr({"dir":Vector2.ZERO,"yaw":atan2(aim.x,aim.z),"pitch":atan2(aim.y,Vector2(aim.x,aim.z).length())-0.085,"knappar":0})
	await pilot.vanta(0.35)
	pilot.logg("LOOK %d m from %s camera %s" % [tag,game.varld.pos(),game.kam.position])
	await _still("foundry",tag,approach)
	pilot._mat_borja()


# Stay on the actual curved trail. Ring control points mirror district 6
# in karna/src/varld/ytter.rs. This script sends only client inputs.
func _coastal_road() -> Array[Vector2]:
	var route: Array[Vector2] = []
	var normal := (LADLES-HARBOUR).normalized().orthogonal() * -1.
	for index in range(1,33):
		var t := index / 32.0
		var deviation := 60. * smoothstep(0.1,0.35,t)
		if t >= 0.35: deviation = lerpf(60.,-108.,smoothstep(0.35,0.64,t))
		if t >= 0.64: deviation = -108. * (1.-smoothstep(0.64,0.90,t))
		route.append(HARBOUR.lerp(LADLES,t) + normal * deviation)
	return route

func _sample() -> void:
	if not game.inne: return
	var state: Dictionary = game.varld.natlage()
	var p: Vector3 = game.varld.pos()
	loaded[Vector2i(floori(p.x / 128.),floori(p.z / 128.))] = true
	largest = largest.max(Vector3i(state.terrain_tiles,state.collision_chunks,state.tile_jobs))

func _walk(point: Vector2, radius := 4.) -> void:
	var target := Vector3(point.x,game.varld.hojd(point.x,point.y),point.y)
	var arrived := func():
		var p: Vector3 = game.varld.pos()
		return pilot.platt(p,target) < radius and absf(p.y-target.y) < 4. and game.forut.lage == 0 and game.forut.hp > 0.
	var distance := point.distance_to(previous)
	# Sum the actual displacement of each leg separately. Do not count
	# joining the world, loading a save, or the gap between two sessions.
	var start: Vector3 = game.varld.pos()
	var departed: float = game.varld.tid()
	var started := Time.get_ticks_msec()
	var deadline := started + int((60.+distance/2.5)*2000./pilot.tempo)
	while not arrived.call():
		if not game.inne or game.forut.nere > 0. or Time.get_ticks_msec() > deadline:
			pilot.slapp()
			await pilot.fel("road blocked towards %s at %s" % [target, game.varld.pos()])
		var d: Vector3 = target - game.varld.pos()
		if pilot.val.has("foundry") and (not reverse or turn_metres > 0.):
			var progress := length+distance-Vector2(d.x,d.z).length()
			await _look(2.*turn_metres-progress if reverse else progress,d)
			if view_index == views.size():
				if not rolling: pilot._mat_slut("Foundry exit")
				pilot.slapp()
				game.avsluta(0)
				await pilot.vanta(1e9)
		if game.forut.id != sid or game.forut.rider >= 0 or game.forut.fast or game.forut.lage not in [0,1]:
			await pilot.fel("left the trail on a mount, wing or different character")
		# Save short bursts for the open road. Jog while recovering naturally.
		if game.forut.trott or game.forut.ork < 18. or d.length() < 8.: sprinting = false
		elif game.forut.ork > 85. and d.length() > 16.: sprinting = true
		pilot.styr({"dir":Vector2(d.x,d.z).normalized(),"yaw":atan2(d.x,d.z),"pitch":-0.12,"knappar":2 if sprinting else 0})
		await pilot.get_tree().process_frame
	pilot.slapp()
	var elapsed: float = game.varld.tid() - departed
	var moved: float = pilot.platt(start,game.varld.pos())
	if elapsed <= 0. or moved > elapsed * 6.7 + 1.:
		await pilot.fel("implausible road leg %.1f m in %.2f game seconds" % [moved,elapsed])
	ground_metres += moved
	travel_seconds += elapsed
	wall_ms += Time.get_ticks_msec() - started
	legs += 1
	length += distance
	previous = point

func _anchor(place: String) -> void:
	await pilot.vanta(0.7)
	_sample()
	var state: Dictionary = game.varld.natlage()
	pilot.logg("%s at %s · %d tiles · %d collision chunks · %d queued" % [
		place,game.varld.pos(),state.terrain_tiles,state.collision_chunks,state.tile_jobs])
	pilot.krav("arrived on foot at " + place, game.forut.id == sid and game.forut.hp > 0. and game.forut.lage == 0)
	await pilot.bild(place.replace(" ","_"))

func _reopen(point: Vector2) -> void:
	var before: Vector3 = game.varld.pos()
	game.lamna_varlden()
	await pilot.vanta(1.0)
	await pilot.borja(PROFILE)
	await pilot.vanta(1.)
	var now: Vector3 = game.varld.pos()
	pilot.logg("reopened %s · before %s · after %s · ID %d" % [point,before,now,game.forut.id])
	pilot.krav("same traveller and position after server restart", game.forut.id == sid and before.distance_to(now)<1. and pilot.platt(now,Vector3(point.x,0,point.y))<6.)
	pilot.krav("no pledge or objective imposed on return",not game.mer.valt and game.hud.riktmarke.is_empty())

# Follow the worker on their normal round until the real Talk prompt
# selects them. A passer-by or mount can be closer. Never press twice.
func _listen(worker: String, key: String) -> void:
	var deadline := Time.get_ticks_msec() + 22000
	while true:
		if not game.inne or game.forut.id != sid or game.forut.nere > 0. or Time.get_ticks_msec() > deadline:
			await pilot.fel("could not approach %s at %s · %s" % [worker,game.varld.pos(),game.varld.anvand_nu()])
		var d := Vector2.ZERO
		for actor in game.varld.skyltar(game.varld.pos(),48):
			if actor.namn == worker:
				var delta: Vector3 = actor.pos - game.varld.pos()
				d = Vector2(delta.x,delta.z)
				break
		var prompt: Array = game.varld.anvand_nu()
		if prompt.size() >= 2 and prompt[0] == "prata" and prompt[1] == worker and d.length() < 1.65: break
		if d.is_zero_approx(): pilot.slapp()
		else: pilot.styr({"dir":d.normalized(),"yaw":atan2(d.x,d.y),"pitch":-0.1,"knappar":0})
		await pilot.get_tree().process_frame
	pilot.slapp()
	pilot.hort.clear()
	pilot.tryck("anvand",true)
	Input.flush_buffered_events()
	await pilot.get_tree().process_frame
	await pilot.vanta(0.13)
	pilot.tryck("anvand",false)
	Input.flush_buffered_events()
	deadline = Time.get_ticks_msec() + 2500
	while game.inne and not pilot.hort.has(key) and Time.get_ticks_msec() < deadline:
		await pilot.get_tree().process_frame
	var line: Array = game.hud.pratare
	pilot.logg("%s at %s · events %s · %s" % [worker,game.varld.pos(),pilot.hort,line])
	pilot.krav(worker + " · " + key,pilot.hort.has(key) and line[0] == worker and line[1] == Text.t(key) and line[2] > 0.)
	await pilot.vanta(0.35)
	var jobs: Array = game.menyer.arbeten()
	pilot.krav(worker + " leaves the choice open",not game.mer.valt and game.menyer.skarm == "" and game.hud.riktmarke.is_empty() and not jobs.is_empty() and jobs.all(func(job): return not job.aktiv and not job.kand and not job.klar))

func run(prov: Node) -> void:
	pilot = prov
	game = prov.spel
	pilot.start_ms = Time.get_ticks_msec()
	pilot.tempo = float(pilot.val.get("tempo","1"))
	trace = OS.get_user_data_dir().path_join("coast-%d.samples" % Time.get_ticks_usec())
	game.extra_server = ["--tempo",str(pilot.tempo),"--stream-samples",trace]
	if FileAccess.file_exists("user://min.varld"): await pilot.fel("use a fresh local profile for the coastal walk")
	rolling = pilot.val.has("foundry") and pilot.val.has("rolling")
	reverse = pilot.val.has("foundry") and pilot.val.has("reverse")
	if rolling and reverse: await pilot.fel("reverse is a still survey only")
	if rolling:
		# Suppress the appearance photograph during setup as well.
		pilot.val.erase("ut")
		pilot.resprov = true
	await pilot._choose_origin(1)
	if rolling: pilot.resprov = false
	await pilot.borja(PROFILE)
	await pilot.vanta(2.)
	sid = game.forut.id
	pilot.krav("unpledged arrival at Old Kettle",not game.mer.valt and game.varld.pos().distance_to(Vector3(4.,10.,578.))<1.6)
	if OS.get_cmdline_user_args()[0] == "pace":
		await _pace()
		return
	var watch := Timer.new()
	pilot.add_child(watch)
	watch.timeout.connect(_sample)
	watch.start(0.5)
	var road := _coastal_road()
	var lane: PackedVector2Array = game.varld.foundry_lane()
	if rolling:
		print("ROLLING start %.3f s · focused=%s" % [Time.get_ticks_usec()/1000000.,DisplayServer.window_is_focused()])
		pilot.get_tree().process_frame.connect(process.tick)
		if DisplayServer.get_name() != "headless":
			RenderingServer.render_loop_enabled = true
			RenderingServer.frame_post_draw.connect(draws.tick)
	elif pilot.val.has("foundry"):
		centre_line.append(HOME)
		centre_line.append_array(lane)
		centre_line.append(TURN[0])
		var folder: String = pilot.val.get("ut","user://")
		var file := folder.path_join("reverse-camera.jsonl" if reverse else "foundry-camera.jsonl")
		poses = FileAccess.open(file,FileAccess.WRITE)
		if not poses: await pilot.fel("could not open camera log " + file)
		print("CAMERA LOG ",file)
		if not reverse: pilot._mat_borja()
	lane[0] = VERGE
	lane = PackedVector2Array(STREET) + lane
	if pilot.val.has("crew") and not pilot.val.has("foundry"):
		pilot.resprov = true
		var first := STREET.size()
		var stops := {first:["Iona Cole","casting_rim"],first+2:["Bea Law","casting_haul"],
			first+7:["Ren Shale","casting_strip"],first+9:["Joss Vane","casting_sail"]}
		for i in lane.size():
			await _walk(lane[i])
			if stops.has(i): await _listen(stops[i][0],stops[i][1])
		await _walk(TURN[0])
		await _anchor("The Bellfoundry")
		watch.stop()
		pilot.krav("all four visits and the yard on foot",lane.size()>9+STREET.size() and game.forut.rider<0 and not game.mer.valt and game.hud.riktmarke.is_empty())
		print("CREW %s: %d of %d checks" % ["DONE" if pilot.antal_fel == 0 else "FAILED",pilot.antal_krav-pilot.antal_fel,pilot.antal_krav])
		game.avsluta(0 if pilot.antal_fel == 0 else 1)
		return
	for q in lane: await _walk(q)
	if reverse:
		# Approach on foot, turn beyond the gate, then take the same
		# nominal stations in descending order. Never relocate the camera.
		await _walk(TURN[0])
		await _walk(TURN[0].lerp(TURN[1],0.25))
		turn_metres = length
		views.reverse()
		lane.reverse()
		pilot._mat_borja()
		await _walk(TURN[0])
		for q in lane: await _walk(q)
		await _walk(HOME + Vector2(4,6))
		await pilot.fel("return survey ended before the last station")
	for q in TURN: await _walk(q)
	await _anchor("Greasewater")
	for q in road: await _walk(q)
	await _anchor("Ladles")
	await _reopen(LADLES)
	road.reverse()
	for q in road.slice(1): await _walk(q)
	await _walk(HARBOUR)
	await _anchor("Greasewater return")
	await _reopen(HARBOUR)
	watch.stop()
	var peak := Vector3i.ZERO
	var samples := 0
	if FileAccess.file_exists(trace):
		for line in FileAccess.get_file_as_string(trace).split("\n",false):
			var fields := line.split(" ",false)
			if fields.size() != 4: continue
			peak = peak.max(Vector3i(int(fields[1]),int(fields[2]),int(fields[3])))
			samples += 1
	print("COAST route %.0f m · %d distinct 128 m squares · %d server samples" % [length,loaded.size(),samples])
	print("COAST travel %.1f m in %.1f game s and %.1f wall s over %d legs" % [ground_metres,travel_seconds,wall_ms/1000.,legs])
	print("CLIENT peak tiles %d · collision chunks %d · pending jobs %d" % [largest.x,largest.y,largest.z])
	print("SERVER peak active cells %d · populated cells %d · collision chunks %d" % [peak.x,peak.y,peak.z])
	pilot.krav("continuous road and both crossings of the district boundary",length > 5400. and ground_metres > 5400. and loaded.size() >= 26 and legs == lane.size()+TURN.size()+2*road.size())
	pilot.krav("resident client terrain stays local",largest.x > 0 and largest.y > 0 and largest.y < 260 and largest.z <= 12)
	pilot.krav("server samples include active and populated cells",samples > 100 and peak.x > 0 and peak.y > 0 and peak.z > 0)
	pilot.krav("cold ground retires outside the active set",peak.z <= peak.x*4+128)
	print("COAST %s: %d of %d checks" % ["DONE" if pilot.antal_fel == 0 else "FAILED",pilot.antal_krav-pilot.antal_fel,pilot.antal_krav])
	game.avsluta(0 if pilot.antal_fel == 0 else 1)

# Measure only steady strides on the first stretch of the real road.
# The same forward input stays down across the three changes of pace.
func _pace() -> void:
	for q: Vector2 in NORTH: await _walk(q, 2.5)
	var start: Vector3 = game.varld.pos()
	var direction := Vector2(0.,-1.)
	var aim := atan2(direction.x,direction.y)
	var deadline := Time.get_ticks_msec() + 60000
	var sprint_start := 0.
	for gait in [["walk",4096,5.,6.],["jog",0,9.,6.],["sprint",2,24.,2.5]]:
		var began: float = game.varld.tid()
		if gait[0] == "sprint": sprint_start = began
		var sampling := false
		var at := Vector3.ZERO
		var time := 0.
		while true:
			if not game.inne or Time.get_ticks_msec() >= deadline: await pilot.fel("lost the road measuring " + str(gait[0]))
			pilot.styr({"dir":direction,"yaw":aim,"pitch":-0.12,"knappar":gait[1]})
			await pilot.get_tree().process_frame
			if game.forut.lage != 0 or game.forut.rider >= 0: await pilot.fel("expected a grounded traveller")
			if not sampling and game.varld.tid()-began >= 0.75:
				at = game.varld.pos()
				time = game.varld.tid()
				sampling = true
			if pilot.val.has("trace") and sampling:
				pilot.logg("pace trace %.3f %s %s walk=%s" % [game.varld.tid()-time,game.varld.pos(),game.forut.fart,game.walking])
			if sampling and game.varld.tid()-time >= gait[3]: break
		var duration: float = game.varld.tid()-time
		var metres: float = pilot.platt(at,game.varld.pos())
		var speed := metres * 3.6 / duration
		pilot.logg("PACE %s %.2f km/h over %.2f m in %.2f game s" % [gait[0],speed,metres,duration])
		pilot.krav("%s steady speed" % gait[0], absf(speed-float(gait[2])) < float(gait[2])*0.1)
	while game.inne and not game.forut.trott and game.varld.tid()-sprint_start < 10.:
		if Time.get_ticks_msec() > deadline: await pilot.fel("sprint never exhausted")
		await pilot.get_tree().process_frame
	if not game.inne: await pilot.fel("lost connection during sprint")
	var burst: float = game.varld.tid()-sprint_start
	pilot.logg("PACE exhaustion after %.2f game s at %s" % [burst,game.varld.pos()])
	pilot.krav("sprint exhausts a fresh traveller",game.forut.trott and game.forut.ork < 5. and burst > 4. and burst < 8.)
	await pilot.vanta(0.7/pilot.tempo)
	var velocity: Vector3 = game.forut.fart
	pilot.krav("held sprint slows to a jog",Vector2(velocity.x,velocity.z).length() < 2.8 and game.forut.ork < 10.)
	pilot.slapp()
	await pilot.vanta(1./pilot.tempo)
	pilot.krav("rest restores stamina gradually",game.forut.ork > 10. and game.forut.ork < game.forut.maxork * 0.5)
	await pilot.vanta(4./pilot.tempo)
	pilot.krav("fully recovered on the road",game.forut.ork == game.forut.maxork and pilot.platt(start,game.varld.pos()) > 44. and game.forut.id == sid)
	print("PACE %s: %d of %d checks" % ["DONE" if pilot.antal_fel == 0 else "FAILED",pilot.antal_krav-pilot.antal_fel,pilot.antal_krav])
	game.avsluta(0 if pilot.antal_fel == 0 else 1)
