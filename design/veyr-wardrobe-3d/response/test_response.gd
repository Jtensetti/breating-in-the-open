extends SceneTree
## Standalone synthetic rig. Run from this directory, without a project or game client.

const Response = preload("wardrobe_response.gd")
var checks := 0
var failed := 0
var rig := Skeleton3D.new()
var actor := Response.new("demo", rig)


func check(ok: bool, label: String) -> void:
	checks += 1
	if not ok:
		failed += 1
		printerr("FAIL ", label)


func _initialize() -> void:
	await process_frame
	root.add_child(rig)
	rig.name = "DemoRig"
	for i in 5:
		rig.add_bone(["head", "pennant", "fringe", "neighbour", "cape"][i])
		rig.set_bone_parent(i, [-1, 0, 1, 0, 0][i])
		var rest := Transform3D(Basis.IDENTITY, Vector3.DOWN * 0.1)
		if i == 2:
			rest.basis = Basis(Vector3.UP, PI / 2.0)
		rig.set_bone_rest(i, rest)
	rig.reset_bone_poses()
	_test_air()
	_test_ownership()
	_test_material()
	_test_contact()
	rig.free()
	if checks != 58:
		failed += 1
		printerr("Incomplete test run. Expected 58 checks.")
	print("Response checks: %d. Failures: %d" % [checks, failed])
	quit(1 if failed else 0)


func _swing() -> float:
	var basis := rig.get_bone_global_pose(2).basis
	return (rig.global_basis * basis * Vector3.DOWN).x


func _drive(air: Vector3, velocity := Vector3.ZERO, flags := 0, hz := 60, overrides := {}) -> float:
	var valid := true
	for i in hz * 2:
		valid = actor.step(1.0 / hz, air, velocity, flags, overrides) and valid
	check(valid, "accepted samples at %d Hz" % hz)
	return _swing()


func _test_air() -> void:
	var wind := Vector3.RIGHT * 2
	check(not actor.step(0.01, wind, Vector3.ZERO, 0), "needs explicit clip selection")
	check(not actor.add_chain("head", ["fringe"], Vector3.BACK, Vector3.DOWN, 30), "reject skipped parent")
	check(not actor.add_chain("head", ["lost"], Vector3.BACK, Vector3.DOWN, 30), "reject missing joint")
	check(not actor.add_chain("head", ["pennant"], Vector3.DOWN, Vector3.DOWN, 30), "reject undefined hinge")
	check(actor.add_chain("head", ["pennant", "fringe"], Vector3.BACK, Vector3.DOWN, 30), "explicit free chain")
	check(not actor.add_chain("head", ["pennant"], Vector3.BACK, Vector3.DOWN, 30), "reject duplicate owner")
	check(actor.add_chain("head", ["cape"], Vector3.BACK, Vector3.RIGHT, 45), "second, vertical hinge")
	actor.select_clips([])
	var right := _drive(wind)
	var left := _drive(-wind)
	check(right > 0.1 and left < -0.1 and absf(left + right) < 0.001, "wind reversal")
	check(rig.get_bone_pose_rotation(0).is_equal_approx(Quaternion.IDENTITY), "anchor pinned")
	check(rig.get_bone_pose_rotation(3).is_equal_approx(Quaternion.IDENTITY), "sibling untouched")
	var frozen := _drive(wind, Vector3.ZERO, Response.FRUSEN)
	check(is_equal_approx(left, frozen), "frozen holds last pose")
	var wet := _drive(wind, Vector3.ZERO, Response.BLOT)
	check(wet > 0.0 and wet < right, "wet response attenuated")
	check(absf(_drive(wind, wind)) < 0.0001, "moving carrier cancels air")
	check(_drive(wind, Vector3.ZERO, 0, 60, {"head": wind * 2}) < -0.1, "anchor velocity overrides actor")
	rig.rotation.y = PI / 2.0
	check(absf(_drive(wind)) < 0.0001, "wind parallel to hinge axis")
	rig.rotation.y = PI
	check(_drive(wind) > 0.1, "world direction survives actor rotation")
	rig.rotation.y = 0.0
	actor.reset()
	var low := _drive(wind, Vector3.ZERO, 0, 30)
	actor.reset()
	var high := _drive(wind, Vector3.ZERO, 0, 120)
	check(absf(low - high) < 0.00001, "fixed-step convergence")
	var peak := 0.0
	for i in 240:
		actor.step(1.0 / 120, wind * (100 if i % 80 < 40 else -100), Vector3.ZERO, 0)
		peak = maxf(peak, absf(_swing()))
	check(peak <= sin(deg_to_rad(30.0)) + 0.00001, "chain stays inside 30 degrees")
	check(not actor.step(0.01, Vector3.INF, wind, 0), "non-finite sample rejected")
	check(not actor.step(1.0, wind, wind, 0), "large discontinuity rejected")
	print("Tip world X for unit length. Dry %.6f, reversed %.6f, wet %.6f, peak %.6f" % [right, left, wet, peak])


