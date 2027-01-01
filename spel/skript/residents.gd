extends Node3D
## Residents and passers-by. The client library says who is near and where
## (klient/src/neighbours.rs and residents.rs). This node dresses them, loading each character
## in the background the first time someone wears it.

const FOLDER := "res://residents/"
const CLOSE := [11.0, 20.0, 32.0]
const LIMIT := [14, 28, 48]
const REACH := [70.0, 105.0, 150.0]
## Characters kept in memory after the last wearer has left.
const SPARE := 40
## Row value for somebody asleep. The others follow ResidentFigure.Clip.
const LIE := -1
## Numbers per row. See residents::foot in the client library.
const ROW := 14

var _files := PackedStringArray()
var _faces := []
var _models := {}      # index: [ResidentModel, Texture2D]
var _loading := {}     # index: path
var _figures := {}     # id: ResidentFigure
var _leaving: Array[ResidentFigure] = []

func setup(varld: Node) -> void:
	var index: Array = JSON.parse_string(FileAccess.get_file_as_string(FOLDER + "index.json"))
	var rows := PackedVector4Array()
	for m: Array in index:
		_files.append(FOLDER + m[0] + ".res")
		_faces.append(m.slice(5))
		rows.append(Vector4(m[1], m[2], m[3], m[4]))
	varld.resident_cast(rows)

func _ready_model(i: int) -> Array:
	if not _models.has(i) and not _loading.has(i) and _loading.size() < 3:
		ResourceLoader.load_threaded_request(_files[i], "", false, ResourceLoader.CACHE_MODE_IGNORE)
		_loading[i] = true
	return _models.get(i, [])

## Finish every load, also when the wearer has walked away meanwhile.
func _collect() -> void:
	for i: int in _loading.keys():
		if ResourceLoader.load_threaded_get_status(_files[i]) == ResourceLoader.THREAD_LOAD_IN_PROGRESS: continue
		var model: ResidentModel = ResourceLoader.load_threaded_get(_files[i])
		_loading.erase(i)
		if model:
			model.face = _faces[i]
			_models[i] = [model, model.texture()]

## `snow` is how deep the land is in snow or ash, `wind` in metres per second.
## Middle of everybody awake within 35 metres, and how many voices they make.
var voices := Vector4.ZERO
func step(varld: Node, hour: float, eye: Vector3, delta: float, quality: int, wind := Vector2.ZERO, snow := 0.0) -> void:
	_collect()
	var rows: PackedFloat32Array = varld.residents(hour, eye, delta, LIMIT[quality], REACH[quality])
	var seen := {}
	var talk := Vector4.ZERO
	for r in range(0, rows.size(), ROW):
		var id := int(rows[r])
		var at := Vector3(rows[r + 2], rows[r + 3], rows[r + 4])
		var loud := clampf(1.0 - at.distance_to(eye) / 35.0, 0.0, 1.0)
		if loud > 0.0 and int(rows[r + 6]) != LIE:
			loud = 1.0 if int(rows[r + 6]) == ResidentFigure.Clip.TALK else 0.4
			talk += Vector4(at.x * loud, at.y * loud, at.z * loud, loud)
		var figure: ResidentFigure = _figures.get(id)
		if figure == null:
			var got := _ready_model(int(rows[r + 1]))
			if got.is_empty(): continue
			figure = ResidentFigure.new()
			add_child(figure)
			figure.dress(got[0], got[1], fposmod(id * 0.731, 7.0), rows[r + 8], rows[r + 9], rows[r + 10])
			figure.set_meta("model", int(rows[r + 1]))
			_figures[id] = figure
		seen[id] = true
		var clip := int(rows[r + 6])
		if clip == LIE:
			# On their back with the head by the wall.
			var head := Vector3(sin(rows[r + 5]), 0.0, cos(rows[r + 5]))
			figure.transform = Transform3D(Basis(head.cross(Vector3.UP), head, Vector3.UP), at - head * figure.model.height * 0.5 + Vector3.UP * 0.12).scaled_local(figure.build)
			clip = 0
		else:
			figure.stand(at, rows[r + 5], Vector2(rows[r + 12], rows[r + 13]), eye, delta)
		figure.weather(rows[r + 11], wind, snow, delta)
		figure.step(delta, clip, rows[r + 7], at.distance_to(eye) < CLOSE[quality], false)
	voices = Vector4(talk.x / talk.w, talk.y / talk.w + 1.5, talk.z / talk.w, talk.w) if talk.w > 0.0 else Vector4.ZERO
	for id: int in _figures.keys():
		if not seen.has(id):
			_leaving.append(_figures[id])
			_figures.erase(id)
	for figure in _leaving.duplicate():
		figure.step(delta, 0, 1.0, false, true)
		if figure.gone():
			_leaving.erase(figure)
			figure.queue_free()
	if _models.size() > SPARE + _figures.size(): _forget()

func _forget() -> void:
	var worn := {}
	for f: ResidentFigure in _figures.values() + _leaving: worn[f.get_meta("model")] = true
	for i: int in _models.keys():
		if not worn.has(i):
			_models.erase(i)
			return

## Two residents talking close by. Each line shows once and never over an answer.
var _caught := []
func overhear(varld: Node, hud: Node) -> void:
	var now: Array = varld.overheard()
	if now == _caught or now.is_empty(): return
	if hud.pratare[2] > 0.0 and not hud.pratare[1] == _passing: return
	_caught = now
	_passing = Text.t("chat_%d_%d" % [now[1], now[2]])
	hud.pratare = [now[0], _passing, 5.5]
var _passing := ""

## The resident last spoken to, when they remember an earlier day.
func again(h: Dictionary, hud: Node) -> String:
	if h.who != _last.get("id", -1): return ""
	var line := Text.t("folk_again_deals", [h.deals]) if h.deals >= 5 else Text.t("folk_again_day") if h.days == 1 else Text.t("folk_again_days", [h.days]) if h.days < 30 else Text.t("folk_again_long")
	if _last.bench.is_empty(): hud.tal(_last.name, line)
	return line

## Ask once for what they are doing, then for their trade, then for home.
var _heard := {}
var _last := {}
func greet(who: Dictionary, hud: Node) -> String:
	if who.is_empty(): return ""
	_last = who
	if who.trade == "school" and who.age < 15:
		who.trade = "pupil"
		if who.doing == "work": who.doing = "learn"
		if who.plan == "work": who.plan = "learn"
	var n: int = _heard.get(who.id, 0)
	_heard[who.id] = n + 1
	var line := ""
	match n % 3:
		0: line = Text.t("folk_rain" if who.rain and who.doing in ["rest", "walk"] else "folk_%s" % (("to_" + who.plan) if who.doing == "walk" else who.doing))
		1:
			if who.trade != "": line = Text.t("folk_trade_" + who.trade)
			else: line = Text.t("folk_child" if who.age < 15 else "folk_elder" if who.age >= 70 else "folk_idle")
		2:
			if who.family.is_empty(): line = Text.t("folk_alone")
			else: line = Text.t("folk_home_%d" % (int(who.id >> 16) % 3), [who.family[int(who.id >> 16) % who.family.size()]])
	hud.tal(who.name, line)
	return line

func places() -> PackedVector3Array:
	var at := PackedVector3Array()
	for figure: ResidentFigure in _figures.values(): at.append(figure.position)
	return at

func count() -> int:
	return _figures.size()
