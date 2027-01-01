extends RefCounted
## The rest of a first day at one home, after the neighbour's favour: join the
## local people, climb a house, glide off it, walk out and meet the Choke.
## The same lessons at all four homes. Ordinary input only.
## Run with: godot --path spel -- origins practice=1 first_day=1 home=1..4 ut=<folder>

# The nearest wild Stiflings. `four_homes_offer_the_same_first_lessons` prints them.
const FOES := [Vector2(-32, 363), Vector2(-359, -41), Vector2(-145, -433), Vector2(785, 45)]
const CLIMB := 3
const GLIDE := 2

static func run(p: Node, i: int, home: Vector3) -> void:
	var game: Node = p.spel
	p.krav("no advice box unless asked for", not Val.v.visa_rad)
	await _pledge(p, i)
	await _roof(p, i, home)
	await _fight(p, i)

static func _pledge(p: Node, i: int) -> void:
	var game: Node = p.spel
	p.tryck("meny", true); await p.vanta(0.1); p.tryck("meny", false); await p.vanta(0.25)
	await p._val(Text.t("g_valj_folk"))
	var doors: Array = game.menyer.find_children("*", "Button", true, false).filter(func(b): return b.text == Text.t("valj") and b.is_visible_in_tree())
	p.krav("all four peoples stand open at every home", doors.size() == 4)
	await p.bild("peoples_%d" % i)
	await p.klicka(doors[i]); await p.vanta(0.3)
	await p._val(Text.t("bekrafta_folk"))
	await p.vanta(0.4)
	p.krav("joins the people of this village", game.mer.valt and int(game.mer.folk) == i)
	game.menyer.stang_allt()

# A house by the square in each village: where to stand beside its door, and the way to the wall.
const WALLS := [
	[Vector2(-2.48, 20.89), Vector2(-0.174, 0.985)], [Vector2(22.6, -1.3), Vector2(-0.336, -0.942)],
	[Vector2(17.3, -7.8), Vector2(-0.336, -0.942)], [Vector2(-3.4, -18.2), Vector2(-0.970, -0.243)],
]
# Up the wall, then back over the square.
static func _roof(p: Node, i: int, home: Vector3) -> void:
	var game: Node = p.spel
	var out: Vector2 = WALLS[i][1]
	var foot: Vector2 = Vector2(home.x, home.z) + WALLS[i][0]
	var ground: float = game.varld.hojd(foot.x, foot.y)
	await p._walk_square(Vector3(foot.x, ground, foot.y), 1.2, 15.)
	var climbed := false
	var top: float = game.varld.pos().y
	var until := Time.get_ticks_msec() + 9000
	while Time.get_ticks_msec() < until:
		p.styr({"dir": out, "yaw": atan2(out.x, out.y), "pitch": 0.15, "knappar": 0})
		await p.get_tree().process_frame
		if game.forut.lage == CLIMB and not climbed:
			climbed = true; await p.bild("climb_%d" % i)
		top = maxf(top, game.varld.pos().y)
		if climbed and game.forut.lage == 0 and game.varld.pos().y > ground + 2.5: break   # on the roof
	p.slapp(); await p.vanta(0.5)
	p.krav("a wall can be climbed by walking into it, and the roof holds", climbed and game.forut.lage == 0 and game.varld.pos().y > ground + 2.5)
	await p.bild("roof_%d" % i)
	p.logg("roof at %.1f m" % (top - ground))
	var flew := 0
	var since := 0
	var off: Vector3 = game.varld.pos()
	var back := Vector2(home.x - off.x, home.z - off.z).normalized()
	until = Time.get_ticks_msec() + 9000
	while Time.get_ticks_msec() < until:
		# Jump, let go, hold to open the wing and fold it over the square.
		var t := Time.get_ticks_msec() - until + 9000
		p.styr({"dir": back, "yaw": atan2(back.x, back.y), "pitch": -0.2, "knappar": 1 if t > 150 and t < 260 or t > 420 and p.platt(home, game.varld.pos()) > 9. else 0})
		await p.get_tree().process_frame
		if game.forut.lage == GLIDE:
			if flew == 0: since = Time.get_ticks_msec()
			flew += 1
			if flew == 12: await p.bild("glide_%d" % i)
		if flew > 0 and game.forut.lage == 0: break
	var aloft := Time.get_ticks_msec() - since if flew > 0 else 0
	p.slapp(); await p.vanta(0.4)
	await p.bild("landed_%d" % i)
	# Brindlewick has a frame on the square to land on, so ground is not required.
	p.krav("the wing carries you from the roof to a landing", aloft > 500 and game.forut.lage == 0 and game.varld.pos().y < off.y and p.platt(off, game.varld.pos()) > 8.)
	p.logg("glided %.1f m · landed %.1f m up · state %d · %d ms" % [p.platt(off, game.varld.pos()), game.varld.pos().y - home.y, game.forut.lage, aloft])

static func _fight(p: Node, i: int) -> void:
	var game: Node = p.spel
	var at := Vector3(FOES[i].x, game.varld.hojd(FOES[i].x, FOES[i].y), FOES[i].y)
	p.krav("the village itself is safe", game.varld.zon() == 0)
	var foes := {}   # id -> last health seen
	var look := func() -> bool:
		for g in game.varld.skyltar(game.varld.pos(), 26):
			if g.fiende: foes[g.id] = g.hp
		return not foes.is_empty()
	# Close enough to see what it is, but before it strikes.
	var nearest := [Vector3.INF]
	var close := func() -> bool:
		look.call()
		for g in game.varld.skyltar(game.varld.pos(), 26):
			if g.fiende and g.pos.distance_to(game.varld.pos()) < 13.: nearest[0] = g.pos; return true
		return false
	if not await p.spela_mot("ga", at, close, 90., "", false): await p.fel("met nobody outside the village")
	var toward: Vector3 = nearest[0] - game.varld.pos()
	p.styr({"dir": Vector2.ZERO, "yaw": atan2(toward.x, toward.z), "pitch": -0.1, "knappar": 0})
	await p.vanta(0.15); await p.bild("foe_%d" % i)
	p.krav("first foes wait outside the safe ground", game.varld.zon() != 0 or p.platt(game.varld.pos(), at) < 45.)
	var before: float = game.forut.hp
	var falls: int = p.down_polls
	var low := [before]
	var gone := func() -> bool:
		low[0] = minf(low[0], game.forut.hp)
		look.call()
		var near: Array = game.varld.skyltar(game.varld.pos(), 26).filter(func(g): return g.fiende)
		return near.is_empty() and not game.forut.strid and foes.values().any(func(h): return h < 1.)
	var won: bool = await p.spela_mot("hall", at, gone, 40., "", false)
	p.krav("a new traveller can win the first fight", won and p.down_polls == falls)
	p.logg("met %d foes · health %.0f to %.0f at the lowest" % [foes.size(), before, low[0]])
	await p.bild("won_%d" % i)
