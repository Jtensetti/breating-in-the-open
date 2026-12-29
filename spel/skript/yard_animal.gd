extends Node3D
## Ground wildlife for the twelve coastal yards. Local -Z is forward.
## One skinned surface, with feet driven by the caller's distance phase.
enum { HARE, OTTER, MARTEN, FOX }
# Body plan, back, throat, ear and foot markings. In ward order.
const COATS := [
	[HARE,   "d7e4ea", "fff8e6", "495476"], # ice flecks
	[OTTER,  "795239", "ffdc94", "322d37"], # peat
	[MARTEN, "997058", "ffca69", "412d41"], # cliff
	[FOX,    "e69b4a", "fff3d4", "783d32"], # salt
	[MARTEN, "5b4a4b", "edbd9b", "292238"], # quarry
	[HARE,   "d2845a", "ffdda5", "71434a"], # clay
	[MARTEN, "4c4148", "f58b52", "201d29"], # clinker
	[FOX,    "cb7643", "ffda84", "472a30"], # dry flats
	[HARE,   "a97142", "f7d8ac", "443245"], # orchard
	[OTTER,  "48616a", "f2dfb6", "272539"], # reed beds
	[MARTEN, "52707c", "f3e8cd", "25334a"], # glass cliff
	[HARE,   "afbdcd", "fff0cf", "3e4656"], # moraine
]
const INK := Color("201928")
const UP := Basis(Vector3.RIGHT, -PI/2)
const DOWN := Basis(Vector3.RIGHT, PI/2)
const CM := 0.01
# Shoulder height, half stride and reach from the centre to each hip in cm.
const FRAME := [Vector3(19,9,12), Vector3(12,5,14), Vector3(16,7,14), Vector3(24,11,13)]
var _rig: Skeleton3D
var _head: int
var _tail: int
var _ears: Array[int] = []
var _legs: Array[int] = []
var _kind: int
var _frame: Vector3
var _fur: Color
var _bib: Color
var _socks: Color

# Build in centimetres about neutral joint locations. Store rest offsets
# relative to the parent so all geometry can share a single bind pose.
class Coat:
	var rig := Skeleton3D.new()
	var at := PackedVector3Array()
	var tool := SurfaceTool.new()
	var count := 0

	func _init() -> void:
		tool.begin(Mesh.PRIMITIVE_TRIANGLES)

	func joint(label: String, p: Vector3, parent: int = 0) -> int:
		var bone := rig.get_bone_count()
		rig.add_bone(label)
		at.append(p)
		if bone > 0:
			rig.set_bone_parent(bone, parent)
			p -= at[parent]
		rig.set_bone_rest(bone, Transform3D(Basis.IDENTITY, p * CM))
		return bone

	# Cross sections along +Z. Each ring gives station, rise and two radii.
	func shape(bone: int, centre: Vector3, rings: Array[Vector4], top: Color, bottom: Color,
			axes := Basis.IDENTITY, sides := 8) -> void:
		var base := count
		for i in rings.size():
			var r := rings[i]
			var slope := rings[mini(i+1,rings.size()-1)] - rings[maxi(i-1,0)]
			for j in sides:
				var x := cos(TAU*j/sides)
				var y := sin(TAU*j/sides)
				var normal := Vector3(-y*maxf(r.z,0.01),x*maxf(r.w,0.01),0).cross(
					Vector3(x*slope.z,slope.y+y*slope.w,slope.x)).normalized()
				tool.set_normal(axes * normal)
				tool.set_color(bottom if y < -0.3 else top)
				tool.set_bones(PackedInt32Array([bone,0,0,0]))
				tool.set_weights(PackedFloat32Array([1.,0.,0.,0.]))
				tool.add_vertex((at[bone] + centre + axes * Vector3(r.z*x,r.y+r.w*y,r.x)) * CM)
				count += 1
				if i == 0: continue
				var a := base + (i-1)*sides + j
				var b := base + (i-1)*sides + (j+1)%sides
				if r.z > 0.0:
					tool.add_index(a)
					tool.add_index(a+sides)
					tool.add_index(b+sides)
				if rings[i-1].z > 0.0:
					tool.add_index(a)
					tool.add_index(b+sides)
					tool.add_index(b)

	func tuft(bone: int, centre: Vector3, r: Vector3, colour: Color, sides := 6) -> void:
		shape(bone,centre,[Vector4(-r.z,0,0,0), Vector4(-0.45*r.z,0,0.88*r.x,0.88*r.y),
			Vector4(0.38*r.z,0,0.92*r.x,0.92*r.y),Vector4(r.z,0,0,0)],colour,colour,Basis.IDENTITY,sides)

	func finish() -> void:
		rig.reset_bone_poses()
		var skin := MeshInstance3D.new()
		var material := StandardMaterial3D.new()
		material.vertex_color_use_as_albedo = true
		material.vertex_color_is_srgb = true
		material.roughness = 0.88
		tool.set_material(material)
		skin.mesh = tool.commit()
		skin.custom_aabb = AABB(Vector3(-0.48,-0.05,-0.5),Vector3(0.96,0.82,1.15))
		skin.skin = rig.create_skin_from_rest_transforms()
		skin.skeleton = NodePath("..")
		rig.add_child(skin)

