extends RefCounted
## One traveller per home village carries water, frost and embers from the
## square to the ground nearby. Every step is ordinary input. The pilot only
## reads what the client shows: the bed, the field on it, sounds and carried stock.
## Run with: godot --path spel -- nature [home=0] ut=<folder>
enum { FIRE, WET, ICE, CHAR, STEAM }
const BELLOWS := 1
const TONGS := 2
const FLASK := 3
const SCOOP := 4
# Mark id in karna::kemi, name, step sound, tile centre. Flat patches near each square.
const BEDS := [
	[[0, "grass", "step_grass", Vector2(5, 551)], [3, "ash", "step_sand", Vector2(5, 579)]],
	[[4, "sand", "step_sand", Vector2(-637, -23)], [10, "clay", "step_mud", Vector2(-583, -67)]],
	[[12, "gravel", "step_gravel", Vector2(37, -639)], [2, "snow", "step_snow", Vector2(59, -697)]],
	[[14, "ore", "step_ore", Vector2(627, -11)], [11, "soil", "steg", Vector2(575, -87)], [1, "heather", "step_grass", Vector2(589, -5)]]]
const PEOPLE := ["Juniper", "Linseed", "Beryl", "Quince"]

static func run(p: Node) -> void:
	p.start_ms = Time.get_ticks_msec()
	p.tempo = 1.0
	if p.val.has("harm"):
		await _harm(p)
		return
	var only := int(p.val.get("home", -1))
	for i in 4:
		if only >= 0 and i != only: continue
		await p._choose_origin(i + 1)
		await p.borja(PEOPLE[i])
		await p.vanta(2.0)
		for bed in BEDS[i]: await _bed(p, i, bed)
		p.spel.lamna_varlden()
	print("NATURE %s: %d of %d checks" % ["DONE" if p.antal_fel == 0 else "FAILED", p.antal_krav - p.antal_fel, p.antal_krav])
	p.spel.avsluta(0 if p.antal_fel == 0 else 1)

## harm=1: the traveller walks into a fire of their own making and puts it out.
static func _harm(p: Node) -> void:
	await p._choose_origin(1)
	await p.borja(PEOPLE[0])
	await p.vanta(2.0)
	await _supply(p, 0)
	var v: Node = p.spel.varld
	# The peace of the village spares everybody, so look for dry grass beyond it.
	var tile := Vector3.INF
	for step in range(20, 260, 2):
		var at := Vector3(5, 0, 551 - step)
		at.y = v.hojd(at.x, at.z)
		if v.ground_at(at) == Vector2i(0, -1) and Vector2(at.x, at.z).distance_to(Vector2(0, 570)) > 196.0:
			tile = at
			break
	p.krav("dry grass outside the village", tile != Vector3.INF)
	await p._walk_square(tile + Vector3.BACK * 2., 0.39, 90.)
	await p._tool_shot(TONGS, tile)
	await p.vanta(0.35)
	p.krav("the grass burns", v.ground_at(tile).y == FIRE)
	var whole: float = p.spel.forut.hp
	# Grass burns out in seconds and the fire creeps on, so follow it.
	for i in 40:
		if int(p.spel.forut.st) & 1: break
		var me: Vector3 = v.pos()
		var near := Vector3.INF
		for x in range(-4, 5): for z in range(-4, 5):
			var at := me + Vector3(x * 2., 0, z * 2.)
			if v.ground_at(at).y == FIRE and me.distance_to(at) < me.distance_to(near): near = at
		if near == Vector3.INF: break
		var way := near - me
		p.styr({"dir": Vector2(way.x, way.z).normalized(), "yaw": atan2(way.x, way.z), "pitch": -0.1, "knappar": 0})
		await p.vanta(0.1)
	p.styr({"dir": Vector2.ZERO, "yaw": PI, "pitch": -0.1, "knappar": 0})
	p.krav("the fire takes hold of the coat", int(p.spel.forut.st) & 1 == 1)
	await p.vanta(0.4)
	await p.bild("harm_1_burning")
	p.krav("and it hurts", p.spel.forut.hp < whole)
	await p._walk_square(tile + Vector3.BACK * 6., 0.6, 20.)
	await p.vanta(6.0)
	await p.bild("harm_2_out")
	p.krav("away from the fire the flames die", int(p.spel.forut.st) & 1 == 0)
	print("HARM %s: %d of %d checks" % ["DONE" if p.antal_fel == 0 else "FAILED", p.antal_krav - p.antal_fel, p.antal_krav])
	p.spel.avsluta(0 if p.antal_fel == 0 else 1)

