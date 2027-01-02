extends RefCounted
## One isolated preview actor. The caller supplies simulation state and contact samples.
## Call select_clips before sampling a clip or blend, then step after the body pose.

# Low status bits from karna/src/kemi.rs. Ignore movement and attack fields.
const BRAND := 1
const BLOT := 2
const FRUSEN := 4
const KYLA := 8
const STEL := 16
const SKOR := 32
const DT := 1.0 / 120.0

var _plate: String
var _rig: Skeleton3D
var _chains: Array[Dictionary] = []
var _pairs: Dictionary = {}
var _materials: Dictionary = {}
var _ready_for_pose := false
var _elapsed := 0.0


func _init(plate: String, rig: Skeleton3D) -> void:
	_plate = plate
	_rig = rig


## The hinge and the line from root to tip are expressed in the anchor's local frame.
## Each name after the anchor must be the immediate child of its predecessor.
func add_chain(anchor: StringName, names: PackedStringArray, axis: Vector3,
		tip: Vector3, limit_degrees: float, frequency_hz := 2.0) -> bool:
	if _ready_for_pose or not is_instance_valid(_rig) or names.is_empty():
		return false
	if not axis.is_finite() or not tip.is_finite() or axis.cross(tip).is_zero_approx():
		return false
	if not is_finite(limit_degrees) or limit_degrees <= 0.0 or limit_degrees > 90.0:
		return false
	if not is_finite(frequency_hz) or frequency_hz < 0.25 or frequency_hz > 6.0:
		return false
	var parent := _rig.find_bone(anchor)
	if parent < 0:
		return false
	for chain in _chains:
		if anchor in chain.names or chain.anchor in names:
			return false
		for name in names:
			if name in chain.names:
				return false
	var joints: Array[Dictionary] = []
	var frame := Basis.IDENTITY
	for name in names:
		var bone := _rig.find_bone(name)
		if bone < 0 or _rig.get_bone_parent(bone) != parent:
			return false
		var rest := _rig.get_bone_rest(bone).basis.orthonormalized()
		frame *= rest
		joints.append({
			"bone": bone, "rest": rest.get_rotation_quaternion(),
			"axis": frame.transposed() * axis.normalized(),
			"angle": 0.0, "speed": 0.0,
		})
		parent = bone
	_chains.append({
		"anchor": anchor, "index": _rig.find_bone(anchor), "names": names.duplicate(),
		"joints": joints, "direction": axis.cross(tip).normalized(),
		"limit": deg_to_rad(limit_degrees) / names.size(),
		"omega": TAU * frequency_hz, "live": false,
	})
	return true


## Pass ALL current and incoming animations during blends. Even one keyed free
## joint reserves the entire chain for the animation. [] means no baked tracks.
func select_clips(clips: Array[Animation]) -> void:
	var keyed := {}
	for clip in clips:
		for i in clip.get_track_count():
			if not clip.track_is_enabled(i) or clip.track_get_key_count(i) == 0:
				continue
			var path := clip.track_get_path(i)
			if path.get_subname_count() > 0:
				keyed[String(path.get_subname(0))] = true
	for chain in _chains:
		var live := true
		for name in chain.names:
			if keyed.has(name):
				live = false
				break
		if not _ready_for_pose or chain.live != live:
			for joint in chain.joints:
				joint.angle = 0.0
				joint.speed = 0.0
				if live or chain.live:
					_rig.reset_bone_pose(joint.bone)
		chain.live = live
	_ready_for_pose = true


## Reset before a discontinuity. A baked chain belongs entirely to its player.
func reset() -> void:
	_elapsed = 0.0
	for chain in _chains:
		if chain.live:
			for joint in chain.joints:
				joint.angle = 0.0
				joint.speed = 0.0
				_rig.reset_bone_pose(joint.bone)
	for pair in _pairs.values():
		pair.armed = false
		pair.time = -INF


