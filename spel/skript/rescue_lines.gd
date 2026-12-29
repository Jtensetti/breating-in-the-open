extends Node3D
## Three repairs to one old rescue line. Placement and discovery both come
## from the world. The trail is on local +Z, the foot at the local origin.
const Wards := preload("res://skript/wards.gd")
const OAK := Color("75452e")
const HONEY := Color("bb8051")
const TAR := Color("442e2a")
const WOOL := Color("fff0cb")
const COPPER := Color("d87b42")
const BLUE := Color("30719a")
const RED := Color("c73934")
const SHOW := 96.0
const DROP := 120.0

# One opaque draw per stop. Vertex alpha stores a wool bend weight
# (0–0.5), lantern glass (0.7), salt (0.8), or ordinary solid (1).
const FINISH := """
shader_type spatial;
render_mode cull_disabled;
global uniform float andning;
uniform float motion = 0.0;
uniform float wick = 0.0;
void vertex() {
	if (COLOR.a < 0.55 && motion > 0.0) {
		float loose = COLOR.a * 2.0;
		float wave = abs(andning) * sin(TIME * 3.2 - loose * 4.0 + VERTEX.x);
		vec2 radial = MODEL_MATRIX[3].xz;
		vec2 wind = radial / max(1.0, length(radial)) * andning;
		vec3 gust = transpose(mat3(MODEL_MATRIX)) * vec3(wind.x,0.0,wind.y);
		VERTEX += loose * motion * (gust * 0.16 + vec3(0.0,0.04,0.065) * wave);
	}
}
void fragment() {
	vec3 dye = OUTPUT_IS_SRGB ? COLOR.rgb : pow(max(COLOR.rgb,vec3(0.0)),vec3(2.2));
	float glow = 0.0;
	if (COLOR.a > 0.65 && COLOR.a < 0.85) {
		glow = COLOR.a < 0.75 ? wick : 1.05;
	}
	ALBEDO = dye;
	EMISSION = dye * (0.08 + glow);
	ROUGHNESS = 0.82;
	SPECULAR = 0.14;
}
"""

var _anchors: Array[Transform3D] = []
var _active := -1
var _post: MeshInstance3D
var _paint := ShaderMaterial.new()
var _b: Wards.Batch

# Preserve the regular workshop dialogue until the traveller brings evidence.
func reply(voice: String, seen: int) -> String:
	var bit: int
	match voice:
		"neighbour_2_1": bit = 1
		"white_fleece": bit = 2
		"lid_salt": bit = 4
		_: return ""
	if seen == 0:
		return ""
	if seen == 7:
		return voice + "_home"
	return voice + ("_wool" if (seen & bit) != 0 else "_trail")

func setup(atlas: Dictionary) -> void:
	_clear()
	_anchors.clear()
	var stops: Array = atlas.get("rescue_lines", [])
	if stops.size() != 3:
		return
	for stop in stops:
		var front: Vector3 = stop[1]
		_anchors.append(Transform3D(Basis(Vector3.UP.cross(front), Vector3.UP, front), stop[0]))
	_paint.shader = Shader.new()
	_paint.shader.code = FINISH

func _clear() -> void:
	if _post:
		_post.free()
		_post = null
	_active = -1

func step(_dt: float, outdoors: bool, p: Vector3, still: bool, seen: int, hour: float) -> void:
	# The stops are on separate layers, more than a stream radius apart.
	if _active >= 0 and p.distance_squared_to(_anchors[_active].origin) > DROP*DROP:
		_clear()
	if _post:
		_post.visible = outdoors
	if not outdoors:
		return
	if _active < 0:
		for i in _anchors.size():
			if p.distance_squared_to(_anchors[i].origin) <= SHOW*SHOW:
				_build(i)
				break
		if _active < 0:
			return
	var known := (seen & (1 << _active)) != 0
	var night := smoothstep(5.0, 7.0, absf(hour - 12.0))
	_paint.set_shader_parameter("wick", 0.45 + night if known else 0.0)
	_paint.set_shader_parameter("motion", 0.0 if still else 1.0)

func _build(index: int) -> void:
	_active = index
	_b = Wards.Batch.new()
	match index:
		0: _runner()
		1: _fork()
		2: _reel()
	_signal()
	_post = MeshInstance3D.new()
	_post.mesh = _b.finish(_paint)
	_b = null
	_post.extra_cull_margin = 0.35
	add_child(_post)
	_post.global_transform = _anchors[index]

# A shared rail hangs from all three supports. Leave real openings
# through the rings so their silhouettes survive against the sky.
func _signal() -> void:
	_b.box(Vector3(0,1.56,0.085),0.58,0.046,0.045,OAK)
	for i in [-1,0,1]:
		var hub := Vector3(i*0.215,1.393,0.16)
		_b.box(hub + Vector3(0,0.135,0),0.019,0.08,0.016,HONEY)
		_ring(hub)
	_strip(Vector3(0.43,1.6,0.145),Vector3(0.07,-0.72,0.08),0.071,0.48)
	var lamp := Vector3(-0.45,1.16,0.11)
	_b.box(lamp+Vector3.UP*0.3,0.012,0.073,0.012,TAR)
	_b.box(lamp,0.091,0.024,0.09,TAR)
	_b.course(lamp,0.078,0.068,0.17,Color("ffb050",0.7),6)
	_b.course(lamp+Vector3.UP*0.17,0.12,0.016,0.07,COPPER,6)
	for s in [-1,1]:
		_b.box(lamp+Vector3(s*0.073,0.088,0.026),0.009,0.088,0.009,TAR)

