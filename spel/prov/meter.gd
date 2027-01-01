extends Node
## What a journey costs: real frames, draw calls, memory and ground that came late.
## Add meter=1 to any pilot. A leg ends at mark() and the last one when the game closes.
## A larger number also ends a leg after that many seconds, for pilots without marks.
const PEAKS := {draws = Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME, triangles = Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME,
	video_mb = Performance.RENDER_VIDEO_MEM_USED, memory_mb = Performance.MEMORY_STATIC, nodes = Performance.OBJECT_NODE_COUNT}
var frames: Array[float] = []
var peak := {}
var before := 0
# Start of the present wait for ground, missing then coarse, and the longest so far.
var since := [0, 0]
var waited := [0, 0]
var nearest := [INF, INF]
# When the loading screen came up, when the world answered and when all ground stood.
var loading := 0
var joined := 0
var loaded := false
@onready var game: Node = get_parent().spel
@onready var span := int(get_parent().val.meter)
var legs := 1
var leg_ms := 0

func _ready() -> void:
	if DisplayServer.get_name() != "headless": RenderingServer.frame_post_draw.connect(_frame)
	tree_exiting.connect(mark.bind("the rest"))
	_clear()

func _clear() -> void:
	frames.clear(); before = 0; since = [0, 0]; waited = [0, 0]; nearest = [INF, INF]
	peak = {people = 0, creatures = 0, tiles = 0}
	for k in PEAKS: peak[k] = 0.0

func _frame() -> void:
	var now := Time.get_ticks_usec()
	if before: frames.append((now - before) / 1000.0)
	before = now

func _process(_dt: float) -> void:
	if loading == 0 and game.menyer.skarm == "laddar": loading = Time.get_ticks_msec()
	if not game.inne: before = 0; return
	if joined == 0: joined = Time.get_ticks_msec()
	RenderingServer.render_loop_enabled = true
	if leg_ms == 0: leg_ms = Time.get_ticks_msec()
	if span > 1 and Time.get_ticks_msec() - leg_ms > span * 1000: mark("leg %d" % legs)
	for k in PEAKS: peak[k] = maxf(peak[k], Performance.get_monitor(PEAKS[k]))
	var net: Dictionary = game.varld.natlage()
	peak.people = maxi(peak.people, game.residents.count()); peak.creatures = maxi(peak.creatures, net.synliga); peak.tiles = maxi(peak.tiles, net.terrain_tiles)
	var now := Time.get_ticks_msec()
	if not loaded and net.terrain_tiles > 0 and net.missing_at < 0.0 and net.coarse_at < 0.0:
		loaded = true
		print("METER loaded · the world answered after %d ms · all ground stood %d ms later" % [joined - loading if loading else 0, now - joined])
	for i in 2:
		var at: float = net[["missing_at", "coarse_at"][i]]
		if at < 0.0: since[i] = 0; continue
		if since[i] == 0: since[i] = now
		waited[i] = maxi(waited[i], now - since[i]); nearest[i] = minf(nearest[i], at)

func mark(leg: String) -> void:
	frames.sort()
	var n := frames.size()
	var line := "METER %s" % leg
	if n: line += " · %d frames · median %.1f ms · p95 %.1f ms · p99 %.1f ms · worst %.0f ms · %d over 50 ms" % [n, frames[n / 2], frames[int(n * 0.95)], frames[int(n * 0.99)], frames[-1], frames.filter(func(f): return f > 50.0).size()]
	line += " · %d draws · %.2f M triangles · %d MB video · %d MB engine · %d nodes" % [peak.draws, peak.triangles / 1e6, peak.video_mb / 1048576.0, peak.memory_mb / 1048576.0, peak.nodes]
	line += " · %d people · %d creatures · %d tiles" % [peak.people, peak.creatures, peak.tiles]
	for i in 2:
		line += " · %s ground " % ["missing", "coarse"][i] + ("none" if waited[i] == 0 and nearest[i] == INF else "%.0f m away, %d ms at most" % [nearest[i], waited[i]])
	print(line)
	legs += 1; leg_ms = 0
	_clear()
