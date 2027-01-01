extends Node
## Tests and pictures. Run with: godot --path spel -- <mode> [key=value …]
var spel: Node3D
var val := {}
var resprov := false
var flygbild := false
var hort := {}   # keys the server has said since last time
# Blows seen since the start, by karna::kemi::Handelse.
const REACTIONS := ["ignited", "thawed", "steamed", "wetted", "doused", "frozen", "slowed", "chilled", "chained", "shocked", "pushed", "fanned", "brittle", "guard broken", "shattered", "plain"]
var reactions := {}
func handelse(h: Dictionary) -> void:
	if h.typ == "traff": reactions[REACTIONS[h.vad]] = reactions.get(REACTIONS[h.vad], 0) + 1
	if h.typ == "sag": hort[h.nyckel] = true
	elif h.typ == "tal" and resprov:
		hort[h.nyckel] = true
		if h.nyckel.begins_with("order_"): logg("%s · %s" % [Text.namn(h.vem), Text.t(h.nyckel)])
	elif h.typ == "traff" and h.jag and val.has("prat"): print("hit ", h.skada, " event ", h.vad, " at ", spel.varld.pos(), " ground ", spel.varld.marktyp())
	elif h.typ == "nej": print("NO ", h.nyckel)
func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	for x in a.slice(1):
		var d := x.split("=", true, 1)
		val[d[0]] = d[1] if d.size() > 1 else "1"
	if val.has("film") and DisplayServer.get_name() != "headless":
		var film: Node = load("res://prov/film.gd").new()
		film.folder = val.film
		film.gap = int(1000. / float(val.get("fps", "20")))
		film.only_leaders = val.get("film_at", "") == "boss"
		add_child(film)
	# meter=1 goes with any pilot: frame, draw, memory and ground figures per leg.
	if val.has("meter"): add_child(load("res://prov/meter.gd").new())
	match a[0]:
		"bilder": bilder.call_deferred()
		"meny": meny.call_deferred()
		"hav": hav.call_deferred()
		"coast", "pace": _coast.call_deferred()
		"islander": _islander.call_deferred()
		"arbete": arbete.call_deferred()
		"origins": origins.call_deferred()
		"wool": wool.call_deferred()
		"lek": lek.call_deferred()
		"norr": norr.call_deferred()
		"mounts": load("res://prov/mounts.gd").run.call_deferred(self)
		"motion": load("res://prov/motion.gd").run.call_deferred(self)
		"river": load("res://prov/river.gd").run.call_deferred(self)
		"story": load("res://prov/story.gd").run.call_deferred(self)
		"trade": load("res://prov/trade.gd").run.call_deferred(self)
		"ferry": load("res://prov/ferry.gd").run.call_deferred(self)
		"journey": load("res://prov/journey.gd").run.call_deferred(self)
		"menus": load("res://prov/menus.gd").run.call_deferred(self)
		"rooms": load("res://prov/rooms.gd").run.call_deferred(self)
		"visit": load("res://prov/visit.gd").run.call_deferred(self)
		"nature": load("res://prov/nature.gd").run.call_deferred(self)
		"titta": titta.call_deferred()
		"klient": klientprov.call_deferred()
		"aterbesok": aterbesok.call_deferred()
		"market_return": market_return.call_deferred()
		"resa": resa.call_deferred()
		"resident": resident.call_deferred()
		"genomspelning": genomspelning.call_deferred()
# macOS can keep ticking process_frame while an obscured window receives
# no frame_post_draw. Never leave the pilot waiting with controls held.
var ritade := 0
func _rakna_bild() -> void:
	ritade += 1

func _rita(antal: int, namn: String) -> void:
	RenderingServer.render_loop_enabled = true
	ritade = 0
	RenderingServer.frame_post_draw.connect(_rakna_bild)
	var grans := Time.get_ticks_msec() + 10000
	while ritade < antal and Time.get_ticks_msec() < grans:
		var sist := ritade
		await get_tree().process_frame
		# A hidden macOS window can skip presentation. A screenshot still
		# needs a finished draw. Never manufacture samples for frame timings.
		if antal == 4 and ritade == sist and Time.get_ticks_msec() > grans - 9700:
			RenderingServer.force_draw(false)
		if ritade > sist: grans = Time.get_ticks_msec() + 10000
	RenderingServer.frame_post_draw.disconnect(_rakna_bild)
	if ritade < antal:
		await _bildfel(namn + " · no complete frame before the deadline")

func _bildfel(orsak: String) -> void:
	slapp()
	logg("FAILED: " + orsak)
	spel.avsluta(1)
	await vanta(1e9)

func _spara_bild(namn: String, bilddata: Image = null) -> bool:
	var ut: String = val.get("ut", "user://")
	if bilddata == null: bilddata = get_viewport().get_texture().get_image()
	if bilddata == null or bilddata.is_empty() or bilddata.save_png(ut.path_join(namn + ".png")) != OK:
		return false
	print("SCREENSHOT ", namn)
	return true

func bild(namn: String) -> void:
	if DisplayServer.get_name() == "headless" or (resprov and not val.has("ut")): return
	await _rita(4, namn)
	if not _spara_bild(namn): await _bildfel("could not save " + namn)

# Capture a completed frame with the wing open. Keep steering on every tick.
var flygkort := ""
var kortgrans := 0
var flight_image: Image
var flight_filename := ""
var forced_flight_draw := false
func _boka_flygkort(namn: String) -> void:
	if DisplayServer.get_name() == "headless" or (resprov and not val.has("ut")): return
	flygkort = namn
	kortgrans = Time.get_ticks_msec() + 10000
	forced_flight_draw = false
	RenderingServer.render_loop_enabled = true
	RenderingServer.frame_post_draw.connect(_flygkort)

func _flygkort() -> void:
	if not spel.inne or spel.forut.lage != 2 or Time.get_ticks_msec() > kortgrans: return
	RenderingServer.frame_post_draw.disconnect(_flygkort)
	# Read back the live frame here, but save it after landing. Synchronous
	# PNG compression can starve the network of held-wing input.
	var start := Time.get_ticks_msec()
	flight_image = get_viewport().get_texture().get_image()
	flight_filename = flygkort
	print("WING FRAME ", flygkort, " readback ", Time.get_ticks_msec()-start, " ms")
	flygkort = ""
	RenderingServer.render_loop_enabled = RenderingServer.frame_post_draw.is_connected(_efter_bild)

func _kontrollera_flygkort(klart: bool) -> void:
	if not flygkort.is_empty():
		if klart or Time.get_ticks_msec() > kortgrans:
			RenderingServer.frame_post_draw.disconnect(_flygkort)
			await _bildfel("no frame in flight · " + flygkort)
		# The camera has updated since the request. If the normal draw was
		# skipped, render once without presenting. Only frame_post_draw saves it.
		if not forced_flight_draw and spel.inne and spel.forut.lage == 2:
			forced_flight_draw = true
			RenderingServer.force_draw(false)
	if klart and not flight_filename.is_empty():
		if flight_image == null or flight_image.is_empty() or not _spara_bild(flight_filename,flight_image):
			await _bildfel("could not save the flight frame")
		flight_image = null
		flight_filename = ""

func vanta(s: float) -> void:
	RenderingServer.render_loop_enabled = false
	await get_tree().create_timer(s).timeout
func meny() -> void:
	await vanta(float(val.get("t", "9")))
	await bild("meny")
	spel.avsluta()
## Look at a place in the world without playing.
func bilder() -> void:
	spel.menyer.stang_allt()
	spel.menyer.visible = false
	# quality=0 calm=1 shows the lowest setting with reduced motion. Never saved.
	if val.has("quality"): Val.v.grafik = int(val.quality)
	if val.has("calm"): Val.v.mindre_rorelse = val.calm == "1"
	spel.hold_detail = not val.has("scale")
	spel.detail.step = int(val.get("step", 0))
	spel.review_rain = float(val.get("rain", "0"))
	spel._val()
	var rum := -2
	for r in FileAccess.get_file_as_string(val.lista).split("\n", false):
		var d := r.split(" ", false)   # namn x y z  mx my mz  klocka
		var f := []
		for i in range(1, 8): f.append(float(d[i]))
		spel.klocka = f[6]
		spel.skarm_ljus = 1.0
		var fr := Vector3(f[0], f[1], f[2])
		var ti := Vector3(f[3], f[4], f[5])
		spel.review_deep = -fr.y if fr.y < 0.0 and fr.y > -300.0 and d.size() < 9 else 0.0
		var motiv := int(d[8].trim_prefix("rum=")) if d.size() > 8 and d[8].begins_with("rum=") else -1
		if motiv != rum and val.has("galleri"):
			if motiv >= 0:
				spel.varld.gallerirum(motiv)
			else:
				spel.varld.galleri(Vector3(103, 330.05, 324))
			rum = motiv
		if d.size() > 8 and motiv < 0:   # y relativt marken
			fr.y += maxf(spel.varld.hojd(f[0], f[2]), 0); ti.y += maxf(spel.varld.hojd(f[3], f[5]), 0)
		spel.fast_kamera = [fr, ti]
		# kind=17 on a line stands that creature where the camera looks.
		if d.size() > 9 and d[9].begins_with("kind="):
			spel.varld.review_kind(int(d[9].trim_prefix("kind=")), Vector3(ti.x, spel.varld.hojd(ti.x, ti.z), ti.z), PI)
		await vanta(float(val.get("t", "8")))
		# folk=4 walks up to the nearest four townsfolk.
		if val.has("folk"):
			await bild(d[0])
			print("TOWNSFOLK ", d[0], " ", spel.residents.count())
			var figures: Array = spel.residents.get_children()
			figures.sort_custom(func(a, b): return a.position.distance_to(fr) < b.position.distance_to(fr))
			for i in mini(int(val.folk), figures.size()):
				if not is_instance_valid(figures[i]): continue
				var at: Vector3 = figures[i].position
				var look: Vector3 = Vector3.FORWARD.rotated(Vector3.UP, figures[i].rotation.y + PI + 0.5)
				spel.fast_kamera = [at + look * 3.4 + Vector3(0, 1.7, 0), at + Vector3(0, 0.95, 0)]
				await vanta(0.8)
				await bild("%s_%d_%s" % [d[0], i, figures[i].model.id if is_instance_valid(figures[i]) else "gone"])
			continue
		# wild=6 walks up to the nearest animal of up to six species in view.
		if val.has("wild"):
			await _wildlife(d[0], fr, int(val.wild))
			continue
		# perf=3 times real frames at each view. Run with --disable-vsync --max-fps 0.
		if val.has("perf"):
			get_window().size = Vector2i(1280, 720)   # the limit holds at this size, whatever the desktop did
			RenderingServer.render_loop_enabled = true
			await get_tree().create_timer(1.0).timeout
			_mat_borja()
			await get_tree().create_timer(float(val.perf)).timeout
			if tider.is_empty(): await _draw_hidden()
			_mat_slut(d[0])
		await bild(d[0])
	spel.avsluta()

