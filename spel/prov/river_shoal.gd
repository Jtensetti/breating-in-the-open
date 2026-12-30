extends Node3D
const Shoal := preload("res://skript/river_shoal.gd")

# The headless renderer has no transform buffer. Record the actual draw calls.
class Survey extends Shoal:
	var poses := {}
	func _pose(batch: MultiMesh, slot: int, pose: Transform3D) -> void:
		super._pose(batch,slot,pose)
		if not poses.has(batch): poses[batch] = {}
		poses[batch][slot] = pose

var fish := Survey.new()
var checks := 0
var failures := 0

func check(ok: bool, why: String) -> void:
	checks += 1
	if not ok:
		if failures < 8: push_error(why)
		failures += 1

func _atlas() -> Dictionary:
	var lines := []
	for ward in [1,2,4,5,8,9,10,11]:
		var points := []
		for i in 24:
			points.append(Vector3(3000+i*20,maxf(21-i,0)*1.5,ward*600+8*sin(i*0.7)))
		lines.append([ward,points,PackedFloat32Array()])
	return {"waterlines":lines}

func _survey(row: Array) -> void:
	var start: Vector3 = row[1][0]
	var edge := start+Vector3(10,0,0)
	fish.step(0.05,true,edge,false,0,0)
	var course := fish._active
	check(course != null and course.ward == row[0],"Wrong course")
	if not course: return
	check(fish.get_child_count()==3,"Geometry grew with distance travelled")
	check(fish._used>0 and fish._used<=Shoal.BUDGET,"Invalid fish count")
	check(fish._tail.visible_instance_count>0 and fish._wake.visible_instance_count>0,"Missing tail or wake")
	var body: Transform3D = fish.poses[fish._body][0]
	var tail: Transform3D = fish.poses[fish._tail][0]
	check(body.basis.x.x<0 and body.basis.x.y>0,"Nose does not face upstream")
	check(tail.origin.is_equal_approx(body*Vector3(-0.29,0,0)),"Disconnected tail")
	fish.step(0.32,true,edge,false,1,0.32)
	var leap: Transform3D = fish.poses[fish._body][0]
	var crest := leap.origin+fish.position
	check(leap.origin.x<body.origin.x and crest.y>course.at(crest.x-start.x).y,"Missed surface leap")
	check(course.alarm[0]==0,"A quiet approach spooked the school")
	fish.step(0.4,true,edge,true,8,35)
	fish.step(0.4,true,edge,true,8,36)
	check(leap.is_equal_approx(fish.poses[fish._body][0]),"Reduced motion drifted")
	fish.step(0.32,true,edge,false,7,0.64)
	var dive: Transform3D = fish.poses[fish._body][0]
	check(course.alarm[0]>0.9 and dive.origin.y<leap.origin.y-0.8,"Fast approach did not disperse the school")
	fish.step(3,true,edge,false,0,3.64)
	check(course.alarm[0]==0,"The school did not settle")
	var bridge: Vector3 = row[1][5]
	var form: Array = Shoal.RUNS[course.ward]
	var period := course.metres[-1]+(int(form[2])-1)*0.73
	var t := (period*(1.0+0.31/course.alarm.size())-course.metres[5])/float(form[4])
	fish.step(0.35,true,bridge+4.1*Vector3.UP,false,9,t)
	var crossing: Transform3D = fish.poses[fish._body][0]
	check(course.alarm[0]==0 and crossing.origin.y< -0.65,"Fish breached the crossing or reacted to the deck")
	fish.step(0.05,true,bridge+Vector3.UP*30,false,0,t)
	check(fish._used>0 and fish._tail.visible_instance_count==0,"Distant tail detail not culled")
	fish.step(0.05,true,row[1][-1],false,0,1800000000.1)
	check(fish._used>0 and fish._used<=Shoal.BUDGET,"No fish at the mouth")

func _ready() -> void:
	add_child(fish)
	var atlas := _atlas()
	fish.setup(atlas)
	for row: Array in atlas.waterlines: _survey(row)
	fish.step(0.1,false,Vector3.ZERO,false,0,0)
	for batch: MultiMesh in [fish._body,fish._tail,fish._wake]:
		check(batch.visible_instance_count==0,"Visible indoors")
	fish.setup(atlas)
	_survey(atlas.waterlines[0])
	fish.step(0.1,true,Vector3.ZERO,false,0,10)
	check(not fish._active and fish._used==0,"Remote river still active")
	fish.setup({"waterlines":[]})
	check(fish._runs.is_empty(),"Old courses retained")
	print("River shoal: %d checks, %d failures" % [checks,failures])
	await Ljud.stoppa()
	await get_tree().create_timer(0.4).timeout
	get_tree().quit(1 if failures else 0)
