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
var network_checked := false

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

func check_network(k: Karta) -> void:
	var atlas: Dictionary = tabeller.atlas
	var charted := {}
	for link in atlas.leder:
		charted[Vector2i(link[0], link[1])] = true
		charted[Vector2i(link[1], link[0])] = true
	for i in range(1, atlas.oar.size()):
		for ends in [Vector2i(0, i), Vector2i(i, 0)]:
			var start: Array = atlas.oar[ends.x]
			var finish: Array = atlas.oar[ends.y]
			var p := Vector3(start[1].x, start[2], start[1].y)
			k._update_passage(p, [finish[0], finish[1], finish[2]])
			k.fit_passage()
			var path := k.passage
			var valid: bool = path.size() >= 2 and path[0] == ends.x and path[-1] == ends.y
			for j in path.size():
				if not k.ram.grow(-13).has_point(k._pos(atlas.oar[path[j]][1])): valid = false
				if j > 0 and not charted.has(Vector2i(path[j - 1], path[j])): valid = false
			krav(valid, "Only public crossings, all landings framed %s" % ends)
	network_checked = true

func check_passages(k: Karta) -> void:
	var islands: Array = tabeller.atlas.oar
	var kettle: Array = [Text.KAJ, islands[11][1], islands[11][2]]
	var target := k.punkter.find(kettle)
	krav(target >= 0, "Little Kettle is on the Isles chart")
	if target < 0: return
	k.knappar[target].grab_focus()
	await vanta()
	klick(k.knappar[target].get_global_rect().get_center())
	await vanta()
	krav(k.passage == PackedInt64Array([0, 20, 11]), "Kite's End to Little Kettle via Dumpling")
	krav(k.mal.text.contains("Via Dumpling · 2 crossings"), "First landing and number of crossings")
	var scroll: ScrollContainer = k.lista.get_meta("rulle")
	krav(scroll.get_global_rect().encloses(k.knappar[target].get_global_rect()), "Focused island remains visible after wrapping")
	krav(hud.riktmarke == kettle, "The first landing never replaces the final bearing")
	krav(k.fit_button.is_visible_in_tree(), "Route framing is available")
	klick(k.fit_button.get_global_rect().get_center())
	await vanta()
	# Z spans 266 to 582 m including both shores. Leave 8% on either side.
	krav(is_equal_approx(k.bredd, 366.56) and hud.riktmarke == kettle, "Frame the short passage without changing the bearing")
	for id in k.passage:
		krav(k.ram.grow(-13).has_point(k._pos(islands[id][1])), "Landing %d fits the chart" % id)
	var panel := get_viewport().get_visible_rect().grow(1)
	for part in [k.mal, k.lista.get_meta("rulle"), k.skala, k.tecken, k.fit_button]:
		krav(panel.encloses(part.get_global_rect()), "The route and controls fit together")
	k.zooma(64)
	krav(k.tecken.text == Text.t("chart_thread_far"), "The overview explains the solid line")
	klick(k.knappar[target].get_global_rect().get_center())
	await vanta()
	krav(k.passage.is_empty() and hud.riktmarke.is_empty(), "Deselecting removes the route")
	krav(not k.fit_button.visible, "Framing hides after clearing a bearing")
	krav(k.tecken.text == Text.t("kart_led"), "Original legend restored")
	# Journal marks can be off-centre. Reject positions directly below them.
	var iven := ["Iven Pike", Vector2(109.65, 314.4), 330.0]
	k._update_passage(Vector3(0, 240, 562), iven)
	krav(k.passage == PackedInt64Array([11, 20, 0]), "Reverse journey to the market stall")
	k._update_passage(Vector3(0, 10, 562), iven)
	krav(k.passage.is_empty(), "No departure from the village under Little Kettle")
	k._update_passage(Vector3(0, 290, 562), iven)
	krav(k.passage.is_empty(), "No departure in free flight high above a landing")
	k._update_passage(Vector3(0, 240, 590), iven)
	krav(k.passage.is_empty(), "No departure beyond the bank at landing height")
	k._update_passage(Vector3(120, 330, 300), ["Old Kettle", Vector2(0, 562), 10.0])
	krav(k.passage.is_empty(), "No arrival at the island above a village")
	k._update_passage(Vector3(120, 330, 300), iven)
	krav(k.passage.is_empty(), "No crossing to a neighbour on our own island")
	if not network_checked: check_network(k)
	k._update_passage(Vector3(120, 330, 300), [])
	k.centrera()

