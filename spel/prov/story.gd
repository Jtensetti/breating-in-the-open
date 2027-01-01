extends RefCounted
## The long story in the running client, told through the same conversations a
## player has. Walks the last steps to each host and presses the real buttons.
## Between places the save is edited while the world is closed. That moves the
## traveller, sets the clock and stands in for instance wins, which the full
## playthrough covers. Errands, choices and pay are always settled by the server.
## Run with: godot --path spel -- story ut=<folder>
const NAME := "Story walker"
static var p: Node

static func run(pilot: Node) -> void:
	p = pilot
	p.start_ms = Time.get_ticks_msec()
	p.tempo = 1.0
	await p.borja(NAME)
	await p.vanta(1.5)
	await _at(37)
	await _meet(37)
	p.krav("Etta keeps the stamp to herself with a stranger", not _offers(56))
	await _at(37, "'$.journal.klara', json('[37]')")
	await _meet(37)
	p.krav("Etta brings up the stamp once the names are sorted", _offers(56))
	await p.bild("etta_offers")
	await _open(56)
	await p.bild("stamp_offer")
	await p._val(Text.t("ar_ta"))
	p.krav("the stamp is in the journal and not solved", _job(56).aktiv and not _job(56).redo)
	await _at(5)
	await _meet(5)
	p.spel.menyer.stang_allt()
	await _at(55)
	await _meet(55)
	await p.bild("ephra")
	p.krav("Ephra says nothing of the sheet before Etta has heard", not _offers(57))
	await _settle(37, 56, false)
	await _take(55, 57)
	p.krav("no pillar, no answer", not _job(57).redo)
	await _at(55, "'$.mer.klarat', 64")
	await _pay(55, 57, true)
	p.krav("paid in frostglass", p.spel.menyer.antal(_glass()) >= 2)
	await _take(55, 58)
	await p.bild("sheet_ephra")
	await _take(37, 59)
	await p.bild("sheet_etta")
	p.krav("both people are still asking", _job(58).aktiv and _job(59).aktiv)
	await _settle(55, 58, false)
	p.krav("one answer withdraws the other", _job(58).klar and not _job(59).aktiv and not _job(59).oppet)
	await _at(37)
	await _meet(37)
	p.krav("Etta no longer asks and talks about the copy", not _offers(59) and not _offers(61) and _says("She’s even drawn the smudge"))
	await p.bild("etta_after")
	await _take(55, 60)
	p.krav("the last chapter waits below", _job(60).aktiv and not _job(60).redo)
	await _at(55, "'$.mer.klarat', 320")
	await _pay(55, 60, false)
	await _at(55)
	await _meet(55)
	p.krav("Ephra reads four names", _says("Aven Bell. Edric May. Neris Hale. Kit Lorn."))
	await p.bild("four_names")
	await _take(4, 62)
	await p.bild("table")
	p.krav("the table asks for soup", not _job(62).redo)
	# A home with its first errand done has more to tell.
	await _at(0, "'$.journal.klara', json('[0,1,37,56,57,58,60]')")
	await _meet(0)
	p.krav("Nella has a pillar and a neighbour on her mind", _offers(66) and _offers(70) and not _offers(63))
	await p.bild("nella")
	# These two wait for the sky.
	for wait in [[17, 74, "rain", 1750.0, 2000.0], [26, 75, "night", 1641.6, 2217.6]]:
		for due: bool in [false, true]:
			await _at(wait[0], "'$.journal.klara', json('[17,26]')", wait[3 + int(due)])
			await p.vanta(6.0)
			await _meet(wait[0])
			if not _job(wait[1]).aktiv:
				await _open(wait[1])
				await p._val(Text.t("ar_ta"))
				await _meet(wait[0])
			p.krav("%s %s" % [wait[2], "has come" if due else "has not come"], _job(wait[1]).mal[0].ok == due)
			await _open(wait[1])
			await p.bild(wait[2] + ("_yes" if due else "_no"))
			p.spel.menyer.stang_allt()
	var n: int = p.antal_krav
	print("STORY %s: %d of %d checks" % ["DONE" if p.antal_fel == 0 else "FAILED", n - p.antal_fel, n])
	p.spel.avsluta(0 if p.antal_fel == 0 else 1)

