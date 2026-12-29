extends Node
## Measure the real Leth assemblies without a connection, player or save.
const District := preload("res://skript/sodra.gd")
const SQUARE := Vector3(400, 11, 400)
const EPS := 0.0002

class Survey extends District:
	var parts := {}
	# The city's level apron in karna/src/varld.rs. No native world needed.
	func _mark(p: Vector2) -> Vector3: return Vector3(p.x, 11, p.y)
	func _rekvisita(_name: String, _p: Vector3, _yaw: float, _hanging: bool) -> void: pass
	# Headless MultiMeshes return identity on readback. Inspect the submissions.
	func _ut(distance: float) -> void:
		parts[str(_plats.name)] = _hog.duplicate(true)
		super._ut(distance)

var district := Survey.new()
var checks := 0
var failed := 0

func check(ok: bool, why: String) -> void:
	checks += 1
	if not ok:
		failed += 1
		if failed <= 8: push_error(why)

func payload_bounds(node: Node3D) -> AABB:
	var parts: Dictionary = district.parts[str(node.name)]
	var bounds := AABB()
	for key: String in parts:
		var mesh: Mesh = district._former[key.get_slice(":", 0)]
		for transform: Transform3D in parts[key][0]:
			bounds = bounds.merge(transform * mesh.get_aabb())
	return bounds

func check_sling(rig: District.Hoist) -> void:
	var pieces: Dictionary = district.parts[str(rig.load_root.name)]
	var joints := 0
	for rod: Transform3D in pieces["rund:0"][0]:
		if (rod * (Vector3.UP * 0.5)).length() < EPS: joints += 1
	check(joints == (3 if rig.water else 4), "Every sling must reach the hoist line")
	if rig.water: return
	var boxes: Array = pieces["lada:0"][0]
	# Inspect the actual boxes by size so draw order can change.
	var bands: Array[AABB] = []
	var slats: Array[AABB] = []
	var boxes_unit := AABB(Vector3.ONE * -0.5, Vector3.ONE)
	for box: Transform3D in boxes:
		var bounds := box * boxes_unit
		if is_equal_approx(bounds.size.z, 0.07): bands.append(bounds)
		if is_equal_approx(bounds.size.z, 0.28): slats.append(bounds)
	check(bands.size() == 6 and slats.size() == 5, "Three strapped bales and five slats")
	for band in bands:
		var supports := 0
		for other: AABB in slats + bands:
			if absf(other.end.y - band.position.y) > EPS: continue
			if other.end.x <= band.position.x or other.position.x >= band.end.x: continue
			if other.end.z <= band.position.z or other.position.z >= band.end.z: continue
			supports += 1
		check(supports == (2 if band.get_center().y > -District.SLING_HEIGHT + 0.5 else 1), "Each strap bears on wood or on both lower bales")

func check_drive(rig: District.Hoist) -> void:
	var barrel := rig.wheel - rig.frame.x * 0.53
	var head := rig.anchor - rig.frame.z * District.DRUM_RADIUS
	var feed := 0
	var drums := 0
	for rod: Transform3D in district.parts.Leth["rund:0"][0]:
		var radius := rod.basis.x.length()
		if absf(radius - 0.42) < EPS and minf(rod.origin.distance_to(barrel), rod.origin.distance_to(head)) < EPS:
			drums += 1
		if absf(radius - 0.04) > EPS or rod.basis.y.length() < 10: continue
		var start := rod * (Vector3.DOWN * 0.5)
		var finish := rod * (Vector3.UP * 0.5)
		if start.distance_to(barrel) > 1: continue
		feed += 1
		for offset: Vector3 in [start - barrel, finish - head]:
			check(absf(offset.length() - District.DRUM_RADIUS) < EPS, "Feed touches the drum")
			check(absf(offset.dot(rod.basis.y.normalized())) < EPS, "Line leaves the drum on a tangent")
	check(drums == 2 and feed == 1, "One continuous feed between two drums")

