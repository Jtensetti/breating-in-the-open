extends "res://prov/party.gd"
## Draw the real travel HUD with measured inputs, without a world or save.

class Air extends SceneData:
	var here := Vector3(143, 330, 295)
	var strength := 0.0
	var material := 0
	var samples := 0
	func material_nu() -> int: return material
	func pos() -> Vector3: return here
	func uppvind() -> float:
		samples += 1
		return strength

class TravelMenu extends Menu:
	var open := false
	func oppen() -> bool: return open

class Instrument extends Display:
	var reading := []
	var stamina := false
	var wing_at := Vector2.ZERO
	var feather_at := Vector2.ZERO
	func _draw() -> void:
		reading.clear()
		stamina = false
		super._draw()
	func _ork(q: Vector2, j: Dictionary) -> void:
		stamina = true
		feather_at = q
		super._ork(q, j)
	func _draw_air(at: Vector2, bands: int, flying: bool, climb: int) -> void:
		wing_at = at
		reading = [bands, flying, climb]
		super._draw_air(at, bands, flying, climb)

var varldmer := {}
var air := Air.new()
var menu := TravelMenu.new()
var gauge := Instrument.new()

func _ready() -> void:
	hud.free()
	hud = gauge
	menyer = menu
	varld = air
	forut.merge({"rider":-1, "fart":Vector3.ZERO, "mall":-1, "strid":false}, true)
	kam.position = air.here + Vector3(0, 1.5, 6)
	add_child(kam)
	var layer := CanvasLayer.new()
	add_child(layer)
	hud.spel = self
	layer.add_child(hud)
	hud.set_anchors_preset(Control.PRESET_TOP_LEFT)
	Val.v.visa_rad = false
	Val.v.visa_natlage = false

	# A stationary grate changes with the pressure wave. Refresh on movement too.
	var p := air.here
	air.strength = 15.0
	check(gauge._read_air(p, 0) == 3, "Full pressure")
	air.strength = 0.0
	for tick in range(1, 100):
		check(gauge._read_air(p, tick) == 3 and air.samples == 1, "Reuse recent reading")
	check(gauge._read_air(p, 100) == 0 and air.samples == 2, "Grate closed")
	air.strength = 7.6
	check(gauge._read_air(p + Vector3.RIGHT, 101) == 2, "Cross into hearth")
	air.strength = 0.0
	check(gauge._read_air(p + Vector3.UP, 102) == 0, "Leave the top of the column")
	hud.rensa()
	air.strength = 0.4
	check(gauge._read_air(p + Vector3.UP, 103) == 1, "No carryover across sessions")
	for dims in [Vector2(1280,720), Vector2(1720,720), Vector2(1280,960)]:
		hud.size = dims
		for scale_ui in [0.8, 1.0, 1.4, 1.6]:
			Val.v.textstorlek = scale_ui
			Val.v.mindre_rorelse = scale_ui > 1
			Val.v.farger = scale_ui > 1
			for offset in [Vector2.ZERO, dims * 0.5 + Vector2(64,0), dims]:
				var feather := gauge._feather_position(offset)
				var at := feather + Vector2(46,0)
				check(at.y - 30 > dims.y * 0.18 + 50, "Below place name")
				check(at.y + 30 < dims.y * 0.7 - 32, "Above action")
				check(at.x - 22 > dims.x * 0.5 + 40 and at.x + 22 < dims.x * 0.70, "Stay clear of aim and advice")
			for pair in [[0.0,0],[0.2,1],[1.9,1],[2.0,2],[7.6,2],[10.0,2],[15.0,3]]:
				air.strength = pair[0]
				hud.rensa()
				forut.lage = 0
				forut.trott = false
				forut.fart = Vector3.ZERO
				await wait_for_draw()
				check(gauge.reading == ([] if pair[1] == 0 else [pair[1], false, 0]), "On foot")
				check(not gauge.stamina, "Full feather stays hidden")
				forut.lage = 2
				for motion in [[-9.0,-1],[-0.1,0],[0.1,0],[5.7,1]]:
					forut.fart = Vector3(8, motion[0], 0)
					forut.trott = motion[0] == -9.0
					await wait_for_draw()
					check(gauge.reading == [pair[1], true, motion[1]], "Actual climb independent of air")
					check(gauge.stamina == forut.trott, "Exhaustion visible independently")
	# A traveller can aim the bellows at a fire while standing in its column.
	hud.size = Vector2(1280,720)
	Val.v.visa_rad = true
	forut.merge({"mangd":[0,0], "kapacitet":2, "ork":45.0}, true)
	air.material = 1
	await wait_for_draw()
	check(not gauge.reading.is_empty() and gauge.wing_at.y + 30 < 338, "Keep air clear of material hint")
	check(gauge.stamina and gauge.feather_at.y + 34 < 338, "Keep feather clear of material hint")
	check(gauge.feather_at.x + 22 < gauge.wing_at.x - 22, "Separate feather and wing")
	for pad in [false, true]:
		Val.kontroll = pad
		var hint := Val.fyll(Text.t("rad_3"))
		check(hint.contains("[" + Val.knappnamn("hopp") + "]") and not hint.contains("{"), "Bound jump key")
		var lines := hud.inter.get_multiline_string_size(hint, HORIZONTAL_ALIGNMENT_LEFT, 330, hud.st(14))
		check(lines.y + 38 < hud.size.y * 0.32 - 34, "Flight advice leaves instruments clear")
	air.material = 0
	Val.v.visa_rad = false
	forut.lage = 1
	await wait_for_draw()
	check(gauge.reading == [3, false, 1], "Rising air before unfolding")
	for field in [{"rider":15},{"mall":0},{"fast":true},{"nere":1.0},{"lage":3},{"lage":4},{"lage":5},{"lage":6}]:
		var before := forut.duplicate()
		var count := air.samples
		forut.merge(field, true)
		await wait_for_draw()
		check(gauge.reading.is_empty() and count == air.samples, "No reading for %s" % field)
		forut = before
	menu.open = true
	await wait_for_draw()
	check(gauge.reading.is_empty(), "Menu open")
	air.strength = 0.0
	menu.open = false
	await wait_for_draw()
	check(gauge.reading.is_empty(), "Return after pressure ends")
	kam.position.z -= 12
	forut.lage = 2
	await wait_for_draw()
	check(gauge.reading.is_empty(), "No mirrored reading behind camera")
	print("Wing and air · %d checks, %d failures" % [checks, failures])
	get_tree().quit(1 if failures else 0)
