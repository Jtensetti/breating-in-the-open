extends RefCounted
## A single traveller walks from Old Kettle to another port, reopens
## the same world and finds the way back. No spawning at a waypoint.
const HOME := Vector2(0,570)
const HARBOUR := Vector2(0,2688)
const LADLES := Vector2(-1344,2328)
const TURN := [Vector2(-280,744),Vector2(-300,760),Vector2(-354,696),
	Vector2(-430,788),Vector2(-426,991),Vector2(-373,1178),Vector2(-242,1281),
	Vector2(-92,1338),Vector2(0,1360),Vector2(0,1560),Vector2(0,2090),
	Vector2(0,2470),HARBOUR]
const PROFILE := "Northglass"
var pilot: Node
var game: Node
var trace: String
var previous := HOME
var length := 0.
var largest := Vector3i.ZERO
var loaded := {}
var sid := 0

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
	# Keep walking past hostile patrols instead of chasing them off the trail.
	var deadline := Time.get_ticks_msec() + int((60.+distance/3.)*2000./pilot.tempo)
	while not arrived.call():
		if not game.inne or game.forut.nere > 0. or Time.get_ticks_msec() > deadline:
			pilot.slapp()
			await pilot.fel("road blocked towards %s at %s" % [target, game.varld.pos()])
		var d: Vector3 = target - game.varld.pos()
		var sprint: bool = game.forut.ork > 24. and d.length() > 8.
		pilot.styr({"dir":Vector2(d.x,d.z).normalized(),"yaw":atan2(d.x,d.z),"pitch":-0.12,"knappar":2 if sprint else 0})
		await pilot.get_tree().process_frame
	pilot.slapp()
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

func run(prov: Node) -> void:
	pilot = prov
	game = prov.spel
	pilot.start_ms = Time.get_ticks_msec()
	pilot.tempo = float(pilot.val.get("tempo","1"))
	trace = OS.get_user_data_dir().path_join("coast-%d.samples" % Time.get_ticks_usec())
	game.extra_server = ["--tempo",str(pilot.tempo),"--stream-samples",trace]
	if FileAccess.file_exists("user://min.varld"): await pilot.fel("use a fresh local profile for the coastal walk")
	await pilot._choose_origin(1)
	await pilot.borja(PROFILE)
	await pilot.vanta(2.)
	sid = game.forut.id
	pilot.krav("unpledged arrival at Old Kettle",not game.mer.valt and game.varld.pos().distance_to(Vector3(4.,10.,578.))<1.6)
	var watch := Timer.new()
	pilot.add_child(watch)
	watch.timeout.connect(_sample)
	watch.start(0.5)
	var road := _coastal_road()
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
	print("CLIENT peak tiles %d · collision chunks %d · pending jobs %d" % [largest.x,largest.y,largest.z])
	print("SERVER peak active cells %d · populated cells %d · collision chunks %d" % [peak.x,peak.y,peak.z])
	pilot.krav("continuous road and both crossings of the district boundary",length > 5400. and loaded.size() >= 26)
	pilot.krav("resident client terrain stays local",largest.x > 0 and largest.y > 0 and largest.y < 260 and largest.z <= 12)
	pilot.krav("server samples include active and populated cells",samples > 100 and peak.x > 0 and peak.y > 0 and peak.z > 0)
	pilot.krav("cold ground retires outside the active set",peak.z <= peak.x*4+128)
	print("COAST %s: %d of %d checks" % ["DONE" if pilot.antal_fel == 0 else "FAILED",pilot.antal_krav-pilot.antal_fel,pilot.antal_krav])
	game.avsluta(0 if pilot.antal_fel == 0 else 1)
