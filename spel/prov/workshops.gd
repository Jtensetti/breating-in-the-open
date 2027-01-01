extends Node3D
## Check the pieces in isolation and again inside the production batches.
const Wards := preload("res://skript/wards.gd")
var wards := Wards.new()
var checks := 0
var failures := 0
var trades := {}
var fronts := {}
var signs := 0

func check(ok: bool, why: String) -> void:
	checks += 1
	if not ok:
		if failures < 8: push_error(why)
		failures += 1

func _piece(batch: Wards.Batch, max_triangles: int, label: String) -> void:
	check(batch.index.size() > 0 and batch.index.size() <= 3*max_triangles, label + " triangle count")
	var valid := true
	for i in batch.points.size():
		if not batch.points[i].is_finite() or not batch.normals[i].is_normalized():
			valid = false
			break
	check(valid, label + " invalid position or normal")

func _front(lot: Array) -> void:
	wards._prepare(lot)
	wards._gable()
	var b := wards._b
	_piece(b,132,"Parapet")
	var high := 0.0
	for v in b.points:
		high = maxf(high,v.y-wards._h)
	check(high > 1.25, "Low or missing street crown")
	fronts[Vector2i(roundi(high*100),b.points.size())] = true

func _trade(lot: Array) -> void:
	wards._prepare(lot)
	var origin := Vector3(wards._w-2.37,3.83,-wards._d+0.54)
	wards._workrail(origin)
	var b := wards._b
	_piece(b,600,"Trade rack")
	var clear := true
	var shape := PackedVector3Array()
	for v in b.points:
		if v.y < 2.0 or v.x < 2.45 or v.x > wards._w-0.16 or v.z > 1.4-wards._d:
			clear = false
		shape.append((v-origin).snapped(Vector3.ONE*0.001))
	check(clear,"Gear projects into a visitor's route in district %d" % int(lot[1]))
	trades[hash(shape)] = true
	wards._prepare(lot)
	wards._room()
	check(wards._b.points.has(b.points[-1]),"Missing gear in exchange")

func _wayfinding(lot: Array) -> void:
	wards._prepare(lot)
	wards._blade()
	var b := wards._b
	_piece(b,150,"Street sign")
	var hems := 0
	var clear := true
	for i in b.points.size():
		var v := b.points[i]
		if v.y < 3.65 or v.x < 2.4 or v.z < wards._d:
			clear = false
		if is_equal_approx(b.colours[i].a,0.8):
			hems += 1
			if v.z < wards._d+1.12: clear = false
	check(clear,"Sign hangs across the cart path")
	check(hems==6,"Unanchored ribbons or a rigid hem")
	# From either direction along the street, a ray at sign height
	# meets the board in front of the eaves.
	var eyes := Vector3(wards._w-0.44,wards._h-0.07,wards._d+2.243)
	wards._prepare(lot)
	wards._roof()
	for s: float in [-1.0,1.0]:
		var origin := eyes+Vector3.RIGHT*s*9.0
		var seen := false
		var roof := wards._b
		for i in range(0,roof.index.size(),3):
			var a := roof.points[roof.index[i]]
			var c := roof.points[roof.index[i+1]]
			var d := roof.points[roof.index[i+2]]
			if Geometry3D.segment_intersects_triangle(origin,eyes,a,c,d) != null:
				seen = true
				break
		check(seen,"Trade cannot be seen along the street")
	signs += 1

func _ready() -> void:
	await get_tree().create_timer(0.55).timeout
	add_child(wards)
	var atlas: Dictionary = Varldsvy.tabeller().atlas
	wards.setup(atlas)
	for lot: Array in wards._lots:
		var kind: int = lot[2]
		if kind in [1,4,6]: _front(lot)
		if kind==1: _trade(lot)
		if kind in [1,2,3,5,6]: _wayfinding(lot)
	check(trades.size()==16,"Two exchanges have the same tools")
	check(fronts.size()>=10,"The parapets lost their regional silhouettes")
	# The streets at Old Kettle, Reedle and Pearwood added lots from slot 7 up.
	var first := func(lot: Array) -> bool: return lot[2] in [1,2,3,5,6] and (int(lot[0]) & 15) < 7
	check(wards._lots.filter(first).size()==72,"Expected five public services per port and three per home")
	print("WORKSHOPS %s · %d checks · %d failures · %d local trades · %d blade signs" % [
		"DONE" if failures==0 else "FAILED", checks, failures, trades.size(), signs])
	await Ljud.stoppa()
	await get_tree().create_timer(0.4).timeout
	get_tree().quit(0 if failures==0 else 1)
