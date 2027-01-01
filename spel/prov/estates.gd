extends Node3D
## Production atlas, buildings and bridges. Only the server door bits are simulated.
const Wards := preload("res://skript/wards.gd")
const Crossings := preload("res://skript/crossings.gd")

class Doors:
	var raised := -1
	func ward_door_open(id: int) -> bool:
		return id == raised

var tabeller := Varldsvy.tabeller()
var varld := Varldsvy.new()
var doors := Doors.new()
var checks := 0
var failures := 0
var ids := {}
var crowns := {}

func check(ok: bool, why: String) -> void:
	checks += 1
	if not ok:
		if failures < 8: push_error(why)
		failures += 1

func _geometry(house: Wards.House, lot: Array) -> void:
	var back: Vector2 = lot[4]
	var depth: float = lot[6]
	var height: float = lot[7]
	check(house.position.is_equal_approx(lot[3]) and house.basis.z.is_equal_approx(Vector3(back.x,0,back.y))
			and is_equal_approx(house.basis.determinant(),1.0), "Misplaced lot " + house.name)
	for part: MeshInstance3D in [house,house.shutter,house.inside]:
		check(part.mesh.get_surface_count() == 1, "Unbatched geometry " + house.name)
	var walls := house.mesh.get_faces()
	var peak := 0.0
	for v in walls:
		peak = maxf(peak,v.y)
	check(walls.size() > 300 and peak > height+0.35, "Missing shell or roof " + house.name)
	if int(lot[2]) == 0:
		check(peak > height+4.0, "Missing hall crown " + house.name)
		crowns[Vector2i(roundi((peak-height)*100),walls.size())] = true
	# Trace the entrance at standing eye height with the shutter removed.
	var a := Vector3(0,1.55,depth+1.6)
	var b := Vector3(0,1.55,depth-1.6)
	var blocked := false
	for i in range(0,walls.size(),3):
		if Geometry3D.segment_intersects_triangle(a,b,walls[i],walls[i+1],walls[i+2]) != null:
			blocked = true
			break
	check(not blocked,"Solid wall across the opening " + house.name)
	var counter := Vector3(1.65,1.02,2.15-depth)
	var furnished := false
	for v in house.inside.mesh.get_faces():
		if v.is_equal_approx(counter):
			furnished = true
			break
	check(furnished,"Counter disagrees with the serving position " + house.name)

func _shutter(wards: Wards, house: Wards.House, lot: Array) -> void:
	var p: Vector3 = lot[3]
	var gate := house.shutter
	check(gate.visible and gate.position.is_equal_approx(Vector3(0,0,lot[6])), "Shutter misses the threshold")
	doors.raised = int(lot[0])
	wards.step(0.125,true,p,false,doors)
	check(gate.visible and is_equal_approx(gate.position.y,1.8) and gate.position.y+gate.scale.y*3.6 <= float(lot[7])+0.001, "Shutter clips roof")
	wards.step(0.125,true,p,false,doors)
	check(not gate.visible, "Opening did not clear in a quarter second")
	for other: Wards.House in wards._live.values():
		if other != house: check(other.shutter.visible, "A different property opened too")
	doors.raised = -1
	wards.step(0.25,true,p,false,doors)
	check(gate.visible and is_zero_approx(gate.position.y), "Shutter did not return")
	doors.raised = int(lot[0])
	wards.step(0.0,true,p,true,doors)
	check(not gate.visible, "Reduced motion ignored the server")
	doors.raised = -1
	wards.step(0.0,true,p,true,doors)
	check(gate.visible and is_zero_approx(gate.position.y), "Reduced motion left the room open")

func _district(wards: Wards, cluster: Array, theme: int) -> void:
	var expected := 14 if theme == 0 else (16 if theme == 3 else (13 if theme == 8 else (7 if theme<12 else 3)))
	check(cluster.size() == expected,"Unexpected lot count for district %d" % theme)
	if cluster.is_empty(): return
	var centre: Vector3 = cluster[0][3]
	for i in expected: wards.step(0.016,true,centre,false,doors)
	var kinds := {}
	for lot: Array in cluster:
		var id: int = lot[0]
		var kind: int = lot[2]
		check(int(lot[1]) == theme and not ids.has(id) and ((theme in [0,3,8] and (id & 15) >= 7) or not kinds.has(kind)),"Duplicated lot, theme or service")
		ids[id] = true
		kinds[kind] = true
		check(wards._live.has(id),"Missing building for lot %d" % id)
		if not wards._live.has(id): continue
		var house := wards._live[id]
		if wards._reins.has(id):
			var line := house.get_node_or_null("DroversCloths") as MeshInstance3D
			check(line != null and line.mesh.get_surface_count() == 1, "Missing stable cloths")
			if line:
				for gate: Array in wards._reins[id]:
					for edge: Vector3 in [gate[1],gate[2]]:
						check(line.mesh.get_aabb().grow(0.01).has_point(house.to_local(edge)), "Detached verge")
		wards.step(0.016,true,lot[3],false,doors)
		check(house.inside != null and house.inside.visible,"Room missing on entry")
		if not house.inside: continue
		_geometry(house,lot)
		_shutter(wards,house,lot)
	for kind in range(0 if theme<12 else 1, 7 if theme<12 else 4):
		check(kinds.has(kind), "Missing service %d" % kind)
	var old := wards._live.values()
	wards.step(0.01,true,centre+Vector3.UP*880.0,false,doors)
	check(wards._live.is_empty(), "A distant district stayed loaded")
	for node: Wards.House in old:
		check(not node.visible and node.is_queued_for_deletion(), "A released facade stayed visible")
	var first: int = cluster[0][0]
	doors.raised = first
	wards.step(0.01,true,centre,true,doors)
	check(wards._live.has(first) and not wards._live[first].shutter.visible, "Re-entry lost the current door state")
	wards.step(0.01,false,centre,false,doors)
	check(wards._live.is_empty(), "Houses survived leaving the world")
	doors.raised = -1