func _ring(hub: Vector3) -> void:
	# Return the rim all the way around so the copper also reads edge-on.
	var depth := Vector3.FORWARD*0.022
	var prev := Vector3.RIGHT
	for j in 12:
		var angle := TAU*(j+1)/12
		var edge := Vector3(cos(angle),sin(angle),0)
		var a := hub + prev*0.096
		var b := hub + edge*0.096
		var c := hub + edge*0.068
		var d := hub + prev*0.068
		var tint := COPPER.lightened(0.24) if j in [1,2,7] else COPPER
		_b.face(a,b,c,d,tint)
		_b.face(d+depth,c+depth,b+depth,a+depth,tint)
		_b.face(b,a,a+depth,b+depth,COPPER)
		_b.face(d,c,c+depth,d+depth,COPPER.darkened(0.25))
		prev = edge

func _strip(start: Vector3, fall: Vector3, width: float, flex: float) -> void:
	var hem := Vector3(-fall.y,fall.x,0).normalized()*width
	var a := start
	for j in 8:
		var t := (j+1)/8.0
		var b := start + fall*t + Vector3(0,-0.064,0.045)*sin(t*PI)
		_b.face(a-hem,b-hem,b+hem,a+hem,Color(BLUE if j == 6 else WOOL,flex*t*0.5))
		for k in [1,4]:
			var n: int = _b.colours.size()-k
			_b.colours[n].a = flex*j/16.0
		a = b

func _runner() -> void:
	# One upturned runner, its snapped rails still lashed together.
	_b.box(Vector3(0,0.91,0),0.084,0.91,0.052,OAK)
	_b.beam(Vector3(0,1.8,0),Vector3(-0.11,2.1,0),0.074,OAK)
	_b.beam(Vector3(-0.11,2.08,0),Vector3(-0.33,2.22,0),0.063,HONEY)
	for i in 3:
		var root := Vector3(0.035*i,1.81,0)
		_b.beam(root,root+Vector3(0.042*i,0.2-0.045*i,0),0.019,HONEY)
	for s in [-1,1]:
		_b.beam(Vector3(s*0.31,0.025,0),Vector3(0,0.53,0),0.046,TAR)
	_b.box(Vector3(-0.16,1.05,0),0.34,0.035,0.05,HONEY)
	_b.box(Vector3(-0.23,0.85,0.075),0.15,0.24,0.032,BLUE)
	_b.box(Vector3(-0.23,0.66,0.11),0.15,0.024,0.012,WOOL)
	var cuff := Vector3(0.104,1.084,0.156)
	_b.beam(cuff,Vector3(0,1.21,0.05),0.013,TAR)
	_b.box(cuff,0.087,0.047,0.052,WOOL)
	_b.box(cuff+Vector3.DOWN*0.138,0.084,0.105,0.052,RED)
	_b.box(cuff+Vector3.DOWN*0.251,0.067,0.026,0.047,RED)
	_b.beam(cuff+Vector3(0.065,-0.09,0),cuff+Vector3(0.141,-0.152,0),0.035,RED)

func _fork() -> void:
	_b.beam(Vector3(0,0,0),Vector3(0,1.8,0),0.075,OAK)
	for s in [-1,1]:
		_b.beam(Vector3(0,1.73,0),Vector3(0.43*s,2.33,-0.04),0.046,OAK)
		_b.beam(Vector3(0.26*s,2.09,-0.02),Vector3(0.49*s,2.15,0),0.029,HONEY)
		_strip(Vector3(0.404*s,2.28,0),Vector3(0.44*s,-1.03,-0.42),0.091,1.0)
	for h in [0.26,0.34,1.76,1.84]:
		_b.course(Vector3(0,h,0),0.118,0.118,0.063,HONEY,8)

func _reel() -> void:
	# The line broke. Its old spool is now a weighted base.
	_b.box(Vector3(0,0.96,0),0.077,0.96,0.071,TAR)
	_b.course(Vector3(0,0,0),0.45,0.45,0.105,OAK,12)
	for i in 9:
		var y := 0.105+i*0.064
		_b.course(Vector3(0,y,0),0.32,0.34,0.04,HONEY,10)
		_b.course(Vector3(0,y+0.04,0),0.34,0.32,0.024,HONEY.darkened(0.27),10)
	_b.course(Vector3(0,0.681,0),0.45,0.45,0.105,OAK,12)
	for h in [0.105,0.786]:
		_b.course(Vector3(0,h,0),0.451,0.04,0.009,HONEY,12)
	for x in [-0.16,0.0,0.16]:
		var root := Vector3(x,0.795,0.19)
		_b.course(root,0.098,0.017,0.39-absf(x),Color("ff8235",0.8),5)
	_b.course(Vector3(0,1.87,0),0.137,0.012,0.33,Color("ff9c36",0.8),5)