## Join the world where the save stands, walk up to somebody, greet them three
## times with the use key, then watch the same person for follow=1440 seconds.
func resident() -> void:
	await borja(val.get("name", "Reader"))
	if val.has("portraits"): await _portraits(int(val.portraits)); return
	var deadline := Time.get_ticks_msec() + 60000
	while (spel.varld.anvand_nu() + [""])[0] not in ["greet", "counter"]:
		if Time.get_ticks_msec() > deadline: await fel("nobody within reach of a greeting"); return
		var me: Vector3 = spel.varld.jag().pos
		var goal := Vector3.INF
		for f: ResidentFigure in spel.residents._figures.values():
			if f.basis.y.y > 0.9 and absf(f.position.y - me.y) < 1.6 and f.position.distance_to(me) < goal.distance_to(me): goal = f.position
		if goal != Vector3.INF:
			var d := goal - me
			styr({yaw=atan2(d.x, d.z), pitch=0.0, dir=Vector2(d.x, d.z).normalized(), knappar=0})
		await get_tree().process_frame
	slapp()
	var who: Dictionary = spel.varld.greet()
	var said := {}
	for i in 3:
		tryck("anvand", true); await vanta(0.15); tryck("anvand", false); await vanta(0.4)
		print("GREETED ", who.id, " ", spel.hud.pratare)
		if spel.hud.pratare[2] > 0.0: said[spel.hud.pratare[1]] = true
		elif spel.menyer.skarm == "counter": said[spel.menyer._keeper.line] = true
		spel.menyer.stang_allt()
		if i == 0: await bild("greeting")
	if said.size() != 3: await fel("three greetings gave %d different answers" % said.size()); return
	# With see=EAT, CARRY or STAIR the camera waits for that and stays with it.
	if val.has("see"): await _see(val.see, float(val.get("follow", "20"))); return
	# With trade=1 the traveller walks behind somebody in the house who has a
	# trade, in their own footsteps. Otherwise only the camera follows.
	var along := val.has("trade")
	if along:
		var house: int = who.id & ~0xff
		who = {}
		for slot in 8:
			var p: Dictionary = spel.varld.resident(house | slot)
			if who.is_empty() and p.get("trade", "") != "": who = p
		if who.is_empty(): await fel("nobody in the house has a trade"); return
	var trail: Array[Vector3] = []
	var behind := 0.0
	var length := float(val.get("follow", "60"))
	var t0 := Time.get_ticks_msec()
	var last: Dictionary = spel.varld.resident(who.id)
	var before := t0
	var fastest := 0.0
	var walked := 0.0
	var unseen := 0.0
	var round := []
	var shot := 0.0
	while Time.get_ticks_msec() - t0 < length * 1000.0:
		var now: Dictionary = spel.varld.resident(who.id)
		var tick := Time.get_ticks_msec()
		if now.is_empty() or now.name != who.name: await fel("lost sight of %s after %d s" % [who.name, (tick - t0) / 1000]); return
		var step: float = now.at.distance_to(last.at)
		walked += step
		# The same slack as the test in people.rs, and one frame of clock.
		if step > 1.5 * (tick - before + 40) / 1000.0 + 0.07: await fel("%s jumped %.2f m in %d ms" % [who.name, step, tick - before]); return
		if tick > before: fastest = maxf(fastest, step * 1000.0 / maxf(tick - before, 16.0))
		var shown := false
		for f: ResidentFigure in spel.residents._figures.values(): shown = shown or f.position.distance_to(now.at) < 1.2
		if not shown: unseen += (tick - before) / 1000.0
		if now.doing != last.doing or round.is_empty(): round.append("%d:%s" % [(tick - t0) / 1000, now.doing])
		if along:
			var me: Vector3 = spel.varld.jag().pos
			behind = maxf(behind, me.distance_to(now.at))
			if trail.is_empty() or trail[-1].distance_to(now.at) > 0.6: trail.append(now.at)
			while not trail.is_empty() and Vector2(trail[0].x - me.x, trail[0].z - me.z).length() < 0.7: trail.pop_front()
			# The traveller's own camera, turned towards whoever they follow.
			var arrived := trail.is_empty() or me.distance_to(now.at) < 2.0
			var look: Vector3 = now.at - me
			var d := Vector3.ZERO if arrived else trail[0] - me
			styr({yaw=atan2(look.x, look.z), pitch=-0.12, dir=Vector2(d.x, d.z).normalized(), knappar=0})
		else: spel.fast_kamera = [now.at + (Vector3(1.9, 1.75, 1.9) if now.indoors else Vector3(3.2, 2.3, 3.2)), now.at + Vector3(0, 0.9, 0)]
		if (tick - t0) / 1000.0 >= shot:
			shot += maxf(length / 12.0, 5.0)
			await bild("follow_%04d_%s" % [(tick - t0) / 1000, now.doing])
			tick = Time.get_ticks_msec()
			now = spel.varld.resident(who.id)
		last = now
		before = tick
		await get_tree().process_frame
	slapp()
	if along:
		print("WALKED ALONG with a ", who.trade, " · farthest behind %.1f m" % behind)
		if not round.any(func(r: String) -> bool: return r.ends_with(":work")): await fel("no work seen"); return
	print("FOLLOWED ", who.id, " ", who.name, " for ", int(length), " s · walked %.0f m · fastest %.2f m/s · undrawn %.1f s · " % [walked, fastest, unseen], round)
	spel.avsluta()

## Stand two metres in front of one resident after another, as somebody would
## who stops to talk.
func _portraits(count: int) -> void:
	await vanta(6.0)
	var seen := {}
	var due := Time.get_ticks_msec() + 90000
	while seen.size() < count:
		if Time.get_ticks_msec() > due: break
		var me: Vector3 = spel.varld.jag().pos
		var next: ResidentFigure = null
		for f: ResidentFigure in spel.residents._figures.values():
			if seen.has(f) or f.basis.y.y < 0.9 or f._present < 1.0 or f.position.distance_to(me) > 28.0 or val.has("outdoors") and not f.outdoors or val.has("calm") and f._air.length() > 0.04: continue
			if next == null or f.position.distance_to(me) < next.position.distance_to(me): next = f
		if next == null: await vanta(0.5); continue
		seen[next] = true
		for frame in 24:
			if not is_instance_valid(next): break
			var back := float(val.get("back", "2.0"))
			var face := next.position + Vector3(0, next.model.height * next.build.y * (0.78 if back < 2.5 else 0.5), 0)
			spel.kam.fov = float(val.get("fov", "38"))   # the view of a conversation
			spel.soften(0.0 if val.has("sharp") else back)
			spel.fast_kamera = [face + next.basis.z.normalized().rotated(Vector3.UP, 0.35 if back < 2.5 else 0.9) * back + Vector3(0, 0.1, 0), face]
			await get_tree().process_frame
		if is_instance_valid(next):
			print("PORTRAIT ", seen.size(), " ", next.model.id, " ", next.model.people, " wet %.2f snow %.2f air %s" % [next._wet, next._snow, next._air])
			for shot in int(val.get("shots", "1")):   # the same person again shows what the wind moves
				await bild("portrait_%02d_%s%s" % [seen.size(), next.model.id, "_%d" % shot if shot else ""])
				await vanta(0.35)
				if not is_instance_valid(next): break
	print("PORTRAITS DONE: ", seen.size())
	spel.avsluta()

func _see(what: String, length: float) -> void:
	var due := Time.get_ticks_msec() + 900000
	var found: ResidentFigure = null
	while found == null:
		if Time.get_ticks_msec() > due: await fel("nobody seen with " + what); return
		for f: ResidentFigure in spel.residents._figures.values():
			if f._stair and f.position.distance_to(spel.varld.pos()) < 9.0 and absf(fposmod(f.position.y - spel.varld.pos().y, 3.4) - 1.5) < 0.4 if what == "STAIR" else f._clip == ResidentFigure.Clip[what]: found = f; break
		await get_tree().process_frame
	print("SEEN ", what, " ", found.model.title, " after ", Time.get_ticks_msec() / 1000, " s")
	due = Time.get_ticks_msec() + int(length * 1000)
	while is_instance_valid(found) and Time.get_ticks_msec() < due:
		var at := found.position
		spel.fast_kamera = [at + found.basis.z.normalized() * 2.4 + Vector3(0.9, 1.7, 0.9), at + Vector3(0, 0.95, 0)]
		if what == "STAIR": spel.fast_kamera = [at - found.basis.z.normalized() * 1.9 + Vector3(0, 1.2, 0), at + Vector3(0, 0.35, 0)]
		if absf(Time.get_ticks_msec() - due + length * 500) < 9 and hort.get("shot") == null:
			hort.shot = true
			await bild("see_" + what.to_lower())
		await get_tree().process_frame
	spel.avsluta()

## Frame each species found near a view from standing height.
func _wildlife(view: String, eye: Vector3, limit: int) -> void:
	var count := {}
	var first := {}
	for a: Array in spel.varld.wildlife_seen(eye):
		count[a[0]] = count.get(a[0], 0) + 1
		if not first.has(a[0]): first[a[0]] = a[1]
	print("WILDLIFE ", view, " ", count)
	for species: String in first.keys().slice(0, limit):
		var at: Vector3 = first[species]
		for i in 2:   # the animal walks while the camera moves over
			var from := at + Vector3(4.6, 0, 3.4)
			from.y = maxf(at.y + 1.3, spel.varld.hojd(from.x, from.z) + 1.0) if absf(at.y) < 150 else at.y + 1.3
			spel.fast_kamera = [from, at + Vector3(0, 0.6, 0)]
			await vanta(1.2 if i == 0 else 0.25)
			for a: Array in spel.varld.wildlife_seen(at):
				if a[0] == species: at = a[1]; break
		await bild("%s_%s" % [view, species])

## Photograph an ongoing battle or a base on a server that is already running (server robot scen).
func titta() -> void:
	var adress: String = val.adress
	spel.menyer.stang_allt(); spel.menyer.visa_laddar()
	spel.anslutning = [adress, "Kamera", 0]; spel.varld.anslut(adress, "Kamera", "hemlig-Kamera", 0, 1.0)
	while not spel.inne: await get_tree().process_frame
	spel.klocka = 0.42; spel.hud.modulate.a = 1.0
	await vanta(float(val.get("t", "6")))
	for r in FileAccess.get_file_as_string(val.lista).split("\n", false):
		var d := r.split(" ", false); var f := []
		for i in range(1, 7): f.append(float(d[i]))
		if d.size() > 7: f[1] += spel.varld.hojd(f[0], f[2]); f[4] += spel.varld.hojd(f[3], f[5])
		spel.fast_kamera = [Vector3(f[0], f[1], f[2]), Vector3(f[3], f[4], f[5])]
		await vanta(1.5); await bild(d[0])
	spel.avsluta()

# ---- Riktiga inmatningar ----
var nere := {}
func tryck(h: String, ned: bool, plats := 0) -> void:
	if nere.get(h, false) == ned:
		# macOS releases held keys when the test window loses focus.
		# Restore only continuous steering, never repeat an interaction.
		if not ned or h not in ["fram", "bak", "hoger", "vanster", "hopp", "spring"] or Input.is_action_pressed(h): return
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
## Translate the will of the brain to mouse and keys.
func styr(i: Dictionary) -> void:
	var k: float = 0.0026 * float(Val.v.kanslighet)
	mus(Vector2(-wrapf(i.yaw - spel.yaw, -PI, PI) / k, -(clampf(i.pitch, -1.3, 1.15) - spel.pitch) / k))
	# X toggles walking and wing trim. Send a key edge only when the desired
	# gait differs, then release on the next frame. Never write the game state.
	var walk := (int(i.knappar) & 4096) != 0
	tryck("walk", not nere.get("walk",false) and walk != spel.walking)
	var d: Vector2 = i.dir
	var f := d.dot(Vector2(sin(i.yaw), cos(i.yaw))); var h := d.dot(Vector2(-cos(i.yaw), sin(i.yaw)))
	var t := 0.38 * d.length() if d.length() > 0.1 else 9.0
	tryck("fram", f > t); tryck("bak", f < -t); tryck("hoger", h > t); tryck("vanster", h < -t)
	for p in [["hopp", 1], ["spring", 2], ["slag", 4], ["hamta", 8], ["bruka", 16], ["rulla", 32], ["anvand", 64], ["surf", 128], ["parera", 256], ["vissla", 512], ["ata", 1024], ["byt", 2048]]: tryck(p[0], (int(i.knappar) & p[1]) != 0)
## Start from the menu, like a person.
func borja(namn: String) -> void:
	await vanta(0.5)
	var n: LineEdit = spel.menyer.find_children("*", "LineEdit", true, false)[0]
	await klicka(n)
	n.text = ""
	await skriv(namn)
	Input.flush_buffered_events()
	await get_tree().process_frame
	await klicka(knapp(Text.t("spela_ensam")))
	var deadline := Time.get_ticks_msec() + 45000
	while not spel.inne:
		if Time.get_ticks_msec() >= deadline:
			await fel("local world did not open within 45 seconds · menu '%s'" % spel.menyer.skarm)
			return
		await get_tree().process_frame
	print("Joined as ", spel.varld.jag().id)
## A tour of Kite's End with real input and the server's own amounts of material.
func _verktygstryck(h: String, job := -1) -> void:
	# A timer may expire in the same frame that queued the input. Flush
	# both edges and hold across a client update before starting the timer.
	if not spel.fangad(): await fel("gameplay controls unavailable for " + h)
	var expected := -1
	if h == "byt": expected = (int(spel.forut.verktyg) + 1) % 6
	elif h == "hamta":
		var source: int = spel.varld.material_nu()
		if source > 0: expected = source + 1
	# A real key arrives before the frame is counted, never after it is drawn.
	await get_tree().process_frame
	tryck(h, true)
	Input.flush_buffered_events()
	await get_tree().process_frame
	await vanta(0.25 if h == "hamta" else 0.13)
	tryck(h, false)
	Input.flush_buffered_events()
	await vanta(0.23)
	# The menu and journal travel independently. Wait for one request to
	# arrive, never repeat a key press to repair a missed interaction.
	if expected < 0 and h != "anvand": return
	var deadline := Time.get_ticks_msec() + 2500
	while spel.inne and Time.get_ticks_msec() < deadline:
		if expected >= 0:
			if spel.forut.verktyg == expected: return
		elif spel.menyer.skarm != "" and (job < 0 or _jobb(job).get("kand", false)):
			return
		await get_tree().process_frame
	if not spel.inne: await fel("lost connection after " + h)
	await fel("no response to %s · expected slot %d, job %d · menu '%s' · nearest %s" % [
		h,expected,job,spel.menyer.skarm,spel.varld.anvand_nu()])

