extends Node3D
## Draw the HUD against synthetic nameplates and party messages. No server or save.
class Display extends "res://skript/hud.gd":
	var feed_count := 0
	var feed_width := 0.0
	var speaker_box := Rect2()
	var prompt_end := 0.0
	func _speech_box(action_bottom: float) -> Rect2:
		speaker_box = super._speech_box(action_bottom)
		prompt_end = action_bottom
		return speaker_box
	func _draw_feed(top: float, bottom: float, width: float) -> int:
		feed_width = width
		feed_count = super._draw_feed(top, bottom, width)
		return feed_count

class Menu:
	var speaker := Vector3.INF
	func tacker() -> bool: return false

class SceneData:
	var plates := []
	func pos() -> Vector3: return Vector3.ZERO
	func skyltar(_camera: Vector3, limit: int) -> Array: return plates.slice(0, limit)
	func material_nu() -> int: return 0
	func anvand_nu() -> Array: return ["g_broms", "", 0]
	func order_nu() -> String: return "o_hall"
	func region() -> int: return 0
	func zon() -> int: return 0

var kam := Camera3D.new()
var varld := SceneData.new()
var menyer := Menu.new()
var hud := Display.new()
var inne := true
var yaw := PI
var mer := {"grupp":[]}
var tabeller := {"mallar":[{"namn":["","The Bellfoundry"]}], "sorter":[["","Guardian"]]}
var forut := {"id":42, "hp":400.0, "maxhp":400.0, "mall":0, "strid":true, "nere":0.0,
	"st":0, "matt":0.0, "tryck":0.0, "ork":100.0, "maxork":100.0, "trott":false,
	"verktyg":0, "lage":0, "fast":false, "tamjer":0.0, "ater":0.0}
var failures := 0
var checks := 0

func check(ok: bool, message: String) -> void:
	checks += 1
	if not ok:
		failures += 1
		push_error("%s at %s, scale %.1f" % [message, hud.size, Val.v.textstorlek])

func wait_for_draw() -> void:
	hud.queue_redraw()
	await get_tree().process_frame
	await get_tree().process_frame

