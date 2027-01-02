extends RefCounted
## Opt-in, bounded additive wind on top of evaluated animation poses.
## The host must call begin_pose() BEFORE advancing the player or tree, then
## end_pose() AFTER evaluation. Do not use wardrobe_response's free-chain
## driver for the same bones. All state is local to this skeleton.
const DT := 1.0 / 120.0
const BLOT := 2
const FRUSEN := 4

var _rig: Skeleton3D
var _chains: Array[Dictionary] = []
var _base: Dictionary = {}
var _open := false
var _started := false
var _remainder := 0.0
var blocked_chains := 0
var unsafe_baselines := 0

func _init(rig: Skeleton3D) -> void:
	_rig = rig

## tip is the approximate direction from anchor to free end in anchor rest
## space. limit_degrees bounds the sum of ALL local additive bends.
## clearance must examine the posed skeleton and return bool; production
## registrations without a guard are rejected. Only isolated tests may use
## calibration=true (no garment collision claim).
func add_chain(anchor: StringName, names: PackedStringArray, tip: Vector3,
		limit_degrees: float, frequency_hz: float, clearance: Callable,
		calibration := false, material_profile: Dictionary = {}) -> bool:
	if _started or not is_instance_valid(_rig) or names.is_empty():
		return false
	if not tip.is_finite() or tip.length_squared() < 0.000001:
		return false
	if not is_finite(limit_degrees) or limit_degrees <= 0.0 or limit_degrees > 25.0:
		return false
	if not is_finite(frequency_hz) or frequency_hz < 0.25 or frequency_hz > 6.0:
		return false
	if not clearance.is_valid() and not calibration:
		return false
	# Optional shared material coefficients. Keep the historical default profile
	# exactly when none is supplied. These are normalized presentation parameters.
	var response := {"flexibility": 1.0, "wet_factor": 0.6, "dry_damping": 0.85, "wet_damping": 1.1}
	if not material_profile.is_empty():
		for field in ["flexibility", "absorbency", "damping"]:
			if not material_profile.has(field):
				return false
			var coefficient: Variant = material_profile[field]
			if not (coefficient is float or coefficient is int) or not is_finite(float(coefficient)) or float(coefficient) < 0.0 or float(coefficient) > 1.0:
				return false
		if float(material_profile.flexibility) <= 0.0:
			return false
		response.flexibility = float(material_profile.flexibility)
		response.wet_factor = 1.0 - 0.5 * float(material_profile.absorbency)
		response.dry_damping = lerpf(0.55, 1.05, float(material_profile.damping))
		response.wet_damping = response.dry_damping + 0.35 * float(material_profile.absorbency)
	var parent := _rig.find_bone(anchor)
	if parent < 0:
		return false
	var anchor_index := parent
	for c in _chains:
		if anchor in c.names or c.anchor in names:
			return false
		for n in names:
			if n in c.names:
				return false
	var joints: Array[Dictionary] = []
	var frame := Basis.IDENTITY
	for n in names:
		var b := _rig.find_bone(n)
		if b < 0 or _rig.get_bone_parent(b) != parent:
			return false
		frame *= _rig.get_bone_rest(b).basis.orthonormalized()
		joints.append({"bone": b, "from_anchor": frame.transposed(),
			"bend": Vector3.ZERO, "speed": Vector3.ZERO})
		parent = b
	_chains.append({"anchor": anchor, "index": anchor_index,
		"names": names.duplicate(), "tip": tip.normalized(),
		"limit": deg_to_rad(limit_degrees) / names.size(),
		"omega": TAU * frequency_hz, "joints": joints, "guard": clearance,
		"calibration": calibration, "response": response})
	return true

## Restore the last unmodified pose before the animator evaluates a new frame.
## This is required even if no animation advanced (pause, sparse tracks, LOD).
func begin_pose() -> bool:
	if _open or not is_instance_valid(_rig) or not _rig.is_inside_tree():
		return false
	_restore()
	_started = true
	_open = true
	return true

func _restore() -> void:
	if is_instance_valid(_rig):
		for b in _base:
			_rig.set_bone_pose_rotation(b, _base[b])
	_base.clear()

## Call before seeks, teleports, LOD swaps or after a long gap, BEFORE the next
## animation evaluation. Recreate this object when replacing the skeleton.
func reset() -> void:
	_restore()
	_open = false
	_remainder = 0.0
	blocked_chains = 0
	unsafe_baselines = 0
	for chain in _chains:
		for j in chain.joints:
			j.bend = Vector3.ZERO
			j.speed = Vector3.ZERO