# Observe one real press, including the hold and release inside _verktygstryck.
# Server inventory, cooldown and sound events can arrive on separate frames.
func _stroke(tool: int, sound := "") -> Dictionary:
	if tool == 1: sound = "puff_luft"
	var before: Array = spel.forut.mangd.duplicate()
	var after := before.duplicate()
	if tool != 1: after[tool-1] -= 1
	if spel.forut.verktyg != tool or spel.forut.vila > 0. or after[tool-1] < 0:
		await fel("tool %d not ready for a single stroke" % tool)
	var clicks := int(Ljud.spelade.get("bruka",0))
	var puffs := int(Ljud.spelade.get(sound,0))
	var proof := {"used":false,"heard":sound.is_empty(),"invalid":false}
	var start := Time.get_ticks_msec()
	var observe := func():
		if not spel.inne or Time.get_ticks_msec() - start > 2500: return
		var supply: Array = spel.forut.mangd
		if spel.forut.verktyg != tool or (supply != after and (proof.used or supply != before)):
			proof.invalid = true
		if tool == 1:
			if spel.forut.vila > 0.: proof.used = true
		elif supply == after: proof.used = true
		if not sound.is_empty():
			var click := int(Ljud.spelade.get("bruka",0)) - clicks
			var puff := int(Ljud.spelade.get(sound,0)) - puffs
			proof.heard = click == 1 and puff == 1
			if click > 1 or puff > 1: proof.invalid = true
	get_tree().process_frame.connect(observe)
	await _verktygstryck("bruka")
	observe.call()
	while spel.inne and not proof.invalid and not (proof.used and proof.heard) and Time.get_ticks_msec() - start < 2500:
		await get_tree().process_frame
	get_tree().process_frame.disconnect(observe)
	if not spel.inne: await fel("lost connection during tool %d stroke" % tool)
	if proof.invalid or spel.forut.mangd != after: proof.used = false
	if not proof.used or not proof.heard:
		logg("single stroke tool %d after %d ms · stock %s to %s · cooldown %.3f · sound deltas %d/%d · %s" % [
			tool,Time.get_ticks_msec()-start,before,spel.forut.mangd,spel.forut.vila,
			int(Ljud.spelade.get("bruka",0))-clicks,int(Ljud.spelade.get(sound,0))-puffs,proof])
	return proof

func _handprov() -> void:
	var tomt := [0, 0, 0, 0, 0]
	krav("empty hands at the start", spel.forut.verktyg == 0 and spel.forut.mangd == tomt)
	krav("no material at spawn", spel.varld.material_nu() == -1)
	await _verktygstryck("hamta")
	krav("Q gathers nothing in open air", spel.forut.verktyg == 0 and spel.forut.mangd == tomt and not Ljud.spelade.has("fyll"))
	await _verktygstryck("bruka")
	krav("empty hands fire nothing", spel.forut.vila <= 0 and not Ljud.spelade.has("bruka"))
	for id in [1, 2, 3, 4, 5, 0]:
		await _verktygstryck("byt")
		krav("Tab selects tool %d" % id, spel.forut.verktyg == id)
		if id == 1:
			var proof := await _stroke(1)
			krav("one stroke without a reservoir", proof.used and spel.forut.mangd == tomt)
			krav("bellows are heard only after the stroke", proof.heard)
		elif id == 2:
			var ljud: int = Ljud.spelade.get("bruka", 0)
			await _verktygstryck("bruka")
			krav("empty tongs stay empty", spel.forut.mangd == tomt and spel.forut.vila <= 0 and ljud == int(Ljud.spelade.get("bruka", 0)))
	# Down and up again inside a single frame, as with a quick tap at a low frame rate.
	await get_tree().process_frame   # before the game reads its keys, like a real press
	tryck("byt", true); tryck("byt", false)
	Input.flush_buffered_events()
	await vanta(0.4)
	krav("the shortest tap still counts", spel.forut.verktyg == 1)
	while spel.forut.verktyg != 0: await _verktygstryck("byt")
	await _verktygstryck("slag")
	await vanta(0.2)
	krav("a strike with empty hands is heard", Ljud.spelade.has("svep"))

# Only a return visit in a separate test world made by the client test.
func aterbesok() -> void:
	if not FileAccess.file_exists("user://min.varld") or not val.has("id") or not val.has("x") or not val.has("z"):
		spel.avsluta(1)
		return
	await borja("Knappen")
	await vanta(2.0)
	var pos: Vector3 = spel.varld.pos()
	var sparad := Vector2(float(val.x), float(val.z))
	krav("same player after upgrade", spel.forut.id == int(val.id))
	krav("position preserved on return", Vector2(pos.x, pos.z).distance_to(sparad) < 0.2)
	krav("no materials in tools after login", spel.forut.verktyg == 0 and spel.forut.mangd == [0, 0, 0, 0, 0])
	krav("legacy Q and right mouse bindings retained", Val.bindningar.hamta[0] == ["t", KEY_J] and Val.bindningar.bruka[0] == ["t", KEY_K])
	await _verktygstryck("byt")
	var proof := await _stroke(1)
	krav("returning player can use the bellows", spel.forut.verktyg == 1 and proof.used and proof.heard)
	print("RETURN %s: %d of %d checks" % ["DONE" if antal_fel == 0 else "FAILED", antal_krav - antal_fel, antal_krav])
	spel.avsluta(0 if antal_fel == 0 else 1)

# Reopen one of the two test travellers on a recovered copy. No inventory
# or world state is supplied to the simulation. The values are expectations.
func market_return() -> void:
	if not FileAccess.file_exists("user://min.varld"):
		spel.avsluta(1)
		return
	for key in ["name", "id", "x", "z", "coins", "berries", "seeds", "whole"]:
		if not val.has(key):
			spel.avsluta(1)
			return
	start_ms = Time.get_ticks_msec()
	tempo = 1.0
	await borja(val.name)
	await vanta(1.0)
	var pos: Vector3 = spel.varld.pos()
	krav("same traveller and seeds", spel.forut.id == int(val.id) and int(spel.mer.fron) == int(val.seeds))
	krav("same quay in Leth", Vector2(pos.x, pos.z).distance_to(Vector2(float(val.x), float(val.z))) < 0.2 and absf(pos.y - 11.0) < 0.25)
	krav("same Breeze and berries", spel.menyer.antal(0) == int(val.coins) and spel.menyer.antal(7) == int(val.berries))
	var whole := int(val.whole) == 1
	krav("same foundry delivery", spel.varldmer.get("klapp") == whole)
	var district = spel.sodra
	krav("one matching alarm in Old Kettle", district._alarm_striker.visible == whole
			and district._alarm_pan.visible != whole and district._alarm_pattern.visible != whole
			and district._alarm_mallet.visible != whole)
	await _till_leth("reopened")
	krav("sold berry still absent", spel.menyer.bud_laddade and spel.menyer.bud.is_empty())
	spel.menyer.stang_allt()
	print("MARKET RETURN %s: %d of %d checks" % ["DONE" if antal_fel == 0 else "FAILED", antal_krav - antal_fel, antal_krav])
	spel.avsluta(0 if antal_fel == 0 else 1)

## Measure real frame intervals within a part of the journey. Keep loading,
## screenshots (GPU reads) and pauses out of the measured interval.
var tider: Array[float] = []
var foregaende := 0
func _efter_bild() -> void:
	var nu := Time.get_ticks_usec()
	if foregaende > 0: tider.append((nu - foregaende) / 1000.0)
	foregaende = nu

func _mat_borja() -> void:
	if DisplayServer.get_name() == "headless": return
	tider.clear()
	foregaende = 0
	RenderingServer.render_loop_enabled = true
	RenderingServer.frame_post_draw.connect(_efter_bild)

## macOS presents no frames for a covered window, so draw them without presenting.
## The GPU queue still holds the loop back. A presented frame costs a little more.
func _draw_hidden() -> void:
	print("HIDDEN WINDOW: the next times are drawn without presenting")
	for i in 90:
		await get_tree().process_frame
		RenderingServer.force_draw(false)
	tider = tider.slice(20)

func _mat_slut(plats: String) -> void:
	if not RenderingServer.frame_post_draw.is_connected(_efter_bild): return
	RenderingServer.frame_post_draw.disconnect(_efter_bild)
	if tider.is_empty(): return
	tider.sort()
	var antal := tider.size()
	var p95 := tider[ceili(0.95 * antal) - 1]
	var medel: float = tider.reduce(func(a,b): return a+b,0.0) / float(antal)
	print("FRAME TIME step ", spel.detail.step, " ",  "%s %s quality %s view distance %s · %d frames · median %.1f ms · p95 %.1f ms · %.1f fps" % [
		plats, get_viewport().get_texture().get_size(), Val.v.grafik, Val.v.sikt,
		antal, tider[antal/2], p95, 1000.0/medel], " · %d draws %d k triangles" % [
		RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME),
		RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1000])
	if val.has("foundry"):
		print("FRAME TAIL %s p99 %.1f ms worst %.1f ms" % [plats,tider[ceili(0.99*antal)-1],tider[-1]])

## Cross the village and fly north using movement, mouse and wing controls.
## Use a fresh profile at normal speed. The world's wind drives the glider.
func norr() -> void:
	start_ms = Time.get_ticks_msec()
	tempo = 1.0
	await borja("Svale")
	await vanta(5.)
	# An Enter event can land in the blank chat box as the Mac window
	# opens. Dismiss only an empty draft in this isolated flight test.
	if spel.menyer.chattrad and spel.menyer.chattrad.text.is_empty():
		await _arrow(KEY_ESCAPE)
		await vanta(0.35)
	await bild("norr_kite")
	if DisplayServer.get_name() != "headless":
		await _rita(30, "warm-up")
		_mat_borja()
		await _rita(121, "frame timing")
		_mat_slut("at the bell")
	var strand := Vector3(110.,330.,311.)
	var kant := Vector3(108.,330.,271.)
	var forsta := Vector3(107.,324.,235.)
	var andra := Vector3(91.,355.,158.)
	for p: Vector3 in [strand, kant]:
		if p == kant: _mat_borja()
		await _walk_square(p, 1.0, 16.0)
		if p == kant: _mat_slut("across the bridge")
		styr({"dir": Vector2.ZERO, "yaw": 3.235, "pitch": -0.10, "knappar": 0})
		await vanta(0.35)
		await bild("norr_bro" if p == strand else "norr_kant")
	for mal: Vector3 in [forsta, andra]:
		var lyft := mal == andra
		if lyft:
			# Launch early in the same pressure wave that lifts the leaves.
			var stopp := Time.get_ticks_msec() + 65000
			while fposmod(spel.varld.tid(),60.) < 4. or fposmod(spel.varld.tid(),60.) > 13.:
				if Time.get_ticks_msec() > stopp: await fel("no pressure wave")
				await vanta(0.1)
			krav("updraught from the island vent", spel.varld.uppvind() > 10.)
		var t0 := Time.get_ticks_msec()
		var lyfte := false
		var ute := false
		var kort := false
		while Time.get_ticks_msec() - t0 < 20000:
			await get_tree().process_frame
			if not spel.inne: await fel("lost connection during glide")
			await _kontrollera_flygkort(false)
			var q: Vector3 = spel.varld.pos()
			var d := Vector2(mal.x-q.x,mal.z-q.z)
			# Land outside the updraught. Keep the wing open until the
			# whole body has passed the edge of the island.
			var landa := d.length() < 10. and q.y < mal.y + 5. and lyfte
			if q.y < mal.y - (34. if lyft else 6.): await fel("missed island " + str(mal))
			if spel.forut.lage == 2: lyfte = true
			if lyfte and spel.forut.lage == 3: await fel("climbed during glide")
			if lyfte and absf(q.y-mal.y) < 0.12 and spel.forut.lage == 0 and d.length() < 12.: break
			if not lyft or q.y > mal.y + 9.: ute = true
			if not ute: d = Vector2(forsta.x-q.x,forsta.z-q.z)
			else: d.y += 8.
			var rikt := d if d.length() > (1.3 if ute else 0.7) else Vector2.ZERO
			var sikte := atan2(d.x,d.y) if ute and d.length() > 3. else 3.34
			# Feather the wing near the rising air and during the final turn.
			var wing := 4097 if not ute or d.length() < 30. else 1
			styr({"dir": rikt, "yaw": sikte, "pitch": -0.26 if ute else 0.07, "knappar": 0 if landa else wing})
			if not kort and lyfte and ute and q.z < (206. if lyft else 261.):
				kort = true
				_boka_flygkort("norr_flykt" if lyft else "norr_glid")
		slapp()
		await _kontrollera_flygkort(true)
		if not kort and DisplayServer.get_name() != "headless": await _bildfel("missing frame flying to " + str(mal))
		await vanta(0.3)
		logg("landing " + str(spel.varld.pos()))
		if not lyfte or absf(spel.varld.pos().y-mal.y) > 0.15 or platt(spel.varld.pos(),mal)>13.:
			await fel("landing " + str(mal))
		krav("glide to " + str(mal), spel.forut.lage == 0)
		await _walk_square(mal, 1.0, 5.0)
		styr({"dir": Vector2.ZERO, "yaw": 3.34 if not lyft else 0.2, "pitch": 0.08 if not lyft else -0.42, "knappar": 0})
		await vanta(0.35)
		await bild("norr_utsikt" if lyft else "norr_lyft")
		if not lyft and val.has("hearth"):
			await load("res://prov/hav.gd").hearth_crossing(self, forsta)
			return
	print("NORTH %s: %d of %d checks" % ["DONE" if antal_fel == 0 else "FAILED", antal_krav - antal_fel, antal_krav])
	spel.avsluta(0 if antal_fel == 0 else 1)

