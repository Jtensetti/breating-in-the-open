extends RefCounted
## Start with a new traveler and a fresh save on the western route from Kite's End.
## Use the same mouse and keyboard events as the northbound test.
## Run "hav harvest onward" to work the quarry and reach the next island.

static func _ga(prov: Node, mal: Vector3) -> void:
	var framme := func(): return prov.platt(prov.spel.varld.pos(), mal) < 1.1
	if not await prov.spela_mot("ga", mal, framme, 12., "", false):
		await prov.fel("could not reach " + str(mal))
	await prov.vanta(0.25)

static func _flyg(prov: Node, brunn: Vector3, mal: Vector3, namn: String) -> void:
	var spel: Node = prov.spel
	var riktning := atan2(mal.x - brunn.x, mal.z - brunn.z)
	prov.styr({"dir": Vector2.ZERO, "yaw": riktning, "pitch": -0.15, "knappar": 0})
	await prov.vanta(0.35)
	await prov.bild("hav_" + namn + "_vent")
	# The server clock advances while the player waits for wind.
	var grans := Time.get_ticks_msec() + 66000
	while true:
		if Time.get_ticks_msec() > grans: await prov.fel("no outgoing pressure wave")
		if not spel.inne: await prov.fel("lost connection at the vent")
		var fas := fposmod(spel.varld.tid(), 60.)
		if fas >= 4. and fas <= 12. and spel.forut.ork > 95.: break
		await prov.vanta(0.15)
	if spel.varld.uppvind() <= 10.: await prov.fel("the vent provided no lift")
	prov.logg("launch from %s at t=%.2f" % [spel.varld.pos(), spel.varld.tid()])
	var topp: float = mal.y + 16. + 0.23 * prov.platt(brunn, mal)
	var stiger := true
	var glid := false
	var foto := false
	var hogst := brunn.y
	var hp: float = spel.forut.hp
	grans = Time.get_ticks_msec() + 50000
	while Time.get_ticks_msec() < grans:
		await prov.get_tree().process_frame
		await prov._kontrollera_flygkort(false)
		if not spel.inne: await prov.fel("lost connection in flight")
		var p: Vector3 = spel.varld.pos()
		var fart: Vector3 = spel.forut.fart
		hogst = maxf(hogst, p.y)
		if spel.forut.lage == 2: glid = true
		if glid and spel.forut.lage == 3: await prov.fel("started climbing during the glide")
		if glid and spel.forut.lage == 0: break
		if stiger and p.y >= topp: stiger = false
		if p.y < brunn.y - 1. or (not stiger and p.y < mal.y - 0.6):
			await prov.fel("missed the western route at " + str(p))
		var sikte := brunn if stiger else mal
		var d := Vector2(sikte.x - p.x, sikte.z - p.z)
		# Release directional input early to give the wing room to slow down.
		var styr := d - Vector2(fart.x, fart.z) * 0.43
		if styr.length() < 0.85: styr = Vector2.ZERO
		var dyk := not stiger and d.length() < 5. and p.y > mal.y + 17.
		var pitch := -0.15 if stiger else clampf(atan2(mal.y - p.y, d.length()), -0.8, 0.12)
		prov.styr({"dir": styr, "yaw": riktning, "pitch": pitch, "knappar": 0 if dyk else 1})
		if not foto and not stiger and d.length() < 88.:
			foto = true
			prov._boka_flygkort("hav_" + namn + "_glide")
	prov.slapp()
	await prov._kontrollera_flygkort(true)
	await prov.vanta(0.45)
	var slut: Vector3 = spel.varld.pos()
	prov.logg("landed at %s, peak altitude %.1f, stamina %.1f" % [slut, hogst, spel.forut.ork])
	if not glid or not foto or spel.forut.lage != 0 or slut.distance_to(mal) >= 4.:
		await prov.fel("unsafe landing near " + str(mal))
	prov.krav("gained altitude on the wing", hogst >= topp)
	prov.krav("landed without taking damage", spel.forut.hp >= hp)
	# Look towards the buildings from the landing site.
	prov.styr({"dir": Vector2.ZERO, "yaw": 3.25, "pitch": -0.13, "knappar": 0})
	await prov.vanta(0.6)
	await prov.bild("hav_" + namn + "_land")

## Use the armor test's resource query to find the nearest rock.
## Verify that the rock disappears and the server credits the harvest.
static func _bryt(prov: Node) -> void:
	var spel: Node = prov.spel
	var sten: Vector3 = spel.varld.narmast(2)
	if prov.platt(sten, Vector3(-62,352,304)) > 22. or sten.y < 352.:
		await prov.fel("no mineable rock in the quarry")
	var nara := func(): return prov.platt(spel.varld.pos(), sten) < 2.45 and absf(spel.varld.pos().y - sten.y) < 1.8
	if not await prov.spela_mot("ga", sten, nara, 12., "", false):
		await prov.fel("could not reach the rock on foot")
	await prov.vanta(0.35)
	var fore: int = spel.menyer.antal(2)
	var grans := Time.get_ticks_msec() + 7000
	while Time.get_ticks_msec() < grans and spel.menyer.antal(2) == fore:
		var sikt: Vector3 = sten - spel.varld.pos()
		for knapp in [4, 0]:
			prov.styr({"dir": Vector2.ZERO, "yaw": atan2(sikt.x,sikt.z), "pitch": -0.32, "knappar": knapp})
			await prov.vanta(0.08)
	prov.slapp()
	await prov.vanta(0.5)
	prov.krav("received two stones", spel.menyer.antal(2) == fore+2)
	prov.krav("harvested rock removed from the world", spel.varld.narmast(2) != sten)
	await prov.bild("hav_23_quarry")

static func kor(prov: Node) -> void:
	prov.start_ms = Time.get_ticks_msec()
	prov.tempo = 1.0
	await prov.borja("Wester")
	await prov.vanta(4.)
	if prov.spel.varld.pos().distance_to(Vector3(112, 330, 318)) > 2.:
		await prov.fel("this test needs a new traveler at Kite's End")
	var start := Vector3(143, 330, 295)
	for p: Vector3 in [Vector3(115,330,312), Vector3(120,330,302), Vector3(128,330,298), start]:
		await _ga(prov, p)
	await _flyg(prov, start, Vector3(-60.3,352,318.28), "23")
	if prov.val.has("harvest") or prov.val.has("skord"): await _bryt(prov)
	if prov.val.has("onward") or prov.val.has("vidare"):
		var byte := Vector3(-60.7,352,299.9)
		await _ga(prov, byte)
		await _flyg(prov, byte, Vector3(-175.55,362,243.58), "24")
	print("HAV %s: %d of %d checks" % ["DONE" if prov.antal_fel == 0 else "FAILED", prov.antal_krav - prov.antal_fel, prov.antal_krav])
	prov.spel.avsluta(0 if prov.antal_fel == 0 else 1)
