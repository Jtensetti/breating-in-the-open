extends "res://prov/auto.gd"
## Real gate controls, recorded commands. No world, connection or save.
class Menu extends "res://skript/menyer.gd":
	func visa_huvud() -> void: pass

class Village:
	func arbeten() -> String: return "[]"
	func hojd(_x: float, _z: float) -> float: return 0.0

class Client extends Node3D:
	var menyer: Menu
	var inne := true
	var forut := {}
	var mer := {}
	var varldmer := {}
	var varld := Village.new()
	var tabeller := {"mallar":[], "dungeons":[Vector2.ZERO]}
	var commands := []
	func _init():
		for title in ["The Bellfoundry", "The House That Walks", "The Blind Menagerie", "The Last Lantern",
				"The Crucible of Kharoven", "The Sea That Swallowed Heaven", "The Court of Hollow Kings",
				"The Mother of Thunder", "The Last Exhalation"]:
			tabeller.mallar.append({"namn":["",title], "max":5 if tabeller.mallar.size() < 4 else 16})
	func kmd(command: Variant) -> void: commands.append(command)

var menu := Menu.new()
var client := Client.new()

func settle() -> void:
	for frame in 6: await get_tree().process_frame

func has_line(line: String) -> bool:
	for label in menu.rot.find_children("*","Label",true,false):
		if label.is_visible_in_tree() and label.text == line: return true
	return false

func picker() -> OptionButton:
	return menu.rot.find_child("CrewLimit",true,false) as OptionButton

func bounds() -> void:
	var panel := menu.rot.find_children("*","PanelContainer",true,false)[0] as PanelContainer
	var rect := panel.get_global_rect()
	var context := "%s, %.1f, %s" % [menu.size,Val.v.textstorlek,rect]
	krav("Keep margins " + context, menu.get_global_rect().grow(-28).encloses(rect))
	for c in panel.find_children("*","Control",true,false):
		if c.is_visible_in_tree() and (c is Label or c is Button or c is Menu.CrewSketch):
			krav("On panel " + c.name + context, rect.encloses(c.get_global_rect()))
			if c is Menu.CrewSketch:
				krav("Whole sketch visible", c.size.x >= 280 and c.size.y >= 96)
			if c is Label:
				krav("No clipped lines " + context, c.get_visible_line_count() == c.get_line_count())

func open_gate(mall: int) -> void:
	menu.visa_ingang(mall)
	await settle()
	var limit := 4 if mall < 4 else 8
	krav("Default focus", knapp(Text.t("med_foljare")).has_focus())
	krav("Default count", picker().item_count == limit and picker().get_selected_id() == limit)
	krav("Only two gates have notes", (knapp(Text.t("crew_notes")) != null) == (mall in [0,4]))
	krav("Group rule", has_line(Text.t("grupp_inga")) == (client.mer.get("gruppid",0) != 0))
	bounds()

func choose(count: int) -> void:
	await _arrow(KEY_RIGHT)
	krav("Reach limit with arrow", picker().has_focus())
	await _arrow(KEY_ENTER)
	await settle()
	var popup := picker().get_popup()
	krav("Popup shown", popup.visible and popup.get_focused_item() == picker().selected)
	for i in picker().item_count - count: await _arrow(KEY_UP)
	await _arrow(KEY_ENTER)
	await settle()
	krav("Choose limit", picker().get_selected_id() == count and picker().text == Text.t("crew_upto",[count]))
	await _arrow(KEY_LEFT)
	krav("Back on entry", knapp(Text.t("med_foljare")).has_focus())

func inspect_notes(mall: int, escape: bool) -> void:
	await _arrow(KEY_DOWN)
	krav("Group only", knapp(Text.t("med_grupp")).has_focus())
	await _arrow(KEY_DOWN)
	krav("Reach notes", knapp(Text.t("crew_notes")).has_focus())
	await _arrow(KEY_ENTER)
	await settle()
	krav("Only Back", knapp(Text.t("tillbaka")).has_focus() and knapp(Text.t("med_foljare")) == null and not picker().is_visible_in_tree())
	krav("Current controls", has_line(Val.fyll(Text.t("crew_hands"))))
	if mall == 0:
		krav("Cart", has_line(Text.t("crew_cart")) and not has_line(Text.t("crew_vents")))
		var delivered: Variant = client.varldmer.get("klapp")
		krav("Awaiting", has_line(Text.t("crew_waiting")) == (delivered == null))
		krav("Whole", has_line(Text.t("crew_whole")) == (delivered == true))
		krav("Cracked", has_line(Text.t("crew_pattern")) == (delivered == false))
	else:
		krav("Hatches", has_line(Text.t("crew_vents")) and has_line(Text.t("crew_pressure")) and not has_line(Text.t("crew_cart")))
	bounds()
	await _arrow(KEY_ESCAPE if escape else KEY_ENTER)
	await settle()
	krav("Return without entering", menu.skarm == "ingang" and client.commands.is_empty())
	krav("Preserve focus and count", knapp(Text.t("crew_notes")).has_focus() and picker().get_selected_id() == 2)
	bounds()

func submit(count: int) -> void:
	krav("No early entry", client.commands.is_empty())
	await _arrow(KEY_ENTER)
	await settle()
	krav("One command for %d" % count, client.commands == [{"GaIn":{"fyll":count}}] and not menu.oppen())
	client.commands.clear()

