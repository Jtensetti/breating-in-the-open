extends "res://prov/auto.gd"
## Real first-run controls, synthetic character preview, no disk writes or connection.
class Menu extends "res://skript/menyer.gd":
	var saves := 0
	func _spara_resenar() -> void:
		_apply_appearance()
		saves += 1
	func _utseende_klart() -> void: visa_huvud()

class Preview:
	var sjal := 0
	var calling := -1
	var craft := -1
	var rendered: Array[Vector2i] = []
	var jobs := []
	func arbeten() -> String: return JSON.stringify(jobs)
	var figur_mat := StandardMaterial3D.new()
	func provfigur() -> Mesh:
		rendered.append(Vector2i(calling, craft))
		return CapsuleMesh.new()

class Client extends Node3D:
	var menyer: Menu
	var inne := false
	var varld := Preview.new()
	var hud := {"riktmarke":[]}
	var tabeller := {"regioner":[]}
	var launches := []
	var joins := []
	var port := 7777
	func _init():
		for people in ["The Hearthbound", "The Merefolk", "The Skeld Watch", "The Stormkin"]:
			tabeller.regioner.append({"folk":["",people]})
	func starta_server(public_world: bool) -> bool:
		launches.append(public_world)
		return true
	func anslut(address: String, traveller: String):
		joins.append([address, traveller, menyer.start_origin])

var menu := Menu.new()
var client := Client.new()

func settle() -> void:
	for i in 6: await get_tree().process_frame

func check_panel() -> void:
	var panel := menu.rot.find_children("*","PanelContainer",true,false)[0] as PanelContainer
	var bounds := panel.get_global_rect()
	var label := "%s %s at %.1f" % [menu.skarm, menu.size, Val.v.textstorlek]
	krav("Keep margins " + label, bounds.position.y >= 28 and bounds.end.y <= menu.size.y - 28)
	krav("Keep the right side clear " + label, bounds.end.x <= menu.size.x * 0.5)
	for c in menu.rot.find_children("*", "Control", true, false):
		if c.is_visible_in_tree() and (c is Label or c is Button or c is LineEdit):
			krav("Control on screen " + label + " " + c.name, bounds.encloses(c.get_global_rect()))

func pick(index: int) -> void:
	var choice := menu.rot.find_child("StartOrigin", true, false) as OptionButton
	krav("Entry focuses the home selector", choice.has_focus())
	await _arrow(KEY_ENTER)
	await settle()
	krav("Popup opened", choice.get_popup().visible)
	# Reopening the list focuses the previous choice. Home does not reset a popup.
	var previous := choice.get_popup().get_focused_item()
	krav("Keep the last selection", previous == menu.start_origin)
	for i in absi(index - previous): await _arrow(KEY_DOWN if index > previous else KEY_UP)
	await _arrow(KEY_ENTER)
	await settle()
	krav("Home committed", menu.start_origin == index and choice.selected == index)
	var story := menu.rot.find_child("LandingStory", true, false) as Label
	var flag := story.get_parent().get_child(0) as Menu.LandingPennant
	krav("Local story", story.text == Text.t("landing_%d" % index) and flag.port == index)
	krav("Addressed to newcomers", choice.accessibility_description.contains(story.text) and choice.accessibility_description.contains(Text.t("origin_rule")))
	krav("Space for the illustration", flag.size.x >= 52 and not flag.get_global_rect().intersects(story.get_global_rect()))
	check_panel()
	await _arrow(KEY_DOWN)
	krav("Back reachable", knapp(Text.t("tillbaka")).has_focus())
	await _arrow(KEY_ENTER)
	await settle()
	var place: String = Text.START if index == 0 else Text.BYAR[index - 1]
	krav("New traveller summary", knapp(Text.t("arrival_at", [place])) != null)
	check_panel()

func select_profile(choice: OptionButton, index: int) -> void:
	var before := client.varld.rendered.size()
	await _arrow(KEY_ENTER)
	await settle()
	var previous := choice.get_popup().get_focused_item()
	for i in absi(index - previous): await _arrow(KEY_DOWN if index > previous else KEY_UP)
	await _arrow(KEY_ENTER)
	await settle()
	krav("One selection updates the preview", choice.selected == index and client.varld.rendered.size() == before + 1)
	krav("Preview uses both choices", client.varld.rendered.back() == Vector2i(Val.ancestry(), Val.calling()))

