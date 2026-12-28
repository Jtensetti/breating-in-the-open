extends RefCounted
## Start with a new traveler and a fresh save on the western route from Kite's End.
## Use the same mouse and keyboard events as the northbound test.
## Run "hav harvest onward" to work the quarry and reach the next island.

static func _ga(prov: Node, mal: Vector3) -> void:
	await prov._walk_square(mal, 1.1, 27.)

static func _flyg(prov: Node, brunn: Vector3, mal: Vector3, namn: String, hearth := false) -> void:
	var spel: Node = prov.spel
	var riktning := atan2(mal.x - brunn.x, mal.z - brunn.z)
	prov.styr({"dir": Vector2.ZERO, "yaw": riktning, "pitch": -0.15, "knappar": 0})
	await prov.vanta(0.35)
	await prov.bild("hav_" + namn + "_vent")
	# Choose a departure window by waiting for the actual server clock.
	# For the hearth route, the grates must stay still for the entire flight.
	var grans := Time.get_ticks_msec() + 66000
	while true:
		if Time.get_ticks_msec() > grans: await prov.fel("no outgoing pressure wave")
		if not spel.inne: await prov.fel("lost connection at the vent")
		var fas := fposmod(spel.varld.tid(), 60.)
		var window := (fas >= 27. and fas <= 33.) if hearth else (fas >= 4. and fas <= 12.)
		if window and spel.forut.ork > 95.: break
		await prov.vanta(0.15)
	if hearth:
		prov.krav("steady lift beside the pot", spel.varld.uppvind() > 6. and spel.varld.uppvind() < 9.)
	elif spel.varld.uppvind() <= 10.: await prov.fel("the vent provided no lift")
	prov.logg("launch from %s at t=%.2f" % [spel.varld.pos(), spel.varld.tid()])
	var topp: float = maxf(brunn.y + 13., mal.y + 16. + 0.23 * prov.platt(brunn, mal))
	if hearth: topp = brunn.y + 14.5
	var stiger := true
	var diving := false
	var final_approach := false
	var glid := false
	var foto := false
	var hogst := brunn.y
	var hp: float = spel.forut.hp
	grans = Time.get_ticks_msec() + 50000
	while Time.get_ticks_msec() < grans:
		await prov.get_tree().process_frame
		await prov._kontrollera_flygkort(false)
		if not spel.inne: await prov.fel("lost connection in flight")
		if hearth and fposmod(spel.varld.tid(),60.) < 26.:
			await prov.fel("a pressure wave reached the flight path")
		var p: Vector3 = spel.varld.pos()
		var fart: Vector3 = spel.forut.fart
		hogst = maxf(hogst, p.y)
		if spel.forut.lage == 2: glid = true
		if glid and spel.forut.lage == 3: await prov.fel("started climbing during the glide")
		if glid and spel.forut.lage == 0:
			if prov.val.has("trace"): prov.logg("touchdown at %s, velocity %s" % [p, fart])
			break
		if stiger and p.y >= topp: stiger = false
		if (stiger and p.y < brunn.y - 1.) or (not stiger and p.y < mal.y - 0.6):
			await prov.fel("missed the air route at " + str(p))
		var sikte := brunn if stiger else mal
		var d := Vector2(sikte.x - p.x, sikte.z - p.z)
		# Release directional input early to give the wing room to slow down.
		var travel := Vector2(fart.x, fart.z)
		var styr := d - travel * 0.46
		if styr.length() < 0.85: styr = Vector2.ZERO
		# A 2.6/s wing response uses nearly 0.4 seconds of vertical travel
		# to arrest a dive. Reserve a further input and network margin,
		# especially on accelerated test worlds. The player gets no assists.
		var height := p.y - mal.y
		var pull_up := maxf(32., 12. - (0.72 + 0.15 * prov.tempo) * fart.y)
		if diving and (height <= pull_up or d.length() > 3.5):
			diving = false
			final_approach = true
			if prov.val.has("trace"): prov.logg("opening wing at %s, velocity %s" % [p, fart])
		elif not diving and not final_approach and not stiger and height > pull_up + 9. and d.length() < 3. and travel.length() < 4.:
			diving = true
			if prov.val.has("trace"): prov.logg("folding wing at %s, velocity %s" % [p, fart])
		var pitch := -0.15 if stiger else clampf(atan2(mal.y - p.y, d.length()), -0.8, 0.12)
		# Release jump a step above the ground on a slow final approach.
		# Reasserting a held key after losing focus can otherwise jump again.
		var step_down := not stiger and height < 0.55 and fart.y < 0. and fart.y > -4. and d.length() < 2.
		prov.styr({"dir": styr, "yaw": riktning, "pitch": pitch, "knappar": 0 if diving or step_down else (4097 if d.length() < 15. else 1)})
		if not foto and not stiger and d.length() < (45. if hearth else 88.) and spel.forut.lage == 2:
			foto = true
			prov._boka_flygkort("hav_" + namn + "_glide")
	prov.slapp()
	# Deliver the release before encoding the flight frame.
	await prov.get_tree().process_frame
	await prov._kontrollera_flygkort(true)
	await prov.vanta(0.45)
	var slut: Vector3 = spel.varld.pos()
	prov.logg("landed at %s, peak altitude %.1f, stamina %.1f" % [slut, hogst, spel.forut.ork])
	if not glid or not foto or spel.forut.lage != 0 or slut.distance_to(mal) >= 4.:
		await prov.fel("unsafe landing near " + str(mal))
	prov.krav("gained altitude on the wing", hogst >= topp)
	if spel.forut.hp < hp: prov.logg("lost health on " + namn + " from " + str(hp) + " to " + str(spel.forut.hp))
	prov.krav("landed without taking damage", spel.forut.hp >= hp)
	# Look towards the buildings from the landing site.
	prov.styr({"dir": Vector2.ZERO, "yaw": 3.25, "pitch": -0.13, "knappar": 0})
	await prov.vanta(0.6)
	await prov.bild("hav_" + namn + "_land")