func _coast() -> void:
	await load("res://prov/coast.gd").new().run(self)

func hav() -> void:
	await load("res://prov/hav.gd").kor(self)

func _jobb(nr := 6) -> Dictionary:
	var a: Array = spel.menyer.arbeten()
	return a[nr] if a.size() > nr else {}

func _traffa_iven() -> void:
	var plats := Vector3(109.65,330,314.4)
	if not await spela_mot("ga",plats,func(): return platt(spel.varld.pos(),plats)<1.55,12,"",false):
		await fel("could not find Iven")
	await vanta(0.35)
	var vem: Array = spel.varld.anvand_nu()
	if vem.size() < 2 or vem[1] != "Iven Pike": await fel("wrong neighbour " + str(vem))
	await _verktygstryck("anvand",6)
	if spel.menyer.skarm != "arbete": await fel("no conversation with Iven")
	krav("talked to Iven", _jobb().kand)

func _val(text: String) -> void:
	var b := knapp(text)
	if not b or b.disabled: await fel("missing reply " + text)
	await klicka(b)
	await vanta(0.38)

func arbete() -> void:
	start_ms = Time.get_ticks_msec()
	tempo = 1.0
	if val.has("tour"):
		await vanta(2.0)
		await bild("menu")
	await borja("Jory")
	await vanta(3.0)
	var morning := fposmod(spel.varld.tid(),1440.0)
	krav("a fresh local world starts in morning light", morning >= 45.0 and morning < 90.0)
	var jag: int = spel.forut.id
	if _jobb().is_empty(): await fel("no jobs available")
	krav("own empty journal on arrival", not _jobb().kand and not _jobb().tand)
	await bild("kaj_ankomst")
	if val.has("atlas"):
		await flik("karta")
		for ort in ["kart_hem","kart_kust","kart_ovre","kart_djup"]:
			await _val(Text.t(ort))
			await bild(ort)
		spel.menyer.stang_allt()
	var bar: int = spel.menyer.antal(7)
	var pengar: int = spel.menyer.antal(0)
	await _traffa_iven()
	krav("no job offer until requested", knapp(Text.t("ar_ta")) == null and spel.hud.riktmarke.is_empty())
	await _val(Text.t("ask_lesson"))
	krav("lesson is free and does not sign you up", not _jobb().aktiv and spel.hud.riktmarke.is_empty())
	await bild("first_lesson")
	await _val(Text.t("ask_job"))
	await bild("kaj_iven")
	await _val(Text.t("ar_sen"))
	krav("conversation without commitment", not _jobb().aktiv)
	await _traffa_iven()
	await _val(Text.t("ask_job"))
	await _val(Text.t("ar_ta"))
	krav("accepted a job", _jobb().aktiv and not _jobb().redo)
	await flik("vaska")
	await _val(Text.t("journal"))
	await _val(_jobb().titel)
	await _val(Text.t("ar_visa"))
	krav("optional bearing", not spel.hud.riktmarke.is_empty() and spel.hud.riktmarke[1] == Vector2(115,307))
	var back := Vector3(115,330,307)
	if not await spela_mot("ga",back,func(): return platt(spel.varld.pos(),back)<1.8,16,"",false): await fel("could not find the water")
	styr({"dir": Vector2.ZERO, "yaw": PI, "pitch": -0.5, "knappar": 0})
	await vanta(0.4)
	await _verktygstryck("hamta")
	krav("learned water handling through play", "Water bottle" in str(spel.varld.field_notes()))
	krav("water collected, berries untouched", _jobb().redo and spel.menyer.antal(7) == bar)
	await flik("vaska")
	await _val(Text.t("journal"))
	await _val(_jobb().titel)
	await bild("journal_entry")
	await _val(Text.t("ar_avsta"))
	krav("discovery retained after dropping job", not _jobb().aktiv and _jobb().redo)
	await _traffa_iven()
	await _val(Text.t("ask_job"))
	await _val(Text.t("ar_ta"))
	spel.lamna_varlden()
	await borja("Jory")
	await vanta(1.7)
	krav("commitment and discovery after restart", spel.forut.id == jag and _jobb().aktiv and _jobb().redo)
	await _traffa_iven()
	await bild("kaj_svar")
	await _val(_jobb().lon)
	krav("berry and payment", spel.menyer.antal(7) == bar-1 and spel.menyer.antal(0) == pengar+6)
	krav("job complete and lantern lit", _jobb().klar and not _jobb().aktiv and _jobb().tand)
	krav("signal visible", spel.fyrar.nara.has(6) and spel.fyrar.nara[6].has_meta("tand") and spel.fyrar.nara[6].find_child("lens",true,false).material_override != null)
	styr({"dir": Vector2.ZERO, "yaw": -2.72, "pitch": -0.12, "knappar": 0})
	await vanta(0.65)
	await bild("kaj_lykta")
	await _traffa_iven()
	krav("no duplicate payment", knapp(_jobb().lon) == null)
	await _val(Text.t("ar_hej"))
	spel.lamna_varlden()
	await borja("Moss")
	await vanta(1.5)
	krav("next traveller sees the same light with a separate journal", spel.forut.id != jag and _jobb().tand and not _jobb().kand and not _jobb().klar)
	spel.lamna_varlden()
	await borja("Jory")
	await vanta(1.3)
	krav("receipt and payment persisted", _jobb().klar and spel.menyer.antal(0) == pengar+6 and spel.menyer.antal(7) == bar-1)
	print("JOURNAL %s: %d of %d checks" % ["DONE" if antal_fel == 0 else "FAILED",antal_krav-antal_fel,antal_krav])
	if val.has("tour") and antal_fel == 0:
		spel.lamna_varlden()
		antal_krav = 0
		await origins()
		return
	spel.avsluta(0 if antal_fel == 0 else 1)

func _arrow(code: Key) -> void:
	for down in [true,false]:
		var event := InputEventKey.new()
		event.keycode = code
		event.pressed = down
		Input.parse_input_event(event)
		await get_tree().process_frame

func _choose_origin(index: int) -> void:
	await vanta(0.65)
	await _val(Text.t("utseende"))
	var choice := spel.menyer.rot.find_child("StartOrigin", true, false) as OptionButton
	if not choice or choice.item_count != 5: await fel("missing home selector")
	if choice.selected != 0: await fel("previous choice leaked into character creation")
	# A cold graphical start can give native focus to the window during
	# the first menu interaction. Wait for the popup before navigating.
	if DisplayServer.get_name() != "headless": await _rita(4, "origin picker")
	var popup := choice.get_popup()
	choice.grab_focus()
	await get_tree().process_frame
	await _arrow(KEY_ENTER)
	await vanta(0.35)
	if not popup.visible:
		await klicka(choice)
		await vanta(0.35)
	if not popup.visible: await fel("home list did not open")
	if val.has("trace"): logg("origin focus before input %d" % popup.get_focused_item())
	await _arrow(KEY_HOME)
	for unused in range(index): await _arrow(KEY_DOWN)
	if val.has("trace"): logg("origin focus after input %d" % popup.get_focused_item())
	await _arrow(KEY_ENTER)
	await vanta(0.35)
	if spel.menyer.start_origin != index: await fel("could not select home %d, got %d" % [index,spel.menyer.start_origin])
	if index == 1: await bild("appearance")
	await _val(Text.t("tillbaka"))

func _walk_square(point: Vector3, tolerance := 1.15, max_s := 8.0) -> void:
	# Allow the entire approach at ordinary jogging speed plus a stop and turn.
	# Long legs may need more time than the original local interaction budget.
	var budget := maxf(max_s, platt(spel.varld.pos(), point) / 2.5 + 3.0)
	var deadline := Time.get_ticks_msec() + budget * 2000.0 / tempo
	if not await spela_mot("ga",point,func(): return platt(spel.varld.pos(),point)<1.75,budget,"",false):
		await fel("could not approach " + str(point))
	await vanta(0.28)
	# Move the last metre at a walk. Check the resting position after letting go.
	while spel.inne and Time.get_ticks_msec() < deadline:
		var d: Vector3 = point - spel.varld.pos()
		if Vector2(d.x,d.z).length() < tolerance: break
		styr({"dir":Vector2(d.x,d.z).normalized(),"yaw":atan2(d.x,d.z),"pitch":-0.15,"knappar":4096})
		while spel.inne and Time.get_ticks_msec() < deadline:
			await get_tree().process_frame
			if platt(spel.varld.pos(), point) < tolerance: break
			var to_goal: Vector3 = point - spel.varld.pos()
			if Vector2(d.x,d.z).dot(Vector2(to_goal.x,to_goal.z)) <= 0.: break
		slapp()
		await vanta(0.24)
	slapp()
	if not spel.inne: await fel("lost connection approaching " + str(point))
	if Time.get_ticks_msec() >= deadline or platt(spel.varld.pos(),point) >= tolerance:
		await fel("unable to reach %s on foot from %s" % [point,spel.varld.pos()])

func _aim_at_worksite(tool: int, point: Vector3) -> void:
	# A live window can deliver more mouse motion between aiming and firing.
	# Keep the original settling time, measured with the reticle on target.
	var deadline := Time.get_ticks_msec() + 1500
	var steady_since := -1
	while spel.inne and Time.get_ticks_msec() < deadline:
		Input.flush_buffered_events()
		var delta: Vector3 = point - spel.varld.pos()
		var yaw := atan2(delta.x,delta.z)
		var pitch := 0.0 if tool == 1 else -atan2(0.98,Vector2(delta.x,delta.z).length()-0.68)
		var aligned := absf(wrapf(yaw - spel.yaw, -PI, PI)) < 0.015 and absf(pitch - spel.pitch) < 0.015
		if not aligned or not spel.fangad() or not spel.mus_last or spel.forut.vila > 0.0:
			steady_since = -1
			styr({"dir":Vector2.ZERO, "yaw":yaw, "pitch":pitch, "knappar":0})
		elif steady_since < 0:
			steady_since = Time.get_ticks_msec()
		elif Time.get_ticks_msec() - steady_since >= 160:
			return
		await get_tree().process_frame
	await fel("could not steady tool %d on %s · aim %.3f,%.3f" % [tool, point, spel.yaw, spel.pitch])

func _tool_shot(tool: int, point: Vector3) -> void:
	for step in range(6):
		if spel.forut.verktyg == tool: break
		await _verktygstryck("byt")
	if spel.forut.verktyg != tool: await fel("tool selection failed")
	await _aim_at_worksite(tool,point)
	var stock := int(spel.forut.mangd[tool - 1])
	logg("tool %d · aim %.3f,%.3f · wind %s · supply %d" % [tool,spel.yaw,spel.pitch,spel.varld.vind_vid(point),stock])
	if val.has("trace"):
		logg("bystanders %s" % str(spel.varld.skyltar(point,3.8)))
	var proof := await _stroke(tool)
	await vanta(0.2)
	# Only the bellows can fire without consuming a charge. Never retry a shot.
	if not proof.used or not proof.heard: await fel("unconfirmed tool %d stroke at %s" % [tool,point])
	if tool != 1 and int(spel.forut.mangd[tool - 1]) != stock - 1:
		await fel("tool %d did not spend one charge at %s · aim %.3f,%.3f" % [tool,point,spel.yaw,spel.pitch])
	if val.has("trace"): logg("site %s · notes %s" % [point, spel.varld.field_notes()])

