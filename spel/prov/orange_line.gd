extends Node3D
## Isolated native geography, synthetic swimmer and host. No save is opened.
const Pool := preload("res://skript/orange_line.gd")
const Lamps := preload("res://skript/fyrar.gd")
var checks := 0
var failures := 0
var splashing := false
var inne := true
var menyer := self
var varld := Varldsvy.new()
var varldmer := {}
var bank: Vector3

func shoal_disturbed() -> bool:
	return splashing

func arbeten() -> Array:
	return [{"nr":38.0, "pos":[bank.x, bank.y, bank.z]}]

func check(ok: bool, why: String) -> void:
	checks += 1
	if not ok:
		if failures < 5: push_error(why)
		failures += 1

func _ready() -> void:
	await get_tree().create_timer(0.55).timeout
	var atlas: Dictionary = Varldsvy.tabeller().atlas
	var pool := Pool.new()
	add_child(pool)
	pool.setup(atlas)
	var c := pool.centre
	check(c.y < -340 and c.distance_to(Vector3(-1338, c.y, 2152)) < 0.1, "wrong layer or grid")
	check(pool.marks.size() == 4 and pool.roots.size() == 3, "missing native anchors")
	bank = atlas.sounder
	add_child(varld)
	var lamps := Lamps.new()
	add_child(lamps)
	lamps.steg(self, bank)
	var foot := lamps.orter[0]
	check(foot.y > c.y and foot.y < -340.0, "lamp underwater or projected up to the Reach")
	check(is_equal_approx(foot.y, varld.cave_floor(foot.x, foot.z)), "lamp off the bank")
	lamps.rensa()
	pool.step(0.1, true, Vector3(c.x, 33, c.z), false, true, self)
	check(pool.reef == null and pool.line == null, "wrong layer loaded")
	pool.step(0.1, true, bank, false, false, self)
	check(pool.shoal != null and pool.reef != null and pool.line == null, "pool or premature corks")
	var bounds := pool.reef.mesh.get_aabb()
	check(bounds.end.y < -2.13 and bounds.position.y < -4.5, "reef crowds the swim lane")
	check(pool.shoal.multimesh.instance_count == Pool.COUNT, "fry missing")
	var frame := pool.shoal.multimesh.custom_aabb
	for i in Pool.COUNT:
		for j in 128:
			var tr := Pool.pose(i, j * 0.37, float(j % 3) * 0.5)
			check(tr.is_finite() and tr.basis.determinant() > 0.3, "invalid fish pose")
			check(frame.encloses(tr * pool.shoal.multimesh.mesh.get_aabb()), "fish escaped the pool")
	splashing = true
	for i in 12:
		pool.step(0.05, true, bank, false, false, self)
	check(pool._spread == 1.0, "fish never parted")
	splashing = false
	for i in 45:
		pool.step(0.05, true, bank, false, false, self)
	check(pool._spread == 0.0, "shoal did not regroup")
	var tick := pool._clock
	pool.step(0.1, true, bank, true, true, self)
	check(pool.line.visible and pool.line.get_child_count() == 4, "late repair did not arrive")
	for i in 4:
		var cork := pool.line.get_child(i) as Node3D
		check(cork.global_position.is_equal_approx(pool.marks[i]), "floating marker drift")
		check(cork.find_children("*", "MeshInstance3D", true, false).size() > 0, "empty cork")
	pool.step(30.0, true, bank, true, true, self)
	check(pool._clock == tick, "reduced motion")
	pool.step(0.05, true, bank, false, true, self)
	check(is_equal_approx(pool._clock, tick + 0.05), "motion jumped after resuming")
	pool.step(0.1, true, c + Vector3.RIGHT * 100, true, true, self)
	check(pool.reef != null, "thrashing on the boundary")
	pool.step(0.1, true, c + Vector3.RIGHT * 114, true, true, self)
	check(not pool.reef and not pool.line and not pool.shoal, "pool not retired")
	pool.step(0.1, true, c, true, false, self)
	check(pool.reef != null and not pool.line, "repair leaked across visits")
	pool.step(0.1, false, c, false, true, self)
	check(not pool.reef and not pool.line, "cave props in another room")
	print("ORANGE LINE %s · %d checks · %d failures" % ["DONE" if failures == 0 else "FAILED", checks, failures])
	await Ljud.stoppa()
	await get_tree().create_timer(0.4).timeout
	get_tree().quit(0 if failures == 0 else 1)
