extends Node3D
## One hammer blow in each kind of room, measured on the bus the player hears.
## With `save=DIR` every take is also written as a WAV file to listen to.

const TAKE := 1.4
var ear := AudioEffectCapture.new()
var failures := 0

func check(what: String, ok: bool) -> void:
	print(("PASS  " if ok else "FAIL  ") + what)
	if not ok: failures += 1

func _ready() -> void:
	var kam := Camera3D.new()
	add_child(kam)
	kam.make_current()
	ear.buffer_length = 4.0
	AudioServer.add_bus_effect(AudioServer.get_bus_index(&"Ljud"), ear)
	Ljud.byt_musik(-2)
	for p in Ljud.musik + [Ljud.vind, Ljud.rain]: p.volume_db = -80.0
	var tail := {}
	var pitch := {}
	for room: String in Ljud.ROOMS:
		var take := await _take(room, "work_anvil", Vector3(0, 0, -3))
		tail[room] = _power(take, 0.5, 1.3) / maxf(_power(take, 0.0, 0.3), 1e-9)
		pitch[room] = _brightness(take)
		print("%s: tail %.5f of the blow, brightness %.3f" % [room, tail[room], pitch[room]])
	check("a cave rings longer than a house, a house longer than the open", tail.cave > tail.house * 1.5 and tail.house > tail.open)
	check("a hall rings longest of the dry rooms", tail.hall > tail.cave * 0.8 and tail.hall > tail.house * 2.0)
	check("water swallows the high notes", pitch.water < pitch.open * 0.5)
	var near := _power(await _take("open", "call_fox", Vector3(0, 0, -4)), 0.0, 1.0)
	var far := _power(await _take("open", "call_fox", Vector3(0, 0, -50)), 0.0, 1.0)
	check("a fox fifty metres off is fainter than one beside you", near > far * 8.0 and far > 0.0)
	var mute := 0
	for n: String in Ljud.ljud:
		if Ljud.ljud[n].data.size() < 400: mute += 1
	check("all %d sounds are made" % Ljud.ljud.size(), mute == 0 and Ljud.ljud.size() > 110)
	Ljud.room = "open"
	Ljud.murmur(Vector3(0, 0, -5), 9.0)
	await get_tree().create_timer(3.0).timeout
	check("a busy street is heard", Ljud.crowd.playing and Ljud.crowd.volume_db > -20.0)
	Ljud.murmur(Vector3.ZERO, 0.0)
	await get_tree().create_timer(6.0).timeout
	check("an empty street falls silent", not Ljud.crowd.playing)
	print("ACOUSTICS DONE, %d failures" % failures)
	await Ljud.stoppa()
	get_tree().quit(1 if failures else 0)

func _take(room: String, sound: String, at: Vector3) -> PackedVector2Array:
	Ljud.room = room
	await get_tree().create_timer(1.6).timeout
	ear.clear_buffer()
	Ljud.spela(sound, at)
	await get_tree().create_timer(TAKE).timeout
	var take := ear.get_buffer(ear.get_frames_available())
	for a in OS.get_cmdline_user_args():
		if a.begins_with("save="): _save(take, "%s/%s-%s-%d.wav" % [a.trim_prefix("save="), sound, room, int(-at.z)])
	return take

func _power(take: PackedVector2Array, from: float, to: float) -> float:
	var hz := AudioServer.get_mix_rate()
	var sum := 0.0
	for i in range(int(from * hz), mini(int(to * hz), take.size())): sum += take[i].length_squared()
	return sum

## Size of the steps between samples against the samples. High notes step further.
func _brightness(take: PackedVector2Array) -> float:
	var steps := 0.0
	var sum := 1e-9
	for i in range(1, take.size()):
		steps += (take[i] - take[i - 1]).length_squared()
		sum += take[i].length_squared()
	return sqrt(steps / sum)

func _save(take: PackedVector2Array, path: String) -> void:
	var data := PackedByteArray()
	data.resize(take.size() * 4)
	for i in take.size():
		data.encode_s16(i * 4, int(clampf(take[i].x, -1.0, 1.0) * 32000.0))
		data.encode_s16(i * 4 + 2, int(clampf(take[i].y, -1.0, 1.0) * 32000.0))
	var w := AudioStreamWAV.new()
	w.format = AudioStreamWAV.FORMAT_16_BITS
	w.stereo = true
	w.mix_rate = int(AudioServer.get_mix_rate())
	w.data = data
	w.save_to_wav(path)
