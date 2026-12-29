extends RefCounted
## A market visit through normal movement and interaction keys. Use an
## isolated world. No crafted packets, teleports, inventory or NPC overrides.
static func visit(p: Node) -> void:
	if p.val.has("school"):
		await school(p)
		return
	var game: Node = p.spel
	p.start_ms = Time.get_ticks_msec()
	p.tempo = 1.0
	await p.borja("Alpine")
	await p.vanta(3.)
	var islands: Array = game.tabeller.atlas.oar
	var names := {}
	for island in islands: names[island[0]] = true
	p.krav("all 180 islands have distinct names", names.size() == 180 and not names.has(""))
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

# Enter from the square with no journal work, then reopen the same traveller
# and a stranger. No position overrides or server-side fixture commands.
static func school(p: Node) -> void:
	var game: Node = p.spel
	p.start_ms = Time.get_ticks_msec()
	p.tempo = 1.0
	await p.borja("Finch")
	await p.vanta(2.)
	var id: int = game.forut.id
	var job: Dictionary = p._jobb(37)
	if job.is_empty():
		await p.fel("the Low Ferry clerk is missing")
		return
	p.krav("no school clue on arrival", not job.kand and not job.aktiv and not job.mal[0].ok and not job.mal[1].ok)
	await p._walk_square(Vector3(112.6,330.,311.),0.65)
	await p._walk_square(Vector3(112.6,330.,301.),0.68)
	await p._walk_square(Vector3(106.,330.,298.),0.45)
	await p.vanta(0.7)
	job = p._jobb(37)
	p.krav("read the school rail on foot", job.mal[0].ok and "Under the school rail" in str(game.varld.field_notes()) and game.forut.lage == 0 and p.falls == 0)
	p.krav("the school and its clerk are still unknown", not job.mal[1].ok and not job.kand and not job.aktiv and not job.redo and game.hud.riktmarke.is_empty())
	await p.bild("gate_school_rail")
	await p._walk_square(Vector3(112.6,330.,301.),0.65)
	await p._walk_square(Vector3(112.6,330.,311.),0.65)
	game.lamna_varlden()
	await p.borja("Finch")
	await p.vanta(1.3)
	job = p._jobb(37)
	p.krav("the inscription survived away from the gate", game.forut.id == id and game.varld.pos().z > 308. and job.mal[0].ok and not job.aktiv and "Under the school rail" in str(game.varld.field_notes()))
	await p._walk_square(Vector3(117.,330.,313.),0.8)
	await p._walk_square(Vector3(127.,330.,313.),0.8)
	await p._walk_square(Vector3(127.,330.,305.),0.62)
	await p._verktygstryck("anvand",5)
	await p._val(Text.t("ask_rail"))
	var receipt := false
	for label in game.menyer.find_children("*","Label",true,false):
		if label.visible and label.text == Text.t("school_receipt"): receipt = true
	p.krav("Mara remembers the receipt without giving an order", receipt and not p._jobb(5).aktiv and not p._jobb(37).aktiv and game.hud.riktmarke.is_empty())
	await p._val(Text.t("ar_hej"))
	game.lamna_varlden()
	await p.borja("Plover")
	await p.vanta(1.3)
	job = p._jobb(37)
	p.krav("a second traveller has no inherited evidence", game.forut.id != id and not job.mal[0].ok and not job.mal[1].ok and not job.kand and not p._jobb(5).has("school") and "Under the school rail" not in str(game.varld.field_notes()))
	print("SCHOOL %s: %d of %d checks" % ["DONE" if p.antal_fel == 0 else "FAILED",p.antal_krav-p.antal_fel,p.antal_krav])
	game.avsluta(0 if p.antal_fel == 0 else 1)
