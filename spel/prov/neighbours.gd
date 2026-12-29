extends "res://prov/auto.gd"
## Exercise conversations with the public catalogue only. No server, character or save.
class Menu extends "res://skript/menyer.gd":
	func visa_huvud() -> void: pass

class Compass:
	var riktmarke := []

class Client extends Node3D:
	var menyer: Menu
	var inne := true
	var forut := {}
	var mer := {"saker":[]}
	var tabeller := Varldsvy.tabeller()
	var hud := Compass.new()
	var commands := []
	func kmd(command: Variant) -> void: commands.append(command)

var menu := Menu.new()
var client := Client.new()
var islands: Array = client.tabeller.atlas.oar
var previous := ["Brook",Vector2(115,307),330.0]

func settle() -> void:
	for frame in 5: await get_tree().process_frame

func picker() -> OptionButton:
	return menu.rot.find_child("NextIsland",true,false) as OptionButton

func bounds(place: String) -> void:
	var panel := menu.rot.find_children("*","PanelContainer",true,false)[0] as PanelContainer
	var rect := panel.get_global_rect()
	krav("Keep margins at " + place, menu.get_global_rect().grow(-28).encloses(rect))
	for c in panel.find_children("*","Control",true,false):
		if c.is_visible_in_tree() and (c is Label or c is Button or c is Menu.CrossingSight):
			krav("On panel " + place + " " + c.name, rect.encloses(c.get_global_rect()))
			if c is Label:
				if c.get_parent().get_parent() is ScrollContainer:
					krav("Read without scrolling at " + place, c.get_parent().get_parent().get_global_rect().encloses(c.get_global_rect()))
				krav("Read the entire line at " + place, c.get_visible_line_count() == c.get_line_count())

func walk_chart() -> void:
	var chart := {}
	for edge in client.tabeller.atlas.leder:
		chart[Vector2i(edge[0],edge[1])] = true
		chart[Vector2i(edge[1],edge[0])] = true
	krav("Two distinct directions per crossing", chart.size() == 2 * client.tabeller.atlas.leder.size())
	# The branch through Old Wick and Bellwether Downs continues to the loom.
	var branch := [147, 176, 177, 178, 179]
	for step in range(1, branch.size()):
		krav("Charted branch to island %d" % branch[step], chart.has(Vector2i(branch[step - 1], branch[step])))
	for start in islands.size():
		var origin: Array = islands[start]
		menu.island_visit(start,origin[5].worker)
		await settle()
		bounds(origin[0])
		krav("Conversation starts on goodbye", knapp(Text.t("ar_hej")).has_focus())
		knapp(Text.t("island_ask")).pressed.emit()
		await settle()
		var choice := picker()
		krav("Every worker has a suggestion", choice.item_count > 0 and choice.has_focus())
		var sight := menu.rot.find_child("CrossingSight",true,false) as Menu.CrossingSight
		for slot in choice.item_count:
			choice.select(slot)
			choice.item_selected.emit(slot)
			await settle()
			var id := choice.get_selected_id()
			var dest: Array = islands[id]
			var terms: Dictionary = dest[5]
			krav("One direct crossing", chart.erase(Vector2i(start,id)))
			krav("Stable destination", choice.text == dest[0])
			krav("Needle points to " + dest[0], sight.course.is_equal_approx(origin[1].direction_to(dest[1])))
			var description := choice.accessibility_description
			krav("Neighbour and work", description.contains(terms.worker) and description.contains(terms.work))
			krav("Offer", description.contains(Text.t("island_offer",[menu.saknamn(terms.receive),terms.count,menu.saknamn(terms.give)])))
			krav("Keep the neighbour's story for arrival", not description.contains(terms.line))
			if start == 0 or id == 0:
				krav("Two sides of each story", description.contains(Text.t("island_word_%d_%d" % [start,id])))
			krav("Reading preserves the old bearing", client.hud.riktmarke == previous)
			bounds(dest[0])
			knapp(Text.t("valj_marke")).pressed.emit()
			krav("Chart and compass agree", client.hud.riktmarke == [dest[0],dest[1],dest[2]] and not menu.oppen())
			client.hud.riktmarke = previous.duplicate()
			if slot + 1 < choice.item_count:
				menu._across(start)
				await settle()
				choice = picker()
				sight = menu.rot.find_child("CrossingSight",true,false) as Menu.CrossingSight
	krav("Every crossing covered", chart.is_empty())
	krav("No trade, travel or pledge", client.commands.is_empty())

