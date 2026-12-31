extends RefCounted
## Walk to a spring and follow its water to the sea, by swimming and wading.
## Run with: godot --path spel -- river nr=4 home=4 tempo=4 ut=<folder>
static func run(p: Node) -> void:
	p.start_ms = Time.get_ticks_msec()
	p.tempo = float(p.val.get("tempo", "4"))
	var game: Node = p.spel
	game.extra_server = ["--tempo", str(p.tempo)]
	await p._choose_origin(int(p.val.get("home", 4)))
	await p.borja("Brook")
	await p.vanta(2.0)
	var nr := int(p.val.get("nr", 4))
	var course: Array = game.tabeller.atlas.waterlines.filter(func(r): return r[0] == nr)[0][1]
	var name := "river_%d" % nr
	var spring: Vector3 = course[0]
	if not await p.spela_mot("ga", spring, func(): return p.platt(game.varld.pos(), spring) < 14., 2400, "", false): await p.fel("could not find the spring")
	p.logg("at the spring %s" % spring)
	await _look(p, course[0], course[1], name + "_0_spring")
	var top := INF; var wet := 0; var climbed := 0.
	var shots := {course.size() / 3: "_1_upper", course.size() * 2 / 3: "_2_lower"}
	for j in course.size():
		var node: Vector3 = course[j]
		var until: int = Time.get_ticks_msec() + int(240000. / p.tempo)
		while p.platt(game.varld.pos(), node) > 3.:
			if game.forut.nere > 0.:
				# Something on the bank won. Wake, walk back and go on from here.
				p.logg("fell beside point %d" % j)
				if not await p.spela_mot("ga", node, func(): return game.forut.nere <= 0. and p.platt(game.varld.pos(), node) < 14., 2400, "", false): await p.fel("could not get back to point %d" % j)
				until = Time.get_ticks_msec() + int(240000. / p.tempo)
			if not game.inne or Time.get_ticks_msec() > until: await p.fel("the water stopped before point %d at %s" % [j, game.varld.pos()])
			var d: Vector3 = node - game.varld.pos()
			p.styr({"dir": Vector2(d.x, d.z).normalized(), "yaw": atan2(d.x, d.z), "pitch": -0.25, "knappar": 0})
			await p.get_tree().process_frame
		var y: float = game.varld.pos().y
		if j > 0: climbed = maxf(climbed, y - top)
		top = minf(top, y)
		if game.forut.lage == 4 or game.varld.ground_at(game.varld.pos()).x == 6: wet += 1
		if shots.has(j): await _look(p, node, course[mini(j + 1, course.size() - 1)], name + shots[j])
	p.logg("followed %d points, %d in the water, from %.1f m to %.1f m, highest step up %.2f m" % [course.size(), wet, spring.y, top, climbed])
	p.krav("water all the way from the spring", wet == course.size())
	p.krav("the water only runs down", climbed < 0.6)
	p.krav("the river ends in the sea", absf(top + 0.9) < 0.6)
	await _look(p, course[-2], course[-1], name + "_3_sea")
	print("RIVER %s: %d of %d checks" % ["DONE" if p.antal_fel == 0 else "FAILED", p.antal_krav - p.antal_fel, p.antal_krav])
	game.avsluta(0 if p.antal_fel == 0 else 1)

static func _look(p: Node, from: Vector3, to: Vector3, picture: String) -> void:
	p.styr({"dir": Vector2.ZERO, "yaw": atan2(to.x - from.x, to.z - from.z), "pitch": -0.12, "knappar": 0})
	await p.vanta(0.5)
	await p.bild(picture)
