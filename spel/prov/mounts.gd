extends RefCounted
## One traveller looks for a wild animal, wins it alone, rides it, climbs off
## and whistles for it. Ordinary input only. Positions come from what is in sight.
## Run with: godot --path spel -- mounts home=1|2|4 ut=<folder>
const WALK := 4096
const SPRINT := 2
# Village, animal, name. Skerrick and Bellowram need more hands.
const HERDS := {1: [13, "copperjaw"], 2: [14, "gullump"], 4: [12, "brindlehorn"]}

static func run(p: Node) -> void:
	p.start_ms = Time.get_ticks_msec()
	p.tempo = 1.0
	var home := int(p.val.get("home", 4))
	var sort: int = HERDS[home][0]
	var name: String = HERDS[home][1]
	var game: Node = p.spel
	await p._choose_origin(home)
	await p.borja("Marlow")
	await p.vanta(3.0)
	p.krav("a new traveller owns no mount", game.mer.get("tam") == null)
	for attempt in 8:
		if await _approach(p, sort): break
		p.logg("attempt %d lost the %s" % [attempt + 1, name])
	p.krav("a quiet hand wins a seat on the %s" % name, game.forut.rider == sort)
	if game.forut.rider != sort: await p.fel("never got into the saddle")
	p.krav("sitting on it is not owning it", game.forut.tamjer > 0. and game.mer.get("tam") == null)
	await p.bild(name + "_1_first_ride")
	await _train(p)
	# The seat is earned in the simulation, the receipt comes from the ledger.
	var due := Time.get_ticks_msec() + 4000
	while game.mer.get("tam") == null and Time.get_ticks_msec() < due: await p.get_tree().process_frame
	p.krav("the first ride earns the %s" % name, game.forut.tamjer == 0. and game.mer.get("tam") != null)
	await p.vanta(0.5)
	var speeds := []
	for gait in [WALK, 0, SPRINT]:
		speeds.append(await _pace(p, gait))
		await p.bild("%s_%s" % [name, {WALK: "2_walk", 0: "3_trot", SPRINT: "4_rush"}[gait]])
	p.logg("%s speeds %.1f, %.1f and %.1f km/h" % [name, speeds[0], speeds[1], speeds[2]])
	p.krav("three gaits, each faster", speeds[0] < speeds[1] and speeds[1] < speeds[2])
	p.slapp(); await p.vanta(1.2)
	await _press(p, "anvand")
	p.krav("climbs off", game.forut.rider < 0)
	await p.vanta(1.5)
	await _press(p, "vissla")
	var called: Array = game.varld.mounts_near().filter(func(a): return a[0] == sort and p.platt(a[1], game.varld.pos()) < 6.)
	p.krav("a whistle brings it to the owner's side", not called.is_empty())
	await p.bild(name + "_5_whistle")
	# It stops a few steps away. Walk up to the saddle as anyone would.
	var due_ride := Time.get_ticks_msec() + 6000
	while not called.is_empty() and Time.get_ticks_msec() < due_ride:
		var prompt: Array = game.varld.anvand_nu()
		if prompt.size() > 0 and prompt[0] == "rid": break
		var d: Vector3 = called[0][1] - game.varld.pos()
		_steer(p, Vector2(d.x, d.z).normalized(), WALK)
		await p.get_tree().process_frame
	p.slapp()
	if not called.is_empty(): await _press(p, "anvand")
	p.krav("the owner mounts at once and has nothing left to prove", game.forut.rider == sort and game.forut.tamjer == 0.)
	print("MOUNTS %s: %d of %d checks" % ["DONE" if p.antal_fel == 0 else "FAILED", p.antal_krav - p.antal_fel, p.antal_krav])
	game.avsluta(0 if p.antal_fel == 0 else 1)

static func _press(p: Node, key: String) -> void:
	p.tryck(key, true); await p.vanta(0.13); p.tryck(key, false); await p.vanta(0.6)

static func _steer(p: Node, dir: Vector2, keys: int) -> void:
	p.styr({"dir": dir, "yaw": atan2(dir.x, dir.y), "pitch": -0.18, "knappar": keys})

static func _approach(p: Node, sort: int) -> bool:
	var game: Node = p.spel
	var nearest := func() -> Array:
		for a in game.varld.mounts_near(): if a[0] == sort: return a
		return []
	var herd: Array = nearest.call()
	if herd.is_empty(): await p.fel("no animal of that kind in sight")
	await p.spela_mot("ga", herd[1], func():
		var a: Array = nearest.call()
		return not a.is_empty() and p.platt(a[1], game.varld.pos()) < 9., 40., "", false)
	p.slapp(); await p.vanta(3.0)   # let it settle
	var until := Time.get_ticks_msec() + 30000
	while Time.get_ticks_msec() < until and game.inne:
		var a: Array = nearest.call()
		if a.is_empty(): return false
		if game.varld.anvand_nu().size() > 0 and game.varld.anvand_nu()[0] == "rid":
			p.slapp(); await p.vanta(0.25)
			await _press(p, "anvand")
			return game.forut.rider == sort
		# Aim for the flank and tail. Never cross in front of the head.
		var goal: Vector3 = a[1] - Vector3(sin(a[2]), 0, cos(a[2])) * 1.5
		var d: Vector3 = goal - game.varld.pos()
		_steer(p, Vector2(d.x, d.z).normalized(), WALK)
		await p.get_tree().process_frame
	return false

# Ride at a walk in the most open direction, then let the animal stop.
static func _train(p: Node) -> void:
	var game: Node = p.spel
	var until := Time.get_ticks_msec() + 45000
	var dir := Vector2.from_angle(0.6)
	var last: Vector3 = game.varld.pos(); var check := Time.get_ticks_msec() + 1500
	while game.inne and game.forut.tamjer > 0.011 and Time.get_ticks_msec() < until:
		_steer(p, dir, WALK)
		await p.get_tree().process_frame
		if Time.get_ticks_msec() > check:
			if p.platt(last, game.varld.pos()) < 1.: dir = dir.rotated(1.9)
			last = game.varld.pos(); check = Time.get_ticks_msec() + 1500
	p.slapp()
	while game.inne and game.forut.tamjer > 0. and Time.get_ticks_msec() < until: await p.get_tree().process_frame

# Best second of a straight run, in km/h. Turns away from walls.
static func _pace(p: Node, gait: int) -> float:
	var best := 0.; var dir := Vector2(sin(p.spel.yaw), cos(p.spel.yaw))
	for i in 5:
		var from: Vector3 = p.spel.varld.pos(); var t: float = p.spel.varld.tid()
		var until := Time.get_ticks_msec() + 1000
		while Time.get_ticks_msec() < until:
			_steer(p, dir, gait); await p.get_tree().process_frame
		var made: float = 3.6 * p.platt(from, p.spel.varld.pos()) / maxf(p.spel.varld.tid() - t, 0.1)
		if made < best * 0.5: dir = dir.rotated(1.9)
		best = maxf(best, made)
	return best