func setup(ward: int) -> void:
	if _rig:
		_rig.free()
	_legs.clear()
	_ears.clear()
	var dyes: Array = COATS[ward]
	_kind = dyes[0]
	_frame = FRAME[_kind]
	_fur = Color(dyes[1])
	_bib = Color(dyes[2])
	_socks = Color(dyes[3])
	var model := Coat.new()
	_rig = model.rig
	model.joint("Chest",Vector3.ZERO)
	var rise: float = [10., 6., 7., 8.][_kind]
	var width: float = [10., 8., 7., 8.][_kind]
	var depth: float = [11., 6.5, 7., 8.5][_kind]
	var length := _frame.z
	var y := _frame.x
	model.shape(0,Vector3.UP*y,[Vector4(-length-7,rise*0.54,0,0),
		Vector4(-length,rise*0.32,width*0.85,depth), Vector4(0,2,width,depth*0.96),
		Vector4(length,3,width,depth),Vector4(length+7,2,width*0.73,depth*0.72),
		Vector4(length+10,1,0,0)],_fur,_bib,Basis.IDENTITY,12)
	_head = model.joint("Nape",Vector3(0,y+rise*0.77,-length-2))
	_tail = model.joint("Brush",Vector3(0,y+3,length+6))
	_face(model)
	_brush(model)
	for rear in [false,true]:
		for side: int in [-1,1]:
			_leg(model,side,rear,width)
	model.finish()
	add_child(_rig)
	pose(0.,0.,0.,true)

func _face(model: Coat) -> void:
	var nose: float = [17.,17.,18.,22.][_kind]
	var brow := 10.0 if _kind==HARE else 8.0
	var jaw := 5.9 if _kind==OTTER else 3.8
	model.shape(_head,Vector3.ZERO,[Vector4(-nose,-2,0,0),Vector4(-nose+2,-2,jaw,3.8),
		Vector4(-10,1,7.8,brow*0.83),Vector4(-5,2,8.2,brow),Vector4(1,1,6.6,brow*0.74),
		Vector4(5,-2,0,0)],_fur,_bib,Basis.IDENTITY,12)
	model.tuft(_head,Vector3(0,-1,-nose),Vector3(2.2,1.55,1.35),INK)
	for side: int in [-1,1]:
		var eye := Vector3(side*6.48,3.5,-11.2)
		model.tuft(_head,eye,Vector3(1.7,1.96,2.1),_socks)
		model.tuft(_head,eye+Vector3(side*0.54,0.12,-0.53),Vector3(1.43,1.65,1.67),INK,8)
		model.tuft(_head,eye+Vector3(side*1.35,0.77,-1.62),Vector3.ONE*0.48,Color.WHITE)
		model.tuft(_head,Vector3(side*jaw*0.53,-2.8,-nose+2.6),Vector3(jaw*0.69,2.65,2.84),_bib)
		if _kind == MARTEN or _kind == FOX:
			model.tuft(_head,Vector3(side*6.6,-1.4,-5.7),Vector3(3.2,3.2,4.7),_bib)
		var ear := model.joint("Ear%d" % (side+1),model.at[_head]+Vector3(4.5*side,brow*0.73,-4),_head)
		_ears.append(ear)
		var h: float = [19.,4.5,7.,14.][_kind]
		var w: float = [3.,2.8,3.7,5.6][_kind]
		var peak: float = [0.86,0.66,0.65,0.38][_kind]
		model.shape(ear,Vector3.ZERO,[Vector4(-2,0,0,0),Vector4(1,0,w*0.8,2.1),
			Vector4(h*0.45,0,w,1.8),Vector4(h*0.82,0,w*peak,1.3),
			Vector4(h,0,0,0)],_socks,_fur,UP)
		model.shape(ear,Vector3.FORWARD*1.48,[Vector4(0,0,0,0),Vector4(0.32*h,0,w*0.71,0.74),
			Vector4(h*0.81,0,0,0)],Color("e59982"),_socks,UP,6)

