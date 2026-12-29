extends "res://prov/auto.gd"
## Exercise the real menus with the JSON boundary from klient/src/arbete.rs.
## Run directly as a scene. Never start a client, a server or a save.

class Menu extends "res://skript/menyer.gd":
	func visa_huvud() -> void: pass

class Records:
	var jobs := []
	func arbeten() -> String: return JSON.stringify(jobs)

class Compass:
	var riktmarke := []

class Traveller extends Node3D:
	var menyer: Control
	var inne := true
	var hud := Compass.new()
	var varld := Records.new()
	var varldmer := {}
	var forut := {}
	var commands := []
	func kmd(command: Variant) -> void: commands.append(command)

var traveller := Traveller.new()
var menu := Menu.new()

func _has_line(line: String) -> bool:
	for label in menu.rot.find_children("*", "Label", true, false):
		if label.text == line: return true
	return false

func _lamp_lit() -> bool:
	for control in menu.rot.find_children("*", "Control", true, false):
		if control is Menu.JournalLamp: return control.lit
	return false

func _press(title: String) -> void:
	var b := knapp(title)
	if b == null:
		push_error("Missing button " + title)
		get_tree().quit(1)
	else:
		await klicka(b)
	await get_tree().process_frame
	await get_tree().process_frame

func _ready() -> void:
	set_process(false)
	spel = traveller
	traveller.menyer = menu
	add_child(traveller)
	menu.spel = traveller
	add_child(menu)
	menu.set_anchors_preset(Control.PRESET_TOP_LEFT)
	menu.size = Vector2(1280,720)
	var iven := {"nr":6, "namn":"Iven Pike", "ort":"Kite's End", "pos":[109.65,330,314.4],
		"kand":false, "aktiv":false, "klar":false, "tand":true, "redo":true, "mal":[],
		"titel":"One for the road", "fraga":"Five mouths and four berries.", "svar":"The fifth one’s mine.",
		"lon":"6 coins", "vara":"2 sticks"}
	var mara := iven.duplicate(true)
	mara.merge({"nr":5, "namn":"Mara Finch", "pos":[129,330,305]}, true)
	traveller.varld.jobs = [mara, iven]
	var people := Text.t("ar_mott")
	var find := Text.t("ar_hitta", [iven.namn])
	menu.visa_flikar("journal")
	await get_tree().process_frame
	krav("A shared light and prior progress cannot reveal strangers", knapp(people) == null)
	iven.kand = true
	iven.tand = false
	menu._conversation(iven)
	await get_tree().process_frame
	await _press(Text.t("ask_job"))
	await _press(Text.t("ar_sen"))
	menu.visa_flikar("journal")
	await get_tree().process_frame
	krav("Declining creates no commitment", _has_line(Text.t("ar_tom")) and knapp(iven.titel) == null)
	await _press(people)
	krav("Remember Iven and the bridge", _has_line(iven.ort) and _has_line(Text.t("local_6")))
	krav("Unlit stall", not _lamp_lit() and not _has_line(Text.t("ar_granne")))
	krav("No stranger in a familiar town", knapp(Text.t("ar_hitta", [mara.namn])) == null)
	krav("No remote offer", knapp(Text.t("ar_ta")) == null and not _has_line(iven.fraga))
	krav("Focus without a bearing", knapp(find).has_focus() and traveller.hud.riktmarke.is_empty())
	await _press(find)
	krav("Return to the right height", not menu.oppen() and traveller.hud.riktmarke == [iven.namn, Vector2(109.65,314.4),330.0])
	menu.visa_flikar("journal")
	await get_tree().process_frame
	await _press(Text.t("ar_rensa"))
	krav("Clear bearing", traveller.hud.riktmarke.is_empty())
	iven.tand = true
	var old := ["Brook", Vector2(115,307), 330.0]
	traveller.hud.riktmarke = old.duplicate()
	await _press(people)
	krav("Another traveller lit this lamp", _lamp_lit() and _has_line(Text.t("ar_granne")) and not _has_line(iven.svar))
	await _press(Text.t("journal"))
	krav("Browsing keeps the previous bearing", traveller.hud.riktmarke == old)
	iven.klar = true
	mara.kand = true
	mara.aktiv = true
	mara.titel = "A seam in the wind"
	menu.visa_flikar("journal")
	await get_tree().process_frame
	krav("Jobs still have their own entries", knapp(iven.titel) != null and knapp(mara.titel) != null)
	await _press(people)
	krav("Own receipt", _has_line(iven.svar) and _has_line(Text.t("ar_tand")))
	krav("Sorted contacts with distinct voices", knapp(find).has_focus() and _has_line(Text.t("local_5")))
	var cancel := InputEventAction.new()
	cancel.action = "ui_cancel"
	cancel.pressed = true
	Input.parse_input_event(cancel)
	await get_tree().process_frame
	await get_tree().process_frame
	krav("Back to journal", menu.skarm == "flikar" and menu.flik == "journal")
	mara.aktiv = false
	# textprov checks the last voice against native jobs. Include every row
	# through that voice here so gaps and clipped clues fail by number.
	var job_count := 5
	for key: String in Text.T:
		var suffix := key.trim_prefix("local_")
		if key.begins_with("local_") and suffix.is_valid_int():
			job_count = maxi(job_count, suffix.to_int() + 1)
	for nr in job_count:
		if nr in [5, 6]: continue
		var person := iven.duplicate(true)
		person.merge({"nr":nr, "namn":"Worker %d" % nr, "ort":"Yard %d" % nr, "klar":false}, true)
		traveller.varld.jobs.append(person)
	Val.v.textstorlek = 1.6
	menu._tema()
	await get_tree().process_frame
	await _press(people)
	krav("Still know Mara after dropping her job", knapp(Text.t("ar_hitta", [mara.namn])) != null)
	for nr in job_count:
		if nr == 6: continue
		var voice := "tal_ledare_%d" % nr if nr < 5 else "local_%d" % nr
		krav("Voice %d" % nr, Text.T.has(voice) and _has_line(Text.t(voice)))
	var scroll: ScrollContainer = menu.rot.find_children("*", "ScrollContainer", true, false)[0]
	var rows: VBoxContainer = scroll.get_meta("lista")
	krav("One entry per meeting", rows.get_child_count() == job_count)
	for index in range(rows.get_child_count() - 1, -1, -1):
		var row: Control = rows.get_child(index)
		var button: Button = row.find_children("*", "Button", true, false)[0]
		button.grab_focus()
		await get_tree().process_frame
		await get_tree().process_frame
		krav("Place, worker and clue fit at maximum text size, row %d" % index,
			scroll.get_global_rect().encloses(row.get_global_rect()) and button.accessibility_description != "")
	krav("Return fits at maximum text size", menu.get_global_rect().encloses(knapp(Text.t("journal")).get_global_rect()))
	# A private clue can change a conversation without changing the bearing.
	menu._conversation(mara)
	await get_tree().process_frame
	krav("No question before reading the rail", knapp(Text.t("ask_rail")) == null)
	for key in ["school_receipt", "school_match", "school_return"]:
		mara.school = key
		mara.aktiv = key == "school_match"
		mara.klar = key == "school_return"
		if mara.aktiv: menu._visa_arbete(mara, true)
		else: menu._conversation(mara)
		await get_tree().process_frame
		await _press(Text.t("ask_rail"))
		krav("The right reply at " + key, _has_line(Text.t(key)) and knapp(Text.t("ask_rail")) == null)
		krav("No assignment or bearing at " + key, traveller.commands.is_empty() and traveller.hud.riktmarke == old)
		krav("Exit fits at " + key, menu.get_global_rect().encloses(knapp(Text.t("ar_hej")).get_global_rect()))
	krav("The original receipt is legible", Text.t("school_receipt").contains("Kite, E. · 28 life jackets, small."))
	menu.rensa_session()
	traveller.varld.jobs = [iven]
	iven.kand = false
	iven.klar = false
	menu.visa_flikar("journal")
	await get_tree().process_frame
	krav("No entries carry over to another traveller", knapp(people) == null and knapp(find) == null)
	krav("No world commands sent", traveller.commands.is_empty())
	print("Journal contacts: %d/%d" % [antal_krav - antal_fel, antal_krav])
	await Ljud.stoppa()
	await get_tree().create_timer(0.40).timeout
	get_tree().quit(1 if antal_fel else 0)