## From Fen's cooking pot to the eastern outcrop, while both grates are quiet.
static func hearth_crossing(prov: Node, grate: Vector3) -> void:
	var game: Node = prov.spel
	var fire := grate + Vector3(4.29,0,6.63)
	prov.styr({"dir":Vector2.ZERO, "yaw":atan2(4.29,6.63), "pitch":-0.18, "knappar":0})
	await prov.vanta(0.35)
	await prov.bild("reedwake_fire")
	await prov._walk_square(fire + Vector3.LEFT,0.42)
	prov.krav("embers within reach at Reedwake", game.varld.material_nu() == 1)
	await _flyg(prov,fire,Vector3(163.,324.,264.5),"hearth",true)
	prov.krav("crossed on fire alone while the grates were quiet", game.forut.lage == 0 and not prov._jobb(9).aktiv)
	if prov.val.has("revisit"):
		var traveller: int = game.forut.id
		var vent := Vector3(161.2,324.,260.2)
		await prov._walk_square(vent,0.9)
		await _flyg(prov,vent,Vector3(120.,330.,289.),"home")
		await prov._walk_square(Vector3(110.,330.,311.),1.,16.)
		prov.styr({"dir":Vector2.ZERO,"yaw":3.235,"pitch":-0.10,"knappar":0})
		await prov.vanta(0.35)
		await prov.bild("bridge_return")
		prov._mat_borja()
		await prov._walk_square(Vector3(108.,330.,271.),1.,16.)
		prov._mat_slut("across the bridge on return")
		prov.krav("returned unpledged to the same bridge",game.forut.id == traveller and not game.mer.valt and prov.falls == 0 and absf(game.varld.pos().y - 330.) < 0.6)
	print("HEARTH %s: %d of %d checks" % ["DONE" if prov.antal_fel == 0 else "FAILED", prov.antal_krav-prov.antal_fel,prov.antal_krav])
	if prov.val.has("tour") and prov.antal_fel == 0:
		game.lamna_varlden()
		prov.antal_krav = 0
		await prov.origins()
		return
	game.avsluta(0 if prov.antal_fel == 0 else 1)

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
	if prov.val.has("south"):
		prov.tempo = float(prov.val.get("tempo","1"))
		prov.spel.extra_server = ["--tempo",str(prov.tempo)]
	await prov.borja("Wester")
	await prov.vanta(4.)
	if prov.spel.varld.pos().distance_to(Vector3(112, 330, 318)) > 2.:
		await prov.fel("this test needs a new traveler at Kite's End")
	var start := Vector3(143, 330, 295)
	for p: Vector3 in [Vector3(115,330,312), Vector3(120,330,302), Vector3(128,330,298), start]:
		await _ga(prov, p)
	if prov.val.has("south"):
		await _detour(prov, start)
		return
	await _flyg(prov, start, Vector3(-60.3,352,318.28), "23")
	if prov.val.has("harbours"):
		var game: Node = prov.spel
		prov.styr({"dir":Vector2.ZERO,"yaw":2.76,"pitch":-0.18,"knappar":0})
		await prov.vanta(0.65)
		await prov.bild("sawtooth")
		var west := Vector3(-55.,352.,296.)
		await prov._walk_square(west,1.3,18.)
		prov.styr({"dir":Vector2.ZERO,"yaw":2.02,"pitch":-0.25,"knappar":0})
		await prov.vanta(0.55)
		await prov.bild("spring")
		await prov._walk_square(Vector3(-54.,352.,293.8),0.7)
		await prov._walk_square(Vector3(-50.44,352.,293.8),0.65)
		prov.krav("standing on the bridge above the spring",game.forut.lage==0 and game.varld.pos().y>353.)
		prov.styr({"dir":Vector2.ZERO,"yaw":3.14,"pitch":-0.25,"knappar":0})
		await prov.vanta(0.55)
		await prov.bild("springhead")
		await prov._walk_square(Vector3(-46.6,352.,293.8),0.85)
		prov.krav("reached the eastern bank",game.forut.lage==0 and prov.falls==0)
		prov.styr({"dir":Vector2.ZERO,"yaw":-1.42,"pitch":-0.19,"knappar":0})
		await prov.vanta(0.55)
		await prov.bild("return_bank")
	if prov.val.has("harvest") or prov.val.has("skord"): await _bryt(prov)
	if prov.val.has("onward") or prov.val.has("vidare"):
		var byte := Vector3(-60.7,352,299.9)
		await _ga(prov, byte)
		await _flyg(prov, byte, Vector3(-175.55,362,243.58), "24")
	print("HAV %s: %d of %d checks" % ["DONE" if prov.antal_fel == 0 else "FAILED", prov.antal_krav - prov.antal_fel, prov.antal_krav])
	prov.spel.avsluta(0 if prov.antal_fel == 0 else 1)

