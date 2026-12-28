extends Node
## Prov och bilder. Körs med: godot --path spel -- <läge> [nyckel=värde …]
var spel: Node3D
var val := {}
var hort := {}   # nycklar servern sagt sedan sist
func handelse(h: Dictionary) -> void:
	if h.typ == "sag": hort[h.nyckel] = true
	elif h.typ == "traff" and h.jag and val.has("prat"): print("träffad ", h.skada, " vad ", h.vad, " vid ", spel.varld.pos(), " mark ", spel.varld.marktyp())
	elif h.typ == "nej": print("NEJ ", h.nyckel)
func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	for x in a.slice(1):
		var d := x.split("=", true, 1)
		val[d[0]] = d[1] if d.size() > 1 else "1"
	match a[0]:
		"bilder": bilder.call_deferred()
		"meny": meny.call_deferred()
		"lek": lek.call_deferred()
		"genomspelning": genomspelning.call_deferred()
func bild(namn: String) -> void:
	# Utan grafikkort är det ritandet som tar tid. Därför ritas bara bilderna strax före varje kort.
	RenderingServer.render_loop_enabled = true
	for i in 4: await RenderingServer.frame_post_draw
	var ut: String = val.get("ut", "user://")
	get_viewport().get_texture().get_image().save_png(ut.path_join(namn + ".png"))
	print("BILD ", namn)
func vanta(s: float) -> void:
	RenderingServer.render_loop_enabled = false
	await get_tree().create_timer(s).timeout
func meny() -> void:
	await vanta(float(val.get("t", "9")))
	await bild("meny")
	spel.avsluta()
## Titta på en plats i världen utan att spela.
func bilder() -> void:
	spel.menyer.stang_allt()
	spel.menyer.visible = false
	if val.has("galleri"):
		var g := Vector3(112, 330.05, 318)
		spel.varld.galleri(g + Vector3(-9, 0, 6))
	for r in FileAccess.get_file_as_string(val.lista).split("\n", false):
		var d := r.split(" ", false)   # namn x y z  mx my mz  klocka
		var f := []
		for i in range(1, 8): f.append(float(d[i]))
		spel.klocka = f[6]
		spel.skarm_ljus = 1.0
		var fr := Vector3(f[0], f[1], f[2])
		var ti := Vector3(f[3], f[4], f[5])
		if d.size() > 8:   # y relativt marken
			fr.y += maxf(spel.varld.hojd(f[0], f[2]), 0); ti.y += maxf(spel.varld.hojd(f[3], f[5]), 0)
		spel.fast_kamera = [fr, ti]
		await vanta(float(val.get("t", "8")))
		await bild(d[0])
	spel.avsluta()

# ---- Riktiga inmatningar ----
var nere := {}
func tryck(h: String, ned: bool, plats := 0) -> void:
	if nere.get(h, false) == ned: return
	nere[h] = ned
	var e: InputEvent = Val.handelse(Val.bindningar[h][plats])
	if e is InputEventJoypadMotion: e.axis_value = e.axis_value if ned else 0.0
	else: e.pressed = ned
	if e is InputEventMouseButton: e.device = 0; e.position = get_viewport().get_visible_rect().size / 2; e.global_position = e.position
	Input.parse_input_event(e)
func slapp() -> void:
	for h in nere.keys(): tryck(h, false)
func mus(rel: Vector2) -> void:
	if rel.length() < 0.01: return
	var e := InputEventMouseMotion.new()
	e.relative = rel; e.position = get_viewport().get_visible_rect().size / 2
	Input.parse_input_event(e)
func klicka(b: Control) -> void:
	var p: Vector2 = get_viewport().get_screen_transform() * (b.get_global_transform_with_canvas() * (b.size / 2))
	var m := InputEventMouseMotion.new(); m.position = p; m.global_position = p; Input.parse_input_event(m)
	for ned in [true, false]:
		await get_tree().process_frame
		var e := InputEventMouseButton.new(); e.button_index = MOUSE_BUTTON_LEFT; e.pressed = ned; e.position = p; e.global_position = p
		Input.parse_input_event(e)
	await get_tree().process_frame
func knapp(t: String) -> Button:
	for b in spel.menyer.find_children("*", "Button", true, false):
		if b.text == t and b.is_visible_in_tree() and not b.is_queued_for_deletion(): return b
	return null
