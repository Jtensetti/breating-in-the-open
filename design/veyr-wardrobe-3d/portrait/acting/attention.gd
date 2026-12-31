extends SkeletonModifier3D
## Optional live layer for a single cast instance in Godot 4.8.
## Load roles.json once in the host, then pass the matching row to attach().
## Leave the skeleton's modifier clock on the same mode as the player. For
## manual playback call player.advance(dt), then skeleton.advance(dt).
## Dispose via detach() and free(), or let the actor own this node.

const FACE := [&"Blink", &"LookLeft", &"LookRight", &"Lift", &"HalfSmile"]
const IDLE := &"idle-loop"
var _player: AnimationPlayer
var _meshes: Array[MeshInstance3D] = []
var _indices := PackedInt32Array()
var _channels := PackedInt32Array()
var _chest := -1
var _neck := -1
var _action := &""
var _state := &""
var _owns_face := false
var _energy := 0.0
var _watch := 1.0
var _phase := 0.0
var _clock := 0.0
var _age := 0.0
var _gaze := 0.0
var _manual := false
var _target := 0.0
var _blink_period := 0.0
var _blink_offset := 0.0
var _mood := 0.0


func attach(actor: Node, code: String, role: Dictionary, spawn_index: int = 0) -> bool:
	if get_parent() != null or not is_instance_valid(actor):
		return false
	var players := actor.find_children("*", "AnimationPlayer", true, false)
	var rigs := actor.find_children("*", "Skeleton3D", true, false)
	if players.size() != 1 or rigs.size() != 1:
		return false
	var rig: Skeleton3D = rigs[0]
	var player: AnimationPlayer = players[0]
	_chest = rig.find_bone("chest")
	_neck = rig.find_bone("neck")
	var expected := ("action_" + code + "_" + str(role.get("action", ""))).to_lower()
	for clip in player.get_animation_list():
		if clip.to_lower() == expected:
			_action = clip
	if _chest < 0 or _neck < 0 or _action == &"" or not player.has_animation(IDLE):
		return false
	for mesh: MeshInstance3D in actor.find_children("*", "MeshInstance3D", true, false):
		for index in mesh.get_blend_shape_count():
			var channel := FACE.find(mesh.mesh.get_blend_shape_name(index))
			if channel >= 0:
				_meshes.push_back(mesh)
				_indices.push_back(index)
				_channels.push_back(channel)
	if not _channels.has(0) or not _channels.has(1) or not _channels.has(2):
		detach()
		return false
	var rng := RandomNumberGenerator.new()
	rng.seed = (code + "/" + str(spawn_index)).hash()
	_energy = clampf(float(role.get("energy", 5)) * 0.1, 0.1, 1.0)
	_watch = 1.0 if role.get("watch", "L") == "L" else -1.0
	_phase = rng.randf_range(0.0, TAU)
	_blink_period = rng.randf_range(3.0, 4.8) - 0.64 * _energy
	_blink_offset = rng.randf_range(0.0, _blink_period)
	_mood = rng.randf_range(-0.45, 0.45)
	_player = player
	_player.animation_started.connect(_begin)
	rig.add_child(self)
	return true


## Horizontal eye target in actor space. Positive is the character's left.
func look_at_side(value: float) -> void:
	_manual = is_finite(value)
	_target = clampf(value, -1.0, 1.0) if _manual else 0.0


func release_gaze() -> void:
	_manual = false
	_target = 0.0


func _neutral() -> void:
	if _owns_face:
		for i in _meshes.size():
			if is_instance_valid(_meshes[i]):
				_meshes[i].set_blend_shape_value(_indices[i], 0.0)
	_owns_face = false
	_age = 0.0
	_gaze = 0.0


func _begin(clip: StringName) -> void:
	_neutral()
	_state = clip


func detach() -> void:
	_neutral()
	if is_instance_valid(_player) and _player.animation_started.is_connected(_begin):
		_player.animation_started.disconnect(_begin)
	_player = null
	_meshes.clear()
	_indices.clear()
	_channels.clear()
	_state = &""
	_action = &""
	_clock = 0.0
	release_gaze()
	if get_parent() != null:
		get_parent().remove_child(self)


func _process_modification_with_delta(delta: float) -> void:
	if not is_instance_valid(_player):
		_neutral()
		return
	var current := _player.current_animation
	if current != _state:
		_begin(current)
	if current == IDLE or (current != _action and current not in [&"walk-loop", &"run-loop", &"turn"]):
		return
	if delta <= 0.0 or not is_finite(delta) or not _player.is_playing():
		return
	_clock += delta
	_age += delta
	var fade := smoothstep(0.0, 0.21, _age)
	var running := current == &"run-loop"
	var rate := (1.39 if running else 0.93) + 0.41 * _energy
	var breath := sin(_clock * rate * 1.57 + _phase)
	var pulse := fposmod(_clock + _blink_offset + 0.12 * sin(_clock * 1.16 + _phase), _blink_period)
	var blink := smoothstep(0.0, 0.067, pulse) * (1.0 - smoothstep(0.098, 0.225, pulse))
	var attention := smoothstep(0.29, 0.83, sin(_clock * 1.41 + _phase))
	var glance := _watch * (0.32 + 0.24 * _energy) * attention
	# Quiet eyes during task-specific work and turning. Allow an authored target.
	if current == _action or current == &"turn":
		glance *= 0.37
	_gaze = lerpf(_gaze, _target if _manual else glance, 1.0 - exp(-24.0 * delta))
	var eye := _gaze * (1.0 - blink)
	_owns_face = true
	for i in _meshes.size():
		var value := 0.0
		match _channels[i]:
			0: value = blink
			1: value = maxf(0.0, eye)
			2: value = maxf(0.0, -eye)
			3: value = (0.08 + 0.07 * attention) * (1.0 - blink)
			4: value = 0.12 + 0.06 * breath + 0.1 * _mood
		_meshes[i].set_blend_shape_value(_indices[i], value * fade)
	# Modifier evaluation is transient. Godot restores the animation's pose
	# after skinning. Never write a rest transform, resource, or global override.
	var rig := get_skeleton()
	var amplitude := fade * (0.21 if current == _action else 0.45)
	var pitch := deg_to_rad(amplitude * (breath - 0.2 * _mood))
	var tilt := deg_to_rad(amplitude * (_mood + 0.42 * _gaze))
	rig.set_bone_pose_rotation(_chest, rig.get_bone_pose_rotation(_chest) * Quaternion(Vector3.RIGHT, pitch))
	rig.set_bone_pose_rotation(_neck, rig.get_bone_pose_rotation(_neck) * Quaternion(Vector3.BACK, tilt))
