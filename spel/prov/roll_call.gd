extends Node
## Isolated geometry test with the real lantern controller and a synthetic host.
const Cloth := preload("res://skript/roll_call.gd")
const Lanterns := preload("res://skript/fyrar.gd")
const RAIL := Vector3(106, 330, 297)
var checks := 0
var failures := 0

class Visitor extends Node3D:
	var inne := true
	var menyer := self
	var varld := self
	var varldmer := {}
	func arbeten() -> Array:
		return [{"nr":37.0, "pos":[3069, 0, 1488], "mal":[{"pos":[106, 330, 297]}]}]
	func tid() -> float: return 1798539927.10
	func vind_vid(_at: Vector3) -> Vector2: return Vector2(0, -1)
	func hojd(_x: float, _z: float) -> float: return 0.

func check(ok: bool, why: String) -> void:
	checks += 1
	if ok: return
	if failures < 5: push_error(why)
	failures += 1

func _ready() -> void:
	# Let the autoloads initialise audio before stopping the test scene.
	await get_tree().create_timer(0.55).timeout
	var lamps := Lanterns.new()
	var guest := Visitor.new()
	add_child(guest)
	add_child(lamps)
	var at := RAIL + Vector3.BACK
	guest.varldmer = {"fyrar":[35.0]}
	lamps.steg(guest, at)
	check(lamps.cloth == null, "unrelated lamp hung the cloth")
	guest.varldmer = {"fyrar":[37.0]}
	lamps.steg(guest, at)
	check(lamps.cloth != null, "standing visitor missed a change of beacon")
	if lamps.cloth:
		var fabric := lamps.cloth
		check(fabric.position == RAIL, "cloth followed the clerk")
		check(fabric.multimesh.instance_count == 29, "one strip for each passenger")
		var mesh := fabric.multimesh.mesh
		var faces := mesh.get_faces()
		check(faces.size() == 36, "unexpected cloth geometry")
		for i in 29:
			var still := Cloth.pose(i, 0, Vector2.ZERO, true)
			check(still == Cloth.pose(i, 2.73, Vector2.DOWN, true), "reduced motion changed a strip")
			if i in [0, 13, 14, 27, 28]:
				check(still != Cloth.pose(i, 0, Vector2.UP, false), "wind has no effect")
			for wind in [Vector2.ZERO, Vector2.UP * 5, Vector2.DOWN * 5]:
				var pose := Cloth.pose(i, 2.73, wind, false)
				check(pose.origin == still.origin, "detached pin")
				for vertex in faces:
					var v := pose * vertex
					check(fabric.multimesh.custom_aabb.has_point(v), "clipping bounds")
					check(absf(v.z) < 0.18 and absf(v.x) < 1.77 and v.y > 0., "outside physical rail")
					if i < 28:
						check(v.y > 0.555 and absf(v.x) > 0.122 and absf(v.x) < 1.478, "crosses bar or post")
					elif v.y < 0.828:
						check(v.z > 0.122, "last strip buried in centre post %s" % v)
			var count := 0
			var prev := false
			for step in 1120:
				var t := 1798539927.1 + step * 0.04
				var lit := Cloth.glint(i, t) > 0.5
				if lit and not prev: count += 1
				prev = lit
			check(count == (1 if i == 28 else 2), "unexpected number of glints on strip %d" % i)
		lamps.steg(guest, at)
		check(lamps.cloth == fabric, "mesh rebuilt while standing still")
		lamps.steg(guest, at + Vector3.LEFT * 43)
		lamps.steg(guest, at + Vector3.LEFT * 41)
		check(lamps.cloth == fabric, "mesh rebuilt at the visibility boundary")
		lamps.steg(guest, at + Vector3.LEFT * 50)
		check(lamps.cloth == null, "cloth remained loaded away from the gate")
		lamps.steg(guest, at)
		check(lamps.cloth != null, "cloth missing on return")
		lamps.rensa()
		check(lamps.cloth == null and lamps.rail == Vector3.INF, "cloth leaked on disconnect")
		guest.varldmer = {}
		lamps.steg(guest, at)
		check(lamps.cloth == null, "another world inherited the cloth")
	print("ROLL CALL %s · %d checks · %d failures" % ["DONE" if failures == 0 else "FAILED", checks, failures])
	await Ljud.stoppa()
	await get_tree().create_timer(0.4).timeout
	get_tree().quit(0 if failures == 0 else 1)
