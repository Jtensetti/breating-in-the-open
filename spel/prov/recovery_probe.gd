extends Node

# Traveller ID, time down, health, expected transition.
const SAMPLES := [
	[1, 0.0, 1.0, 0],
	[1, 14.0, 0.0, 1],
	[1, 8.0, 0.0, 0],
	[1, 0.2, 0.0, 0],
	[1, 0.0, 0.0, 0],
	[1, 0.1, 0.0, 0],
	[1, 0.0, 0.4, -1],
	[1, 12.0, 0.0, 1],
	[2, 0.0, 1.0, 0],
	[2, 12.0, 0.0, 1],
	[2, 0.0, 0.6, -1],
]

func _ready() -> void:
	var pilot = load("res://prov/auto.gd").new()
	var failed := false
	for row in SAMPLES:
		if pilot._observe_fall(row[0], row[1], row[2]) != row[3]:
			push_error("Bad recovery at %s" % [row])
			failed = true
	print("Observed falls ", pilot.falls, " after ", SAMPLES.size(), " samples")
	if pilot.falls != 3: failed = true
	pilot.free()
	await get_tree().create_timer(0.55).timeout
	await Ljud.stoppa()
	await get_tree().create_timer(0.4).timeout
	get_tree().quit(1 if failed else 0)