func hollis() -> void:
	var name_tag: String = islands[0][5].worker
	menu.island_visit(0,name_tag)
	await settle()
	var trade := Text.t("island_deal",[4,"Berries","Ore"])
	krav("No credit", knapp(trade).disabled)
	await _arrow(KEY_DOWN)
	krav("Ask without paying", knapp(Text.t("island_ask")).has_focus())
	await _arrow(KEY_ENTER)
	await settle()
	krav("First landing", picker().accessibility_description.contains("NE · 59 m · 6 m below"))
	await _arrow(KEY_ENTER)
	await settle()
	for i in 4: await _arrow(KEY_DOWN)
	await _arrow(KEY_ENTER)
	await settle()
	krav("Quarry bearing", picker().text == "Sawtooth Quarry" and picker().accessibility_description.contains("W · 182 m · 22 m above"))
	bounds("Quarry")
	await _arrow(KEY_ESCAPE)
	await settle()
	krav("Back to the same worker", knapp(Text.t("island_ask")).has_focus() and knapp(trade).disabled)
	await _arrow(KEY_ENTER)
	await settle()
	client.mer.saker = [[islands[0][5].give,4]]
	await _arrow(KEY_DOWN)
	krav("Reach compass", knapp(Text.t("valj_marke")).has_focus())
	await _arrow(KEY_DOWN)
	await _arrow(KEY_ENTER)
	await settle()
	krav("Reading costs nothing", client.commands.is_empty() and client.hud.riktmarke == previous)
	krav("Current goods on return", not knapp(trade).disabled)
	knapp(trade).grab_focus()
	client.mer.saker[0][1] = 3
	menu.uppdatera()
	krav("No stale trade", knapp(trade).disabled and knapp(Text.t("ar_hej")).has_focus())
	krav("Current cost item", knapp(trade).accessibility_description == Text.t("island_stock",[3,"Berries"]))
	client.mer.saker[0][1] = 4
	menu.uppdatera()
	krav("Goods arrived", not knapp(trade).disabled and knapp(Text.t("ar_hej")).has_focus())
	knapp(trade).pressed.emit()
	krav("Only the local offer", client.commands == [{"Barter":0}] and not menu.oppen())

func pad(button: JoyButton) -> void:
	for down in [true,false]:
		var event := InputEventJoypadButton.new()
		event.button_index = button
		event.pressed = down
		Input.parse_input_event(event)
		await get_tree().process_frame

func fly_back() -> void:
	client.commands.clear()
	menu.island_visit(23,islands[23][5].worker)
	await settle()
	await pad(JOY_BUTTON_DPAD_DOWN)
	krav("Ask Beck with goods in hand", knapp(Text.t("island_ask")).has_focus())
	await pad(JOY_BUTTON_A)
	await settle()
	krav("Beck remembers the bridge", picker().accessibility_description.contains(Text.t("island_word_23_0")))
	await pad(JOY_BUTTON_B)
	await settle()
	krav("Back restores focus", knapp(Text.t("island_ask")).has_focus() and client.hud.riktmarke == previous)
	await pad(JOY_BUTTON_A)
	await settle()
	await pad(JOY_BUTTON_DPAD_DOWN)
	await pad(JOY_BUTTON_A)
	await settle()
	krav("A bearing home",client.hud.riktmarke == ["Kite's End", Vector2(120,300),330.0])
	krav("No payment",client.commands.is_empty() and not menu.oppen())

func _ready() -> void:
	set_process(false)
	val.tyst = true
	spel = client
	client.menyer = menu
	add_child(client)
	menu.spel = client
	add_child(menu)
	menu.set_anchors_preset(Control.PRESET_TOP_LEFT)
	menu.size = Vector2(1280,720)
	client.hud.riktmarke = previous.duplicate()
	menu.island_visit(-1,"Unknown")
	menu.island_visit(0,"Unknown")
	krav("Reject mismatched speakers", not menu.oppen())
	Val.v.textstorlek = 1.6
	menu._tema()
	await walk_chart()
	for scale in [0.8,1.0,1.4,1.6]:
		Val.v.textstorlek = scale
		menu._tema()
		client.commands.clear()
		client.mer.saker.clear()
		await hollis()
	await fly_back()
	print("Neighbours · %d checks, %d failures" % [antal_krav,antal_fel])
	get_tree().quit(1 if antal_fel else 0)
