extends Node3D
## Native terrain and atlas, simulated pressure and beacon changes. No server.
const Mill := preload("res://skript/wind_sails.gd")
const Market := preload("res://skript/market_shade.gd")

# The dummy renderer returns identity for MultiMesh reads. Observe the actual
# transforms at submission and still send them through the production path.
class Survey extends Market:
	var poses := {}
	func _set_pin(i: int, pose: Transform3D) -> void:
		poses[i] = pose
		super._set_pin(i, pose)

var checks := 0
var failures := 0

func check(ok: bool, why: String) -> void:
	checks += 1
	if not ok:
		if failures < 5: push_error(why)
		failures += 1

func _mill(atlas: Dictionary) -> void:
	var mill := Mill.new()
	add_child(mill)
	mill.setup(atlas)
	var p := mill.anchor
	check(p.is_equal_approx(Vector3(-1509.3, 305, -225.7)), "Old Wick lot moved")
	if not p.is_finite(): return
	var wind := Vector2(p.x, p.z).normalized()
	var approach := p + Vector3.RIGHT * (Mill.RANGE + 1.0)
	mill.step(0.25, true, approach, wind, false)
	check(mill.rotor == null, "loaded before approaching Old Wick")
	mill.step(0.25, true, p, wind, false)
	check(mill.rotor != null and mill.vane != null, "signal mill missing")
	if not mill.rotor or not mill.vane: return
	var wheel := mill.rotor
	var frame := wheel.get_parent() as Node3D
	var radius := 0.0
	var setback := INF
	# Rotation about local Z preserves both values throughout the full sweep.
	for vertex in wheel.mesh.get_faces():
		radius = maxf(radius, Vector2(vertex.x, vertex.y).length())
		setback = minf(setback, -(wheel.position.z + vertex.z))
	var floor_gap := (wheel.position.y - radius) * mill.scale.y
	check(radius > 3.0 and floor_gap > 3.0, "mill reaches into the service approach")
	check(setback > 2.2, "moving canvas crosses the native tower cylinder")
	var axis := (mill.basis * Vector3.FORWARD).normalized()
	var drive := Vector2(axis.x, axis.z)
	var turned := wheel.rotation.z
	check(turned * wind.dot(drive) > 0.01, "radial wind failed to turn the wheel")
	mill.step(0.25, true, approach, drive.orthogonal(), false)
	check(mill.rotor == wheel and is_equal_approx(wheel.rotation.z, turned), "crosswind or boundary reset")
	mill.step(0.25, true, p, Vector2.ZERO, false)
	check(is_equal_approx(wheel.rotation.z, turned) and is_zero_approx(mill.vane.rotation.x), "calm drive")
	mill.step(0.25, true, p, -wind, false)
	check(absf(wheel.rotation.z) < 0.0001, "opposite pressure failed to reverse rotation")
	mill.step(1.0, true, p, wind, true)
	var fork := mill.vane.rotation.x
	mill.step(1.0, true, p, -wind, true)
	check(absf(wheel.rotation.z) < 0.0001 and fork * mill.vane.rotation.x < 0, "reduced motion lost bearing")
	mill.step(0.1, true, p + Vector3.UP * (Mill.RELEASE + 1.0), wind, false)
	check(not frame.visible and frame.is_queued_for_deletion() and not mill.rotor, "tower leaked beyond range")
	mill.step(0.1, true, p, wind, false)
	check(mill.rotor != null and mill.rotor != wheel, "tower failed to reload")
	mill.step(0.1, false, p, wind, false)
	check(not mill.rotor and not mill.vane, "mill leaked after leaving the world")
	print("Old Wick minimum rotor clearance %.3f m" % floor_gap)

