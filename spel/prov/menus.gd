extends RefCounted
## Photograph every menu a player can open, before and after joining.
## Run with: godot --path spel -- menus text=1.0 ut=<folder>
static func run(p: Node) -> void:
	p.start_ms = Time.get_ticks_msec()
	var menus: Node = p.spel.menyer
	if p.val.has("text"): Val.satt("textstorlek", float(p.val.text))
	await p.vanta(4.0)
	await _each(p, {start = menus.visa_huvud, appearance = menus.visa_utseende, network = menus.visa_nat, about = menus.visa_om, settings = menus.visa_installningar, controls = menus.visa_kontroller})
	menus.stang_allt(); menus.visa_huvud()
	await p.borja("Reader")
	await p.vanta(3.0)
	var ingame := {pause = menus.visa_paus, peoples = menus.visa_valj_folk, confirm_people = menus._bekrafta_folk.bind(0), gate = menus.visa_ingang.bind(0)}
	for tab in menus.FLIKAR: ingame["tab_" + tab] = menus.visa_flikar.bind(tab)
	await _each(p, ingame)
	menus.stang_allt(); await p.vanta(0.5); await p.bild("playing")
	print("MENUS DONE")
	p.spel.avsluta()

static func _each(p: Node, screens: Dictionary) -> void:
	for name in screens:
		p.spel.menyer.stang_allt(); screens[name].call()
		await p.vanta(1.2)
		await p.bild(name)
