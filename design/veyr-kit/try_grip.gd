extends SceneTree
## Exercise two imported PackedScenes and a failed transfer to an occupied hand.
const Grip := preload("res://attachment.gd")
const Pose := preload("res://people/pose.gd")
var failures := 0


func _initialize() -> void:
	call_deferred("_run")


func test(ok: bool, action: String) -> void:
	if not ok:
		push_error(action)
		failures += 1


func _run() -> void:
	var traveler := load("res://people/Traveler.glb") as PackedScene
	var lamp := load("res://props/RedLantern.glb") as PackedScene
	if not traveler or not lamp:
		push_error("Import the project before running try_grip.gd")
		quit(1)
		return
	var scene := Node3D.new()
	root.add_child(scene)
	var a := traveler.instantiate() as Node3D
	var b := traveler.instantiate() as Node3D
	var lantern := lamp.instantiate() as Node3D
	scene.add_child(a)
	scene.add_child(b)
	scene.add_child(lantern)
	b.position = Vector3(1.0, 0.1, 0.3)
	b.rotate_y(PI * 0.6)
	var first := a.find_child("GripR", true, false) as Node3D
	var second := b.find_child("GripR", true, false) as Node3D
	var occupied := b.find_child("GripL", true, false) as Node3D
	var handle := lantern.find_child("Grip", true, false) as Node3D
	test(Grip.connect_visual(lantern, handle, first), "take")
	Pose.pose(a, 0.73)
	test(handle.global_transform.is_equal_approx(first.global_transform), "follow")
	test(not Grip.connect_visual(lantern, handle, occupied), "occupied")
	test(lantern.get_parent() == first, "rejected transfer must keep original parent")
	test(Grip.connect_visual(lantern, handle, second), "transfer")
	test(handle.global_transform.is_equal_approx(second.global_transform), "second grip")
	var before := lantern.global_transform
	test(Grip.release_visual(lantern, scene), "release")
	test(lantern.global_transform.is_equal_approx(before), "preserve release transform")
	print("Grip test · %d errors" % failures)
	scene.free()
	quit(1 if failures else 0)