func check_lifts(k: Karta) -> void:
	var a: Dictionary = tabeller.atlas
	var ports := ["Hullfast", "Pillowbank", "Easting", "Greasewater", "Ladles", "White Pippin"]
	var sites := ["The Rib Vault", "The Green Lid", "The Silent Span", "The Buried Mill", "The Inkwell", "The Long Cell"]
	for i in sites.size():
		var site: Array = a.deep_sites[i]
		var quay: Array = a.regional_lifts[i]
		krav(site[0] == sites[i] and quay[0] == ports[i] + " Lower Quay", "Public shaft pair %d" % i)
		var below := Vector3(quay[1].x, quay[2], quay[1].y)
		krav(not Karta._dial_visible(false, below), "A regional shaft does not reveal the locked Rift")
		krav(Text.plats(tabeller, below, -1, 0, -1)[0] == quay[0], "Shelter signs at " + ports[i])
		hud.riktmarke = site
		k._las_plats()
		krav(k.lower_quay == quay and k.mal.text.contains("Via " + quay[0]), "Correct descent to " + sites[i])
		krav(k.fit_button.visible, "Offer framing for freight route")
		k.fit_passage()
		for q in [site, quay]:
			krav(k.ram.grow(-13).has_point(k._pos(q[1])), "Fit both ends of " + sites[i])
		krav(hud.riktmarke == site, "Fit keeps the marked destination")
		krav(k._approach(a, [site[0], site[1], 0.0]).is_empty(), "No shaft for a surface mark")
		krav(k._approach(a, [quay[0], quay[1], quay[2]]).is_empty(), "No detour for the quay itself")
	krav(Karta._dial_visible(false, Vector3(0, a.spegel, 0)), "Recognise the dial underfoot")
	var inkwell: Array = a.deep_sites[4]
	hud.riktmarke = ["A chair", inkwell[1] + Vector2(57, -26), inkwell[2]]
	k._las_plats()
	await vanta()
	krav(k.lower_quay == a.regional_lifts[4], "The school bearing uses Ladles")
	klick(k.fit_button.get_global_rect().get_center())
	await vanta()
	var panel := get_viewport().get_visible_rect().grow(1)
	for part in [k.mal, k.lista.get_meta("rulle"), k.skala, k.tecken, k.fit_button]:
		krav(panel.encloses(part.get_global_rect()), "The shaft and controls fit together")
	krav(k.ram.grow(-13).has_point(k._pos(hud.riktmarke[1])) and k.ram.grow(-13).has_point(k._pos(a.regional_lifts[4][1])), "Fit the off-centre school clue")
	hud.riktmarke = []
	k._las_plats()
	krav(k.lower_quay.is_empty() and not k.fit_button.visible, "No stale shaft after clearing")
	k.mitt = Vector2.ZERO
	k._begransa()

