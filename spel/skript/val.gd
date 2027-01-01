extends Node
## Settings and keys. Saved in the user's folder.

signal andrat
const FIL := "user://installningar.cfg"
var v := {"volym": 0.8, "musik": 0.6, "kanslighet": 1.0, "vand_y": false, "grafik": 1, "sikt": 1, "helskarm": false, "vsync": true, "textstorlek": 1.0, "mindre_rorelse": false, "rorelseoskarpa": 0.0, "farger": false, "vaxla_spring": false, "vaxla_parera": false, "visa_natlage": false, "visa_rad": false, "sjal": 0, "sjalar": {}, "callings": {}, "ancestries": {}, "namn": "", "adress": "127.0.0.1:7777"}
var kontroll := false   # the latest input came from a gamepad

const HANDLINGAR := ["fram", "bak", "vanster", "hoger", "hopp", "spring", "walk", "slag", "hamta", "bruka", "parera", "rulla", "anvand", "byt", "surf", "vissla", "ata", "vaska", "karta", "chatt", "meny", "titta_v", "titta_h", "titta_u", "titta_n"]
# t = tangent, m = musknapp, k = kontrollknapp, a = kontrollaxel [axel, riktning]
const STANDARD := {
	"fram": [["t", KEY_W], ["a", JOY_AXIS_LEFT_Y, -1]], "bak": [["t", KEY_S], ["a", JOY_AXIS_LEFT_Y, 1]], "vanster": [["t", KEY_A], ["a", JOY_AXIS_LEFT_X, -1]], "hoger": [["t", KEY_D], ["a", JOY_AXIS_LEFT_X, 1]],
	"hopp": [["t", KEY_SPACE], ["k", JOY_BUTTON_A]], "spring": [["t", KEY_SHIFT], ["k", JOY_BUTTON_LEFT_STICK]], "walk": [["t", KEY_X], ["k", JOY_BUTTON_MISC1]], "slag": [["m", MOUSE_BUTTON_LEFT], ["k", JOY_BUTTON_X]], "hamta": [["t", KEY_Q], ["a", JOY_AXIS_TRIGGER_LEFT, 1]], "bruka": [["m", MOUSE_BUTTON_RIGHT], ["a", JOY_AXIS_TRIGGER_RIGHT, 1]],
	"parera": [["t", KEY_F], ["k", JOY_BUTTON_LEFT_SHOULDER]], "rulla": [["t", KEY_CTRL], ["k", JOY_BUTTON_B]], "anvand": [["t", KEY_E], ["k", JOY_BUTTON_Y]], "byt": [["t", KEY_TAB], ["k", JOY_BUTTON_RIGHT_SHOULDER]], "surf": [["t", KEY_C], ["k", JOY_BUTTON_RIGHT_STICK]], "vissla": [["t", KEY_V], ["k", JOY_BUTTON_DPAD_DOWN]], "ata": [["t", KEY_R], ["k", JOY_BUTTON_DPAD_UP]],
	"vaska": [["t", KEY_I], ["k", JOY_BUTTON_DPAD_RIGHT]], "karta": [["t", KEY_M], ["k", JOY_BUTTON_BACK]], "chatt": [["t", KEY_ENTER], ["k", JOY_BUTTON_DPAD_LEFT]], "meny": [["t", KEY_ESCAPE], ["k", JOY_BUTTON_START]],
	"titta_v": [["t", KEY_LEFT], ["a", JOY_AXIS_RIGHT_X, -1]], "titta_h": [["t", KEY_RIGHT], ["a", JOY_AXIS_RIGHT_X, 1]], "titta_u": [["t", KEY_UP], ["a", JOY_AXIS_RIGHT_Y, -1]], "titta_n": [["t", KEY_DOWN], ["a", JOY_AXIS_RIGHT_Y, 1]],
}
var bindningar := {}

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	TranslationServer.set_locale("en")
	bindningar = STANDARD.duplicate(true)
	var c := ConfigFile.new()
	if c.load(FIL) == OK:
		for k in v:
			var x = c.get_value("val", k, v[k])
			if typeof(x) == typeof(v[k]) or (x is float and v[k] is int):
				v[k] = x
		for h in HANDLINGAR:
			# Keep your own buttons from older settings files too.
			var nyckel: String = h
			if not c.has_section_key("tangenter", h):
				nyckel = {"hamta": "in", "bruka": "ut"}.get(h, h)
			if not c.has_section_key("tangenter", nyckel): continue
			var b = c.get_value("tangenter", nyckel)
			if b is Array and b.size() == 2:
				bindningar[h] = b
	# Existing named travellers retain the original silhouette.
	for name_key in v.sjalar:
		if not v.callings.has(name_key): v.callings[name_key] = -1
	_kartlagg()
	_menu_buttons()
	tillampa()

# Some builds supply the D-pad but only keyboard events for accept and cancel.
# Keep platform and project button layouts together, including reversed layouts.
func _menu_buttons() -> void:
	for action in ["ui_accept", "ui_cancel"]:
		for event in InputMap.action_get_events(action):
			if event is InputEventJoypadButton: return
	InputMap.action_add_event("ui_accept", handelse(["k", JOY_BUTTON_A]))
	InputMap.action_add_event("ui_cancel", handelse(["k", JOY_BUTTON_B]))

# Colour is a local look. The same name, whatever the capitals, follows the same
# colour on this computer. A choice made before the name becomes the default for new travellers.
func sjal() -> int:
	return clampi(int(v.sjalar.get(v.namn.to_lower(), v.sjal)), 0, 3)

func byt_sjal(i: int) -> void:
	if v.namn == "":
		v.sjal = i
	else:
		v.sjalar[v.namn.to_lower()] = i

