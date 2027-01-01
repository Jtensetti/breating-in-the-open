extends RefCounted
## Ride 2.4 km of road in each of the outer districts on a Brindlehorn of one's
## own, and write down every place where the ground, the road or the rider stops
## being continuous. The save is edited between districts, never along a road.
## Run with: godot --path spel -- journey meter=1 from=0 to=11 ut=<folder>
const SPRINT := 2
const TRADE := preload("res://prov/trade.gd")

static func run(p: Node) -> void:
	p.start_ms = Time.get_ticks_msec()
	p.tempo = 1.0
	TRADE.p = p
	await p.borja("Trader")
	await p.vanta(1.5)
	var roads := FileAccess.get_file_as_string("res://prov/routes.txt").split("\n", false)
	for i in range(int(p.val.get("from", 0)), int(p.val.get("to", roads.size() - 1)) + 1):
		var row := roads[i].split("|")
		var way: Array[Vector2] = []
		for q in row[1].split(" ", false): way.append(Vector2(float(q.get_slice(",", 0)), float(q.get_slice(",", 1))))
		await _ride(p, i, row[0], way)
	print("JOURNEY %s: %d of %d checks" % ["DONE" if p.antal_fel == 0 else "FAILED", p.antal_krav - p.antal_fel, p.antal_krav])
	p.spel.avsluta(0 if p.antal_fel == 0 else 1)

static func _ride(p: Node, nr: int, name: String, way: Array[Vector2]) -> void:
	var game: Node = p.spel
	var start := way[0]; var on := (way[1] - start).normalized()
	await TRADE._at(Vector3(start.x, game.varld.hojd(start.x, start.y), start.y), on, "UPDATE kar SET data=json_set(data,'$.mer.tam','Ragbock');", 4720.0 + nr)
	p.krav("%s · owns a mount" % name, game.mer.get("tam") != null)
	p.tryck("vissla", true); await p.vanta(0.13); p.tryck("vissla", false); await p.vanta(0.8)
	var until := Time.get_ticks_msec() + 12000
	while game.forut.rider < 0 and Time.get_ticks_msec() < until:
		var near: Array = game.varld.mounts_near().filter(func(a): return p.platt(a[1], game.varld.pos()) < 9.0)
		if (game.varld.anvand_nu() + [""])[0] == "rid":
			p.slapp(); p.tryck("anvand", true); await p.vanta(0.13); p.tryck("anvand", false); await p.vanta(0.5)
		elif not near.is_empty():
			var d: Vector3 = near[0][1] - game.varld.pos()
			p.styr({"dir": Vector2(d.x, d.z).normalized(), "yaw": atan2(d.x, d.z), "pitch": -0.15, "knappar": 4096})
		await p.get_tree().process_frame
	p.krav("%s · in the saddle" % name, game.forut.rider >= 0)
	await p.bild("%02d_a" % nr)
	var meter: Node = p.find_children("*", "Node", false, false).filter(func(n): return n.has_method("mark")).pop_back()
	if meter: meter._clear()
	var t0 := Time.get_ticks_msec(); var metres := 0.0; var breaks := []; var stuck := 0; var told := 0
	var seen := t0
	var last: Vector3 = game.varld.pos(); var slow_from := t0; var slow_at := last; var photo := way.size() / 2
	for k in range(1, way.size()):
		var goal := way[k]; var due := Time.get_ticks_msec() + int(way[k - 1].distance_to(goal) * 400.0) + 15000
		while true:
			var me: Vector3 = game.varld.pos(); var left := goal - Vector2(me.x, me.z)
			if left.length() < 5.0: break
			if not game.inne or Time.get_ticks_msec() > due:
				breaks.append("gave up %.0f m from point %d at %s" % [left.length(), k, me])
				break
			# The body never falls through, and never jumps without having moved there.
			var step := Vector2(me.x - last.x, me.z - last.z).length()
			# 13 m/s is faster than any mount, so a slow frame alone is no jump.
			var spent := (Time.get_ticks_msec() - seen) / 1000.0; seen = Time.get_ticks_msec()
			if step > maxf(3.0, 13.0 * spent): breaks.append("jumped %.1f m in %.2f s at %s" % [step, spent, me])
			if me.y < game.varld.hojd(me.x, me.z) - 1.5 and game.varld.sheltered(me): breaks.append("under the ground at %s" % me)
			metres += step; last = me
			var dir := left.normalized()
			# A wall or a cart: go round it as a rider would.
			if Time.get_ticks_msec() - slow_from > 900:
				if p.platt(me, slow_at) < 1.5: stuck += 1
				slow_from = Time.get_ticks_msec(); slow_at = me
			if stuck > 0:
				var side := 1.0 if stuck % 4 < 2 else -1.0
				if stuck == 1: print("  ROUND at %s towards point %d" % [me, k])
				await _around(p, dir, side); stuck = 0 if p.platt(game.varld.pos(), me) > 4.0 else stuck + 1
				slow_from = Time.get_ticks_msec(); slow_at = game.varld.pos(); last = slow_at
				continue
			p.styr({"dir": dir, "yaw": lerp_angle(game.yaw, atan2(dir.x, dir.y), 0.08), "pitch": -0.12, "knappar": SPRINT})
			await p.get_tree().process_frame
		if breaks.size() > told:
			for b in breaks.slice(told): print("  BREAK ", b)
			told = breaks.size()
		if k % 10 == 0: p.logg("%s · point %d of %d · %.0f m" % [name, k, way.size() - 1, metres])
		if k == photo: await p.bild("%02d_b" % nr)
	p.slapp()
	var s := (Time.get_ticks_msec() - t0) / 1000.0
	print("ROAD %s · %.0f m in %.0f s · %.1f km/h · %d breaks" % [name, metres, s, metres / s * 3.6, breaks.size()])
	if meter: meter.mark(name)
	await p.bild("%02d_c" % nr)
	p.krav("%s · the road holds all the way" % name, breaks.is_empty())

static func _around(p: Node, dir: Vector2, side: float) -> void:
	for turn in [1.9, 0.9]:
		var d := dir.rotated(turn * side); var until := Time.get_ticks_msec() + 900
		while Time.get_ticks_msec() < until:
			p.styr({"dir": d, "yaw": atan2(d.x, d.y), "pitch": -0.12, "knappar": 0})
			await p.get_tree().process_frame