func delivery() -> void:
	client.varldmer.clear()
	await open_gate(0)
	await choose(2)
	await _arrow(KEY_DOWN)
	await _arrow(KEY_DOWN)
	await _arrow(KEY_ENTER)
	await settle()
	krav("Silent bell", has_line(Text.t("crew_waiting")))
	for whole in [false,true,null]:
		client.varldmer.klapp = whole
		client.mer.gruppid = 0
		menu.uppdatera()
		await settle()
		krav("Read the current cycle", has_line(Text.t("crew_waiting")) == (whole == null)
			and has_line(Text.t("crew_pattern")) == (whole == false)
			and has_line(Text.t("crew_whole")) == (whole == true))
		krav("Report keeps focus", knapp(Text.t("tillbaka")).has_focus())
		bounds()
	await _arrow(KEY_ENTER)
	await settle()
	krav("Party left", not has_line(Text.t("grupp_inga")))
	await _arrow(KEY_UP)
	await _arrow(KEY_UP)
	krav("Entry reachable after reading", knapp(Text.t("med_foljare")).has_focus())
	await submit(2)
	var loaf := {"nr":0,"pos":[0,0,0],"klar":true,"svar":"Have the heel."}
	for whole in [null,false,true]:
		client.varldmer.klapp = whole
		menu._conversation(loaf)
		await settle()
		krav("Keep personal answer", has_line(loaf.svar))
		krav("Pattern news", has_line(Text.t("tal_klapp_monster")) == (whole == false))
		krav("Bell news", has_line(Text.t("tal_klapp_hel")) == (whole == true))
		krav("Conversation stays on screen", menu.get_global_rect().encloses(knapp(Text.t("ar_hej")).get_global_rect()))
		menu._conversation(loaf,true)
		await settle()
		krav("Lesson still available", has_line(Val.fyll(Text.t("lesson_0"))) and not has_line(loaf.svar))
	krav("No new job or credit", client.commands.is_empty())
	menu.stang_allt()

func pad(button: JoyButton) -> void:
	for down in [true,false]:
		var event := InputEventJoypadButton.new()
		event.button_index = button
		event.pressed = down
		Input.parse_input_event(event)
		await get_tree().process_frame

func switch_device() -> void:
	await open_gate(4)
	await _arrow(KEY_RIGHT)
	await _arrow(KEY_ENTER)
	await settle()
	await _arrow(KEY_UP)
	await _arrow(KEY_ESCAPE)
	await settle()
	krav("Dismiss only the list", menu.skarm == "ingang" and picker().has_focus() and picker().get_selected_id() == 8)
	await pad(JOY_BUTTON_DPAD_DOWN)
	await pad(JOY_BUTTON_DPAD_DOWN)
	await pad(JOY_BUTTON_A)
	await settle()
	krav("Read with a controller", Val.kontroll and has_line(Val.fyll(Text.t("crew_hands"))))
	await pad(JOY_BUTTON_B)
	await settle()
	krav("Controller back", menu.skarm == "ingang" and knapp(Text.t("crew_notes")).has_focus())
	Val.bindningar.anvand[0] = ["t", KEY_J]
	Val.bindningar.vissla[0] = ["t", KEY_K]
	await _arrow(KEY_ENTER)
	await settle()
	krav("Show rebound keys", has_line(Val.fyll(Text.t("crew_hands"))) and not Val.kontroll)
	await _arrow(KEY_ESCAPE)
	await _arrow(KEY_DOWN)
	await _arrow(KEY_ENTER)
	await settle()
	krav("Explicit cancel", not menu.oppen() and client.commands.is_empty())

func controller_exit() -> void:
	await open_gate(0)
	var cancel := InputEventJoypadButton.new()
	cancel.button_index = JOY_BUTTON_B
	cancel.pressed = true
	Input.parse_input_event(cancel)
	await settle()
	krav("Closed while Back is held", menu.skarm == "" and client.commands.is_empty())
	krav("Block shared roll until release", Input.is_action_pressed("rulla") and menu.oppen())
	cancel.pressed = false
	Input.parse_input_event(cancel)
	await settle()
	krav("Restore gameplay on release", not menu.oppen() and not Input.is_action_pressed("rulla"))
	await open_gate(4)
	await pad(JOY_BUTTON_DPAD_RIGHT)
	await pad(JOY_BUTTON_A)
	await settle()
	krav("Controller opens picker", picker().get_popup().visible)
	await pad(JOY_BUTTON_DPAD_UP)
	await pad(JOY_BUTTON_A)
	await settle()
	krav("Controller sets cap", picker().get_selected_id() == 7 and client.commands.is_empty())
	await pad(JOY_BUTTON_DPAD_LEFT)
	await pad(JOY_BUTTON_A)
	await settle()
	krav("Enter once with controller", client.commands == [{"GaIn":{"fyll":7}}] and not menu.oppen())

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
	for mall in 9:
		var limit := 4 if mall < 4 else 8
		await open_gate(mall)
		await submit(limit)
		for count in range(1,limit):
			await open_gate(mall)
			await choose(count)
			await submit(count)
		await open_gate(mall)
		await choose(1)
		await _arrow(KEY_DOWN)
		await submit(0)
	client.mer.gruppid = 7
	for dims in [Vector2(1280,720),Vector2(1720,720),Vector2(1280,960)]:
		menu.size = dims
		for scale in [0.8,1.0,1.4,1.6]:
			Val.v.textstorlek = scale
			menu._tema()
			await settle()
			for mall in [0,4,5]:
				if mall == 0: client.varldmer.klapp = {0.8:null,1.0:false,1.4:true,1.6:false}[scale]
				await open_gate(mall)
				if mall in [0,4]:
					await choose(2)
					await inspect_notes(mall, scale >= 1.4)
				await _arrow(KEY_ESCAPE)
				await settle()
				krav("Cancel without entering", not menu.oppen() and client.commands.is_empty())
	menu.size = Vector2(1280,720)
	await delivery()
	await switch_device()
	await controller_exit()
	print("Crew gate · %d checks, %d failures" % [antal_krav,antal_fel])
	get_tree().quit(1 if antal_fel else 0)