func sweep(rig: District.Hoist) -> void:
	check_sling(rig)
	check_drive(rig)
	var limits := payload_bounds(rig.load_root)
	var line: Transform3D = district.parts[str(rig.line.name)]["rund:0"][0][0]
	var start := 1798502400.0
	var low := INF
	var high := -INF
	var previous := 0.0
	var angle := Vector3.ZERO
	var clearance := INF
	var max_speed := 0.0
	var slip := 0.0
	var contact_error := 0.0
	var repeat := Transform3D.IDENTITY
	for frame in 1081:
		district._quay_tick(SQUARE, start + frame / 30.0, false)
		var root := rig.load_root.transform
		var cord := rig.line.transform * line
		var axle := rig.spokes.basis.z
		if frame == 0: repeat = root
		else:
			var change := root.origin.y - previous
			max_speed = maxf(max_speed, absf(change) * 30)
			slip = maxf(slip, absf(change + angle.signed_angle_to(axle, rig.frame.x) * District.DRUM_RADIUS))
		angle = axle
		previous = root.origin.y
		contact_error = maxf(contact_error, (cord * (Vector3.DOWN * 0.5)).distance_to(rig.anchor))
		contact_error = maxf(contact_error, (cord * (Vector3.UP * 0.5)).distance_to(root.origin))
		low = minf(low, previous)
		high = maxf(high, previous)
		clearance = minf(clearance, (root * limits).position.y - SQUARE.y)
	check(contact_error < EPS, "Both ends of the rope stay attached")
	check(slip < EPS, "Drum winds the length hauled")
	check(clearance >= 6.0, "Room below the complete load")
	check(max_speed <= 0.61, "No jump through the shift change")
	check(absf(high - low - (2.4 if rig.water else 4.0)) < EPS, "Full travel")
	check(repeat.is_equal_approx(rig.load_root.transform), "Return to the same phase")
	check(Vector2(rig.anchor.x, rig.anchor.z).distance_to(Vector2(400, 424)) > 10, "Clear of southern lift")
	print("%s clearance %.3f m, peak %.3f m/s, rope error %.6f m, slip %.6f m" % [rig.load_root.name, clearance, max_speed, contact_error, slip])

func _ready() -> void:
	add_child(district)
	district._s.seed = 570950
	district._tyg_mat = district._material(District.TYG)
	district._yta_mat = district._material(District.YTA)
	district._gor_former()
	district._leth()
	check(district._hoists.size() == 2, "Two shifts")
	check(district._hoists[0].water != district._hoists[1].water, "Two different loads")
	check(not blocked(SQUARE + Vector3.UP * 1.65, SQUARE + Vector3.UP * 12).is_empty(), "Control ray meets the public balance")
	var children := district.get_child_count()
	var batches := 0
	for rig in district._hoists:
		for node: Node3D in [rig.line, rig.spokes, rig.load_root]:
			batches += node.get_child_count()
		sweep(rig)
		view(rig)
		district._quay_tick(SQUARE, 8.0, false)
		var active := rig.load_root.transform
		district._quay_tick(SQUARE + Vector3.RIGHT * 157.5, 8.0, false)
		var half := rig.load_root.position
		district.hide()
		district._quay_tick(SQUARE, 8.0, false)
		district.show()
		check(half.is_equal_approx((active.origin + rig.load_root.position) * 0.5), "Ease into the parked pose")
		district._quay_tick(SQUARE, 8.0, false)
		district._quay_tick(SQUARE, 8.0, true)
		var parked := rig.load_root.transform
		check(not parked.is_equal_approx(active), "Reduced motion parks the rig")
		district._quay_tick(SQUARE, 19.0, true)
		check(parked.is_equal_approx(rig.load_root.transform), "Hold while still")
		district._quay_tick(SQUARE, 8.0, false)
		check(active.is_equal_approx(rig.load_root.transform), "Clock restores the same load")
		district._quay_tick(SQUARE + Vector3.RIGHT * 181, 22.0, false)
		check(parked.is_equal_approx(rig.load_root.transform), "Far field parks the rig")
	check(batches == 8, "Eight moving MultiMeshes")
	check(children == district.get_child_count(), "No node churn")
	print("Leth hoists · %d checks, %d failures" % [checks, failed])
	get_tree().quit(1 if failed else 0)

# The wind shader can move canvas. These rays use only the rest pose.
func blocked(eye: Vector3, target: Vector3) -> String:
	for child in district.get_node("Leth").get_children():
		if child is MeshInstance3D and hit(child.mesh, eye, target): return "sail"
	for key: String in district.parts.Leth:
		var mesh: Mesh = district._former[key.get_slice(":", 0)]
		var box := mesh.get_aabb()
		for place: Transform3D in district.parts.Leth[key][0]:
			if (place * box).intersects_segment(eye, target) == null: continue
			var inv := place.affine_inverse()
			if hit(mesh, inv * eye, inv * target): return key
	return ""

func hit(mesh: Mesh, eye: Vector3, target: Vector3) -> bool:
	if mesh.get_aabb().intersects_segment(eye, target) == null: return false
	var points := mesh.get_faces()
	for i in range(0, points.size(), 3):
		if Geometry3D.segment_intersects_triangle(eye, target, points[i], points[i+1], points[i+2]) != null: return true
	return false

func view(rig: District.Hoist) -> void:
	for clock in [0.0, 6.0, 12.0, 18.0, 24.0, 30.0]:
		district._quay_tick(SQUARE, clock, false)
		var target := rig.load_root.position + Vector3.DOWN * (District.SLING_HEIGHT - 0.5)
		var out := Vector3(target.x - 400, 0, target.z - 400).normalized()
		for radius: float in [0, 24, 58]:
			var eye := SQUARE + out * radius + Vector3.UP * 1.65
			var obstruction := blocked(eye, target)
			check(obstruction.is_empty(), "%s behind %s at radius %.1f, time %.1f" % [rig.load_root.name, obstruction, radius, clock])