func calling_cases() -> void:
	var body := menu.rot.find_child("Ancestry", true, false) as OptionButton
	var choice := menu.rot.find_child("Calling", true, false) as OptionButton
	var origin := menu.rot.find_child("StartOrigin", true, false) as OptionButton
	var story := menu.rot.find_child("CallingStory", true, false) as Label
	krav("Creation opens on ancestry", body.has_focus() and body.item_count == 5 and choice.item_count == 5)
	krav("An independent home does not assign ancestry or craft", body.selected == 0 and choice.selected == 0 and origin.selected == 4)
	var scarf := Val.sjal()
	for index: int in [1, 2, 3, 4, 0, 2]:
		await select_profile(body, index)
		krav("Ancestry shown", body.text == Text.t("ancestry_%d" % index) and Val.ancestry() == index - 1)
		krav("Ancestry preserves craft and home", choice.selected == 0 and Val.calling() == -1 and origin.selected == 4)
		check_panel()
	await _arrow(KEY_TAB)
	krav("Craft reachable by keyboard", choice.has_focus())
	for index: int in [1, 2, 3, 4, 0, 4]:
		await select_profile(choice, index)
		krav("Craft and story shown", choice.text == Text.t("calling_%d" % index) and story.text == Text.t("calling_story_%d" % index))
		krav("Craft preserves ancestry and home", Val.ancestry() == 1 and body.selected == 2 and menu.start_origin == 4 and origin.selected == 4)
		krav("Independent scarf", Val.sjal() == scarf and Val.calling() == index - 1)
		check_panel()
	origin.select(0)
	origin.item_selected.emit(0)
	krav("An independent home leaves the profile intact", menu.start_origin == 0 and Val.calling() == 3 and Val.ancestry() == 1)
	menu.visa_utseende()
	await settle()
	body = menu.rot.find_child("Ancestry", true, false) as OptionButton
	choice = menu.rot.find_child("Calling", true, false) as OptionButton
	origin = menu.rot.find_child("StartOrigin", true, false) as OptionButton
	krav("Reopening preview preserves independent home", menu.start_origin == 0 and choice.selected == 4 and body.selected == 2)
	origin.select(4)
	origin.item_selected.emit(4)
	krav("Explicitly restore the chosen home", menu.start_origin == 4)

func name_cases() -> void:
	var problems := {"":"skriv_namn","A":"name_length","Lady  Gale":"name_space",
		"123-4":"name_letter","No!":"name_symbols","★☆":"name_symbols","OneTwoThreeFour56":"name_length"}
	for action in ["spela_ensam","oppna","anslut"]:
		menu.visa_huvud()
		if action != "spela_ensam": menu.visa_nat()
		await settle()
		var field := menu.rot.find_children("*", "LineEdit", true, false)[0] as LineEdit
		for bad: String in problems:
			field.clear()
			field.insert_text_at_caret(bad)
			field.text_changed.emit(field.text)
			krav("No truncation", field.text == bad)
			krav("No invalid scarf key", Val.v.namn == "")
			krav("Edit dismisses the previous warning", not menu.besked.visible)
			knapp(Text.t(action)).pressed.emit()
			await settle()
			krav("Explain name and restore focus", menu.besked.visible and menu.besked.text == Text.t(problems[bad]) and field.has_focus() and field.is_editing())
			check_panel()
	menu.visa_huvud()
	await settle()
	var draft := menu.rot.find_children("*", "LineEdit", true, false)[0] as LineEdit
	krav("Draft survives a change of screen", draft.text == "OneTwoThreeFour56" and Val.v.namn == "")
	krav("No side effects on rejection", client.joins.is_empty() and client.launches.is_empty() and menu.saves == 0)
	for good in ["Li", "Ada Lewis", "Zoë-2", "日向", "OneTwoThreeFour5"]:
		var field := menu.rot.find_children("*", "LineEdit", true, false)[0] as LineEdit
		field.text = good
		krav("Accepted " + good, menu._check_name(field) and Val.v.namn == good)
	for action in ["spela_ensam","oppna","anslut"]:
		menu.visa_huvud()
		if action != "spela_ensam": menu.visa_nat()
		await settle()
		var field := menu.rot.find_children("*", "LineEdit", true, false)[0] as LineEdit
		field.text = " Mira-7 "
		knapp(Text.t(action)).pressed.emit()
		krav("Correct name and selected home", client.joins.back() == ["127.0.0.1:7777", "Mira-7", 4])
		krav("Appearance applied on local and shared launch", client.varld.calling == 1 and client.varld.craft == 3 and Val.ancestry() == 1 and Val.calling() == 3)
	Val.v.namn = "mIRA-7"
	krav("Profile key ignores case", Val.calling() == 3 and Val.ancestry() == 1)
	Val.v.namn = "Elsewhere"
	krav("No choices leak into another profile", Val.calling() == -1 and Val.ancestry() == -1)
	Val.choose_calling(2)
	Val.v.namn = "Mira-7"
	krav("Existing look survives another profile", Val.calling() == 3 and Val.ancestry() == 1)
	krav("Each launch requested once", client.launches == [false, true] and menu.saves == 3 and client.joins.size() == 3)