func skriv(t: String) -> void:
	for c in t:
		for ned in [true, false]:
			var e := InputEventKey.new(); e.unicode = c.unicode_at(0); e.keycode = c.to_upper().unicode_at(0); e.pressed = ned
			Input.parse_input_event(e)
		await get_tree().process_frame
## Översätt hjärnans vilja till mus och tangenter.
func styr(i: Dictionary) -> void:
	var k: float = 0.0026 * float(Val.v.kanslighet)
	mus(Vector2(-wrapf(i.yaw - spel.yaw, -PI, PI) / k, -(clampf(i.pitch, -1.3, 1.15) - spel.pitch) / k))
	var d: Vector2 = i.dir
	var f := d.dot(Vector2(sin(i.yaw), cos(i.yaw))); var h := d.dot(Vector2(-cos(i.yaw), sin(i.yaw)))
	var t := 0.38 * d.length() if d.length() > 0.1 else 9.0
	tryck("fram", f > t); tryck("bak", f < -t); tryck("hoger", h > t); tryck("vanster", h < -t)
	for p in [["hopp", 1], ["spring", 2], ["slag", 4], ["in", 8], ["ut", 16], ["rulla", 32], ["anvand", 64], ["surf", 128], ["parera", 256], ["vissla", 512], ["ata", 1024], ["byt", 2048]]: tryck(p[0], (int(i.knappar) & p[1]) != 0)
## Börja från menyn, som en människa.
func borja(namn: String) -> void:
	await vanta(0.5)
	var n: LineEdit = spel.menyer.find_children("*", "LineEdit", true, false)[0]
	await klicka(n)
	n.text = ""
	await skriv(namn)
	Input.flush_buffered_events()
	await get_tree().process_frame
	await klicka(knapp(Text.t("spela_ensam")))
	while not spel.inne: await get_tree().process_frame
	print("INNE som ", spel.varld.jag().id)
## En kort lektion i himlen: gå, andas in, tänd gräset, glid.
func lek() -> void:
	await borja("Prov")
	await vanta(6.0); await bild("1_start")
	var eld := Vector3(112, 330.5, 318)
	for s in [[1.6, {"dir": Vector2(0.3, 1).normalized(), "yaw": 0.3, "pitch": -0.2, "knappar": 0}], [0.3, {"dir": Vector2.ZERO, "yaw": 0.3, "pitch": -0.2, "knappar": 8}], [0.8, {"dir": Vector2.ZERO, "yaw": 0.3, "pitch": -0.2, "knappar": 0}]]:
		styr(s[1]); await vanta(s[0])
	slapp(); print(spel.varld.jag()); await bild("2_in")
	styr({"dir": Vector2.ZERO, "yaw": 1.2, "pitch": -0.25, "knappar": 16}); await vanta(0.25); await bild("3_ut"); slapp(); await vanta(3); await bild("4_eld")
	for f in ["vaska", "karta", "tillverka", "folken"]: spel.menyer.visa_flikar(f); await vanta(0.4); await bild("m_" + f)
	spel.menyer.visa_valj_folk(); await vanta(0.4); await bild("m_folk")
	spel.menyer.visa_installningar(); await vanta(0.4); await bild("m_inst")
	spel.menyer.visa_kontroller(); await vanta(0.4); await bild("m_kontr")
	print("NÄTLÄGE ", spel.varld.natlage(), " bildtid ", spel.hud.bildtid)
	spel.avsluta()

# ---- Punkt B: hela äventyret, från ny karaktär till att Urandan är fri ----
var tempo := 4.0
var start_ms := 0
var fall := 0
func logg(t: String) -> void:
	print("[%4d s] %s" % [(Time.get_ticks_msec() - start_ms) / 1000, t])
func fel(t: String) -> void:
	logg("MISSLYCKADES: " + t + "  " + str(spel.forut)); await bild("fel"); spel.avsluta(1)
	await vanta(1e9)
