extends Node3D
## godot --headless --path spel res://prov/atlas.tscn
## For screenshots of the map UI, omit --headless and append -- ut=/existing/folder.
## Exercise the actual map at spawn without a server or a saved character.
const Karta := preload("res://skript/karta.gd")
var menyer := preload("res://skript/menyer.gd").new()
var hud := preload("res://skript/hud.gd").new()
var varld := Varldsvy.new()
var tabeller := Varldsvy.tabeller()
var inne := true
var forut := {"mall": -1}
var varldmer := {"gap": false, "vackta": [false, false, false, false], "vindpelare": [], "overmakt": null}
var yaw := PI
var fel := 0
var antal := 0
var ut := ""
var fota := false

func krav(ok: bool, vad: String) -> void:
	antal += 1
	if not ok:
		fel += 1
		push_error("%s, language %d, scale %.1f" % [vad, Text.EN, Val.v.textstorlek])

func klick(p: Vector2) -> void:
	for ned in [true, false]:
		var e := InputEventMouseButton.new()
		e.pressed = ned
		e.position = p
		e.global_position = p
		e.button_index = MOUSE_BUTTON_LEFT
		get_viewport().push_input(e, true)

func vanta() -> void:
	for i in 5: await get_tree().process_frame

func prov(k: Karta, blad: int) -> void:
	klick(k.flikar[blad].get_global_rect().get_center())
	await vanta()
	krav(k.blad == blad, "Chart %d is selectable" % blad)
	krav(k.kartflik.get_node(k.kartflik.focus_neighbor_bottom) == k.flikar[blad], "Down returns to the selected chart")
	var a: Dictionary = tabeller.atlas
	var mal: Array
	match blad:
		Karta.Blad.HEM:
			krav(k.etiketter.size() == k.punkter.size(), "All homeland labels are visible")
			mal = [Text.BYAR[0], tabeller.byar[0]]
		Karta.Blad.KUST:
			krav(k.punkter.size() == 3 * a.kust.size(), "All coastal settlements are listed")
			krav(k.etiketter.size() == a.kust.size(), "All harbours are named in the overview")
			mal = [a.kust[0][0], a.kust[0][1]]
		Karta.Blad.OAR:
			krav(k.punkter.size() == a.oar.size(), "All islands are listed")
			krav(not k.strander.is_empty(), "Island contours render at local scale")
			for i in a.oar.size():
				var o: Array = a.oar[i]
				krav([Text.o_namn(a.oar, i), o[1], o[2]] in k.punkter, "Island %d has the correct height" % i)
			mal = [Text.START, a.oar[0][1], a.oar[0][2]]
		Karta.Blad.DJUP:
			mal = [Text.FORRAD, Vector2(a.kaj.x, a.kaj.z), a.kaj.y]
			if varldmer.gap:
				krav([Text.SPEGEL, Vector2.ZERO, a.spegel] in k.punkter, "Open passage is charted")
			else:
				krav(k.punkter == [mal], "The sealed passage hides its destination")
	var ruta := get_viewport().get_visible_rect().grow(1)
	for b in [k, k.adress, k.uppgift, k.tecken, k.skala, k.lista.get_meta("rulle")]:
		krav(ruta.encloses(b.get_global_rect()), "The complete map panel fits on chart %d" % blad)
	var i := k.punkter.find(mal)
	krav(i >= 0, "Destination on chart " + str(mal))
	if i < 0: return
	var knapp: Button = k.knappar[i]
	klick(knapp.get_global_rect().get_center())
	await vanta()
	krav(hud.riktmarke == mal, "Select " + mal[0])
	krav(get_viewport().gui_get_focus_owner() == knapp, "Focus on " + mal[0])
	if fota:
		await RenderingServer.frame_post_draw
		var fil := ut.path_join("atlas_%d.png" % blad)
		krav(get_viewport().get_texture().get_image().save_png(fil) == OK, fil)
	klick(k.global_position + k._pos(mal[1]))
	await vanta()
	krav(hud.riktmarke.is_empty(), "Clear on the map " + mal[0])
	klick(k.global_position + k._pos(mal[1]))
	await vanta()
	krav(hud.riktmarke == mal, "Select on the map " + mal[0])
	klick(knapp.get_global_rect().get_center())
	krav(hud.riktmarke.is_empty(), "Clear in the list " + mal[0])
	if blad == Karta.Blad.OAR:
		# Focus a distant stopover in the list and click its marker on the chart.
		var rast: Array = k.punkter.back()
		k.knappar.back().grab_focus()
		await vanta()
		krav(k.ram.has_point(k._pos(rast[1])), "The chart follows list focus")
		klick(k.global_position + k._pos(rast[1]))
		krav(hud.riktmarke == rast, "The compass receives the elevation of the island")
		klick(k.global_position + k._pos(rast[1]))
		krav(hud.riktmarke.is_empty(), "The stopover can be deselected")
		k.centrera()
	var plats := k.ram.get_center() + k.ram.size * 0.1
	var punkt := k.mitt + k.bredd * Vector2(0.1, 0.1)
	k.zooma(0.5, plats)
	krav(k._pos(punkt).distance_to(plats) < 0.01, "Zoom keeps the point under the cursor")
	k.zooma(64.0)
	krav(k.bredd == Karta.BREDD[blad] and k.mitt == Vector2.ZERO, "Zoom fits the entire chart")

func _ready() -> void:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("ut="): ut = arg.trim_prefix("ut=")
	await Ljud.stoppa()
	for pelare in tabeller.vindpelare: varldmer.vindpelare.append({"agare": null})
	menyer.spel = self
	add_child(menyer)
	menyer.stang_allt()
	if ut != "" and DisplayServer.get_name() == "headless":
		krav(false, "Screenshots require a graphics driver")
		ut = ""
	# Check the address even when two layers share the same coordinates.
	var a: Dictionary = tabeller.atlas
	for ort in a.kust:
		for i in [0, 3, 5]:
			var q: Vector2 = ort[i + 1]
			var adress := Text.plats(tabeller, Vector3(q.x, varld.hojd(q.x, q.y), q.y), -1, 1, -1)
			krav(adress[0] == ort[i] and adress[1] == ort[2], ort[i] + " in " + ort[2])
	for i in a.oar.size():
		var o: Array = a.oar[i]
		var adress := Text.plats(tabeller, Vector3(o[1].x, o[2], o[1].y), -1, 0, -1)
		krav(adress[0] == Text.o_namn(a.oar, i), "Address of island %d" % i)
	for storlek in [Vector2i(1280, 720), Vector2i(1720, 720), Vector2i(1280, 960)]:
		get_window().content_scale_size = storlek
		get_window().size = storlek
		for open_passage in [false, true]:
			varldmer.gap = open_passage
			for skala in [0.8, 1.0, 1.4, 1.6]:
				fota = ut != "" and not open_passage and skala == 1.0 and storlek == Vector2i(1280, 720)
				Val.v.textstorlek = skala
				menyer._tema()
				menyer.visa_flikar("karta")
				await vanta()
				var karta: Karta
				for barn in menyer.innehall.find_children("*", "Control", true, false):
					if barn is Karta: karta = barn
				krav(karta != null, "Map opens")
				if karta:
					for blad in 4: await prov(karta, blad)
				menyer.stang_allt()
	print("Atlas · %d checks, %d failures" % [antal, fel])
	get_tree().quit(0 if fel == 0 else 1)

func _exit_tree() -> void:
	varld.free()
	hud.free()