func _sheet(parent: Node3D, open_lane: bool) -> void:
	var sheet := parent.get_node("Canvas") as MeshInstance3D
	var points := sheet.mesh.get_faces()
	var low := INF
	var gap := INF
	for v in points:
		low = minf(low, v.y)
		if v.z < 7.99: gap = minf(gap, absf(v.x))
	check(not points.is_empty() and low > 4.0, "canopy below mounted headroom")
	if open_lane:
		check(gap >= 2.79 and gap < 3.0, "Seven Tents lost the open centre lane")
	print("%s minimum canopy height %.3f m" % [parent.name, low])

func _market(atlas: Dictionary, world: Varldsvy) -> void:
	var market := Survey.new()
	add_child(market)
	market.setup(atlas)
	var p := market.tents
	check(p == Vector3(3293,27,146) and market.awning == Vector3(2256,12,-249), "Salt Hoof endpoints moved")
	if not p.is_finite() or not market.awning.is_finite(): return
	var wind := Vector2(p.x, p.z).normalized()
	var approach := p + Vector3.RIGHT * (Market.RANGE + 1.0)
	market.step(0.1, true, approach, wind, false)
	check(not market.site, "market loaded too early")
	market.step(0.1, true, p, wind, false)
	var square := market.site
	check(square != null and market.poses.size() == 7, "missing ferry colours")
	if not square or market.poses.size() != 7: return
	_sheet(square, true)
	for x in [-10, 10]:
		for z in [-8, 0, 8]:
			var foot := square.transform * Vector3(x, 0, z)
			check(is_equal_approx(foot.y, world.hojd(foot.x, foot.z)), "stall off the native market terrace")
	var opening := market.poses.duplicate()
	market.step(0.1, true, approach, -wind, false)
	check(square == market.site, "market rebuilt in the release margin")
	var direction := Vector3(wind.x, 0, wind.y)
	for i in 7:
		var first: Transform3D = opening[i]
		var last: Transform3D = market.poses[i]
		check(first.origin == last.origin, "flag pulled free")
		check(direction.dot(square.basis * first.basis.y) < -0.3 and
				direction.dot(square.basis * last.basis.y) > 0.3, "pennant did not reverse in world space")
	market.step(0.1, true, p, wind, true)
	var still := market.poses.duplicate()
	market.step(1.0, true, p, -wind, true)
	check(still == market.poses and still[0].basis == Basis.IDENTITY, "reduced motion still moves the pennants")
	market.step(0.1, true, p + Vector3.UP * (Market.RELEASE + 1.0), wind, false)
	check(not square.visible and square.is_queued_for_deletion() and not market.site, "market leaked beyond range")
	market.step(0.1, true, p, wind, false)
	check(market.site != square and market.pennants.multimesh.instance_count == 7, "stale colours after return")
	p = market.awning
	market.step(0.1, true, p, wind, true)
	var shelter := market.site
	check(shelter != null and market.repair != null and not market.repair.visible, "premature repair")
	if not shelter or not market.repair: return
	var foot := shelter.transform * Vector3(0, 0, 12)
	check(is_equal_approx(foot.y, world.hojd(foot.x, foot.z)), "awning mast off the native stall")
	_sheet(shelter, false)
	var beacons := [19.0]
	market.step(0.01, true, p, wind, true, beacons.has(float(Market.JOB)))
	check(shelter == market.site and market.repair.visible, "stationary visitor missed Merle's repair")
	_sheet(market.repair, false)
	market.step(0.1, false, p, wind, true)
	check(not shelter.visible and not market.repair and not market.pennants, "shelter survived disconnect")
	market.step(0.1, true, p, wind, true)
	check(not market.repair.visible, "a different world inherited the spare pole")

func _ready() -> void:
	await get_tree().create_timer(0.55).timeout
	var world := Varldsvy.new()
	add_child(world)
	var atlas: Dictionary = Varldsvy.tabeller().atlas
	_mill(atlas)
	_market(atlas, world)
	print("CLOTHWORKS %s · %d checks · %d failures" % ["DONE" if failures == 0 else "FAILED", checks, failures])
	await Ljud.stoppa()
	await get_tree().create_timer(0.4).timeout
	get_tree().quit(0 if failures == 0 else 1)