## Everything a home asks for after its first errand, on foot and with no edits
## to the save: walk to the instance, clear it, walk home and be paid.
## Run with: godot --path spel -- origins practice=1 errands=1 home=<1..4>
static func errands(pilot: Node, i: int, home: Vector3, elder: Vector3) -> void:
	p = pilot
	var ground := func(q: Vector2) -> Vector3: return Vector3(q.x, p.spel.varld.hojd(q.x, q.y), q.y)
	var pillar: Vector2 = p.spel.tabeller.regioner[i].mitt
	# Crow's Rest and Reedle each lost something in the other's hills.
	var cave: int = [0, 1, 3, 2][i]
	var work := [[[-1, 63, 65, 64][i], ground.call(p.spel.tabeller.dungeons[cave]), cave], [66 + i, ground.call(pillar - pillar.normalized() * 9.0), 4 + i]]
	for w in work:
		if w[0] >= 0:
			await _meet(i)
			await _open(w[0])
			await p._val(Text.t("ar_ta"))
			p.krav("%s · taken, not solved" % _job(w[0]).titel, _job(w[0]).aktiv and not _job(w[0]).redo)
		await p.ga_till(w[1], p.spel.tabeller.mallar[w[2]].namn[0], 4.5)
		await p.rensa(w[2])
		await p.ga_till(elder, "home", 4.0)
		if w[0] < 0: continue
		await _pay(i, w[0], false)
		await _meet(i)
		await p.bild("home_%d_%d" % [i, w[0]])
		p.krav("%s · spoken of afterwards" % _job(w[0]).titel, _says(_job(w[0]).svar))
		p.spel.menyer.stang_allt()
	if i != 0: return
	# The Bellfoundry pays in the next people's reed, so Nella's errand can be run.
	var trust := _trust()
	await _meet(0)
	await _open(70)
	await p._val(Text.t("ar_ta"))
	var there: Array = _job(1).pos
	await p.ga_till(Vector3(there[0], there[1], there[2]), "Brindlewick", 4.0)
	await _meet(1)
	p.spel.menyer.stang_allt()
	await p.ga_till(elder, "home", 4.0)
	await _pay(0, 70, false)
	await p.vanta(0.5)
	p.krav("the two homes trust each other a little more", _trust() > trust + 0.5)

## Read from the save. Players are only shown whole steps of trust.
static func _trust() -> float:
	var out := []
	OS.execute("sqlite3", [ProjectSettings.globalize_path("user://min.varld"), "SELECT json_extract(data,'$.par[0]') FROM kv WHERE nyckel='samhalle'"], out)
	return float(out[0])

static func _job(nr: int) -> Dictionary: return p._jobb(nr)
static func _glass() -> int:
	for id in p.spel.tabeller.saker:
		if p.spel.menyer.saknamn(id) == "Frostglass": return id
	return -1
static func _offers(nr: int) -> bool:
	var t: String = _job(nr).titel
	return p.knapp(t) != null or p.knapp("✓  " + t) != null
static func _says(line: String) -> bool:
	return p.spel.menyer.find_children("*", "Label", true, false).any(func(l): return line in l.text)
static func _open(nr: int) -> void:
	var t: String = _job(nr).titel
	await p._val(t if p.knapp(t) else "✓  " + t)

## Close the world, edit the save, open it again beside this host.
static func _at(nr: int, edit := "", clock := -1.0) -> void:
	var at: Array = _job(nr).pos
	p.spel.menyer.stang_allt()
	p.spel.lamna_varlden()
	await p.vanta(1.5)
	var sql := "UPDATE kar SET data=json_set(data,'$.pos',json('[%f,%f,%f]')%s);" % [at[0] + 2.6, at[1] + 0.3, at[2] + 1.2, "," + edit if edit else ""]
	if clock >= 0.0: sql += "UPDATE kv SET data='%f' WHERE nyckel='tid';" % clock
	var out := []
	if OS.execute("sqlite3", [ProjectSettings.globalize_path("user://min.varld"), sql], out, true) != 0: await p.fel("could not edit the save: %s" % str(out))
	await p.borja(NAME)
	await p.vanta(1.5)

static func _meet(nr: int) -> void:
	var at: Array = _job(nr).pos
	var spot := Vector3(at[0], at[1], at[2])
	p.spel.menyer.stang_allt()
	if not await p.spela_mot("ga", spot, func(): return p.platt(p.spel.varld.pos(), spot) < 1.6, 20, "", false): await p.fel("could not reach %s" % _job(nr).namn)
	await p.vanta(0.35)
	var to: Vector3 = spot - p.spel.varld.pos()
	p.styr({"dir": Vector2.ZERO, "yaw": atan2(to.x, to.z), "pitch": -0.05, "knappar": 0})
	await p.vanta(0.35)
	var who: Array = p.spel.varld.anvand_nu()
	await p._verktygstryck("anvand", nr)
	if p.spel.menyer.skarm != "arbete": await p.fel("no conversation with %s, found %s" % [_job(nr).namn, who])

static func _take(host: int, nr: int) -> void:
	await _at(host)
	await _meet(host)
	await _open(nr)
	await p._val(Text.t("ar_ta"))
	await _meet(host)
	if _offers(nr): await _open(nr)
	p.krav("%s · taken" % _job(nr).titel, _job(nr).aktiv)

static func _settle(host: int, nr: int, goods: bool) -> void:
	await _at(host)
	await _pay(host, nr, goods)

static func _pay(host: int, nr: int, goods: bool) -> void:
	await _meet(host)
	if _offers(nr): await _open(nr)
	await p._val(_job(nr).vara if goods else _job(nr).lon)
	p.krav("%s · settled" % _job(nr).titel, _job(nr).klar and not _job(nr).aktiv)
