extends RefCounted
## A market visit through normal movement and interaction keys. Use an
## isolated world. No crafted packets, teleports, inventory or NPC overrides.
static func visit(p: Node) -> void:
	var game: Node = p.spel
	p.start_ms = Time.get_ticks_msec()
	p.tempo = 1.0
	await p.borja("Alpine")
	await p.vanta(3.)
	var islands: Array = game.tabeller.atlas.oar
	var names := {}
	for island in islands: names[island[0]] = true
	p.krav("all 178 islands have distinct names", names.size() == 178 and not names.has(""))
	var terms: Dictionary = islands[0][5]
	await p._walk_square(Vector3(117.,330.,313.),1.)
	await p._walk_square(Vector3(127.,330.,313.),1.)
	var destination := Vector3.INF
	for actor in game.varld.skyltar(game.varld.pos(),48):
		if actor.namn == terms.worker:
			destination = Vector3(actor.pos.x,330.,actor.pos.z)
			break
	if not destination.is_finite(): await p.fel("no bell hanger in the market")
	p.logg("market round near %s" % destination)
	await p._walk_square(destination,1.35)
	var before: int = game.menyer.antal(terms.give)
	var owned: int = game.menyer.antal(terms.receive)
	var label := Text.t("island_deal",[terms.count,game.menyer.saknamn(terms.give),game.menyer.saknamn(terms.receive)])
	for trade in [false,true]:
		var options: Array = game.varld.anvand_nu()
		if options.size() < 2 or options[1] != terms.worker:
			await p.fel("wrong market interaction %s at %s" % [options,game.varld.pos()])
		await p._verktygstryck("anvand")
		if game.menyer.skarm != "island": await p.fel("missing local conversation")
		p.krav("the worker offers an optional trade",p.knapp(label) != null)
		if trade:
			await p._val(label)
		else:
			await p.bild("hollis")
			await p._val(Text.t("ar_hej"))
			p.krav("listening costs nothing",game.menyer.antal(terms.give) == before and game.menyer.antal(terms.receive) == owned)
	await p.vanta(0.6)
	p.krav("one exchange at the displayed rate",game.menyer.antal(terms.give) == before-terms.count and game.menyer.antal(terms.receive) == owned+1)
	p.krav("no pledge, job or bearing",not game.mer.valt and game.hud.riktmarke.is_empty() and not p._jobb(5).aktiv)
	var door := Vector3(132.5,330.,311.9)
	var centre := Vector3(136.,330.,312.)
	await p._walk_square(door,0.44)
	p.styr({"dir":Vector2.ZERO,"yaw":1.6,"pitch":-0.09,"knappar":0})
	await p.vanta(0.45)
	await p.bild("mill_door")
	await p._walk_square(centre,0.57)
	p.krav("crossed the mill threshold",game.forut.lage==0 and p.platt(game.varld.pos(),centre)<0.6)
	p.styr({"dir":Vector2.ZERO,"yaw":1.6,"pitch":-0.12,"knappar":0})
	await p.vanta(0.5)
	await p.bild("mill_inside")
	game.lamna_varlden()
	await p.borja("Alpine")
	await p.vanta(1.2)
	p.krav("reopened indoors with the traded goods",p.platt(game.varld.pos(),centre)<0.6 and game.menyer.antal(terms.give) == before-terms.count and game.menyer.antal(terms.receive) == owned+1)
	await p._walk_square(door,0.63)
	p.krav("left the same doorway on foot",game.forut.lage==0 and p.falls==0)
	print("ISLANDER %s: %d of %d checks" % ["DONE" if p.antal_fel == 0 else "FAILED",p.antal_krav-p.antal_fel,p.antal_krav])
	if p.val.has("harbours") and p.antal_fel == 0:
		game.lamna_varlden()
		p.antal_krav = 0
		await p.hav()
		return
	game.avsluta(0 if p.antal_fel == 0 else 1)
