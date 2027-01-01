extends RefCounted
## Buys ore over a counter in one town and sells it in another, through the
## same greeting and buttons a player uses. The save is edited between towns:
## that carries the traveller the 470 km, sets the clock to working hours and puts
## 100 Breeze in the purse. The server settles every unit. The last visit is three
## days after the first, to the same bench.
## Run with: godot --path spel -- trade ut=<folder>
const CLOCK := 3.0 * 1440.0 + 200.0
static var p: Node

static func run(pilot: Node) -> void:
	p = pilot
	p.start_ms = Time.get_ticks_msec()
	p.tempo = 1.0
	await p.borja("Trader")
	await p.vanta(1.5)
	var ore := -1
	for id in p.spel.tabeller.saker:
		if p.spel.menyer.saknamn(id) == "Ore": ore = id
	# Tansy in Flue Country, where the hills are full of it.
	await _at(Vector3(95055.875, 14.376, 382116.0), Vector2(-0.9455, -0.3256), "INSERT OR REPLACE INTO saldo SELECT id,0,100 FROM kar; INSERT OR REPLACE INTO saldo VALUES(0,0,-100);")
	var first := await _open()
	p.krav("a market bench deals in all eight goods", p.spel.menyer._keeper.rows.size() == 8)
	p.krav("nothing can be sold that is not carried", p.spel.menyer.rot.find_child("Sell%d" % ore, true, false).disabled)
	p.krav("somebody says where the scarce goods come from", p.spel.menyer._keeper.rows.any(func(r): return r[3] != ""))
	await p.bild("counter_buy")
	var price := _price(ore, 1)
	for i in 5: await _press("Buy%d" % ore)
	p.krav("five units of ore are in the bag", p.spel.menyer.antal(ore) == 5)
	p.krav("the shelf got dearer as it emptied · %d, then %d" % [price, _price(ore, 1)], _price(ore, 1) > price)
	await p.bild("counter_bought")
	# Clove in The Ropewalks, where the smithies burn through more than the land gives.
	await _at(Vector3(-17638.303, 4.535, -85013.76), Vector2(-0.9875, 0.1577))
	var second := await _open()
	p.krav("another town, another keeper · %s, then %s" % [first, second], first != second)
	p.krav("the ore survived the journey", p.spel.menyer.antal(ore) == 5)
	for i in 5: await _press("Sell%d" % ore)
	p.krav("the round paid · 100, then %d Breeze" % p.spel.menyer.antal(0), p.spel.menyer.antal(ore) == 0 and p.spel.menyer.antal(0) > 100)
	await p.bild("counter_sold")
	# Three days later Tansy knows who bought the ore.
	await _at(Vector3(95055.875, 14.376, 382116.0), Vector2(-0.9455, -0.3256), "", CLOCK + 3.0 * 1440.0)
	var again := await _open()
	var words: String = p.spel.menyer._keeper.line
	p.krav("a keeper remembers a customer · " + words, again == first and words in [Text.t("folk_again_deals", [10]), Text.t("folk_again_deals", [5])])
	await p.bild("remembered")
	print("TRADE DONE")
	p.spel.avsluta()

static func _price(good: int, column: int) -> int:
	for row in p.spel.menyer._keeper.rows:
		if int(row[0]) == good: return int(row[column])
	return 0
static func _press(button: String) -> void:
	var b := p.spel.menyer.rot.find_child(button, true, false) as Button
	if not b or b.disabled: await p.fel("cannot press " + button)
	b.pressed.emit()
	await p.vanta(0.35)
static func _open() -> String:
	var until := Time.get_ticks_msec() + 30000
	while (p.spel.varld.anvand_nu() + [""])[0] != "counter":
		if Time.get_ticks_msec() > until: await p.fel("nobody at the bench")
		await p.vanta(0.1)
	await p.bild("before_%d" % int(p.spel.varld.pos().x))
	await p._verktygstryck("anvand")
	await p.vanta(0.5)
	if p.spel.menyer.skarm != "counter": await p.fel("no counter opened")
	return p.spel.menyer._keeper.who.name

## Beside the bench, facing whoever works there.
static func _at(bench: Vector3, facing: Vector2, sql := "", clock := CLOCK) -> void:
	p.spel.menyer.stang_allt()
	p.spel.lamna_varlden()
	await p.vanta(1.5)
	var at := bench - Vector3(facing.x, 0, facing.y) * 1.3 + Vector3.UP * 0.2
	var out := []
	sql += "UPDATE kar SET data=json_set(data,'$.pos',json('[%f,%f,%f]')); UPDATE kv SET data='%f' WHERE nyckel='tid';" % [at.x, at.y, at.z, clock]
	if OS.execute("sqlite3", [ProjectSettings.globalize_path("user://min.varld"), sql], out, true) != 0: await p.fel("could not edit the save: %s" % str(out))
	await p.borja("Trader")
	await p.vanta(1.5)
	p.styr({"dir": Vector2.ZERO, "yaw": atan2(facing.x, facing.y), "pitch": -0.1, "knappar": 0})
