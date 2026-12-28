extends Node
## Prov och bilder. Körs med: godot --path spel -- <läge> [nyckel=värde …]
var spel: Node3D
var val := {}
func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	for x in a.slice(1):
		var d := x.split("=", true, 1)
		val[d[0]] = d[1] if d.size() > 1 else "1"
	match a[0]:
		"bilder": bilder.call_deferred()
		"meny": meny.call_deferred()
		"lek": lek.call_deferred()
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
