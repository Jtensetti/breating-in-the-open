extends RefCounted
## One traveller goes through every ordinary movement with the camera to the
## side, so a film shows the body. Ordinary input only. Add film=<folder>.
## Run with: godot --path spel -- motion [home=1..4] film=<folder> ut=<folder>
const WALK := 4096
const SPRINT := 2
const JUMP := 1
const ROLL := 32
const ROLLING := 6   # karna::kropp::Lage::Rulla

static func run(p: Node) -> void:
	p.start_ms = Time.get_ticks_msec()
	p.tempo = 1.0
	if p.val.has("home"): await p._choose_origin(int(p.val.home))
	await p.borja("Marlow")
	await p.vanta(2.0)
	var side: float = p.spel.yaw
	await _part(p, "idle", side, 0, 0, 7.0)
	var speeds := []
	for gait in [["walk", WALK], ["run", 0], ["sprint", SPRINT]]:
		speeds.append(await _part(p, gait[0], side, 1, gait[1], 2.2))
		await _part(p, gait[0] + " to rest", side, 0, gait[1] & WALK, 1.3)
		await _part(p, gait[0] + " back", side, -1, gait[1], 2.2)
		await _part(p, "turn at a " + gait[0], side, 1, gait[1], 1.2)
		await _part(p, "rest", side, 0, 0, 1.0)
	p.logg("walk %.2f, run %.2f, sprint %.2f m/s" % speeds)
	p.krav("three gaits, each faster", speeds[0] < speeds[1] and speeds[1] < speeds[2])
	var ground: float = p.spel.varld.pos().y
	await _part(p, "jump", side, 0, JUMP, 0.15)
	var top := ground
	var until := Time.get_ticks_msec() + 1600
	while Time.get_ticks_msec() < until:
		top = maxf(top, p.spel.varld.pos().y); await p.get_tree().process_frame
	p.krav("a jump leaves the ground and lands", top > ground + 0.5 and absf(p.spel.varld.pos().y - ground) < 0.6)
	await _part(p, "running jump", side, 1, JUMP, 0.9)
	await _part(p, "rest", side, 0, 0, 1.2)
	for i in 3:
		p.logg("MOTION strike %d" % (i + 1))
		p.tryck("slag", true); await p.vanta(0.12); p.tryck("slag", false); await p.vanta(0.5)
	await _part(p, "rest", side, 0, 0, 1.0)
	# A roll needs a way to go.
	var before: Vector3 = p.spel.varld.pos()
	await _part(p, "roll", side, -1, ROLL, 0.12)
	var rolled := false
	until = Time.get_ticks_msec() + 700
	while Time.get_ticks_msec() < until:
		rolled = rolled or p.spel.forut.lage == ROLLING; await p.get_tree().process_frame
	p.krav("a roll carries the body along", rolled and p.platt(before, p.spel.varld.pos()) > 1.5)
	await _part(p, "rest", side, 0, 0, 0.8)
	p.logg("MOTION guard"); p.tryck("parera", true); await p.vanta(1.2); p.tryck("parera", false); await p.vanta(0.8)
	print("MOTION %s: %d of %d checks" % ["DONE" if p.antal_fel == 0 else "FAILED", p.antal_krav - p.antal_fel, p.antal_krav])
	p.spel.avsluta(0 if p.antal_fel == 0 else 1)

# Move across the view: 1 right, -1 left, 0 stand. Returns metres per second.
static func _part(p: Node, what: String, side: float, way: int, keys: int, length: float) -> float:
	p.logg("MOTION " + what)
	var from: Vector3 = p.spel.varld.pos()
	var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() < t0 + int(length * 1000):
		p.styr({"dir": Vector2(-cos(side), sin(side)) * way, "yaw": side, "pitch": -0.12, "knappar": keys})
		await p.get_tree().process_frame
	p.slapp()
	return p.platt(from, p.spel.varld.pos()) * 1000. / (Time.get_ticks_msec() - t0)
