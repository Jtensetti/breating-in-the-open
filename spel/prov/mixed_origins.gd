extends Node3D
## Exercise the same selectors, mesh preview and journal used at startup.
class Menu extends "res://skript/menyer.gd":
	func _ready() -> void:
		set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		set_process(false)
		_tema()

var varld := Varldsvy.new()
var tabeller: Dictionary
var failures := 0

func check(ok: bool, label: String) -> void:
	if not ok:
		failures += 1
		push_error(label)

func pick(option: OptionButton, index: int) -> void:
	option.select(index)
	option.item_selected.emit(index)

func _ready() -> void:
	# Leave preferences on disk untouched.
	Val.v.callings = {"fenn": 2}
	Val.v.ancestries = {}
	Val.v.sjalar = {}
	Val.v.namn = "Fenn"
	check(Val.ancestry() == 2, "Old scout keeps their Owlkin appearance")
	Val.choose_calling(0)
	check(Val.ancestry() == 2, "Choosing smith changed an old profile")
	Val.v.namn = ""
	Val.choose_ancestry(1)
	Val.choose_calling(3)
	Val.v.namn = "FENN"
	check(Val.ancestry() == 2 and Val.calling() == 0, "Draft affected a saved name")
	Val.v.namn = "Rune"
	tabeller = varld.tabeller()
	var menu := Menu.new()
	menu.spel = self
	add_child(menu)
	menu._apply_appearance()
	check(Val.ancestry() == 1 and Val.calling() == 3, "Lost pre-name choices")
	menu.visa_utseende()
	var body: OptionButton = menu.rot.find_child("Ancestry", true, false)
	var job: OptionButton = menu.rot.find_child("Calling", true, false)
	var origin: OptionButton = menu.rot.find_child("StartOrigin", true, false)
	var jobs := []
	for i in 4:
		jobs.append({"nr":i, "aktiv":false, "klar":false})
		for person in 8:
			var voice := "neighbour_%d_%d" % [i, person]
			check(Text.finns(voice) and Text.finns(voice+"_after"), "Missing voice "+voice)
			check(Text.t(voice) != Text.t(voice+"_after"), "No response to work at "+voice)
	for land in 5:
		pick(origin, land)
		for a in 5:
			pick(body, a)
			for c in 5:
				pick(job, c)
				check(menu.start_origin == land and origin.selected == land, "Landing changed")
				check(varld.calling == a - 1 and varld.craft == c - 1, "Preview lost a choice")
				check(menu._calling_lead(jobs).get("nr", -1) == c - 1, "Work followed ancestry")
				check(Val.ancestry() == a - 1 and Val.calling() == c - 1, "Wrong profile")
	Val.v.namn = "fenn"
	check(Val.ancestry() == 2 and Val.calling() == 0, "Other traveller overwritten")
	Val.v.namn = "New"
	check(Val.ancestry() == -1 and Val.calling() == -1, "Pending choices leaked")
	varld.free()
	print("125 body, craft and starting point combinations. Failures: ", failures)
	get_tree().quit(int(failures > 0))
