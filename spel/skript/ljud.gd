extends Node
## Spelar ljuden och musiken som klient/src/ljud.rs räknar fram.
const HZ := 32000
const STYRKA := {"steg": -14.0, "svep": -9.0, "klick": -10.0, "skott": -4.0, "dov": -5.0, "tal": -6.0, "vinge": -5.0, "tung": 2.0, "ring": 4.0, "fall": 4.0, "blixt": 2.0, "kross": 2.0}
var ljud := {}
var rymd: Array[AudioStreamPlayer3D] = []
var platta: Array[AudioStreamPlayer] = []
var nasta := 0
var vind: AudioStreamPlayer
var musik: Array[AudioStreamPlayer] = []
var onskad := -1
var spelar := -1            # numret på stycket som hörs
var styckena := {}
var verk := Ljudverk.new()
var gors := {}
var strid_kvar := 0.0
var stoppar := false
var spelade := {}           # för provet: vad som faktiskt låtit

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for b in ["Musik", "Ljud"]:
		AudioServer.add_bus()
		AudioServer.set_bus_name(AudioServer.bus_count - 1, b)
	AudioServer.add_bus_effect(0, AudioEffectHardLimiter.new())
	for n in Ljudverk.namn(): ljud[n] = _vag(Ljudverk.ljud(n), false, false)
	for i in 28:
		var p := AudioStreamPlayer3D.new()
		p.bus = &"Ljud"; p.unit_size = 9.0; p.max_distance = 110.0; p.attenuation_filter_cutoff_hz = 9000.0
		add_child(p); rymd.append(p)
	for i in 6:
		var p := AudioStreamPlayer.new(); p.bus = &"Ljud"; add_child(p); platta.append(p)
	for i in 2:
		var p := AudioStreamPlayer.new(); p.bus = &"Musik"; p.volume_db = -60.0; add_child(p); musik.append(p)
	vind = AudioStreamPlayer.new(); vind.bus = &"Ljud"; vind.volume_db = -60.0
	vind.stream = _vag(Ljudverk.vind(), false, true); add_child(vind); vind.play()
	Val.andrat.connect(_val); _val()
	byt_musik(10)
# Släpp även ändlösa slingor medan ljudtråden fortfarande kan mixa klart.
func stoppa() -> void:
	stoppar = true
	set_process(false)
	for p in platta + musik + [vind]:
		p.stop()
		p.stream = null
	for p in rymd:
		p.stop()
		p.stream = null
	await get_tree().create_timer(0.10, true, false, true).timeout

func _vag(d: PackedByteArray, stereo: bool, slinga: bool) -> AudioStreamWAV:
	var w := AudioStreamWAV.new()
	w.format = AudioStreamWAV.FORMAT_16_BITS; w.mix_rate = HZ; w.stereo = stereo; w.data = d
	if slinga: w.loop_mode = AudioStreamWAV.LOOP_FORWARD; w.loop_end = d.size() / (4 if stereo else 2)
	return w
func _val() -> void:
	for p in [["Ljud", "volym"], ["Musik", "musik"]]:
		var i := AudioServer.get_bus_index(p[0]); var v := float(Val.v[p[1]])
		AudioServer.set_bus_mute(i, v <= 0.0)
		if v > 0.0: AudioServer.set_bus_volume_linear(i, v)
func spela(namn: String, pos = null, styrka := 1.0) -> void:
	if stoppar or not ljud.has(namn): return
	spelade[namn] = int(spelade.get(namn, 0)) + 1
	var db := float(STYRKA.get(namn, -14.0 if namn.begins_with("step_") else 0.0)) + linear_to_db(maxf(styrka, 0.05)) - 4.0
	var p = null
	if pos == null:
		for q in platta: if not q.playing: p = q; break
		if p == null: p = platta[0]
	else:
		var k := get_viewport().get_camera_3d()
		if k and k.global_position.distance_to(pos) > 105.0: return
		for i in rymd.size():
			var q := rymd[(nasta + i) % rymd.size()]
			if not q.playing: p = q; nasta += i + 1; break
		if p == null: p = rymd[nasta % rymd.size()]; nasta += 1
		p.position = pos
	p.stream = ljud[namn]; p.volume_db = db; p.pitch_scale = randf_range(0.93, 1.07) if pos != null else 1.0
	p.play()
func klick() -> void: spela("klick")

## Vad passar just nu? Strid hörs direkt, resten får ta sin tid.
func stamning(d: Dictionary) -> void:
	if stoppar: return
	var dt := get_process_delta_time()
	strid_kvar = 6.0 if d.strid else maxf(strid_kvar - dt, 0.0)
	var n := 4
	if d.mall >= 4: n = 8 if strid_kvar > 0.0 else 9
	elif strid_kvar > 0.0: n = 7
	elif d.mall >= 0: n = 9
	elif d.under: n = 6
	elif d.himmel: n = 5
	elif d.region >= 0: n = d.region
	byt_musik(n)
	var fart: float = d.fart
	var luft: bool = d.lage in [1, 2]
	var mal := clampf(0.05 + absf(d.andning) * 0.05 + (0.1 if d.himmel else 0.0) + (clampf(fart / 26.0, 0.0, 0.6) if luft else 0.0) - (0.05 if d.mall >= 0 else 0.0), 0.005, 0.75)
	vind.volume_db = lerpf(vind.volume_db, linear_to_db(mal), 1.0 - exp(-dt * 2.0))
	vind.pitch_scale = lerpf(vind.pitch_scale, 0.85 + clampf(fart / 40.0, 0.0, 0.6) if luft else 0.85, 1.0 - exp(-dt * 2.0))
func byt_musik(n: int) -> void:
	onskad = n
	if n == spelar: return
	if not styckena.has(n):
		gors[n] = true
		return
	spelar = n
	musik.reverse()
	musik[0].stream = styckena[n]
	musik[0].volume_db = -40.0
	musik[0].play()
	var snabb := 0.8 if n in [7, 8] else 3.5
	var tw := create_tween().set_parallel(true)
	tw.tween_property(musik[0], "volume_db", -9.0, snabb)
	tw.tween_property(musik[1], "volume_db", -60.0, snabb * 1.3)
func _process(_dt: float) -> void:
	for n: int in gors.keys():
		var d := verk.musik(n)
		if d.is_empty(): continue
		gors.erase(n)
		styckena[n] = _vag(d, true, true)
		if onskad == n: byt_musik(n)