func _solve_home(i: int, centre: Vector3, elder: Vector3) -> void:
	var site: Array = spel.varld.worksites()[i]
	var target: Vector3 = site[2]
	var tile := target + Vector3.BACK * (2 if i == 1 else 0)
	var sources := [[site[0],3],[centre,2],[site[1],4]]
	for item in sources:
		if (i < 2 and item[1] == 4) or (i == 2 and item[1] == 2): continue
		await _walk_square(item[0],1.1)
		styr({"dir":Vector2.ZERO, "yaw":PI, "pitch":0.0, "knappar":0})
		await vanta(0.25)
		if spel.varld.material_nu() != item[1]-1:
			await fel("supply outside reach at " + str(item))
		await _verktygstryck("hamta")
		if spel.forut.verktyg != item[1]: await fel("missing supply " + str(item))
		if i == 0 and item[1] == 2:
			await flik("vaska")
			await _val(Text.t("tillverka"))
			var cook: Button = await radknapp(spel.menyer.saknamn(9),Text.t("gor"))
			if cook == null: await fel("no soup recipe")
			await klicka(cook)
			await vanta(0.5)
			spel.menyer.stang_allt()
			krav("supper cooked at the village fire", spel.menyer.antal(9)==1 and spel.menyer.antal(7)==2)
	await _walk_square(tile + Vector3.BACK*2.0,0.39)
	logg("aiming from %s at %s" % [spel.varld.pos(),tile])
	await _tool_shot(3,tile)
	krav("water alone cannot solve the problem", not spel.varld.worksite_done(i))
	if i != 2: await _tool_shot(2,tile)
	if i == 1: await _tool_shot(1,tile)
	if i >= 2: await _tool_shot(4,tile)
	await vanta(0.5)
	krav("the right change reaches the journal", spel.varld.worksite_done(i) and _jobb(i).redo)
	await bild("result_%d" % i)
	if not _jobb(i).redo: await fel("missing reaction at " + str(tile) + " · " + str(_jobb(i).mal))
	await _walk_square(elder,1.5)
	await _verktygstryck("anvand",i)
	await _val(_jobb(i).lon)
	# A personal receipt and a shared lantern arrive on different updates.
	# Wait for both, without submitting a second claim.
	var due := Time.get_ticks_msec() + 3000
	while spel.inne and Time.get_ticks_msec() < due:
		var job := _jobb(i)
		if job.get("klar",false) and job.get("tand",false) and not job.get("aktiv",true):
			break
		await get_tree().process_frame
	krav("resident settles the debt", _jobb(i).klar and _jobb(i).tand and not _jobb(i).aktiv)

func _runner_pages() -> int:
	var pages: Array = JSON.parse_string(spel.varld.field_notes())
	return pages.filter(func(page): return page[0] == "Three pulls").size()

func _runner_lit() -> bool:
	if spel.rescue_lines.get_child_count() != 1: return false
	var lamp := spel.rescue_lines.get_child(0) as MeshInstance3D
	var paint := lamp.mesh.surface_get_material(0) as ShaderMaterial
	return float(paint.get_shader_parameter("wick")) > 0.0

func _inspect_runner() -> void:
	var previous: float = spel.hud.pratare[2]
	tryck("anvand", true)
	Input.flush_buffered_events()
	await get_tree().process_frame
	await vanta(0.13)
	tryck("anvand", false)
	Input.flush_buffered_events()
	var due := Time.get_ticks_msec() + 3000
	while spel.inne and Time.get_ticks_msec() < due:
		if spel.rescue_seen == 1 and spel.hud.pratare[2] > maxf(0.0,previous): return
		await get_tree().process_frame

func wool() -> void:
	start_ms = Time.get_ticks_msec()
	tempo = 1.0
	await _choose_origin(3)
	await borja("Rowan")
	await vanta(1.7)
	var reader := int(spel.forut.id)
	krav("new reader at Crow’s Rest", platt(spel.varld.pos(),Vector3(4,10,-562)) < 2.0 and spel.rescue_seen == 0)
	var first: Array = spel.tabeller.atlas.rescue_lines[0]
	var post: Vector3 = first[0]
	var lane: Vector3 = first[1]
	await _walk_square(Vector3(-12,10,-570))
	await _walk_square(post + lane * 3.4)
	await _walk_square(post + lane * 1.65,0.5)
	var action: Array = spel.varld.anvand_nu()
	krav("approach alone leaves the lamp dark", spel.rescue_seen == 0 and not _runner_lit() and not action.is_empty() and action[0] == "read_signal")
	await bild("white_wool")
	await _inspect_runner()
	krav("one press reads the runner", spel.rescue_seen == 1 and _runner_lit() and spel.hud.pratare[1] == Text.t("wool_runner"))
	krav("only local evidence in field notes", _runner_pages() == 1 and not spel.varld.field_notes().contains("Mara spliced"))
	krav("no pledge or assignment", not spel.mer.valt and not _jobb(2).aktiv and spel.hud.riktmarke.is_empty())
	await vanta(0.8)
	var left: float = spel.hud.pratare[2]
	await _inspect_runner()
	krav("a second look without a duplicate page", _runner_pages() == 1 and spel.hud.pratare[2] > left)
	spel.lamna_varlden()
	await borja("Rowan")
	await vanta(1.5)
	krav("the same reader keeps the light after restart", int(spel.forut.id) == reader and spel.rescue_seen == 1 and _runner_lit() and _runner_pages() == 1)
	print("WOOL %s: %d of %d checks" % ["DONE" if antal_fel == 0 else "FAILED",antal_krav-antal_fel,antal_krav])
	spel.avsluta(0 if antal_fel == 0 else 1)

func origins() -> void:
	start_ms = Time.get_ticks_msec()
	tempo = 1.0
	var people := ["Juniper","Linseed","Beryl","Quince"]
	var centres := [Vector3(0,10,570),Vector3(-570,10,0),Vector3(0,10,-570),Vector3(570,10,0)]
	var first_id := 0
	# home=1..4 plays one village, so four runs can share the clock.
	var homes: Array = [int(val.home) - 1] if val.has("home") else range(4)
	var first: int = homes[0]
	for i: int in homes:
		await _choose_origin(i + 1)
		await borja(people[i])
		await vanta(2.0)
		var home: Vector3 = centres[i]
		home.y = spel.varld.hojd(home.x, home.z) # Brindlewick lies lower than the other three
		var spawn := home + Vector3(4,0,8)
		var elder := home + Vector3(4,0,3)
		var here: Vector3 = spel.varld.pos()
		if i == first: first_id = int(spel.forut.id)
		if val.has("again"):
			# A world from an earlier build, copied into this HOME: everybody still stands on the ground with the errand they had.
			krav("old save keeps its place in " + _jobb(i).ort, platt(here, spawn) < 20. and absf(here.y - spel.varld.hojd(here.x, here.z)) < 1. and _jobb(i).aktiv)
			krav("nothing holds " + _jobb(i).namn + "'s neighbour", await spela_mot("ga",elder,func(): return platt(spel.varld.pos(),elder)<1.55,12,"",false))
			spel.lamna_varlden()
			continue
		logg("%s at %s" % [_jobb(i).ort, here])
		krav("arrival near " + _jobb(i).namn, here.distance_to(spawn)<1.5)
		krav("unpledged with no assigned errand", not spel.mer.valt and not _jobb(i).aktiv and not _jobb(i).kand)
		await bild("home_%d" % i)
		if not await spela_mot("ga",elder,func(): return platt(spel.varld.pos(),elder)<1.55,12,"",false):
			await fel("could not approach " + _jobb(i).namn)
		await vanta(0.4)
		var target: Array = spel.varld.anvand_nu()
		if target.size() < 2 or target[0] != "prata" or target[1] != "@ledare_%d" % i:
			await fel("wrong neighbour at " + str(target))
		await _verktygstryck("anvand",i)
		if spel.menyer.skarm != "arbete": await fel("wrong interaction " + str(spel.varld.anvand_nu()))
		krav("a neighbour greets you without a prompt to accept", _jobb(i).kand and not _jobb(i).aktiv and knapp(Text.t("ar_ta")) == null)
		await _val(Text.t("ask_%d" % i))
		krav("advice without auto tracking", not _jobb(i).aktiv and spel.hud.riktmarke.is_empty())
		await _val(Text.t("ask_job"))
		await bild("favour_%d" % i)
		await _val(Text.t("ar_ta"))
		krav("local challenge needs a real solution", _jobb(i).aktiv and not _jobb(i).redo and not spel.varld.worksite_done(i))
		var site: Vector3 = spel.varld.worksites()[i][2]
		var approach := site + Vector3(0,0,4)
		await _walk_square(approach,1.2,15.)
		await vanta(0.4)
		krav("arrival alone does not count", not _jobb(i).redo and not spel.varld.worksite_done(i))
		await bild("worksite_%d" % i)
		if val.has("practice"): await _solve_home(i,home,elder)
		if val.has("first_day"): await load("res://prov/first_day.gd").run(self, i, home)
		if val.has("errands"): await load("res://prov/story.gd").errands(self, i, home, elder)
		spel.lamna_varlden()
	await _choose_origin((first + 2) % 4 + 1)
	await borja(people[first])
	await vanta(1.6)
	krav("returning traveller keeps their identity", int(spel.forut.id) == first_id and bool(spel.mer.valt) == val.has("first_day"))
	krav("birthplace cannot move an existing character", platt(spel.varld.pos(),centres[first])<(260 if val.has("first_day") else 24) and (_jobb(first).klar if val.has("practice") else _jobb(first).aktiv) and not _jobb((first + 2) % 4).aktiv)
	print("ORIGINS %s: %d of %d checks" % ["DONE" if antal_fel == 0 else "FAILED",antal_krav-antal_fel,antal_krav])
	if val.has("harbours") and antal_fel == 0:
		spel.lamna_varlden()
		await _choose_origin(0)
		antal_krav = 0
		await _islander()
		return
	spel.avsluta(0 if antal_fel == 0 else 1)

func lek() -> void:
	start_ms = Time.get_ticks_msec()
	tempo = 1.0
	await borja("Prov")
	await vanta(6.0); await bild("1_start")
	await _verktygstryck("byt")
	await bild("1_handbalg")
	var bellows := await _stroke(1)
	krav("hand bellows in open air", spel.forut.verktyg == 1 and bellows.used and bellows.heard)
	# Approach the brook from the south and look towards the water.
	var back := Vector3(115, 330, 307)
	if not await spela_mot("ga", back, func(): return platt(spel.varld.pos(), back) < 1.8, 24, "", false): await fel("could not find the brook")
	styr({"dir": Vector2.ZERO, "yaw": PI, "pitch": -0.5, "knappar": 0})
	await vanta(0.4)
	krav("water within reach", spel.varld.material_nu() == 2)
	await _verktygstryck("hamta")
	krav("brook fills bottle", spel.forut.verktyg == 3 and spel.forut.mangd[2] == 3 and Ljud.spelade.has("fyll"))
	await bild("1_flaska")
	var eld := Vector3(126, 330, 296)
	if not await spela_mot("ga", eld, func(): return platt(spel.varld.pos(), eld) < 1.9, 24, "", false): await fel("could not find campfire")
	await vanta(0.4)
	krav("embers within reach", spel.varld.material_nu() == 1)
	await _verktygstryck("hamta")
	krav("tongs selected without spilling the water", spel.forut.verktyg == 2 and spel.forut.mangd == [0, 3, 3, 0, 0])
	await bild("2_glodtang")
	krav("the cooking fire lifts a wing before an ember is thrown", spel.varld.uppvind() > 0.)
	# Step out of the hearth's column. The next measurement must start
	# in still air, above unburnt grass, with no change in tool or fuel.
	await _walk_square(Vector3(122.3,330,296), 0.46)
	styr({"dir": Vector2.ZERO, "yaw": -1.65, "pitch": -0.84, "knappar": 0})
	await vanta(0.2)
	var fore: float = spel.varld.uppvind()
	var plats: Vector3 = spel.varld.pos()
	var ember := await _stroke(2,"puff_eld")
	await bild("3_glod"); await vanta(0.4)
	krav("one less ember after throwing", ember.used and ember.heard and spel.forut.mangd == [0, 2, 3, 0, 0])
	var efter: float = spel.varld.uppvind()
	krav("grass fire creates an updraught at the same spot (%.1f to %.1f)" % [fore, efter], is_zero_approx(fore) and (efter > 7.6 or is_equal_approx(efter, 7.6)) and spel.varld.pos().distance_to(plats) < 0.25)
	krav("a fire teaches lift before meeting Orla", "Rising heat" in str(spel.varld.field_notes()) and not _jobb(7).kand)
	await vanta(2.6); await bild("4_eld")
	for f in ["vaska", "karta", "tillverka", "folken"]: spel.menyer.visa_flikar(f); await vanta(0.4); await bild("m_" + f)
	spel.menyer.visa_valj_folk(); await vanta(0.4); await bild("m_folk")
	spel.menyer.visa_installningar(); await vanta(0.4); await bild("m_inst")
	spel.menyer.visa_kontroller(); await vanta(0.4); await bild("m_kontr")
	print("NETWORK ", spel.varld.natlage(), " frame time ", spel.hud.bildtid)
	print("TOOLS %s: %d of %d checks" % ["DONE" if antal_fel == 0 else "FAILED", antal_krav - antal_fel, antal_krav])
	spel.avsluta(0 if antal_fel == 0 else 1)

# ---- Item B: the whole adventure, from a new character until The First Breath is free ----
var tempo := 4.0
var start_ms := 0
# Waking up leaves up to another second on the server clock. Observe
# transitions even while the pilot waits for the button or its response.
# Keep the original poll budget independent of the diagnostic count.
var down_polls := 0
var falls := 0
var down_id := -1