# A pre-name choice belongs to the next new traveller. It cannot change a
# saved profile and is consumed when the player commits a valid name.
var _pending_calling := -1
var _pending_ancestry := -1

# Old profiles paired one craft with one body. Migrate once before edits.
func ancestry() -> int:
	if v.namn.is_empty(): return _pending_ancestry
	var id = v.ancestries.get(v.namn.to_lower(), v.callings.get(v.namn.to_lower(), _pending_ancestry))
	return id if id is int and id >= 0 and id < 4 else -1

func choose_ancestry(id: int) -> void:
	if id < -1 or id >= 4: return
	if v.namn.is_empty():
		_pending_ancestry = id
	else:
		v.ancestries[v.namn.to_lower()] = id
		_pending_ancestry = -1

func calling() -> int:
	var id = v.callings.get(v.namn.to_lower(), _pending_calling)
	return id if id is int and id >= 0 and id < 4 else -1

func choose_calling(id: int) -> void:
	if id < -1 or id >= 4: return
	if v.namn == "":
		_pending_calling = id
	else:
		if not v.ancestries.has(v.namn.to_lower()):
			choose_ancestry(ancestry())
		v.callings[v.namn.to_lower()] = id
		_pending_calling = -1

func spara() -> void:
	var c := ConfigFile.new()
	for k in v:
		c.set_value("val", k, v[k])
	for h in HANDLINGAR:
		if bindningar[h] != STANDARD[h]:
			c.set_value("tangenter", h, bindningar[h])
	c.save(FIL)
func satt(k: String, x) -> void:
	v[k] = x
	tillampa()
	spara()
func tillampa() -> void:
	if DisplayServer.get_name() != "headless":
		var m := DisplayServer.WINDOW_MODE_FULLSCREEN if v.helskarm else DisplayServer.WINDOW_MODE_WINDOWED
		if (DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN) != v.helskarm:
			DisplayServer.window_set_mode(m)
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_ENABLED if v.vsync else DisplayServer.VSYNC_DISABLED)
	andrat.emit()

func handelse(b: Array) -> InputEvent:
	match b[0]:
		"t":
			var e := InputEventKey.new()
			e.physical_keycode = b[1]
			return e
		"m":
			var e := InputEventMouseButton.new()
			e.button_index = b[1]
			e.device = -1
			return e
		"k":
			var e := InputEventJoypadButton.new()
			e.button_index = b[1]
			e.device = -1
			return e
	var e := InputEventJoypadMotion.new()
	e.axis = b[1]
	e.axis_value = b[2]
	e.device = -1
	return e
func _kartlagg() -> void:
	for h in HANDLINGAR:
		if not InputMap.has_action(h):
			InputMap.add_action(h, 0.25 if h in ["hamta", "bruka"] else 0.18)
		InputMap.action_erase_events(h)
		for b in bindningar[h]:
			InputMap.action_add_event(h, handelse(b))
## Turn an input into a binding. [] = cannot be bound.
func tolka(e: InputEvent) -> Array:
	if e is InputEventKey and e.pressed and not e.echo:
		return ["t", e.physical_keycode if e.physical_keycode != 0 else e.keycode]
	if e is InputEventMouseButton and e.pressed:
		return ["m", e.button_index]
	if e is InputEventJoypadButton and e.pressed:
		return ["k", e.button_index]
	if e is InputEventJoypadMotion and absf(e.axis_value) > 0.6:
		return ["a", e.axis, int(signf(e.axis_value))]
	return []
## Rebinds. If the key is already used the two actions change places. Answers with the other's name, or "".
func bind_om(h: String, b: Array) -> String:
	var plats := 0 if b[0] in ["t", "m"] else 1
	var annan := ""
	for x in HANDLINGAR:
		if x != h and bindningar[x][plats] == b:
			bindningar[x][plats] = bindningar[h][plats]
			annan = x
	bindningar[h][plats] = b
	_kartlagg()
	spara()
	return annan
func aterstall_tangenter() -> void:
	bindningar = STANDARD.duplicate(true)
	_kartlagg()
	spara()
func bindnamn(b: Array) -> String:
	match b[0]:
		"t":
			var k: int = DisplayServer.keyboard_get_label_from_physical(b[1]) if DisplayServer.get_name() != "headless" else b[1]
			var n := OS.get_keycode_string(k if k != 0 else b[1])
			return {"Left": "←", "Right": "→", "Up": "↑", "Down": "↓"}.get(n,n)
		"m":
			return {1: "Left mouse", 2: "Right mouse", 3: "Middle mouse"}.get(b[1], "Mouse %d" % b[1])
		"k":
			return {0: "A", 1: "B", 2: "X", 3: "Y", 4: "Back", 6: "Start", 7: "L3", 8: "R3", 9: "LB", 10: "RB", 11: "D↑", 12: "D↓", 13: "D←", 14: "D→", 15: "Misc"}.get(b[1], "K%d" % b[1])
	if b[1] in [4, 5]:
		return "LT" if b[1] == 4 else "RT"
	return ("L" if b[1] < 2 else "R") + (["←", "→"] if b[1] % 2 == 0 else ["↑", "↓"])[0 if b[2] < 0 else 1]
func knappnamn(h: String) -> String:
	return bindnamn(bindningar[h][1 if kontroll else 0])
func fyll(s: String) -> String:
	for h in HANDLINGAR:
		s = s.replace("{%s}" % h, "[%s]" % knappnamn(h))
	return s
func _input(e: InputEvent) -> void:
	if e is InputEventKey or e is InputEventMouseButton or (e is InputEventMouseMotion and e.relative.length() > 3.0):
		kontroll = false
	elif e is InputEventJoypadButton or (e is InputEventJoypadMotion and absf(e.axis_value) > 0.4):
		kontroll = true
