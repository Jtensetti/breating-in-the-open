extends SceneTree
const Layer = preload("wardrobe_live_layer.gd")
const Clearance = preload("bone_clearance.gd")
var passed := 0
var failed := 0
var completion := 0
var metrics: Dictionary = {}
var rig: Skeleton3D
var actor: RefCounted

func check(ok: bool, label: String) -> void:
	if ok:
		passed += 1
	else:
		failed += 1
		printerr("FAIL ", label)

func _initialize() -> void:
	await process_frame
	if synthetic():
		completion += 1
	if guard_test():
		completion += 1
	# Negative control demonstrates the process result is meaningful.
	if "--negative-control" in OS.get_cmdline_user_args():
		check(false, "intentional negative control")
	check(completion == 2, "both test groups completed")
	print("LIVE_METRICS ", JSON.stringify(metrics))
	print("Live layer: %d passed, %d failed" % [passed, failed])
	quit(1 if failed else 0)

func make_rig() -> Skeleton3D:
	var s := Skeleton3D.new()
	root.add_child(s)
	for n in ["head", "free", "tip", "body", "other"]:
		s.add_bone(n)
	for i in 5:
		s.set_bone_parent(i, [-1, 0, 1, 0, 0][i])
		var pos := Vector3.DOWN * 0.1 if i in [1, 2] else Vector3.ZERO
		s.set_bone_rest(i, Transform3D(Basis.IDENTITY, pos))
	s.reset_bone_poses()
	return s

func drive(layer: RefCounted, dt: float, air: Vector3,
		velocity := Vector3.ZERO, flags := 0, strength := 1.0,
		base := Quaternion.IDENTITY, override := {}) -> bool:
	if not layer.begin_pose():
		return false
	# Equivalent contract to manually evaluating an AnimationPlayer/Tree.
	rig.set_bone_pose_rotation(1, base)
	return layer.end_pose(dt, air, velocity, flags, strength, override)

func run(seconds: float, hz: int, air: Vector3, velocity := Vector3.ZERO,
		flags := 0, strength := 1.0, base := Quaternion.IDENTITY,
		override := {}) -> bool:
	var ok := true
	for i in roundi(seconds * hz):
		ok = drive(actor, 1.0 / hz, air, velocity, flags, strength, base, override) and ok
	return ok

func synthetic() -> bool:
	rig = make_rig()
	actor = Layer.new(rig)
	check(not actor.add_chain("head", ["free", "tip"], Vector3.DOWN, 20, 2, Callable()), "missing guard fails closed")
	check(not actor.add_chain("head", ["tip"], Vector3.DOWN, 20, 2, Callable(), true), "non-contiguous chain rejected")
	check(actor.add_chain("head", ["free", "tip"], Vector3.DOWN, 20, 2, Callable(), true), "explicit calibration registered")
	check(not actor.add_chain("head", ["free"], Vector3.DOWN, 5, 2, Callable(), true), "duplicate owner rejected")
	check(not actor.end_pose(0.01, Vector3.ZERO, Vector3.ZERO, 0), "end without begin rejected")
	var base := Quaternion(Vector3.RIGHT, 0.28)
	var wind := Vector3.RIGHT * 5.0
	check(run(2, 60, wind, Vector3.ZERO, 0, 1.0, base), "dry additive on animated base")
	var dry := rig.get_bone_pose_rotation(1)
	var angle := dry.angle_to(base)
	check(angle > deg_to_rad(5.0) and angle < deg_to_rad(10.01), "positive bounded additive")
	check(rig.get_bone_pose_rotation(4).is_equal_approx(Quaternion.IDENTITY), "unowned sibling unchanged")
	check(actor.begin_pose(), "begin restores")
	check(rig.get_bone_pose_rotation(1).is_equal_approx(base), "exact previous animated base restored")
	check(not actor.begin_pose(), "duplicate begin rejected")
	check(actor.end_pose(0.0, wind, Vector3.ZERO, 0), "zero-delta recomposition")
	check(rig.get_bone_pose_rotation(1).is_equal_approx(dry), "zero-delta cannot accumulate transforms")
	for i in 180:
		check(drive(actor, 0.0, wind, Vector3.ZERO, 0, 1.0, base), "repeated zero step %d" % i)
	check(rig.get_bone_pose_rotation(1).is_equal_approx(dry), "180 recompositions no drift")
	check(run(1, 60, -wind, Vector3.ZERO, Layer.FRUSEN, 1.0, base), "frozen reverse wind accepted")
	check(rig.get_bone_pose_rotation(1).is_equal_approx(dry), "frozen offset held")
	check(run(2, 60, -wind, Vector3.ZERO, 0, 1.0, base), "thaw")
	check(rig.get_bone_pose_rotation(1).angle_to(dry) > angle * 1.8, "thaw reverses bend")
	actor.reset()
	check(run(2, 60, wind, Vector3.ZERO, Layer.BLOT, 1.0, base), "wet")
	var wet := rig.get_bone_pose_rotation(1).angle_to(base)
	check(absf(wet / angle - 0.6) < 0.015, "wet response weaker")
	actor.reset()
	check(run(2, 30, wind, Vector3.ZERO, 0, 1.0, base), "30 Hz")
	var slow := rig.get_bone_pose_rotation(1)
	actor.reset()
	check(run(2, 144, wind, Vector3.ZERO, 0, 1.0, base), "144 Hz")
	check(rig.get_bone_pose_rotation(1).is_equal_approx(slow), "fixed-step convergence")
	actor.reset()
	check(run(2, 60, wind, wind, 0, 1.0, base), "carrier cancellation")
	check(rig.get_bone_pose_rotation(1).is_equal_approx(base), "no relative flow")
	check(run(2, 60, wind, Vector3.ZERO, 0, 1.0, base, {"head":wind}), "attachment velocity")
	check(rig.get_bone_pose_rotation(1).is_equal_approx(base), "anchor velocity cancels flow")
	check(run(2, 60, Vector3.BACK * 5.0, Vector3.ZERO, 0, 1.0, base), "crosswind")
	check(rig.get_bone_pose_rotation(1).angle_to(base) > 0.05, "second bend axis")
	check(drive(actor, 0.0, wind, Vector3.ZERO, 0, 0.0, base), "distant LOD")
	check(rig.get_bone_pose_rotation(1).is_equal_approx(base), "LOD zero retains baked pose")
	check(not drive(actor, 0.3, wind, Vector3.ZERO, 0, 1.0, base), "hitch rejected")
	check(rig.get_bone_pose_rotation(1).is_equal_approx(base), "invalid step does not modify pose")
	check(not drive(actor, 0.01, Vector3.INF, Vector3.ZERO, 0, 1.0, base), "non-finite sample rejected")
	check(drive(actor, 0.0, wind, Vector3.ZERO, 0, 1.0, base), "resume after rejected input")
	check(rig.get_bone_pose_rotation(1).is_equal_approx(base), "hitch resets dynamics")
	actor.reset()
	check(rig.get_bone_pose_rotation(1).is_equal_approx(base), "reset doesn't erase animated pose")
	metrics["dry_degrees"] = rad_to_deg(angle)
	metrics["wet_degrees"] = rad_to_deg(wet)
	rig.free()
	return true

