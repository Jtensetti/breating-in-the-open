extends RefCounted
## Gallery poses for the 16 GLBs in this directory. Absolute time in seconds.
## Single-figure preview. Preserve the enclosing node's transform and root height.
## Body-space axes are +Z forward, +Y up, +X left. Joints rest at identity.

static func _turn(body: Node3D, part: StringName, pitch: float, yaw: float, roll: float) -> void:
	var joint := body.find_child(part, true, false) as Node3D
	if joint:
		joint.rotation = Vector3(pitch, yaw, roll)


static func pose(figure: Node3D, time: float) -> void:
	var body := figure.find_child("Body", true, false) as Node3D
	if not body:
		return
	var t := time
	var name_id := body.get_parent().name
	var slow := sin(t * 0.93)
	var breath := sin(t * 2.12)
	var twitch := pow(maxf(0.0, sin(t * 1.22)), 8.0) * sin(t * 21.0)
	var glance := 0.08 * slow + 0.038 * sin(t * 1.53)
	_turn(body, "Head", 0.031 * breath, glance, 0.02 * slow)
	match name_id:
		"Bellowram":
			_turn(body, "Head", 0.032 * breath, 0.36 * glance, 0.023 * slow)
			var bellows := body.get_node("Bellows") as Node3D
			bellows.scale = Vector3(1 + 0.047 * breath, 1 + 0.007 * breath, 1 + 0.064 * breath)
		"Brindlehorn":
			_turn(body, "Neck", 0.061 * slow, 0.5 * glance, 0.0)
			_turn(body, "AntlerL", 0.0, 0.0, 0.013 * twitch)
			_turn(body, "AntlerR", 0.0, 0.0, -0.013 * twitch)
		"Copperjaw":
			var opening := 0.091 * (1.0 - cos(t * 1.8)) + 0.013 * twitch
			_turn(body, "MandibleL", 0.0, opening, 0.0)
			_turn(body, "MandibleR", 0.0, -opening, 0.0)
		"Orrumbel":
			_turn(body, "Head", 0.037 * sin(t * 0.63), 0.031 * sin(t * 0.47), 0.0)
		"Skerrick":
			_turn(body, "Neck", 0.043 * breath, glance, 0.0)
			_turn(body, "Tail", 0.026 * breath, 0.073 * slow, 0.0)
		"Gullump":
			var pouch := body.get_node("Head/Pouch") as Node3D
			var pulse := pow(maxf(0.0, breath), 2.0)
			pouch.scale = Vector3(1 + 0.15 * pulse, 1 + 0.11 * pulse, 1 + 0.19 * pulse)
			_turn(body, "Head", -0.076 * pulse, 0.41 * glance, 0.0)
		"Siltwhale":
			_turn(body, "Tail", 0.101 * slow, 0.051 * breath, 0.0)
			_turn(body, "Dorsal", 0.0, 0.0, 0.018 * slow)
			_turn(body, "FinL", 0.0, 0.0, 0.073 * slow)
			_turn(body, "FinR", 0.0, 0.0, -0.073 * slow)
		"Whifflet":
			_turn(body, "EarL", 0.0, 0.089 * slow, 0.143 * breath + 0.055 * twitch)
			_turn(body, "EarR", 0.0, -0.08 * slow, -0.131 * breath)
		"Vaskyr", "CradleRay", "Wickmoth":
			var sweep := 0.145 * sin(t * 1.48)
			if name_id == "Vaskyr":
				sweep = 0.19 * sin(t * 2.38)
				_turn(body, "Quills", -0.081 * breath, 0.0, 0.0)
				var lift := 0.089 * sin(t * 2.38) * cos(t * 2.38)
				_turn(body, "WristL", 0.0, 0.0, lift)
				_turn(body, "WristR", 0.0, 0.0, -lift)
			elif name_id == "Wickmoth":
				sweep = 0.41 * sin(t * 14.13)
				_turn(body, "FeelerL", -0.072 * breath, glance, 0.0)
				_turn(body, "FeelerR", -0.066 * slow, -glance, 0.0)
			else:
				_turn(body, "StreamerL", sweep * 0.4, 0.053 * slow, 0.0)
				_turn(body, "StreamerR", sweep * 0.5, 0.045 * slow, 0.0)
			_turn(body, "WingL", 0.0, 0.0, sweep)
			_turn(body, "WingR", 0.0, 0.0, -sweep)
		"Mosswick":
			_turn(body, "Herbs", -0.075 * breath, 0.0, 0.12 * slow)
		"Ferryback":
			_turn(body, "Head", 0.046 * slow, 0.045 * sin(t * 0.61), 0.017 * breath)
		"Drellak":
			_turn(body, "Head", 0.031 * breath + 0.018 * twitch, glance, 0.0)
		"Snowmantle":
			_turn(body, "Head", 0.057 * slow, 0.52 * glance, 0.025 * breath)
		"Duneskip":
			_turn(body, "Head", -0.06 * slow, glance, 0.044 * breath)
			_turn(body, "FinL", 0.0, 0.078 * breath, 0.04 * twitch)
			_turn(body, "FinR", 0.0, -0.074 * breath, 0.04 * twitch)