## Styr med hjärnan tills villkoret är sant. Bilden ritas bara när ett kort tas.
func spela_mot(mal: String, plats: Vector3, klart: Callable, max_s: float, kort := "") -> bool:
	RenderingServer.render_loop_enabled = false
	var t0 := Time.get_ticks_msec(); var sist := 0.0; var kort_t := t0 + 5000; var nr := 0
	while Time.get_ticks_msec() - t0 < max_s * 1000.0 / tempo * 2.0:
		await get_tree().process_frame
		if not spel.inne: continue
		if klart.call(): slapp(); return true
		var j: Dictionary = spel.forut
		if j.nere > 0.0:
			slapp(); fall += 1
			logg("föll vid %s" % spel.varld.pos())
			if fall > 25: return false
			await vanta(6.0 / tempo)
			var b := knapp(Text.t("vakna"))
			if b and spel.forut.nere > 0.0: await klicka(b); await vanta(0.5)
			continue
		if spel.menyer.skarm == "folk":
			slapp(); await bild("folk"); logg("väljer folk")
			await klicka(knapp(Text.t("valj"))); await vanta(0.5)
			continue
		var nu := Time.get_ticks_msec() * tempo / 1000.0
		if nu - sist < 0.1: continue
		var i: Dictionary = spel.varld.auto(mal, plats, minf(nu - sist, 0.3)); sist = nu
		var a: Array = spel.varld.anvand_nu()
		if mal == "rensa" and a.size() > 0 and a[0] == "oppna" and int(nu * 10) % 6 < 3: i.knappar |= 64
		elif mal != "rensa": i.knappar &= ~64
		styr(i)
		if kort != "" and nr < 3 and Time.get_ticks_msec() > kort_t and j.strid:
			nr += 1; kort_t = Time.get_ticks_msec() + 6000
			slapp(); await bild("%s_%d" % [kort, nr]); RenderingServer.render_loop_enabled = false
	slapp()
	return false
func platt(a: Vector3, b: Vector3) -> float: return Vector2(a.x - b.x, a.z - b.z).length()
func ga_till(p: Vector3, namn: String, nara := 3.0) -> void:
	if not await spela_mot("ga", p, func(): return platt(spel.varld.pos(), p) < nara and spel.forut.lage == 0, 900): await fel("kom inte fram till " + namn)
	logg("framme vid " + namn)
func rensa(mall: int) -> void:
	var namn: String = spel.tabeller.mallar[mall].namn[0]
	await bild("port_%d" % mall)
	for f in 4:
		tryck("anvand", true); await vanta(0.12); tryck("anvand", false); await vanta(0.4)
		if knapp(Text.t("med_foljare")): break
	if not knapp(Text.t("med_foljare")): await fel("porten till %s svarar inte" % namn)
	await klicka(knapp(Text.t("med_foljare")))
	for i in 100:
		if spel.forut.mall == mall: break
		await vanta(0.1)
	if spel.forut.mall != mall: await fel("kom inte in i " + namn)
	hort.erase("starkare")
	if not await spela_mot("rensa", Vector3.ZERO, func(): return hort.has("starkare"), 600, "rum_%d" % mall): await fel("klarade inte " + namn)
	logg("klarade " + namn)
	await vanta(0.5)
	tryck("meny", true); await vanta(0.1); tryck("meny", false); await vanta(0.2)
	if spel.forut.mall >= 0:
		await klicka(knapp(Text.t("ga_ut")))
		for i in 100:
			if spel.forut.mall < 0: break
			await vanta(0.1)
	else: spel.menyer.stang_allt()
	await vanta(1.0)
## Knappen på samma rad som en text i en lista, framrullad så att musen når den.
func radknapp(text: String, t: String) -> Button:
	for b in spel.menyer.innehall.find_children("*", "Button", true, false):
		if b.text != t or b.is_queued_for_deletion() or b.disabled: continue
		for l in b.get_parent().get_children():
			if l is Label and l.text.begins_with(text):
				var r: Node = b.get_parent()
				while r and not r is ScrollContainer: r = r.get_parent()
				if r: r.ensure_control_visible(b); await get_tree().process_frame; await get_tree().process_frame
				return b
	return null
func flik(namn: String) -> void:
	spel.menyer.stang_allt()
	tryck(namn, true); await vanta(0.1); tryck(namn, false); await vanta(0.3)