func prov(k: Karta, blad: int) -> void:
	klick(k.flikar[blad].get_global_rect().get_center())
	await vanta()
	krav(k.blad == blad, "Chart %d is selectable" % blad)
	krav(k.kartflik.get_node(k.kartflik.focus_neighbor_bottom) == k.flikar[blad], "Down returns to the selected chart")
	var a: Dictionary = tabeller.atlas
	var mal: Array
	match blad:
		Karta.Blad.WORLD:
			krav(k.bredd==800000. and k.punkter.size()==21,"One full chart with a home bearing")
			mal = k.punkter[0]
			for place in a.far_places:
				for layer in 3:
					var here := Vector3(place[1].x,place[layer+2],place[1].y)
					var district := Text.plats(tabeller,here,-1,1,-1)
					krav(district[0]==place[[0,5,6][layer]],"Vertical address")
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
			var dial := [Text.SPEGEL, Vector2.ZERO, a.spegel]
			var expected := [mal]
			if varldmer.gap: expected.append(dial)
			expected.append_array(a.deep_sites)
			expected.append_array(a.regional_lifts)
			krav(k.punkter == expected, "Exact public list including all works, quays and only an open Rift")
			krav(k.punkter.has(dial) == varldmer.gap, "Sealed passage hides the dial at spawn")
			krav(a.deep_sites.size() == 6 and a.regional_lifts.size() == 10, "Six port lifts and four outer depots")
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
	if blad == Karta.Blad.DJUP: await check_lifts(k)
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
		await check_passages(k)
	if blad == Karta.Blad.KUST:
		k.zooma(0.25)
		krav(a.streams.size() == 8 and a.crossings.size() == 8, "Each river has a crossing")
		krav(a.chart_details.size() == 28 and k.punkter.size() == 64, "Zoom reveals towns, springs and mouths")
		for stop: Array in a.chart_details:
			krav([stop[0],stop[1],stop[2]] in k.punkter, "Bearing for " + stop[0])
		var mouth: Array = k.punkter.back()
		k.knappar.back().grab_focus()
		await vanta()
		krav(k.ram.has_point(k._pos(mouth[1])), "Focus the river mouth")
		klick(k.global_position + k._pos(mouth[1]))
		krav(hud.riktmarke == mouth, "Mark the estuary")
		klick(k.global_position + k._pos(mouth[1]))
		krav(hud.riktmarke.is_empty(), "Clear the estuary")
		k.zooma(0.5)
		krav(a.banks.size() == 12 and k.punkter.size() == 76, "The strait reveals a landing per coast")
		for bank: Array in a.banks:
			krav([bank[0],bank[1],bank[2]] in k.punkter and bank[2] > 0.0, "Dry landing on " + bank[0])
		k.knappar.back().grab_focus()
		await vanta()
		var landing: Array = k.punkter.back()
		krav(k.ram.has_point(k._pos(landing[1])), "Focus the strait")
		klick(k.global_position + k._pos(landing[1]))
		krav(hud.riktmarke == landing, "Mark a skerry")
		k.zooma(2.0)
		krav(k.punkter.size() == 64 and hud.riktmarke == landing, "Keep course while zooming out")
		k.zooma(0.25)
		krav(a.yards.size() == 12 and k.punkter.size() == 76 + a.yards.size(), "Yards appear at walking scale")
		for n in a.yards.size():
			var yard: Dictionary = a.yards[n]
			var key: Array = [yard.name,Vector2(yard.site.x,yard.site.z),yard.site.y]
			var entry: Button = k.knappar[k.punkter.find(key)]
			krav(key in k.punkter and entry.tooltip_text.contains(yard.mount)
					and entry.tooltip_text.contains(a.kust[n][2]) and entry.tooltip_text.contains(yard.hall), yard.name)
		k.knappar.back().grab_focus()
		await vanta()
		var fold: Array = k.punkter.back()
		klick(k.global_position + k._pos(fold[1]))
		krav(hud.riktmarke == fold, "Select a drover's yard")
		k.zooma(4.0)
		krav(k.punkter.size() == 64 and hud.riktmarke == fold, "Keep the yard while changing scale")
		hud.riktmarke = []
		k.zooma(64.0)
		krav(k.punkter.size() == 3 * a.kust.size(), "Return to the harbour overview")
	var plats := k.ram.get_center() + k.ram.size * 0.1
	var punkt := k.mitt + k.bredd * Vector2(0.1, 0.1)
	k.zooma(0.5, plats)
	krav(k._pos(punkt).distance_to(plats) < 0.01, "Zoom keeps the point under the cursor")
	k.zooma(64.0)
	var full_span: float = 800000. if blad == Karta.Blad.WORLD else Karta.BREDD[blad]
	krav(k.bredd == full_span and k.mitt == Vector2.ZERO, "Zoom fits the entire chart")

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
					for blad in 5: await prov(karta, blad)
				menyer.stang_allt()
	print("Atlas · %d checks, %d failures" % [antal, fel])
	get_tree().quit(0 if fel == 0 else 1)

func _exit_tree() -> void:
	varld.free()
	hud.free()