func guard_test() -> bool:
	rig = make_rig()
	var guard := Clearance.new(rig)
	check(not guard.check(), "empty guard rejects")
	check(guard.add_capsule("body", "body", Vector3(0.04,-0.5,0), "body", Vector3(0.04,-0.1,0), 0.02), "body proxy")
	check(not guard.add_probe("tip", Vector3.DOWN * 0.1, 0.01, ["unknown"]), "unknown proxy")
	check(guard.add_probe("tip", Vector3.DOWN * 0.1, 0.01, ["body"], 0.002), "garment tip proxy")
	check(guard.check(), "safe base")
	var start_gap := guard.min_gap_m
	actor = Layer.new(rig)
	check(actor.add_chain("head", ["free", "tip"], Vector3.DOWN, 20, 2, guard.check), "guarded chain")
	var blocked := 0
	var min_gap := INF
	var all_safe := true
	for i in 240:
		all_safe = drive(actor, 1.0 / 120.0, Vector3.RIGHT * 15) and all_safe
		all_safe = guard.check() and all_safe
		blocked += actor.blocked_chains
		min_gap = minf(min_gap, guard.min_gap_m)
	check(all_safe, "no sampled guard violation in high wind")
	check(blocked > 0, "collision guard actually rejects offsets")
	check(rig.get_bone_pose_rotation(1).angle_to(Quaternion.IDENTITY) > 0.001, "guard permits some motion")
	check(rig.get_bone_pose_rotation(1).angle_to(Quaternion.IDENTITY) < deg_to_rad(5), "guard limits excessive deflection")
	actor.reset()
	check(actor.begin_pose(), "baseline violation begin")
	rig.set_bone_pose_rotation(1, Quaternion(Vector3.BACK, 0.19))
	var authored := rig.get_bone_pose_rotation(1)
	check(not guard.check(), "intentionally colliding authored base")
	check(actor.end_pose(1.0/60, Vector3.LEFT*10, Vector3.ZERO, 0), "unsafe authored pose reported")
	check(actor.unsafe_baselines == 1, "baseline flagged separately")
	check(rig.get_bone_pose_rotation(1).is_equal_approx(authored), "driver doesn't conceal base defect")
	metrics["guard_initial_gap_mm"] = start_gap * 1000
	metrics["guard_min_gap_mm"] = min_gap * 1000
	metrics["guard_blocked_steps"] = blocked
	actor.reset()
	rig.free()
	return true