## Relative air, including carrier/attachment motion, in world m/s. strength
## is explicitly supplied by presentation (e.g. fade to zero at a distant LOD).
## The simulation's chemical flags are read-only and never changed here.
func end_pose(delta: float, air_world: Vector3, actor_velocity: Vector3,
		flags: int, strength := 1.0, anchor_velocities: Dictionary = {}) -> bool:
	if not _open:
		return false
	_open = false
	if not is_instance_valid(_rig) or not _rig.is_inside_tree():
		return false
	if not is_finite(delta) or delta < 0.0 or delta > 0.25:
		_reset_dynamics()
		return false
	if not air_world.is_finite() or not actor_velocity.is_finite():
		return false
	if not is_finite(strength) or strength < 0.0 or strength > 1.0:
		return false
	for v in anchor_velocities.values():
		if not v is Vector3 or not v.is_finite():
			return false
	blocked_chains = 0
	unsafe_baselines = 0
	_remainder += delta
	var ticks := floori((_remainder + 1e-10) / DT)
	_remainder = maxf(0.0, _remainder - ticks * DT)
	var wet := (flags & BLOT) != 0
	var frozen := (flags & FRUSEN) != 0
	for chain in _chains:
		for j in chain.joints:
			_base[j.bone] = _rig.get_bone_pose_rotation(j.bone)
		var anchor_basis := (_rig.global_basis * _rig.get_bone_global_pose(chain.index).basis).orthonormalized()
		var v: Vector3 = anchor_velocities.get(chain.anchor, actor_velocity)
		var flow := anchor_basis.transposed() * (air_world - v)
		var cross: Vector3 = chain.tip.cross(flow)
		var target := Vector3.ZERO
		if cross.length_squared() > 0.00000001:
			target = cross.normalized() * float(chain.limit) * tanh(cross.length() / 3.0)
		target *= float(chain.response.flexibility)
		if wet:
			target *= float(chain.response.wet_factor)
		for i in chain.joints.size():
			var j: Dictionary = chain.joints[i]
			if frozen:
				j.speed = Vector3.ZERO
			else:
				var omega: float = float(chain.omega) / (1.0 + i * 0.25)
				for tick in ticks:
					_integrate(j, target, omega, float(chain.response.wet_damping) if wet else float(chain.response.dry_damping), chain.limit)
		_apply_guarded(chain, strength)
	# A later chain may interfere with an earlier chain's guard. Check the
	# combined result; if it fails, discard all additive changes for this pose.
	for chain in _chains:
		var guard: Callable = chain.guard
		if guard.is_valid() and guard.call() != true:
			for c in _chains:
				_apply(c, 0.0)
				_zero_chain(c, 0.0)
			blocked_chains = _chains.size()
			break
	return true

func _reset_dynamics() -> void:
	_remainder = 0.0
	for chain in _chains:
		for j in chain.joints:
			j.bend = Vector3.ZERO
			j.speed = Vector3.ZERO

static func _integrate(j: Dictionary, target: Vector3, omega: float,
		damping: float, limit: float) -> void:
	var accel: Vector3 = (target - j.bend) * omega * omega - j.speed * (2.0 * damping * omega)
	j.speed += accel * DT
	j.bend += j.speed * DT
	if j.bend.length_squared() > limit * limit:
		j.bend = j.bend.limit_length(limit)
		j.speed = Vector3.ZERO

func _apply(chain: Dictionary, fraction: float) -> void:
	for j in chain.joints:
		var base: Quaternion = _base[j.bone]
		var bend: Vector3 = j.from_anchor * j.bend * fraction
		var amount := bend.length()
		var offset := Quaternion.IDENTITY
		if amount > 0.0000001:
			offset = Quaternion(bend / amount, amount)
		_rig.set_bone_pose_rotation(j.bone, (base * offset).normalized())

## Finite candidate checks, not continuous cloth collision. Never keep a
## candidate rejected by the guard. If the authored base itself is unsafe,
## report it and preserve the base, rather than inventing a repair.
func _apply_guarded(chain: Dictionary, strength: float) -> void:
	var guard: Callable = chain.guard
	if not guard.is_valid():
		# A bound guard may have become invalid after registration.
		_apply(chain, strength if chain.calibration else 0.0)
		if not chain.calibration:
			blocked_chains += 1
			unsafe_baselines += 1
		return
	# Validate even the starting point. A driver may not conceal a failed
	# baked clearance test; a separate fitting correction is required.
	_apply(chain, 0.0)
	if guard.call() != true:
		blocked_chains += 1
		unsafe_baselines += 1
		_zero_chain(chain, 0.0)
		return
	# Test from the safe base towards the candidate, rather than only testing
	# the endpoint (which can land on the opposite side of a thin collider).
	var accepted := 0.0
	for fraction in [0.125, 0.25, 0.5, 0.75, 1.0]:
		_apply(chain, strength * fraction)
		if guard.call() != true:
			break
		accepted = fraction
	_apply(chain, strength * accepted)
	if accepted < 1.0:
		blocked_chains += 1
		_zero_chain(chain, accepted)


static func _zero_chain(chain: Dictionary, fraction: float) -> void:
	for j in chain.joints:
		j.bend *= fraction
		j.speed = Vector3.ZERO