func _observe_fall(id: int, remaining: float, health: float) -> int:
	if down_id != id: down_id = -1
	if remaining > 0.0 and down_id == -1:
		down_id = id
		falls += 1
		return 1
	if remaining <= 0.0 and health > 0.0 and down_id == id:
		down_id = -1
		return -1
	return 0

func _process(_delta: float) -> void:
	if not spel.inne:
		down_id = -1
		return
	var j: Dictionary = spel.forut
	if j.is_empty(): return
	match _observe_fall(j.id, j.nere, j.hp):
		1: logg("fell at %s · observation %d · traveller %d · %.2f s remaining" % [spel.varld.pos(),falls,j.id,j.nere])
		-1: logg("recovered at %s · traveller %d · health %.2f" % [spel.varld.pos(),j.id,j.hp])

func logg(t: String) -> void:
	print("[%4d s] %s" % [(Time.get_ticks_msec() - start_ms) / 1000, t])
func fel(t: String) -> void:
	slapp()
	logg("FAILED: " + t + "  " + str(spel.forut)); await bild("fel"); spel.avsluta(1)
	await vanta(1e9)
## Steer with the brain until the condition holds. The picture is drawn only when a shot is taken.
func spela_mot(mal: String, plats: Vector3, klart: Callable, max_s: float, kort := "", valj_folk := true) -> bool:
	RenderingServer.render_loop_enabled = RenderingServer.frame_post_draw.is_connected(_efter_bild)
	var t0 := Time.get_ticks_msec(); var sist := 0.0; var kort_t := t0 + 5000; var nr := 0; var bosskort := false
	var nasta_logg := t0 + 15000
	while Time.get_ticks_msec() - t0 < max_s * 1000.0 / tempo * 2.0:
		await get_tree().process_frame
		if not spel.inne:
			slapp()
			logg("lost connection on the way to %s" % plats)
			return false
		if Time.get_ticks_msec() >= nasta_logg:
			nasta_logg += 15000
			logg("%s towards %s · at %s · room %s · state %s · menu %s" % [mal, plats, spel.varld.pos(), spel.forut.mall, spel.forut.lage, spel.menyer.skarm])
		var framme: bool = klart.call()
		await _kontrollera_flygkort(framme)
		if framme: slapp(); return true
		var j: Dictionary = spel.forut
		if resprov and not flygbild and j.lage == 2 and j.pos.y < 300.0:
			flygbild = true
			_boka_flygkort("resa_flyg")
		if j.nere > 0.0:
			slapp()
			down_polls += 1
			logg("down check %d · %.2f s remaining" % [down_polls, j.nere])
			if down_polls > 25 or falls > 25: return false
			await vanta(6.0 / tempo)
			var b := knapp(Text.t("vakna"))
			if b and spel.forut.nere > 0.0: await klicka(b); await vanta(0.5)
			continue
		if spel.menyer.skarm == "folk":
			slapp(); await bild("folk"); logg("choosing a people")
			await klicka(knapp(Text.t("valj"))); await vanta(0.2)
			if not knapp(Text.t("bekrafta_folk")): await fel("missing confirmation of allegiance")
			if spel.mer.get("valt", false): await fel("allegiance saved before confirmation")
			await klicka(knapp(Text.t("bekrafta_folk"))); await vanta(0.5)
			continue
		var nu := Time.get_ticks_msec() * tempo / 1000.0
		if nu - sist < 0.1: continue
		var i: Dictionary = spel.varld.auto(mal, plats, minf(nu - sist, 0.3)); sist = nu
		var a: Array = spel.varld.anvand_nu()
		if valj_folk and mal == "ga" and a.size() > 0 and str(a[0]).trim_prefix("g_") == "valj_folk" and not spel.mer.get("valt", false):
			i.knappar |= 64
		elif mal == "rensa" and a.size() > 0 and a[0] == "oppna" and int(nu * 10) % 6 < 3: i.knappar |= 64
		elif mal != "rensa": i.knappar &= ~64
		styr(i)
		if kort != "" and not bosskort and j.strid:
			for g in spel.varld.skyltar(spel.varld.pos(), 26):
				if g.boss and g.pos.distance_to(spel.varld.pos()) < 9.0:   # the whole boss and the group in one picture
					bosskort = true; slapp()
					# Stand where no wall comes between the lens and the leader.
					var target: Vector3 = g.pos * Vector3(1, 0, 1) + Vector3.UP * (6.0 if mall_stor() else 1.6)
					var away: Vector3 = (spel.varld.pos() - g.pos) * Vector3(1, 0, 1)
					away = away.normalized() if away.length() > 0.5 else Vector3.FORWARD
					var best := Vector3.ZERO
					var open := -1.0
					for turn in [0, 1, -1, 2, -2, 3, -3, 4]:
						var eye: Vector3 = target + away.rotated(Vector3.UP, turn * PI / 4.0) * (12.0 if mall_stor() else 6.5) + Vector3.UP * 2.4
						var free: float = spel.varld.kamera_fri(target, eye)
						if free > open + 0.01: open = free; best = target.lerp(eye, minf(free, 1.0))
					spel.fast_kamera = [best, target]
					await bild(kort + "_boss"); spel.fast_kamera = []; RenderingServer.render_loop_enabled = false
					break
		if kort != "" and nr < 3 and Time.get_ticks_msec() > kort_t and j.strid:
			nr += 1; kort_t = Time.get_ticks_msec() + 6000
			slapp(); await bild("%s_%d" % [kort, nr]); RenderingServer.render_loop_enabled = false
	slapp()
	return false
func mall_stor() -> bool: return spel.forut.mall == 8
func platt(a: Vector3, b: Vector3) -> float: return Vector2(a.x - b.x, a.z - b.z).length()
# Little Kettle lies straight above Old Kettle. A vertical projection
# cannot tell whether we have reached the village or landed on the island 230 m above.
func _till_hembyn(p: Vector3) -> void:
	var ovre: Vector3 = spel.varld.stationer()[1]
	var framme := func():
		var q: Vector3 = spel.varld.pos()
		return spel.forut.lage == 0 and (platt(q, p) < 9.0 or q.distance_to(ovre) < 33.0)
	if not await spela_mot("ga", p, framme, 900): await fel("could not reach Old Kettle")
	if spel.varld.pos().y > 125:
		await ga_till(ovre, "Little Kettle", 2.2)
		await vanta(0.2)
		var a: Array = spel.varld.anvand_nu()
		if a.is_empty() or str(a[0]).trim_prefix("g_") != "old_kettle": await fel("could not find the lift to Old Kettle")
		tryck("anvand", true); await vanta(0.13); tryck("anvand", false); await vanta(0.5)
		if spel.varld.pos().y > 125: await fel("lift stayed at Little Kettle")
	await ga_till(p, "Old Kettle", 9.0)

func ga_till(p: Vector3, namn: String, nara := 3.0) -> void:
	var framme := func():
		var q: Vector3 = spel.varld.pos()
		return platt(q, p) < nara and absf(p.y - q.y) < maxf(nara, 5.5) and spel.forut.lage == 0
	if not await spela_mot("ga", p, framme, 900): await fel("did not arrive at " + namn)
	logg("arrived at " + namn)
func rensa(mall: int) -> void:
	var namn: String = spel.tabeller.mallar[mall].namn[0]
	await bild("port_%d" % mall)
	for f in 8:
		# A tame animal may stand before the gate. Step past it, as the prompt suggests.
		if (spel.varld.anvand_nu() + [""])[0] == "rid":
			styr({"dir": Vector2.RIGHT.rotated(f * 0.8), "yaw": 0.0, "pitch": 0.0, "knappar": 0}); await vanta(0.5); slapp()
			continue
		tryck("anvand", true); await vanta(0.12); tryck("anvand", false); await vanta(0.4)
		if knapp(Text.t("med_foljare")): break
	if not knapp(Text.t("med_foljare")): await fel("gate to %s is unresponsive" % namn)
	await klicka(knapp(Text.t("med_foljare")))
	for i in 100:
		if spel.forut.mall == mall: break
		await vanta(0.1)
	if spel.forut.mall != mall: await fel("could not enter " + namn)
	if resprov: await _prov_vissla(mall)
	hort.erase("starkare")
	if not await spela_mot("rensa", Vector3.ZERO, func(): return hort.has("starkare"), 600, "rum_%d" % mall): await fel("could not clear " + namn)
	logg("cleared " + namn)
	await vanta(0.5)
	tryck("meny", true); await vanta(0.1); tryck("meny", false); await vanta(0.2)
	if spel.forut.mall >= 0:
		await klicka(knapp(Text.t("ga_ut")))
		for i in 100:
			if spel.forut.mall < 0: break
			await vanta(0.1)
	else: spel.menyer.stang_allt()
	await vanta(1.0)
	if spel.forut.mall >= 0: await fel("could not leave " + namn)
## The button on the same row as a text in a list, scrolled into view so that the mouse reaches it.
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
## Chop wood by the road, walk to the forge, and make and put on what the bag allows.
func rusta(by: Vector3) -> void:
	for forsok in 40:
		if spel.menyer.antal(1) >= 8: break
		var t: Vector3 = spel.varld.narmast(1)
		if t == Vector3.ZERO: break
		if not await spela_mot("ga", t, func(): return platt(spel.varld.pos(), t) < 1.9 and absf(spel.varld.pos().y-t.y)<2., 60): break
		var fore: int = spel.menyer.antal(1); var slut := Time.get_ticks_msec() + 6000 / tempo * 2
		while Time.get_ticks_msec() < slut and spel.menyer.antal(1) == fore:
			var v: Vector3 = t - spel.varld.pos()
			for ned in [4, 0]: styr({"dir": Vector2.ZERO, "yaw": atan2(v.x, v.z), "pitch": 0.0, "knappar": ned}); await vanta(0.06)
		slapp()
	logg("has %d Timber" % spel.menyer.antal(1))
	await ga_till(by, "home again", 12.0)
	var s: Vector3 = spel.varld.narmast(-1)
	# The server lets a smith work within 8 m of the middle. The wall itself stands at 5.2.
	await ga_till(s, "the smithy", 7.0)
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
			if b: await klicka(b); await vanta(0.4); logg("forged and equipped " + namn)
	await bild("smide"); spel.menyer.stang_allt()
	if spel.mer.drakt == null: await fel("could not forge any armour")
## A short, separate journey with a new character in an isolated test world.
## No positions are written. The lifts too must be used through a real button.
func _hiss(fran: Vector3, till: Vector3, nyckel: String) -> void:
	await ga_till(fran, nyckel, 1.9)
	await vanta(0.25)
	var a: Array = spel.varld.anvand_nu()
	if a.is_empty() or str(a[0]).trim_prefix("g_") != nyckel: await fel("wrong action at " + nyckel)
	await bild("hiss_" + nyckel + "_" + str(roundi(fran.y)))
	tryck("anvand", true); await vanta(0.13); tryck("anvand", false)
	for i in 30:
		await vanta(0.1)
		if spel.varld.pos().distance_to(till) < 1.5: break
	var framme: bool = spel.varld.pos().distance_to(till) < 1.5
	krav("lift " + nyckel, framme)
	if not framme: await fel("lift did not reach " + nyckel)
	logg("lift " + nyckel + " " + str(spel.varld.pos()))
	await vanta(0.3)

# At the entrance the player has a clear view of the companions.
# Try the real whistle and the answer in the dialogue before the group moves.
func _prov_vissla(mall: int) -> void:
	await vanta(0.8)
	var order: String = spel.varld.order_nu()
	krav("order at entrance %d" % mall, order != "" and Text.finns("o_" + order))
	await bild("resa_order_%d" % mall)
	for par in [["order_fanga", "order_hall"], ["order_folj", "order_slapp"]]:
		for svar in par: hort.erase(svar)
		tryck("vissla", true); await vanta(0.08); tryck("vissla", false)
		for i in 20:
			await vanta(0.1)
			if hort.has(par[0]) or hort.has(par[1]): break
		krav("whistle response " + str(par), hort.has(par[0]) or hort.has(par[1]))
		await vanta(0.3)

func _prov_salar() -> void:
	var d: Vector2 = spel.tabeller.dungeons[0]
	await ga_till(Vector3(d.x, spel.varld.hojd(d.x, d.y), d.y), "The Bellfoundry", 4.5)
	await rensa(0)
	var m: Vector2 = spel.tabeller.regioner[0].mitt
	m -= m.normalized() * 9.0
	await ga_till(Vector3(m.x, spel.varld.hojd(m.x, m.y), m.y), "The Crucible of Kharoven", 4.5)
	await rensa(4)
	await vanta(1.5)
	krav("the pillar in Kharoven awoke", spel.varldmer.vackta[0])

