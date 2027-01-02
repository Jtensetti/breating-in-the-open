extends Node3D
const Waterline := preload("res://skript/waterline.gd")
# The headless renderer discards MultiMesh uploads. Inspect the transforms
# submitted to the actual batches, before the dummy backend drops them.
class Survey extends Waterline:
	var poses := {}
	func _pose(batch: MultiMesh, index: int, pose: Transform3D) -> void:
		super._pose(batch, index, pose)
		if not poses.has(batch): poses[batch] = {}
		poses[batch][index] = pose

	func read(batch: MultiMesh, index: int) -> Transform3D:
		return poses[batch][index]

var scene := Survey.new()
var checks := 0
var failures := 0

func check(ok: bool, why: String) -> void:
	checks += 1
	if not ok:
		if failures < 8: push_error(why)
		failures += 1

func _ready() -> void:
	await get_tree().create_timer(0.55).timeout
	var atlas: Dictionary = Varldsvy.tabeller().atlas
	add_child(scene)
	scene.setup(atlas)
	check(scene.sites.size() == 17 and scene.get_child_count() == 0, "Streamed sites")
	for river: Array in atlas.waterlines:
		var times: PackedFloat32Array = river[2]
		var nodes: Array = river[1]
		for j in nodes.size():
			var p := Waterline.afloat(river,times[j*8])
			check(p.distance_to(nodes[j])<0.002, "Current missed a bend")
		var at: Vector3 = nodes[5]
		scene.step(0.2,true,at,false,false,times[40])
		var batch := scene._drifters
		check(batch!=null and batch.visible_instance_count>0,"A live current under the bridge")
		var prior := scene.read(batch,0)
		scene.step(0.2,true,at,true,false,times[40]+1.0)
		check(prior==scene.read(batch,0),"Still water tracers")
		scene.step(0.2,true,at,false,false,times[40]+1.0)
		check(prior!=scene.read(batch,0),"Drift resumes")
		# The leading chip encounters a narrow frozen band during a slow
		# frame. Check the real batch origin as well as the travel time.
		var barrier := Waterline.afloat(river, times[40]+1.5)
		var radius := 0.2 * barrier.distance_to(Waterline.afloat(river,times[40]+2.5))
		var frozen := func(point: Vector3) -> bool: return point.distance_to(barrier) <= radius
		scene.step(1.0,true,at,false,false,times[40]+2.0,frozen)
		var stopped := scene._travel[0]
		var caught := scene.read(batch,0)
		check(stopped > times[40]+1.0 and stopped < times[40]+1.5,"Stop upstream of ice")
		scene.step(0.25,true,at,false,false,times[40]+2.25,frozen)
		check(stopped==scene._travel[0] and caught==scene.read(batch,0),"No drift through ice")
		scene.step(0.25,true,at,false,false,times[40]+2.5,func(_point: Vector3) -> bool: return false)
		check(absf(scene._travel[0]-stopped-0.25)<0.0001 and caught!=scene.read(batch,0),"Thaw without a jump")
		scene.step(0.1,false,at,false,false)
		await get_tree().process_frame
		scene.poses.clear()
	var springs := {}
	var mouths := {}
	for s in scene.sites:
		var at := s.frame.origin
		scene.step(0.1, true, at, false, false)
		await get_tree().process_frame
		check(scene.get_child_count() <= 2 and s.root != null, "Bounded batches")
		check(absf(s.frame.basis.determinant()-1.0) < 0.001, "River frame")
		if s.kind == Waterline.BRIDGE:
			check(s.net == null and s.fruit.instance_count == 33, "Lost harvest")
			var basket: Node3D = s.root.get_child(0)
			check(basket.get_child_count() == 9 and basket.position.x > 2.0, "Wicker basket clear of the lane")
			for river: Array in atlas.waterlines:
				if river[0] != Waterline.PIP: continue
				var course: Array = river[1]
				check(s.frame.basis.x.dot(course[6]-course[5]) > 0.0, "Catch downstream")
				var float_at := s.root.to_global(scene.read(s.fruit, 0).origin)
				check(absf(float_at.y - course[5].y) < 0.1, "Apples on the water")
			scene.step(0.0,true,at,true,true)
			check(s.net != null, "First hand-in")
			var net: MultiMeshInstance3D = s.net.get_child(0)
			check(net.multimesh.instance_count == 89, "Knot count")
			for i in net.multimesh.instance_count:
				var cord := scene.read(net.multimesh, i)
				check(cord.is_finite() and cord.basis.determinant() > 0.0 and cord.origin.x > s.width-0.01, "Clear passage")
			for i in 11:
				var p := scene.read(s.fruit, i*3).origin
				check(p.x > s.width and p.x < s.width+0.8 and absf(p.z) < 1.5, "Caught windfall")
			scene.step(0.0,true,at,true,false)
			check(s.net == null, "Unmarked save")
		else:
			if s.kind == Waterline.SPRING: springs[s.ward] = true
			else: mouths[s.ward] = true
			check(s.flecks.instance_count == 24, "Mineral foam")
			var before := scene.read(s.flecks, 1)
			scene.step(0.25,true,at,true,true)
			check(before == scene.read(s.flecks, 1), "Reduced motion")
			scene.step(0.25,true,at,false,true)
			check(before != scene.read(s.flecks, 1), "Movement")
			if s.ward == Waterline.PIP and s.kind == Waterline.COVE:
				check(s.fruit != null and s.fruit.instance_count == 33, "Another witness can follow the fruit")
		scene.step(0.1,true,at+Vector3.UP*94.0,true,true)
		check(s.root != null, "Keep near the boundary")
		scene.step(0.1,true,at+Vector3.UP*114.0,true,true)
		check(s.root == null, "Release distant sites")
		scene.poses.clear()
	check(springs.size() == 8 and springs == mouths, "Every river has two ends")
	scene.step(0.1,true,scene.sites[0].frame.origin,false,false)
	scene.step(0.1,false,scene.sites[0].frame.origin,false,false)
	await get_tree().process_frame
	check(scene.get_child_count() == 0, "Clear on entry")
	# A turning wind may bend the ripples, but never fling the whole surface.
	var air := preload("res://skript/atmosphere.gd").new()
	air.setup(Environment.new(), ShaderMaterial.new())
	for i in 60: air.blow(Vector2(6,0), 3600.0+i/60.0)
	var way: Vector2 = air.blown
	check(way.x > 1.2, "Wind pushes the water")
	air.blow(Vector2(-6,3), 3601.0)
	check(air.blown.distance_to(way) < 0.05, "The water jumped when the wind turned")
	air.free()
	print("WATERLINE DONE %d checks, %d failures" % [checks,failures])
	await Ljud.stoppa()
	await get_tree().create_timer(0.4).timeout
	get_tree().quit(1 if failures else 0)