func _test_ownership() -> void:
	var player := AnimationPlayer.new()
	root.add_child(player)
	var anim := Animation.new()
	var track := anim.add_track(Animation.TYPE_ROTATION_3D)
	anim.track_set_path(track, ^"DemoRig:fringe")
	anim.rotation_track_insert_key(track, 0.0, Quaternion.IDENTITY)
	anim.rotation_track_insert_key(track, 1.0, Quaternion(Vector3.RIGHT, 0.8))
	var library := AnimationLibrary.new()
	library.add_animation("baked", anim)
	player.add_animation_library("", library)
	actor.select_clips([Animation.new(), anim])
	player.play("baked")
	player.seek(0.5, true)
	var baked := rig.get_bone_pose_rotation(2)
	check(baked.angle_to(Quaternion(Vector3.RIGHT, 0.4)) < 0.001, "player actually moved keyed child")
	_drive(Vector3.RIGHT * 15 + Vector3.UP * 6)
	var lifted := (rig.get_bone_pose(4).basis * Vector3.RIGHT).y
	check(lifted > 0.6, "updraft moves separate unkeyed chain during blend")
	check(rig.get_bone_pose_rotation(2).is_equal_approx(baked), "baked child untouched")
	check(rig.get_bone_pose_rotation(1).is_equal_approx(Quaternion.IDENTITY), "baked child reserves full chain")
	actor.reset()
	check(rig.get_bone_pose_rotation(2).is_equal_approx(baked), "reset preserves baked pose")
	player.stop()
	actor.select_clips([])
	check(_drive(Vector3.RIGHT * 2) > 0.1, "live chain released after blend")
	player.free()


func _test_material() -> void:
	var shader := Shader.new()
	shader.code = FileAccess.get_file_as_string(get_script().resource_path.get_base_dir().path_join("surface_preview.gdshader"))
	check(not shader.code.is_empty(), "preview shader source found")
	var source := ShaderMaterial.new()
	source.shader = shader
	source.set_shader_parameter("veyr_surface", Vector4.ZERO)
	var coat := actor.actor_material(source)
	var other := Response.new("other", rig).actor_material(source)
	actor.set_surface_state(Response.BLOT | Response.FRUSEN | Response.STEL | (7 << 6))
	check(coat.get_shader_parameter("veyr_surface") == Vector4(1, 0, 0, 1), "wet and frozen bits")
	check(coat.get_shader_parameter("veyr_condition") == Vector2(1, 0), "stun bit independent of locomotion")
	check(other.get_shader_parameter("veyr_surface") == Vector4.ZERO, "other actor dry")
	check(source.get_shader_parameter("veyr_surface") == Vector4.ZERO, "template unchanged")
	actor.set_surface_state(Response.KYLA | Response.BRAND | Response.SKOR)
	check(coat.get_shader_parameter("veyr_surface") == Vector4(0, 1, 1, 0), "state replacement")
	check(coat.get_shader_parameter("veyr_condition") == Vector2(0, 1), "brittle bit")


func _sample(id: StringName, time: float, gap: float, velocity := Vector3.DOWN) -> Dictionary:
	return actor.contact(id, time, gap, Vector3.UP, velocity, Vector3(1, 2, 3))


func _test_contact() -> void:
	check(actor.add_pair("bell", "metal", "metal", 0.5, 0.0), "register metal pair")
	check(actor.add_pair("lining", "metal", "fabric", 0.5, 0.8), "register fabric pair")
	check(_sample("bell", 0.0, 0).is_empty(), "start in contact silently")
	_sample("bell", 0.1, 0.01)
	var hit := _sample("bell", 0.2, -0.001)
	check(hit.get("cue") == "metal_clink" and hit.get("speed_mps") == 1.0, "metal impact")
	check(hit.get("plate") == "demo" and hit.get("point") == Vector3(1, 2, 3), "source and position")
	check(_sample("bell", 0.3, 0).is_empty(), "sustained contact silent")
	_sample("bell", 0.4, 0.001)
	check(_sample("bell", 0.5, 0).is_empty(), "gap jitter silent")
	_sample("bell", 0.6, 0.01)
	check(_sample("bell", 0.7, 0, Vector3.RIGHT).is_empty(), "tangential sweep silent")
	_sample("bell", 0.8, 0.01)
	check(_sample("bell", 0.9, 0, Vector3.UP).is_empty(), "separating contact silent")
	_sample("bell", 1.0, 0.01)
	check(_sample("bell", 1.1, 0).get("cue") == "metal_clink", "rebound after separation")
	_sample("bell", 1.2, 0.01)
	check(_sample("bell", 1.1, 0).is_empty(), "ignore old samples")
	actor.reset()
	check(_sample("bell", 0.0, 0).is_empty(), "reset clears contact history")
	_sample("lining", 0.1, 0.01)
	var soft := _sample("lining", 0.2, 0)
	check(soft.get("cue") == "rustle" and soft.get("gain", 1) < hit.get("gain", 0), "padded contact attenuated")
	print("Contact gain. Metal %.3f, lining %.3f" % [hit.get("gain", 0), soft.get("gain", 0)])
