extends RefCounted
## Looks into one room after another through the traveller's own camera. The
## save is edited between them, so this shows places and not journeys.
## Run with: godot --path spel -- rooms spots=<file> ut=<folder>
## Each line: name x y z facing_x facing_z clock
static func run(p: Node) -> void:
	p.start_ms = Time.get_ticks_msec()
	p.tempo = 1.0
	await p.borja("Trader")
	await p.vanta(1.5)
	var carry: GDScript = load("res://prov/trade.gd")
	carry.p = p
	for line in FileAccess.get_file_as_string(p.val.spots).split("\n", false):
		var w := line.split(" ")
		await carry._at(Vector3(float(w[1]), float(w[2]), float(w[3])), Vector2(float(w[4]), float(w[5])), "", float(w[6]))
		await p.vanta(4.0)
		p.slapp()
		await p.bild(w[0])
		var heard := {}
		for row: ResidentFigure in p.spel.residents._figures.values():
			if row.position.distance_to(p.spel.varld.pos()) < 9.0: heard[row] = true
		print("ROOM %s · %d people near" % [w[0], heard.size()])
	print("ROOMS DONE")
	p.spel.avsluta()