func _bridges(atlas: Dictionary) -> void:
	var bridges := Crossings.new()
	add_child(bridges)
	bridges.setup(atlas)
	var spans: Array = atlas.crossings
	check(spans.size()==8,"Expected eight native crossings")
	for row: Array in spans:
		var id: int = row[0]
		var p: Vector3 = row[1]
		var back: Vector2 = row[2]
		bridges.step(true,p)
		check(bridges._live.has(id), "Missing crossing %d" % id)
		if not bridges._live.has(id): continue
		var span := bridges._live[id]
		check(span.position.is_equal_approx(p) and span.basis.z.is_equal_approx(Vector3(back.x,0,back.y)), "Deck axes differ from collision")
		check(span.multimesh.instance_count>8 and span.has_node("Handwork"), "Missing deck or local detail")
		bridges.step(true,p+Vector3.UP*(Crossings.RANGE+1.0))
		check(bridges._live.get(id) == span,"Bridge rebuilt inside the release margin")
		bridges.step(true,p+Vector3.UP*(Crossings.RELEASE+1.0))
		check(not bridges._live.has(id) and not span.visible and span.is_queued_for_deletion(),"Old crossing not released")
		bridges.step(true,p)
		check(bridges._live.has(id) and bridges._live[id]!=span, "Crossing failed to return")
		bridges.step(false,p)
		check(bridges._live.is_empty(),"Crossing survived disconnect")

func _yards(atlas: Dictionary) -> void:
	var yards := preload("res://skript/yards.gd").new()
	var wildlife := preload("res://skript/commons_wildlife.gd").new()
	add_child(yards)
	add_child(wildlife)
	yards.setup(atlas)
	wildlife._index(self)
	wildlife._select(self,atlas.loom_shelf)
	check(wildlife.position.is_equal_approx(atlas.loom_shelf),"Swifts over the cut")
	var kinds := {}
	var names := {}
	for i in atlas.yards.size():
		var a: Dictionary = atlas.yards[i]
		var p: Vector3 = a.site
		yards.step(true,p)
		var box := yards._piece.mesh.get_aabb()
		check(yards._active==i and yards._piece.position.is_equal_approx(p),a.name)
		check(box.size.x >= 7.59 and box.size.x < 7.8 and box.size.z < 1.75 and
				absf(box.end.y-a.height)<0.4, "Screen misses collision volume at " + a.name)
		check(yards._piece.mesh.get_surface_count()==1 and absf(yards._piece.basis.determinant()-1.0)<0.001,a.name)
		check(wildlife.Kind.has(a.flock.to_upper()) and not a.mount.is_empty(),a.name)
		wildlife._select(self,p)
		check(wildlife.position.distance_to(p)<6.0 and wildlife._flock.visible_instance_count>0,
				"Flock on the wrong side of town at " + a.name)
		names[a.name] = true
		kinds[a.screen] = true
		yards.step(true,p+Vector3.RIGHT*205)
		check(yards._piece.mesh==null,"Load survived eviction")
	check(names.size()==12 and kinds.size()==8,"Distinct yards and cargo")
	yards.step(true,atlas.yards[0].site)
	yards.step(false,atlas.yards[0].site)
	check(yards._piece.mesh==null,"Yard survived disconnection")
	yards.queue_free()
	wildlife.queue_free()

func _ready() -> void:
	await get_tree().create_timer(0.55).timeout
	var atlas: Dictionary = tabeller.atlas
	var wards := Wards.new()
	add_child(wards)
	wards.setup(atlas)
	check(wards._reins.size()==8 and atlas.bridle_posts.size()==16, "Stable road markers")
	for gate: Array in atlas.bridle_posts:
		var span: Vector3 = gate[2]-gate[1]
		check(absf(Vector2(span.x,span.z).length()-8.5)<0.01, "Narrow stable lane")
	var clusters: Array = atlas.estates
	check(clusters.size()==16,"Expected twelve coastal and four homeland districts")
	for i in clusters.size():
		_district(wards,clusters[i],i)
		await get_tree().process_frame
	check(ids.size()==118,"Expected 118 distinct doors")
	check(crowns.size()>=7,"Hall silhouettes lack variety")
	_bridges(atlas)
	_yards(atlas)
	varld.free()
	print("ESTATES %s · %d checks · %d failures · %d doors · %d hall profiles" % ["DONE" if failures==0 else "FAILED",checks,failures,ids.size(),crowns.size()])
	await Ljud.stoppa()
	await get_tree().create_timer(0.4).timeout
	get_tree().quit(0 if failures==0 else 1)