func _ready() -> void:
	add_child(kam)
	var layer := CanvasLayer.new()
	add_child(layer)
	hud.spel = self
	layer.add_child(hud)
	hud.set_anchors_preset(Control.PRESET_TOP_LEFT)
	Val.v.visa_natlage = false
	Val.v.mindre_rorelse = true
	mer.grupp.append([42.0, "Self"])
	for i in 15:
		mer.grupp.append([float(i+1), "WWWWWWWWWWWWWW%d" % (i+1)])
	# Nameplates arrive with positions above the head. Signal a world
	# encounter before its first attack without warning the bypass.
	var kiln := {"sort":0, "namn":"The Bellows Widow", "pos":Vector3(56, 6.35, 0)}
	check(hud._boss_title(kiln, Vector3.ZERO, -1) == kiln.namn, "Named firebox warning before pursuit")
	kiln.pos.x = 78.0
	check(hud._boss_title(kiln, Vector3.ZERO, -1).is_empty(), "No firebox bar on the rescue road")
	check(hud._boss_title(kiln, Vector3.ZERO, 0) == kiln.namn, "Instance range unchanged")
	check(hud._boss_title({"sort":0}, Vector3.ZERO, 0) == "Guardian", "Unnamed guardian keeps its title")
	# Put readings behind the camera and in a different order than membership.
	varld.plates = [
		{"id":91,"boss":true,"hp":0.5,"sort":0,"pa_kna":false,"sparr":-1,"grupp":false},
		{"id":15,"boss":false,"pos":Vector3.BACK,"hp":0.2,"grupp":true,"fiende":false},
		{"id":3,"boss":false,"pos":Vector3.BACK,"hp":0.9,"grupp":false,"fiende":false},
		{"id":1,"boss":false,"pos":Vector3.BACK,"hp":0.8,"grupp":true,"fiende":false},
		{"id":2,"boss":false,"pos":Vector3.BACK,"hp":0.6,"grupp":true,"fiende":true},
		{"id":50,"boss":false,"pos":Vector3.BACK,"hp":0.7,"grupp":true,"fiende":false}]
	for dims in [Vector2(1280,720),Vector2(1720,720),Vector2(1280,960)]:
		hud.size = dims
		for scale in [0.8,1.0,1.4,1.6]:
			Val.v.textstorlek = scale
			Val.v.farger = scale > 1
			hud.rader.clear()
			for i in 7: hud.chatt({"kanal":2, "fran":"Edda", "text":"West brake."})
			await wait_for_draw()
			var panel := hud.party
			check(panel.rows.size() == 15 and not panel.rows.has(42), "Each teammate appears once")
			check(panel.readings == {1:0.8, 15:0.2}, "Only matching friendly readings")
			check(not hud.boss.is_empty(), "Boss remains present")
			check(hud.feed_count >= 4, "Keep at least four short party calls in view")
			var seen := {}
			for row in panel.rows.values():
				var box: Rect2 = row.box
				var width := hud.inter.get_string_size(row.label, HORIZONTAL_ALIGNMENT_LEFT, -1, hud.st(14)).x
				check(box.end.x <= dims.x * 0.34 and width + 30 <= box.size.x, "Name stays in its own column")
				check(not seen.has(row.label), "Long names distinguishable")
				for other in seen.values():
					check(not box.intersects(other), "Separate party rows")
				seen[row.label] = box
			for key in ["order_hall","order_slapp","order_fanga","order_folj","order_nar_inte"]:
				hud.pratare = ["Aster", Text.t(key), 5.0]
				await wait_for_draw()
				check(28 + hud.feed_width < hud.speaker_box.position.x, "Leave the speaker panel clear")
				check(hud.prompt_end > dims.y * 0.7 and hud.speaker_box.position.y >= hud.prompt_end + 8, "Reply clears the whistle")
				check(hud.speaker_box.end.y <= dims.y - 12, "Reply fits on screen")
				check(hud.feed_count >= 4, "Party calls fit during an acknowledgement")
			hud.pratare[2] = 0.0
	# Members who share both a prefix and a suffix must stay distinguishable.
	hud.size = Vector2(1280,720)
	for i in 15:
		mer.grupp[i+1][1] = "Westwind%02dWright" % i
	await wait_for_draw()
	var labels := {}
	for row in hud.party.rows.values(): labels[row.label] = true
	check(labels.size() == 15, "Names differing in the middle remain distinct")
	# Keep the middle visible even when the roster has two similar families.
	for i in 15:
		mer.grupp[i+1][1] = ("Westwind" if i < 8 else "Eastwind") + "%02dWright" % (i % 8)
	await wait_for_draw()
	labels.clear()
	for row in hud.party.rows.values():
		labels[row.label] = true
		check(row.label.left(1) == row.name.left(1) and row.label.contains(row.name.substr(8, 2)), "Keep initial and identifying digits")
	check(labels.size() == 15, "Multiple shared prefixes remain distinct")
	# A final tie after both abbreviations must fit with a roster number.
	for i in 15:
		mer.grupp[i+1][1] = ("Westwind" if i < 8 else "Wastwind") + "%02dWright" % (i % 8)
	await wait_for_draw()
	labels.clear()
	for row in hud.party.rows.values():
		labels[row.label] = true
		var width := hud.inter.get_string_size(row.label, HORIZONTAL_ALIGNMENT_LEFT, -1, hud.st(14)).x
		check(width + 30 <= row.box.size.x, "Tie-break stays within column")
	check(labels.size() == 15, "Final labels are distinct")
	check(labels.keys().any(func(label): return label.contains("#")), "Exercise numbered fallback")
	var stable := hud.party.rows.duplicate(true)
	varld.plates.reverse()
	await wait_for_draw()
	check(hud.party.rows == stable, "Camera order cannot reorder the roster")
	for plate in varld.plates:
		if plate.id == 1: plate.hp = 0.0
	await wait_for_draw()
	check(not hud.party.readings.has(1), "Zero is not a report of a fallen teammate")
	varld.plates.clear()
	await wait_for_draw()
	check(hud.party.readings.is_empty() and hud.party.rows.size() == 15, "No stale health after losing sight")
	var roster: Array = mer.grupp
	for count in [5,8,10,11,13,14,16,1]:
		mer.grupp = roster.slice(0, count)
		await wait_for_draw()
		check(hud.party.rows.size() == count - 1, "Group of %d" % count)
	mer.grupp = [[42, "Self"], [3, "Mara"]]
	await wait_for_draw()
	check(hud.party.rows.size() == 1 and hud.party.rows[3].label == "Mara", "Roster changes in place")
	hud.rensa()
	check(hud.party.rows.is_empty() and hud.party.readings.is_empty(), "No session carryover")
	print("Party HUD · %d checks, %d failures" % [checks, failures])
	await Ljud.stoppa()
	await get_tree().create_timer(0.4).timeout
	get_tree().quit(1 if failures else 0)
