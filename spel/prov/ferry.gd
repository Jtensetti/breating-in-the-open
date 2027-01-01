extends RefCounted
## Walk from a quay to the landing stage, read the board, board the raft, stand
## still across the sound and walk ashore.
## Run with: godot --path spel -- ferry line=0 ut=<folder>
const TRADE := preload("res://prov/trade.gd")

static func run(p: Node) -> void:
	p.start_ms = Time.get_ticks_msec()
	p.tempo = 1.0
	TRADE.p = p
	await p.borja("Trader")
	await p.vanta(1.5)
	var line := int(p.val.get("line", 0)); var game: Node = p.spel
	var from: PackedVector2Array = game.varld.ferry_stage(line)
	var to: PackedVector2Array = game.varld.ferry_stage((line + 1) % 12)
	var quay := from[0] - from[2] * 8.0
	await TRADE._at(Vector3(quay.x, game.varld.hojd(quay.x, quay.y), quay.y), from[2], "", float(p.val.get("clock", 5040.0)))
	await p.bild("quay")
	await _walk(p, from[1] - from[2] * 3.2, 40.0)
	p.krav("the stage is open to the end", (game.varld.anvand_nu() + [""])[0] == "ferry")
	p.tryck("anvand", true); await p.vanta(0.13); p.tryck("anvand", false); await p.vanta(0.6)
	p.krav("the board names both neighbours", game.hud.pratare[1].length() > 20)
	p.logg(game.hud.pratare[1])
	await p.bild("board")
	# The raft for the next port lies on the right of the stage.
	var side := Vector2(-from[2].y, from[2].x)
	var until := Time.get_ticks_msec() + 900000
	while Time.get_ticks_msec() < until:
		var r: Array = game.varld.ferry_raft(line)
		if r[1] == line and r[2] > 25.0: break
		await p.vanta(0.5)
	await p.bild("moored")
	await _walk(p, from[1] - from[2] * 3.2 + side * 3.4, 15.0)
	var me: Vector3 = game.varld.pos()
	p.krav("aboard", absf(me.y - 0.72) < 0.15)
	var photo := 0
	while Time.get_ticks_msec() < until:
		var r: Array = game.varld.ferry_raft(line); me = game.varld.pos()
		if p.platt(me, r[0]) > 5.0 or me.y < 0.4: break
		var share := 1.0 - Vector2(me.x, me.z).distance_to(to[1]) / from[1].distance_to(to[1])
		if photo == 0 and share > 0.12 or photo == 1 and share > 0.5:
			photo += 1; await p.bild("under_way_%d" % photo)
		if r[1] == (line + 1) % 12: break
		await p.vanta(0.25)
	p.krav("carried across without a step", game.varld.ferry_raft(line)[1] == (line + 1) % 12 and me.y > 0.4)
	await p.bild("arrived")
	await _walk(p, to[1] - to[2] * 3.2, 15.0)
	await _walk(p, to[0] - to[2] * 8.0, 40.0)
	me = game.varld.pos()
	p.krav("ashore at the next port", Vector2(me.x, me.z).distance_to(to[0] - to[2] * 8.0) < 2.5)
	await p.bild("ashore")
	print("FERRY %s: %d of %d checks" % ["DONE" if p.antal_fel == 0 else "FAILED", p.antal_krav - p.antal_fel, p.antal_krav])
	game.avsluta(0 if p.antal_fel == 0 else 1)

static func _walk(p: Node, goal: Vector2, seconds: float) -> void:
	var until := Time.get_ticks_msec() + int(seconds * 1000)
	while Time.get_ticks_msec() < until:
		var me: Vector3 = p.spel.varld.pos(); var left := goal - Vector2(me.x, me.z)
		if left.length() < 0.7: break
		var d := left.normalized()
		p.styr({"dir": d, "yaw": atan2(d.x, d.y), "pitch": -0.15, "knappar": 0})
		await p.get_tree().process_frame
	p.slapp()
