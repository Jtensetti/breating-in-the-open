extends RefCounted
## Stand where the save stands, look towards a bearing, walk a little and look
## again, all through the traveller's own camera.
## Run with: godot --path spel -- visit name=<saved name> as=<picture> look=<degrees> ut=<folder>
static func run(p: Node) -> void:
	p.start_ms = Time.get_ticks_msec()
	p.tempo = 1.0
	await p.borja(p.val.get("name", "Marlow"))
	var label: String = p.val.get("as", "visit")
	var yaw := deg_to_rad(float(p.val.get("look", "0")))
	var ahead := Vector2(sin(yaw), cos(yaw))
	p.styr({"dir": Vector2.ZERO, "yaw": yaw, "pitch": -0.08, "knappar": 0})
	await p.vanta(5.0)
	await p.bild(label + "_a")
	var from: Vector3 = p.spel.varld.pos()
	var until := Time.get_ticks_msec() + 3500
	while Time.get_ticks_msec() < until:
		p.styr({"dir": ahead, "yaw": yaw, "pitch": -0.08, "knappar": 0})
		await p.get_tree().process_frame
	await p.bild(label + "_b")
	p.slapp()
	var to: Vector3 = p.spel.varld.pos()
	print("VISIT %s at %s, climate %s, %d residents, walked %.1f m, health %d" % [label, from, p.spel.varld.climate(from), p.spel.residents.count(), Vector2(to.x - from.x, to.z - from.z).length(), p.spel.forut.hp])
	p.spel.avsluta(0)