# Two names in the same local world. No money put in, no goods made up.
func _till_leth(kort: String) -> void:
	var la: Vector2 = spel.tabeller.la
	await ga_till(Vector3(la.x, spel.varld.hojd(la.x, la.y), la.y), "Leth", 7.5)
	await vanta(0.5)
	await bild("resa_leth_" + kort)
	await flik("vaska")
	await klicka(knapp(Text.t("handel")))
	for i in 40:
		await vanta(0.1)
		if spel.menyer.bud_laddade: return
	await fel("market did not respond")

func _prov_leth(saljare: String) -> void:
	var bar: int = spel.menyer.antal(7)
	krav("berries packed before departure", bar > 0)
	await _till_leth("saljare")
	krav("cargo reached Leth", spel.menyer.antal(7) == bar)
	if spel.menyer.varuval.get_selected_id() != 7: await fel("expected berries in a new traveller’s bag")
	var kassa: int = spel.menyer.antal(0)
	await klicka(knapp(Text.t("salj"))); await vanta(0.8)
	var utbud: Array = spel.menyer.bud
	if utbud.size() != 1: await fel("missing listing in Leth")
	var post: Dictionary = utbud[0]
	krav("one item listed for five Breeze", post.egen and int(post.sak) == 7 and int(post.pris) == 5 and int(post.antal) == 1 and spel.menyer.antal(7) == bar - 1)
	krav("only the seller can withdraw the listing", knapp(Text.t("dra_tillbaka")) != null and knapp(Text.t("kop")) == null)
	await bild("resa_annons")
	logg("listed a berry in Leth")
	spel.lamna_varlden(); await vanta(0.5)
	krav("seller listings cleared before changing name", spel.menyer.bud.is_empty() and not spel.menyer.bud_laddade)
	await borja("Trade " + str(Time.get_ticks_usec() % 1000000)); await vanta(1.0)
	await spela_mot("ga", Vector3(108, 330, 271), func(): return spel.mer.get("valt", false), 60)
	if not spel.mer.valt: await fel("buyer could not choose a people")
	await _till_hembyn(spel.varld.stationer()[2])
	var d: Vector2 = spel.tabeller.dungeons[0]
	await ga_till(Vector3(d.x, spel.varld.hojd(d.x, d.y), d.y), "The Bellfoundry", 4.5)
	await rensa(0)
	await _till_leth("kopare")
	var bris: int = spel.menyer.antal(0)
	var fore: int = spel.menyer.antal(7)
	var bud: Array = spel.menyer.bud
	if bud.size() != 1 or not knapp(Text.t("kop")): await fel("buyer could not find the listing")
	krav("buyer sees only the purchase button", knapp(Text.t("dra_tillbaka")) == null)
	krav("same listing after restart", not bud[0].egen and bud[0].id == post.id and bud[0].saljare == saljare and bris >= 5)
	await klicka(knapp(Text.t("kop"))); await vanta(0.9)
	krav("buyer received and paid for the berry", spel.menyer.antal(0) == bris - 5 and spel.menyer.antal(7) == fore + 1 and spel.menyer.bud.is_empty())
	krav("new balance visible immediately", spel.menyer.saldo.text == "%s: %d" % [Text.t("bris"), bris - 5])
	logg("bought the seller’s berry")
	spel.lamna_varlden(); await vanta(0.5)
	await borja(saljare); await vanta(1.0)
	krav("seller was paid while away", spel.menyer.antal(0) == kassa + 5 and spel.menyer.antal(7) == bar - 1)
	await _till_leth("ater")
	krav("sold item still absent after another restart", spel.menyer.bud.is_empty())
	spel.menyer.stang_allt()

func resa() -> void:
	resprov = true
	start_ms = Time.get_ticks_msec()
	tempo = float(val.get("tempo", "1"))
	spel.extra_server = ["--tempo", str(tempo)]
	await vanta(2)
	await bild("resa_meny")
	await klicka(knapp(Text.t("utseende"))); await vanta(0.25)
	for b in spel.menyer.rot.find_children("*", "Button", true, false):
		if b.tooltip_text == Text.t("sjal_2"):
			await klicka(b)
			break
	await vanta(0.25); await bild("resa_sjal")
	krav("traveller wearing a scarf", Val.sjal() == 2 and int(spel.varld.sjal) == 2)
	await klicka(knapp(Text.t("tillbaka"))); await vanta(0.25)
	var resenar := "Veyr " + str(Time.get_ticks_usec() % 10000000)
	await borja(resenar)
	await vanta(1.0); await bild("resa_kite")
	var id: int = spel.varld.jag().id
	krav("scarf visible in the world", Val.sjal() == 2 and int(spel.varld.sjal) == 2)
	tryck("meny", true); await vanta(0.1); tryck("meny", false); await vanta(0.25)
	await klicka(knapp(Text.t("g_valj_folk"))); await vanta(0.25)
	await klicka(knapp(Text.t("valj"))); await vanta(0.25)
	await bild("resa_val")
	await klicka(knapp(Text.t("tillbaka"))); await vanta(0.25)
	await klicka(knapp(Text.t("valj_senare"))); await vanta(0.25)
	krav("choice reversible before confirmation", not spel.mer.get("valt", false) and spel.menyer.skarm == "")
	await ga_till(Vector3(113, 330, 311), "the brook", 1.9)
	await vanta(0.35); await bild("resa_back")
	await ga_till(Vector3(115, 330, 301), "The Tuning Gate", 1.9)
	await vanta(0.35); await bild("resa_klocka")
	await spela_mot("ga", Vector3(108, 330, 271), func(): return spel.mer.get("valt", false), 60)
	if not spel.mer.get("valt", false): await fel("could not choose a people")
	await flik("karta"); await klicka(knapp(Text.BYAR[0])); await vanta(0.3)
	krav("compass destination", spel.hud.riktmarke == [Text.BYAR[0], spel.tabeller.byar[0]])
	await bild("resa_karta"); tryck("karta", true); await vanta(0.1); tryck("karta", false); await vanta(0.2)
	var station: Array = spel.varld.stationer()
	await _till_hembyn(station[2])
	await vanta(0.5); await bild("resa_old_kettle")
	await _hiss(station[0], station[1], "little_kettle")
	await bild("resa_little_kettle")
	await _hiss(station[1], station[0], "old_kettle")
	await _hiss(station[2], station[3], "mjolvalv")
	krav("quay is safe", spel.varld.zon() == 0)
	var maxhp: float = spel.forut.maxhp
	await bild("resa_kaj")
	await ga_till(station[3] + Vector3.RIGHT * 16.0, "The Underfold", 2.0)
	await vanta(0.4)
	krav("pressure and PvP beyond the quay", spel.varld.zon() == 3 and spel.forut.maxhp < maxhp)
	await bild("resa_tryck")
	await ga_till(station[3], "The Flour Vault", 2.0)
	krav("pressure drops at the quay", spel.varld.zon() == 0 and spel.forut.maxhp == maxhp)
	await _hiss(station[3], station[2], "old_kettle")
	spel.lamna_varlden(); await vanta(0.4)
	await borja(resenar); await vanta(1.0)
	krav("people and ID after restart", spel.mer.get("valt", false) and id == spel.varld.jag().id)
	logg("position after restart " + str(spel.varld.pos()))
	var hemma: bool = spel.varld.pos().distance_to(station[2]) < 4
	krav("correct layer after restart", hemma)
	if hemma and val.has("leth"): await _prov_leth(resenar)
	if hemma and val.has("sal"): await _prov_salar()
	print("JOURNEY %s: %d of %d checks" % ["DONE" if antal_fel == 0 else "FAILED", antal_krav - antal_fel, antal_krav])
	spel.avsluta(0 if antal_fel == 0 else 1)

func _tally() -> void:
	print("REACTIONS ", reactions)
	print("VOICES ", Ljud.spelade)
func genomspelning() -> void:
	start_ms = Time.get_ticks_msec()
	tempo = float(val.get("tempo", "4"))
	spel.extra_server = ["--tempo", str(tempo)]
	await borja("Vandrare")
	seed(1)   # after the world has drawn its port, or two pilots would share one
	await vanta(2); await bild("himlen")
	# Walk to the edge and choose a people.
	await spela_mot("ga", Vector3(108, 330, 271), func(): return spel.mer.get("valt", false), 60)
	if not spel.mer.valt: await fel("could not choose a people")
	var hojd := func(p: Vector2) -> Vector3: return Vector3(p.x, spel.varld.hojd(p.x, p.y), p.y)
	var by: Vector2 = spel.tabeller.byar[0]
	await _till_hembyn(hojd.call(by + Vector2(9, -8))); await bild("hemby")
	# With halls=1 the pilot plays the four dungeons and goes home.
	for i in 4 if val.has("halls") else 1:
		await ga_till(hojd.call(spel.tabeller.dungeons[i]), spel.tabeller.mallar[i].namn[0], 4.5); await rensa(i)
	if val.has("halls"):
		_tally(); print("HALLS COMPLETE · falls %d" % falls); spel.avsluta(0); return
	for k in [0, 1, 2, 3] if not val.has("snabb") else [0]:
		var m: Vector2 = spel.tabeller.regioner[k].mitt
		await ga_till(hojd.call(m - m.normalized() * 9.0), "Breath Pillar in " + spel.tabeller.regioner[k].namn[0], 4.5)
		await rensa(4 + k)
		await vanta(1.5)
		if not spel.varldmer.vackta[k]: await fel("pillar did not awaken")
	await rusta(hojd.call(by + Vector2(9, -8)))
	if not spel.varldmer.gap: await fel("the Rift did not open")
	logg("the Rift is open")
	if not await spela_mot("ga", hojd.call(Vector2.ZERO), func(): return spel.varld.pos().y < -300.0 and spel.forut.lage == 0, 600): await fel("failed to reach The Underfold")
	logg("entered The Underfold"); await vanta(2); await bild("underlandet")
	var n: Vector2 = spel.tabeller.regioner[2].mitt; var u := n - n.normalized() * 30.0
	# The final approach crosses a drop. Keep the wing deployed until
	# touchdown and confirm the actual destination before using the gate.
	var gate := Vector3(u.x, -600, u.y)
	var at_gate := func():
		var p: Vector3 = spel.varld.pos()
		var me: Dictionary = spel.forut
		if p.y >= -300. or platt(p,gate) >= 5. or me.hp <= 0. or me.nere > 0. or me.lage != 0: return false
		var action: Array = spel.varld.anvand_nu()
		return action.size() >= 3 and action[0] == "ga_in" and int(action[2]) == 8
	if not await spela_mot("ga", gate, at_gate, 900): await fel("could not find the heart of the depths")
	await rensa(8)
	await vanta(2)
	if not spel.varldmer.utandning: await fel("the world did not exhale")
	await bild("utandning")
	logg("THE FIRST BREATH IS FREE. Sighs %d, hearts %d. Network limited to 127.0.0.1" % [spel.mer.suckar.size(), int(spel.forut.maxhp / 20)])
	_tally()
	print("PLAYTHROUGH COMPLETE")
	spel.avsluta(0)

# ---- Item I: menus, language, keyboard, mouse and gamepad ----
var antal_fel := 0
var antal_krav := 0
func krav(namn: String, ok: bool) -> void:
	antal_krav += 1
	if not ok: antal_fel += 1
	if not ok or not val.has("tyst"): print("  ok  " if ok else "  FAIL ", namn)
func skicka(b: Array, ned: bool) -> void:
	var e: InputEvent = Val.handelse(b)
	if e is InputEventJoypadMotion: e.axis_value = float(b[2]) if ned else 0.0
	else: e.pressed = ned
	if e is InputEventKey: e.keycode = b[1]
	if not e is InputEventKey: e.device = 0
	if e is InputEventMouseButton: e.position = Vector2(5, 5); e.global_position = e.position
	Input.parse_input_event(e); Input.flush_buffered_events()
func filer(mapp: String, slut: String) -> PackedStringArray:
	var ut := PackedStringArray()
	for f in ResourceLoader.list_directory(mapp):
		if f.ends_with(slut): ut.append(mapp.path_join(f))
	return ut