func correction() -> void:
	Val.v.namn = ""
	menu.visa_huvud()
	await settle()
	var field := menu.rot.find_children("*", "LineEdit", true, false)[0] as LineEdit
	await skriv("OneTwoThreeFour56")
	await _arrow(KEY_ENTER)
	await settle()
	krav("Preserve rejected input", field.text == "OneTwoThreeFour56" and field.has_focus() and field.is_editing() and menu.besked.visible)
	krav("Never enter a truncated name", client.joins.size() == 3)
	await _arrow(KEY_BACKSPACE)
	await settle()
	krav("Correct without starting over", not menu.besked.visible and field.text == "OneTwoThreeFour5")
	await _arrow(KEY_ENTER)
	await settle()
	krav("Return starts exactly once after correction", client.joins.size() == 4 and client.joins.back() == ["127.0.0.1:7777", "OneTwoThreeFour5", 4])

func lead_cases() -> void:
	var jobs := client.varld.jobs
	for i in 39:
		jobs.append({"nr":i, "namn":"Worker %d" % i, "ort":"Home %d" % i, "pos":[i,330,307],
			"aktiv":false, "klar":false, "kand":false, "tand":true, "redo":false, "titel":"Work %d" % i})
	Val.choose_calling(-1)
	krav("No suggestion for the original traveller", menu._calling_lead(jobs).is_empty())
	var old := ["Gate", Vector2(32,12), 18]
	for id in 4:
		Val.choose_calling(id)
		client.hud.riktmarke = old
		menu.visa_flikar("journal")
		await settle()
		var find := menu.rot.find_child("CallingLead", true, false) as Button
		krav("Local suggestion preserves the current bearing", client.hud.riktmarke == old and find.accessibility_description.contains(Text.t("calling_lead_%d" % id)))
		krav("No remote acceptance or remembered stranger", knapp(Text.t("ar_ta")) == null and knapp(Text.t("ar_mott")) == null)
		find.pressed.emit()
		krav("Explicit bearing includes altitude", client.hud.riktmarke == [jobs[id].namn, Vector2(id,307), 330.0])
		if id == 1: client.hud.riktmarke = old
		menu.arbetsrad(id, false, jobs[id].namn)
		krav("Only the lead is retired at the worker", client.hud.riktmarke == (old if id == 1 else []))
		client.hud.riktmarke = old
		menu.visa_flikar("journal")
		await settle()
		find = menu.rot.find_child("CallingLead", true, false) as Button
		jobs[id].aktiv = true
		find.pressed.emit()
		krav("A stale entry cannot replace another bearing", client.hud.riktmarke == old and menu._calling_lead(jobs).is_empty())
		jobs[id].aktiv = false
		jobs[id].klar = true
		var specialist: int = [10, 38, 13, 14][id]
		krav("Next invitation follows personal progress", menu._calling_lead(jobs).nr == specialist)
		jobs[specialist].klar = true
		krav("No completed work suggested", menu._calling_lead(jobs).is_empty())

func _ready() -> void:
	set_process(false)
	val.tyst = true
	Val.v.namn = ""
	Val.v.adress = "127.0.0.1"
	Val.v.callings = {}
	Val.v.ancestries = {}
	Val.v.sjalar = {}
	spel = client
	client.menyer = menu
	add_child(client)
	menu.spel = client
	add_child(menu)
	menu.set_anchors_preset(Control.PRESET_TOP_LEFT)
	for dims in [Vector2(1280,720),Vector2(1720,720),Vector2(1280,960)]:
		menu.size = dims
		for scale in [0.8,1.0,1.4,1.6]:
			Val.v.textstorlek = scale
			menu._tema()
			await settle()
			for i in 5:
				var entry := menu.rot.find_child("NewArrival", true, false) as Button
				for step in 4: await _arrow(KEY_TAB)
				krav("Tab from the name to the origin", entry.has_focus())
				await _arrow(KEY_ENTER)
				await settle()
				await pick(i)
	menu.size = Vector2(1280,720)
	knapp(Text.t("utseende")).pressed.emit()
	await settle()
	await calling_cases()
	krav("Picking a home never launches", client.joins.is_empty() and client.launches.is_empty())
	await name_cases()
	await correction()
	await lead_cases()
	print("Arrival checks · %d checks, %d failures" % [antal_krav, antal_fel])
	await Ljud.stoppa()
	await get_tree().create_timer(0.4).timeout
	get_tree().quit(1 if antal_fel else 0)