static func _supply(p: Node, i: int) -> void:
	var home: Array = p.spel.varld.worksites()[i]
	for item in [[home[0], FLASK], [p.spel.tabeller.byar[i], TONGS], [home[1], SCOOP]]:
		var at: Vector3 = item[0] if item[0] is Vector3 else Vector3(item[0].x, home[0].y, item[0].y)
		if p.spel.forut.mangd[item[1] - 1] == 3: continue
		await p._walk_square(at, 1.1, 30.)
		p.styr({"dir": Vector2.ZERO, "yaw": PI, "pitch": 0.0, "knappar": 0})
		await p.vanta(0.25)
		await p._verktygstryck("hamta")
		p.krav("home %d fills tool %d at its own source" % [i, item[1]], p.spel.forut.verktyg == item[1] and p.spel.forut.mangd[item[1] - 1] == 3)

static func _bed(p: Node, i: int, bed: Array) -> void:
	await _supply(p, i)
	var v: Node = p.spel.varld
	var tile := Vector3(bed[3].x, v.hojd(bed[3].x, bed[3].y), bed[3].y)
	var before: int = Ljud.spelade.get(bed[2], 0)
	await p._walk_square(tile + Vector3.BACK * 2., 0.39, 90.)
	p.krav("%s: the bed is what it looks like" % bed[1], v.ground_at(tile).x == bed[0])
	p.krav("%s: its own footstep" % bed[1], Ljud.spelade.get(bed[2], 0) > before)
	await p._aim_at_worksite(FLASK, tile)
	await p.bild("%s_0_dry" % bed[1])
	if bed[0] in [0, 1]:
		# Wild fire can close in on the cloud from every side. Then steam has
		# nowhere to go, so start again on the same bed a few steps away.
		for aside: Vector3 in [Vector3.ZERO, Vector3.LEFT * 8., Vector3.RIGHT * 8.]:
			var at := tile + aside
			if v.ground_at(at) != Vector2i(bed[0], -1): continue
			if aside != Vector3.ZERO: await p._walk_square(at + Vector3.BACK * 2., 0.39, 20.)
			await _use(p, bed[1], TONGS, at, FIRE, "1_fire", "a dry bed catches fire")
			await _use(p, bed[1], FLASK, at, STEAM, "2_steam", "water turns the fire to steam")
			if await _blow(p, bed[1], at): return
			p.logg("%s: fire on every side of the cloud" % bed[1])
		p.krav("%s: a clear patch to blow the steam to" % bed[1], false)
		return
	await _use(p, bed[1], FLASK, tile, WET, "1_wet", "water stays on the ground")
	await _use(p, bed[1], SCOOP, tile, ICE, "2_ice", "frost sets the water")
	await _use(p, bed[1], TONGS, tile, WET, "3_thaw", "an ember thaws the ice")

static func _use(p: Node, bed: String, tool: int, tile: Vector3, expected: int, picture: String, rule: String) -> void:
	# A passer-by can take the throw. Try again while the tool holds a charge,
	# and say so.
	var field := -2
	for attempt in 3:
		if attempt > 0 and p.spel.forut.mangd[tool - 1] == 0: break
		await p._tool_shot(tool, tile)
		await p.vanta(0.35)
		field = p.spel.varld.ground_at(tile).y
		if field == expected: break
		p.logg("%s: tool %d left field %d on try %d · reactions so far %s" % [bed, tool, field, attempt + 1, p.reactions])
	await p.bild("%s_%s" % [bed, picture])
	p.krav("%s: %s (%d)" % [bed, rule, field], field == expected)

# Steam only moves onto a clear patch, and by now the fire has spread its own
# way. Stand where the patch behind the cloud is clear, as the help page says.
static func _blow(p: Node, bed: String, tile: Vector3) -> bool:
	var v: Node = p.spel.varld
	for i in [0, 1, -1, 2, -2]: for j in [0, 1, -1, 2, -2]:
		var cloud := tile + Vector3(i * 2., 0, j * 2.)
		if v.ground_at(cloud).y != STEAM: continue
		for way: Vector3 in [Vector3.FORWARD, Vector3.RIGHT, Vector3.LEFT, Vector3.BACK]:
			var next := cloud + way * 2.
			if v.ground_at(next).y != -1 or v.ground_at(cloud - way * 2.).y in [FIRE, STEAM]: continue
			await p._walk_square(cloud - way * 2., 0.39, 6.)
			await p._tool_shot(BELLOWS, cloud)
			await p.vanta(0.35)
			await p.bild(bed + "_3_blown")
			p.krav("%s: the bellows move the steam to the next patch (%d, %d)" % [bed, v.ground_at(cloud).y, v.ground_at(next).y],
				v.ground_at(cloud).y == -1 and v.ground_at(next).y == STEAM)
			return true
	return false