## Hugg ved vid vägen, gå till smedjan och smid och ta på det väskan räcker till.
func rusta(by: Vector3) -> void:
	for forsok in 40:
		if spel.menyer.antal(1) >= 8: break
		var t: Vector3 = spel.varld.narmast(1)
		if t == Vector3.ZERO: break
		if not await spela_mot("ga", t, func(): return platt(spel.varld.pos(), t) < 1.9, 60): break
		var fore: int = spel.menyer.antal(1); var slut := Time.get_ticks_msec() + 6000 / tempo * 2
		while Time.get_ticks_msec() < slut and spel.menyer.antal(1) == fore:
			var v: Vector3 = t - spel.varld.pos()
			for ned in [4, 0]: styr({"dir": Vector2.ZERO, "yaw": atan2(v.x, v.z), "pitch": 0.0, "knappar": ned}); await vanta(0.06)
		slapp()
	logg("har %d trä" % spel.menyer.antal(1))
	await ga_till(by, "hembyn igen", 12.0)
	var s: Vector3 = spel.varld.narmast(-1)
	await ga_till(s, "smedjan", 5.5)
	for grad in 3:
		for plats in 2:
			var sak: int = spel.tabeller.recept[3 + plats * 3 + grad].sak
			var namn: String = spel.menyer.saknamn(sak)
			await flik("vaska"); await klicka(knapp(Text.t("tillverka"))); await vanta(0.2)
			var b: Button = await radknapp(namn, Text.t("gor"))
			if b == null: continue
			await klicka(b); await vanta(0.4)
			await klicka(knapp(Text.t("vaska"))); await vanta(0.2)
			b = await radknapp(namn, Text.t("bar"))
			if b: await klicka(b); await vanta(0.4); logg("smidde och tog på sig " + namn)
	await bild("smide"); spel.menyer.stang_allt()
	if spel.mer.drakt == null: await fel("kunde inte smida någon rustning")
func genomspelning() -> void:
	start_ms = Time.get_ticks_msec()
	tempo = float(val.get("tempo", "4"))
	seed(1)
	spel.extra_server = ["--tempo", str(tempo)]
	await borja("Vandrare")
	await vanta(2); await bild("himlen")
	# Andas in elden, andas ut den i gräset
	var eld := Vector3(112, 330, 318)
	await spela_mot("ga", eld + Vector3(0, 0, -30), func(): return spel.mer.get("valt", false), 60)
	if not spel.mer.valt: await fel("fick inte välja folk")
	var hojd := func(p: Vector2) -> Vector3: return Vector3(p.x, spel.varld.hojd(p.x, p.y), p.y)
	var by: Vector2 = spel.tabeller.byar[0]
	await ga_till(hojd.call(by + Vector2(9, -8)), "hembyn", 9.0); await bild("hemby")
	var d: Vector2 = spel.tabeller.dungeons[0]
	await ga_till(hojd.call(d), "Vindkanjonen", 4.5); await rensa(0)
	for k in [0, 1, 2, 3] if not val.has("snabb") else [0]:
		var m: Vector2 = spel.tabeller.regioner[k].mitt
		await ga_till(hojd.call(m - m.normalized() * 9.0), "andpelaren i " + spel.tabeller.regioner[k].namn[0], 4.5)
		await rensa(4 + k)
		await vanta(1.5)
		if not spel.varldmer.vackta[k]: await fel("pelaren vaknade inte")
	await rusta(hojd.call(by + Vector2(9, -8)))
	if not spel.varldmer.gap: await fel("Gapet öppnades inte")
	logg("Gapet är öppet")
	if not await spela_mot("ga", hojd.call(Vector2.ZERO), func(): return spel.varld.pos().y < -300.0 and spel.forut.lage == 0, 600): await fel("kom inte ner i Underlandet")
	logg("nere i Underlandet"); await vanta(2); await bild("underlandet")
	var n: Vector2 = spel.tabeller.regioner[2].mitt; var u := n - n.normalized() * 30.0
	if not await spela_mot("ga", Vector3(u.x, -600, u.y), func(): return platt(spel.varld.pos(), Vector3(u.x, 0, u.y)) < 5.0, 900): await fel("hittade inte Djupets hjärta")
	await rensa(8)
	await vanta(2)
	if not spel.varldmer.utandning: await fel("världen andades inte ut")
	await bild("utandning")
	logg("URANDAN ÄR FRI. Suckar %d, hjärtan %d. Kvar av nätet: bara 127.0.0.1" % [spel.mer.suckar.size(), int(spel.forut.maxhp / 20)])
	print("GENOMSPELNING KLAR")
	spel.avsluta(0)