func _brush(model: Coat) -> void:
	match _kind:
		HARE:
			model.tuft(_tail,Vector3(0,2,6),Vector3(6,7,7),_bib,8)
		OTTER:
			model.shape(_tail,Vector3.ZERO,[Vector4(-3,0,0,0),Vector4(3,-1,6,5),
				Vector4(12,-5,4,3.5),Vector4(22,-8,2.7,2.2),Vector4(32,-10,0,0)],_fur,_socks)
		MARTEN:
			model.shape(_tail,Vector3.ZERO,[Vector4(-3,0,0,0),Vector4(4,-2,3.8,4),
				Vector4(15,-7,5.5,5),Vector4(25,-8,5.7,6),Vector4(36,-4,0,0)],_socks,_fur)
		FOX:
			model.shape(_tail,Vector3.ZERO,[Vector4(-4,0,0,0),Vector4(6,-2,4,4),
				Vector4(18,-7,8,7.7),Vector4(24,-7,8.5,8),Vector4(31,-4,0,0)],_fur,_socks)
			model.shape(_tail,Vector3.ZERO,[Vector4(24,-6,0,0),Vector4(28,-5,6.1,5.4),
				Vector4(38,1,0,0)],_bib,_bib)

func _leg(model: Coat, side: int, rear: bool, width: float) -> void:
	var leg := str(_legs.size())
	var origin := Vector3(side*width*0.7,_frame.x,_frame.z if rear else -_frame.z)
	var hip := model.joint("Hip"+leg,origin)
	_legs.append(hip)
	var length := (_frame.x-2.)*0.59
	var knee := model.joint("Knee"+leg,origin+Vector3.DOWN*length,hip)
	var foot := model.joint("Foot"+leg,origin+Vector3.DOWN*length*2.,knee)
	var width_at_hip := 6.6 if _kind == HARE and rear else (4.6 if rear else 3.7)
	model.shape(hip,Vector3.ZERO,[Vector4(-5,0,0,0),Vector4(0,0,width_at_hip,width_at_hip),
		Vector4(length*0.84,0,3,3),Vector4(length+2,0,0,0)],_fur,_fur,DOWN)
	model.shape(knee,Vector3.ZERO,[Vector4(-2,0,0,0),Vector4(0,0,2.7,3.1),
		Vector4(length,0,1.9,2.),Vector4(length+1.6,0,0,0)],_socks,_socks,DOWN,6)
	var toe := 6.1 if (_kind==HARE and rear) else 4.3
	model.tuft(foot,Vector3(0,0,-toe*0.4),Vector3(2.85,2.17,toe),_bib if _kind==HARE else _socks,8)

func _pitch(bone: int, angle: float) -> void:
	_rig.set_bone_pose_rotation(bone,Quaternion(Vector3.RIGHT,angle))

func pose(phase: float, travel: float, alert: float, still: bool) -> void:
	if not _rig: return
	var t := 0.0 if still else phase
	var run := 0.0 if still else clampf(travel,0.,1.)
	var watch := clampf(alert,0.,1.)
	var bob := sin(t*2.)*0.75*run
	if _kind == HARE: bob = run*(1.-cos(t))*1.4
	_rig.set_bone_pose_position(0,Vector3.UP*bob*CM)
	var nod := lerpf(-0.61,0.31,maxf(watch,run*0.67)) + sin(t)*0.065
	var scan := sin(t)*watch*(1.-run)*0.23
	_rig.set_bone_pose_rotation(_head,Quaternion(Vector3.UP,scan)*Quaternion(Vector3.RIGHT,nod))
	for i in 2:
		var side := 2*i-1
		var sweep := lerpf(0.48,0.06,watch)+run*0.44+0.08*sin(2*t+side)
		_rig.set_bone_pose_rotation(_ears[i],Quaternion(Vector3.BACK,-side*(0.24+0.18*watch))*Quaternion(Vector3.RIGHT,sweep))
	_rig.set_bone_pose_rotation(_tail,Quaternion(Vector3.UP,sin(t)*0.25)*Quaternion(Vector3.RIGHT,-0.33*watch-0.09*run))
	for i in 4:
		var hip := _legs[i]
		var gait := t+PI*int(i==1 or i==2)
		if _kind == HARE: gait = t+PI*int(i>=2)+0.18*float(i%2)
		# Swing towards -Z while lifted. Counter-rotate each foot so its sole stays level.
		var stride := -run*_frame.y*cos(gait)
		var lift := run*maxf(0.,sin(gait))*_frame.y*0.42
		var drop := _frame.x-2.+bob-lift
		var aim := atan2(stride,drop)
		var bend := acos(clampf(Vector2(drop,stride).length()/((_frame.x-2.)*1.18),0.,1.))
		if i<2: bend = -bend
		_pitch(hip,aim+bend)
		_pitch(hip+1,-2.*bend)
		_pitch(hip+2,bend-aim)