## World velocities in m/s including any moving platform or mount. Optional entries
## give the complete velocity of a particular anchor, including local body motion.
func step(delta: float, air_world: Vector3, actor_velocity: Vector3,
		flags: int, anchor_velocities: Dictionary = {}) -> bool:
	if not _ready_for_pose or not is_instance_valid(_rig) or not _rig.is_inside_tree():
		return false
	if not is_finite(delta) or delta < 0.0 or delta > 0.25:
		return false
	if not air_world.is_finite() or not actor_velocity.is_finite():
		return false
	for v in anchor_velocities.values():
		if not v is Vector3 or not v.is_finite():
			return false
	_elapsed += delta
	var ticks := floori((_elapsed + 1e-10) / DT)
	_elapsed -= ticks * DT
	var wet := (flags & BLOT) != 0
	var frozen := (flags & FRUSEN) != 0
	for chain in _chains:
		if not chain.live:
			continue
		var basis := _rig.global_basis * _rig.get_bone_global_pose(chain.index).basis
		var velocity: Vector3 = anchor_velocities.get(chain.anchor, actor_velocity)
		var local_flow := basis.orthonormalized().transposed() * (air_world - velocity)
		var target := float(chain.limit) * tanh(local_flow.dot(chain.direction) / 3.0)
		if wet:
			target *= 0.6
		for i in chain.joints.size():
			var joint: Dictionary = chain.joints[i]
			var omega: float = float(chain.omega) / (1.0 + i * 0.25)
			if frozen:
				joint.speed = 0.0
			else:
				for tick in ticks:
					_integrate(joint, target, omega, 1.1 if wet else 0.85, chain.limit)
			var pose: Quaternion = joint.rest * Quaternion(joint.axis, joint.angle)
			_rig.set_bone_pose_rotation(joint.bone, pose)
	return true


static func _integrate(joint: Dictionary, target: float, omega: float, damping: float, limit: float) -> void:
	var acceleration := omega * omega * (target - float(joint.angle))
	acceleration -= 2.0 * damping * omega * float(joint.speed)
	joint.speed += DT * acceleration
	joint.angle += DT * joint.speed
	if absf(joint.angle) > limit:
		joint.angle = clampf(joint.angle, -limit, limit)
		joint.speed = 0.0


## Install the returned copy on this actor only. Shared source materials stay dry.
func actor_material(source: ShaderMaterial) -> ShaderMaterial:
	if not _materials.has(source):
		_materials[source] = source.duplicate()
	return _materials[source]


func set_surface_state(flags: int) -> void:
	var surface := Vector4(float(bool(flags & BLOT)), float(bool(flags & BRAND)),
		float(bool(flags & KYLA)), float(bool(flags & FRUSEN)))
	var condition := Vector2(float(bool(flags & STEL)), float(bool(flags & SKOR)))
	for material: ShaderMaterial in _materials.values():
		material.set_shader_parameter(&"veyr_surface", surface)
		material.set_shader_parameter(&"veyr_condition", condition)


func add_pair(id: StringName, surface_a: StringName, surface_b: StringName,
		effective_mass_kg: float, damping: float) -> bool:
	if id.is_empty() or _pairs.has(id) or surface_a.is_empty() or surface_b.is_empty():
		return false
	if not is_finite(effective_mass_kg) or effective_mass_kg <= 0.0:
		return false
	if not is_finite(damping) or damping < 0.0 or damping > 1.0:
		return false
	var cue := "impact"
	if surface_a == &"metal" and surface_b == &"metal":
		cue = "metal_clink"
	elif surface_a in [&"fabric", &"fur"] or surface_b in [&"fabric", &"fur"]:
		cue = "rustle"
	_pairs[id] = {
		"a": surface_a, "b": surface_b, "cue": cue, "mass": effective_mass_kg,
		"damping": damping, "armed": false, "time": -INF,
	}
	return true


## Supply separated samples as well as contacts. Return {} for silence.
## The normal points from B to A. Velocity is A minus B at the contact point.
func contact(id: StringName, time: float, gap_m: float, normal: Vector3,
		velocity: Vector3, point: Vector3) -> Dictionary:
	if not _pairs.has(id) or not is_finite(time) or not is_finite(gap_m):
		return {}
	if not velocity.is_finite() or not point.is_finite() or not normal.is_finite() or normal.is_zero_approx():
		return {}
	var pair: Dictionary = _pairs[id]
	if time <= pair.time:
		return {}
	pair.time = time
	if gap_m > 0.002:
		pair.armed = true
	if gap_m > 0.0 or not pair.armed:
		return {}
	pair.armed = false
	var speed := -velocity.dot(normal.normalized())
	if speed < 0.05:
		return {}
	var gain := minf(1.0, sqrt(0.5 * float(pair.mass)) * speed) * (1.0 - float(pair.damping))
	if gain <= 0.0:
		return {}
	return {
		"plate": _plate, "pair": id, "surface_a": pair.a, "surface_b": pair.b,
		"cue": pair.cue, "time": time, "point": point, "speed_mps": speed, "gain": gain,
	}