func klientprov() -> void:
	_detail_steps()
	krav("English on every system", TranslationServer.get_locale().get_slice("_",0) == "en" and not Val.v.has("sprak"))
	krav("English controls", Val.bindnamn(["m",2]) == "Right mouse" and Val.bindnamn(["t",KEY_SPACE]) == "Space")
	krav("English start and journal", Text.t("spela_ensam") == "Play on this computer" and Text.t("journal") == "Journal")
	var sk := filer("res://skuggor", ".gdshader")
	for f in sk: (load(f) as Shader).get_shader_uniform_list()   # a shader error is written to the log, which the test reads
	krav("%d shaders loaded" % sk.size(), sk.size() >= 5)
	var skalar: Array = spel.gard.skalar
	krav("one water bowl at the bridge and one at each station", skalar.size() == 1 + spel.varld.stationer().size())
	var skal: MeshInstance3D = skalar[0]
	krav("bowl and water use separate surfaces", skal.mesh.get_surface_count() == 2 and skal.mesh.surface_get_material(1) == spel.gard.skalvatten)
	for i in skalar.size():
		var bas: Vector3 = Vector3(111.19,330.98,308.9) if i == 0 else spel.varld.stationer()[i-1] + Vector3(2,0.96,0.62)
		krav("water bowl %d on its stand" % i, skalar[i].mesh == skal.mesh and skalar[i].global_position.is_equal_approx(bas))
	# Each action can be done with both keyboard/mouse and gamepad, and no button has two jobs
	Val.aterstall_tangenter()
	# The D-pad and Enter would otherwise choose Play with an earlier name.
	# Test the bindings without a menu first, then the menu with the same controls.
	spel.menyer.stang_allt()
	await get_tree().process_frame
	var sett := {}
	for h in Val.HANDLINGAR:
		for plats in 2:
			var b: Array = Val.bindningar[h][plats]
			krav("%s has a distinct %s" % [h, "key" if plats == 0 else "gamepad button"], not sett.has(b) and (b[0] in ["t", "m"]) == (plats == 0)); sett[b] = h
			skicka(b, true); krav("%s responds to %s" % [h, Val.bindnamn(b)], Input.is_action_pressed(h))
			skicka(b, false); krav("%s released" % h, not Input.is_action_pressed(h))
			Val.kontroll = plats == 1; krav("%s shows correct binding" % h, Val.knappnamn(h) == Val.bindnamn(b))
	krav("no server running before start", spel.hjalpserver.is_empty() and not spel.inne)
	spel.menyer.visa_huvud(); await get_tree().process_frame
	# All can be rebound, and change places if the button is taken
	var fria := [KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6, KEY_7, KEY_8, KEY_9, KEY_0, KEY_Z, KEY_F1, KEY_F2, KEY_B, KEY_N, KEY_G, KEY_H, KEY_J, KEY_K, KEY_L, KEY_U, KEY_O, KEY_P, KEY_Y, KEY_T]
	for i in Val.HANDLINGAR.size():
		var h: String = Val.HANDLINGAR[i]
		Val.bind_om(h, ["t", fria[i]]); skicka(["t", fria[i]], true); krav("%s rebound" % h, Input.is_action_pressed(h)); skicka(["t", fria[i]], false)
	var andra: String = Val.HANDLINGAR[1]; var forr: Array = Val.bindningar["fram"][0].duplicate(); var deras: Array = Val.bindningar[andra][0].duplicate()
	krav("occupied keys swap", Val.bind_om("fram", deras) == andra and Val.bindningar[andra][0] == forr)
	Val.bind_om("hopp", ["k", JOY_BUTTON_B]); skicka(["k", JOY_BUTTON_B], true); krav("gamepad can be remapped", Input.is_action_pressed("hopp") and not Input.is_action_pressed("rulla")); skicka(["k", JOY_BUTTON_B], false)
	var c := ConfigFile.new(); c.load(Val.FIL); krav("bindings saved", c.get_value("tangenter", "hopp", [[], []])[1] == ["k", JOY_BUTTON_B])
	# The same thing through the menu, as a player does it
	Val.aterstall_tangenter(); spel.menyer.visa_kontroller(); await vanta(0.2)
	var kn: Button = null
	for b in spel.menyer.find_children("*", "Button", true, false): if b.is_visible_in_tree() and b.text == Val.bindnamn(Val.bindningar["surf"][0]): kn = b; break
	krav("menu shows the key", kn != null)
	if kn: kn.grab_focus(); kn.pressed.emit(); await vanta(0.2); skicka(["t", KEY_G], true); skicka(["t", KEY_G], false); await vanta(0.2)
	krav("rebound in the menu", Val.bindningar["surf"][0] == ["t", KEY_G]); Val.aterstall_tangenter()
	# The menu can be steered with a gamepad alone
	spel.menyer.stang_allt(); spel.menyer.visa_huvud(); await vanta(0.2)
	var f0 := get_viewport().gui_get_focus_owner(); krav("menu receives focus on open", f0 != null)
	skicka(["k", JOY_BUTTON_DPAD_DOWN], true); skicka(["k", JOY_BUTTON_DPAD_DOWN], false); await vanta(0.1)
	krav("D-pad moves focus", get_viewport().gui_get_focus_owner() != f0)
	# Play: walk with the stick, with an arrow key and with a rebound key
	spel.menyer.stang_allt(); spel.menyer.visa_huvud(); await vanta(0.2); await borja("Knappen"); await vanta(3.0)
	await _handprov()
	for sort in [["stick", Val.STANDARD["fram"][1]], ["keyboard", Val.STANDARD["fram"][0]], ["remapped key", ["t", KEY_U]]]:
		if sort[0] == "remapped key": Val.bind_om("fram", sort[1])
		var p: Vector3 = spel.varld.pos(); skicka(sort[1], true); await vanta(1.0); skicka(sort[1], false); await vanta(0.3)
		krav("walk forward using " + sort[0], platt(p, spel.varld.pos()) > 1.5)
	Val.aterstall_tangenter()
	var y0: float = spel.yaw; skicka(Val.bindningar["titta_h"][1], true); await vanta(0.4); skicka(Val.bindningar["titta_h"][1], false); krav("right stick rotates the camera", absf(spel.yaw - y0) > 0.1)
	mus(Vector2(40, 0)); await vanta(0.2)   # the first movement changes from gamepad to mouse
	y0 = spel.yaw; mus(Vector2(120, 0)); await vanta(0.1); krav("mouse rotates the camera", absf(spel.yaw - y0) > 0.05)
	# All menus, both languages, different screens: everything must show and be reachable
	for storlek in [Vector2i(1280, 720), Vector2i(1720, 720), Vector2i(1280, 960)]:
		get_window().content_scale_size = storlek; get_window().size = storlek
		for sp in 2:
			Val.kontroll = bool(sp)
			for text in [0.8, 1.0, 1.4, 1.6]:
				Val.satt("textstorlek", text)
				var alla := {"huvud": spel.menyer.visa_huvud, "paus": spel.menyer.visa_paus, "inst": spel.menyer.visa_installningar, "kontroller": spel.menyer.visa_kontroller, "folk": spel.menyer.visa_valj_folk, "om": spel.menyer.visa_om, "ingang": spel.menyer.visa_ingang.bind(5)}
				alla["nat"] = spel.menyer.visa_nat
				alla["bekrafta_folk"] = spel.menyer._bekrafta_folk.bind(0)
				if spel.varld.has_method("provfigur"): alla["utseende"] = spel.menyer.visa_utseende
				for fl in spel.menyer.FLIKAR: alla[fl] = spel.menyer.visa_flikar.bind(fl)
				for m in alla:
					spel.menyer.stang_allt(); alla[m].call()
					for i in 4: await get_tree().process_frame
					var ram := Rect2(Vector2.ZERO, spel.menyer.get_viewport_rect().size).grow(1.0); var ute := ""; var tomt := 0
					for b in spel.menyer.find_children("*", "Control", true, false):
						if not b.is_visible_in_tree(): continue
						if b is Label and b.text.begins_with("["): ute += " missing text " + b.text
						var q: Node = b.get_parent(); var rullar := false
						while q and q != spel.menyer: rullar = rullar or q is ScrollContainer; q = q.get_parent()
						if b is Button or b is Label: tomt += 1
						if not rullar and not ram.encloses(b.get_global_rect()): ute += " %s %s" % [b.get_class(), b.get_global_rect()]
					krav("%s fits, %s, input profile %d, text %.1f%s" % [m, storlek, sp, text, ute.left(200)], ute == "" and tomt > 1)
					krav("%s accessible with a gamepad" % m, get_viewport().gui_get_focus_owner() != null)
					if m == "folk": krav("choosing a people is optional", get_viewport().gui_get_focus_owner() == knapp(Text.t("valj_senare")))
					if m == "bekrafta_folk": krav("focus starts on Back before confirming", get_viewport().gui_get_focus_owner() == knapp(Text.t("tillbaka")))
	Val.satt("textstorlek", 1.0); Val.kontroll = false
	# Risk, identity and markings must mean the same in both languages.
	for sp in 2:
		Val.kontroll = bool(sp)
		for p in [[32, "fientliga"], [33, "vaksamma"], [66, "vaksamma"], [67, "allierade"]]:
			krav("relation %d" % p[0], Text.relation(p[0], false) == p[1])
		krav("truce masks hostility", Text.relation(0, true) == "vila")
		var t: Dictionary = spel.tabeller
		for plats in [[Vector3(112, 330, 318), 0, Text.START], [Vector3(-12, 240, 562), 0, Text.KAJ], [Vector3(0, 10, 540), 0, Text.BYAR[0]], [Vector3(12, -607, 562), 0, Text.FORRAD], [Vector3(0, -600, 0), 3, Text.SPEGEL]]:
			krav("location " + plats[2], Text.plats(t, plats[0], 0, plats[1], -1)[0] == plats[2])
		spel.menyer.visa_flikar("karta"); await vanta(0.2)
		await klicka(knapp(Text.MARKNAD))
		krav("compass bearing shown", spel.hud.riktmarke == [Text.MARKNAD, t.la])
		await klicka(knapp(Text.MARKNAD))
		krav("compass bearing removable", spel.hud.riktmarke.is_empty())
	Val.kontroll = false
	# Sound and music
	krav("all sounds present", Ljud.ljud.size() == Ljudverk.namn().size() and Ljud.ljud.size() >= 30)
	for i in 100: if Ljud.spelar < 0: await vanta(0.2)
	krav("music playing", Ljud.spelar >= 0 and Ljud.musik[0].playing and Ljud.musik[0].bus == &"Musik")
	krav("buttons make sound", Ljud.spelade.size() > 0)
	Val.satt("musik", 0.0); krav("music can be muted", AudioServer.is_bus_mute(AudioServer.get_bus_index("Musik"))); Val.satt("musik", 0.6)
	# Break off with a conversation and an invitation in progress.
	spel.menyer.stang_allt()
	spel.menyer.inbjudan("bjuden_grupp", "Alva")
	spel.menyer.viskar = "Alva"
	spel.menyer.visa_chatt("Viska")
	spel.menyer.chattrad.text = "An unsent message"
	await vanta(0.1)
	spel.lamna_varlden(); await vanta(0.3)
	krav("no stale conversations after logout", spel.menyer.chattrad == null and spel.menyer.kanal == "Nara" and spel.menyer.viskar == "")
	krav("no stale invitations after logout", spel.menyer.fraga.is_empty() and spel.menyer.fragruta == null)
	# If the world is already open elsewhere the player must be told, not wait for ever
	var annan := OS.execute_with_pipe(spel.serverfil(), ["varld", "--port", "19555", "--fil", OS.get_user_data_dir().path_join("min.varld"), "--med-foralder"], false); await vanta(1.0)
	spel.starta_server(false); spel.menyer.visa_laddar(); spel.anslut("127.0.0.1:%d" % spel.port, "Knappen"); await vanta(2.5)
	krav("already open world shows a message", spel.menyer.skarm == "huvud" and spel.menyer.besked.text == Text.t("varlden_upptagen"))
	annan.stdio.close(); await vanta(1.0)
	print("CLIENT %s: %d of %d checks" % ["DONE" if antal_fel == 0 else "FAILED", antal_krav - antal_fel, antal_krav])
	spel.avsluta(0 if antal_fel == 0 else 1)

func _islander() -> void:
	await load("res://prov/islander.gd").visit(self)

func _detail_steps() -> void:
	var d = load("res://skript/detail.gd").new()
	var run := func(ms: float, seconds: float) -> void: for i in int(seconds * 1000.0 / ms): d.feed(ms / 1000.0)
	run.call(25.0, 30.0)
	krav("steady 25 ms frames keep full detail", d.step == 0)
	for i in 45: d.feed(0.2 if i < 20 else 0.016)
	krav("a loading hitch does not cost detail", d.step == 0)
	run.call(40.0, 4.0)   # two full looks at the slow frames
	krav("slow frames give up one step at a time", d.step == 1)
	run.call(40.0, 60.0)
	krav("detail stops at the last step", d.step == d.STEPS.size() - 1)
	run.call(12.0, 60.0)
	krav("detail does not hurry back after setbacks", d.step == d.STEPS.size() - 1)
	run.call(12.0, 150.0)
	krav("a lighter place gets full detail back within four minutes", d.step == 0)
	run.call(40.0, 60.0)
	run.call(12.0, 1200.0)
	krav("a cool computer gets full detail again", d.step == 0)
	for i in 2700: d.feed(1.0 / 30.0 if i % 3 == 0 else 1.0 / 60.0)
	krav("a 60 Hz screen that misses every third beat keeps full detail", d.step == 0)
	for i in 2700: d.feed(0.045 if i % 9 == 0 else 0.016)
	krav("uneven frames cost the far shapes but never the shadows", d.step == d.EVEN)