# A complete optional outing with a fresh character. No position edits, fast travel
# or special equipment. Bearings come from the public atlas and the actual journal.
static func _vent(i: int, island: Array) -> Vector3:
	var d: Vector2 = [Vector2(3.9,-1.6),Vector2(-3.8,-1.8),Vector2(-1.9,-3.8),Vector2(1.3,-4.1)][i%4]
	if i == 11: d = Vector2(6,-9)
	return Vector3(island[1].x+d.x, island[2], island[1].y+d.y)

static func _detour(prov: Node, start: Vector3) -> void:
	var islands: Array = prov.spel.tabeller.atlas.oar
	var from := start
	var visits := 0
	var identity: int = prov.spel.forut.id
	var price: int = prov.spel.menyer.antal(0)
	for i in [20,11,21,22,7,112,113,114,115,116,117,116,133,116]:
		var data: Array = islands[i]
		var to := Vector3(data[1].x+0.05*data[3],data[2],data[1].y+0.42*data[3])
		if i == 11: to = Vector3(8,240,567)
		prov.logg("bound for island %d" % i)
		await _flyg(prov,from,to,"south_%d_%d" % [i,visits])
		if i == 116:
			visits += 1
			var job: Dictionary = prov._jobb(30)
			var q: Array = job.pos
			var resident := Vector3(q[0],q[1],q[2])
			if visits == 1:
				prov.krav("no assignment before meeting Joby",not job.aktiv and not job.kand and not job.redo)
				await prov._walk_square(resident,1.45)
				await prov._verktygstryck("anvand")
				await prov._val(Text.t("ask_job"))
				await prov.bild("joby_request")
				await prov._val(Text.t("ar_ta"))
				prov.krav("accepted the pie investigation",prov._jobb(30).aktiv)
			elif visits == 2:
				prov.krav("the table is only part of the story",job.mal[0].ok and not job.redo)
			else:
				prov.krav("the roost explains the missing pie",job.redo and job.mal[1].first)
				await prov._walk_square(resident,1.45)
				await prov._verktygstryck("anvand")
				await prov._val(job.lon)
				prov.krav("Joby paid the same traveller",identity == prov.spel.forut.id and prov._jobb(30).klar and prov.spel.menyer.antal(0) == price+22)
				break
		elif i == 117 or i == 133:
			var spot: Vector3 = prov.spel.varld.picnic_spots()[0 if i == 117 else 1]
			await prov._walk_square(spot + Vector3.BACK*2.7,0.7)
			prov.styr({"dir":Vector2.ZERO,"yaw":PI,"pitch":-0.36,"knappar":0})
			await prov.vanta(0.7)
			await prov.bild("breadboard" if i == 117 else "briar_hook")
			prov.krav("inspected the right landmark",prov._jobb(30).mal[0 if i == 117 else 1].ok)
		from = _vent(i,data)
		await prov._walk_square(from,0.9)
	print("DETOUR %s: %d of %d checks" % ["DONE" if prov.antal_fel == 0 else "FAILED", prov.antal_krav-prov.antal_fel,prov.antal_krav])
	prov.spel.avsluta(0 if prov.antal_fel == 0 else 1)
