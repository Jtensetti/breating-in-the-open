extends Node3D
## Only nearby lanterns have nodes and local light sources.
## Conversations and lanterns share positions. The world remembers the flame.
const FYR := preload("res://verkstad/Signal.glb")
var orter: Array[Vector3] = []
var nara := {}
var sista := Vector3.INF
var antal := -1
const RollCall := preload("res://skript/roll_call.gd")
var rail := Vector3.INF
var cloth: RollCall
var glas := StandardMaterial3D.new()

func _ready() -> void:
	glas.albedo_color = Color("ffce70")
	glas.emission_enabled = true
	glas.emission = Color("ffaf48")
	glas.emission_energy_multiplier = 3.8
	glas.roughness = 0.21

func rensa() -> void:
	rail = Vector3.INF
	if cloth:
		cloth.queue_free()
		cloth = null
	for f in nara.values(): f.queue_free()
	nara.clear()
	orter.clear()
	antal = -1
	sista = Vector3.INF

func steg(spel: Node3D, p: Vector3) -> void:
	if not spel.inne: return
	if orter.is_empty():
		for a in spel.menyer.arbeten():
			if a.get("hos") != null: break  # Chapters follow every host and share their lanterns.
			var q: Array = a.pos
			var plats := Vector3(q[0],q[1],q[2]) + Vector3(-1.16,0,-0.72)
			if int(a.nr) == 6: plats += Vector3(0,0,1.3)
			if plats.y < -340.0:
				plats.y = spel.varld.cave_floor(plats.x, plats.z)
			elif plats.y < 120.0:
				plats.y = spel.varld.hojd(plats.x, plats.z)
			orter.append(plats)
			if int(a.nr) == RollCall.JOB:
				var point: Array = a.mal[0].pos
				rail = Vector3(point[0], point[1], point[2])
	var t: Array = spel.varldmer.get("fyrar",[])
	# Use the host's beacon even for visitors who have never met Etta.
	# Check before the movement throttle so a stationary visitor sees it too.
	var distance := rail.distance_squared_to(p)
	if distance < RollCall.RANGE * RollCall.RANGE and t.has(float(RollCall.JOB)):
		if not cloth:
			cloth = RollCall.new()
			cloth.position = rail
			add_child(cloth)
		cloth.update_cloth(spel.varld.tid(), spel.varld.vind_vid(rail), Val.v.mindre_rorelse)
	elif cloth and (distance > RollCall.RELEASE * RollCall.RELEASE or not t.has(float(RollCall.JOB))):
		cloth.queue_free()
		cloth = null
	if sista.distance_squared_to(p) < 16.0 and antal == t.size(): return
	antal = t.size()
	sista = p
	for i in orter.size():
		if orter[i].distance_squared_to(p) > 8100.0:
			if nara.has(i):
				nara[i].queue_free()
				nara.erase(i)
			continue
		if not nara.has(i):
			var f: Node3D = FYR.instantiate()
			f.position = orter[i]
			add_child(f)
			nara[i] = f
		var fyr: Node3D = nara[i]
		if not t.has(float(i)) or fyr.has_meta("tand"): continue
		var lins := fyr.find_child("lens",true,false) as MeshInstance3D
		if lins: lins.material_override = glas
		var sken := OmniLight3D.new()
		sken.position.y = 1.37
		sken.light_color = Color("ffac51")
		sken.light_energy = 2.6
		sken.omni_range = 5.4
		sken.distance_fade_enabled = true
		sken.distance_fade_begin = 32
		sken.distance_fade_length = 9
		fyr.add_child(sken)
		fyr.set_meta("tand",true)
