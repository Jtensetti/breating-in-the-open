extends Node3D
## Town tools and work surfaces. Position, material transfer and credit all
## come from the simulation. These meshes add no collision or interaction.
const OAK := Color("75402f")
const SLATE := Color("3b3040")
const RIM := Color("cc733d")
const GOLD := Color("f6bd63")
const WATER := Color("1684cf")
const ICE := Color("84ceff")
const SNOW := Color("dff9ff")
const WOOD := 0
const METAL := 1
const WET := 2
const COLD := 3
const LIGHT := 4
const CLOTH := 5
const SHADE := """
shader_type spatial;
#include "res://skuggor/ljus.gdshaderinc"
global uniform float rorelse;
varying vec3 tint;
varying vec3 point;
varying float kind;
varying float flat_lay;
void vertex() {
    tint = COLOR.rgb;
    flat_lay = abs(normalize(MODEL_NORMAL_MATRIX * NORMAL).y);
    kind = INSTANCE_CUSTOM.x;
    // Radial boards meet along their entire edge, even on the inside ring.
    VERTEX.x *= 1.0 + VERTEX.z * INSTANCE_CUSTOM.y;
    point = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
    if (kind > 4.5 && kind < 5.5) {
        float motion = sin(2.2 * TIME + dot(point.xz, vec2(0.61, 0.39)));
        VERTEX.x += (0.5 - VERTEX.y) * 0.13 * motion * rorelse;
    }
}
void fragment() {
    vec3 c = tint;
    float bright = 0.0;
    ROUGHNESS = 0.86;
    SPECULAR = 0.12;
    if (kind < 0.5) {
        // Boards also serve as paving, snow and banners. Brush them like the rest
        // of the land, and stretch the strokes along the grain on upright boards.
        c = penslat(c, flat_lay > 0.35 ? point.xz * 0.23 : vec2((point.x + point.z) * 0.11, point.y * 0.9), 0.24);
    } else if (kind < 1.5) {
        ROUGHNESS = 0.35;
        SPECULAR = 0.52;
        METALLIC = 0.38;
    } else if (kind < 2.5) {
        float wave = 0.5 * (sin(point.x * 17.0 + TIME * rorelse * 2.0)
                      + cos(point.z * 13.0 - TIME * rorelse * 1.3));
        c = mix(c, vec3(0.65, 0.99, 1.0), smoothstep(-0.2, 1.0, wave));
        ROUGHNESS = 0.16;
        SPECULAR = 0.65;
        bright = 0.32;
    } else if (kind < 3.5) {
        c = mix(c, vec3(0.94, 1.0, 1.0), 0.34 + 0.17 * sin(dot(point, vec3(13.0, 36.0, 16.0))));
        ROUGHNESS = 0.21;
        SPECULAR = 0.6;
        bright = 0.23;
    } else if (kind < 4.5) {
        bright = 1.55;
    } else {
        c = penslat(c, flat_lay > 0.35 ? point.xz * 0.4 : vec2(point.x + point.z, point.y) * 0.4, 0.2);
        bright = 0.12;
    }
    ALBEDO = lin(c);
    EMISSION = ALBEDO * bright;
}
void light() {
    DIFFUSE_LIGHT += malat(NORMAL, LIGHT, ATTENUATION, LIGHT_COLOR, LIGHT_IS_DIRECTIONAL, VIEW_MATRIX);
    if (kind > 0.5 && kind < 3.5) {
        float s = pow(max(0.0, dot(NORMAL, normalize(LIGHT + VIEW))), 42.0);
        SPECULAR_LIGHT += ATTENUATION * LIGHT_COLOR * 0.26 * s;
    }
}
"""

var _places: Array = []
var _active := -1
var _site: Node3D
var _result: Node3D
var _last := Vector3.INF
var _material := ShaderMaterial.new()
var _shapes: Array[Mesh] = []
var _batches := {}

func _ready() -> void:
	var shader := Shader.new()
	shader.code = SHADE
	_material.shader = shader
	_shapes.append(BoxMesh.new())
	for top: float in [0.5, 0.22]:
		var cylinder := CylinderMesh.new()
		cylinder.radial_segments = 10
		cylinder.rings = 0
		cylinder.height = 1.0
		cylinder.top_radius = top
		cylinder.bottom_radius = 0.5
		_shapes.append(cylinder)

func clear_sites() -> void:
	_unload()
	_places.clear()
	_last = Vector3.INF

func _unload() -> void:
	if _site:
		_site.queue_free()
		_site = null
	_result = null
	_active = -1

func tick(game: Node3D, p: Vector3) -> void:
	if not game.inne or not visible:
		if _site:
			_unload()
			_last = Vector3.INF
		return
	if _places.is_empty():
		_places = game.varld.worksites()
	# The two radii avoid rebuilding the meshes at a single boundary.
	if p.distance_squared_to(_last) >= 4.0:
		_last = p
		if _site and p.distance_squared_to(_site.position) > 88.0 * 88.0:
			_unload()
		if not _site:
			for i in _places.size():
				var points: Array = _places[i]
				if p.distance_squared_to(points[2]) < 72.0 * 72.0:
					_spawn(i, points[0], points[1], points[2])
					break
	# Completion can arrive from the journal even when nobody moves.
	if _result:
		_result.visible = game.varld.worksite_done(_active)

func _spawn(i: int, water: Vector3, frost: Vector3, tile: Vector3) -> void:
	_active = i
	_site = Node3D.new()
	_site.name = ["BakeTray", "NetRack", "SledRails", "RainGauge"][i]
	_site.position = tile
	add_child(_site)
	_supply(water - tile, false)
	_supply(frost - tile, true)
	_plate()
	_work(i, false)
	if i != 0:
		_square(i, Vector3(-1,0,13))
	_flush(_site)
	_result = Node3D.new()
	_result.name = "Completed"
	_site.add_child(_result)
	_work(i, true)
	for x in [-0.71, 0.71]:
		_part(Vector3(x,0.12,0.94),Vector3(0.3,0.03,0.05),GOLD,LIGHT)
	_flush(_result)

# Group by shared primitive. A whole site uses at most six draw batches.
func _part(p: Vector3, size: Vector3, color: Color, kind := WOOD, mesh := 0, axes := Basis.IDENTITY, taper := 0.) -> void:
	if not _batches.has(mesh):
		_batches[mesh] = []
	_batches[mesh].append([Transform3D(axes * Basis.from_scale(size),p),color,kind,taper])

func _rod(a: Vector3, b: Vector3, width: float, color: Color, kind := WOOD) -> void:
	var axis := b-a
	var rot := Basis(Quaternion(Vector3.UP,axis.normalized()))
	_part((a+b)*0.5,Vector3(width,axis.length(),width),color,kind,0,rot)

func _flush(parent: Node3D) -> void:
	for key in _batches:
		var items: Array = _batches[key]
		var mesh := MultiMesh.new()
		mesh.transform_format = MultiMesh.TRANSFORM_3D
		mesh.use_colors = true
		mesh.use_custom_data = true
		mesh.mesh = _shapes[key]
		mesh.instance_count = items.size()
		for j in items.size():
			mesh.set_instance_transform(j,items[j][0])
			mesh.set_instance_color(j,items[j][1])
			mesh.set_instance_custom_data(j,Color(float(items[j][2]),float(items[j][3]),0))
		var group := MultiMeshInstance3D.new()
		group.multimesh = mesh
		group.material_override = _material
		parent.add_child(group)
	_batches.clear()

func _supply(p: Vector3, frost: bool) -> void:
	# Sunk into the pavement. The open top shows the material in profile
	# as well as from above, even with no nearby quest selected.
	var w := 0.66 if frost else 0.94
	_part(p+Vector3.UP*0.145,Vector3(w*2.0,0.30,1.02),SLATE)
	for s in [-1.0,1.0]:
		_part(p+Vector3(s*w,0.31,0),Vector3(0.095,0.59,1.02),OAK)
		for j in 3:
			_part(p+Vector3(0,0.17+0.157*j,s*0.478),Vector3(2*w,0.145,0.07),OAK.lightened(0.061*j))
		_part(p+Vector3(0,0.57,s*0.482),Vector3(w*2+0.08,0.055,0.083),RIM,METAL)
		for side in [-1.0,1.0]:
			_part(p+Vector3(s*(w-0.13),0.315,side*0.532),Vector3(0.064,0.52,0.046),RIM,METAL)
	if frost:
		for j in 3:
			var q := p+Vector3((j-1)*0.38,0.49,0.03)
			var axes := Basis(Vector3.UP,0.15*(j-1)) * Basis(Vector3.RIGHT,0.13*(1-j))
			var h := 0.69 if j == 1 else 0.51
			_part(q,Vector3(0.36,h,0.68),ICE,COLD,0,axes)
			_part(q+axes.y*(0.5*h),Vector3(0.36,0.06,0.68),SNOW,COLD,0,axes)
		for j in 3:
			var ray := Vector3.RIGHT.rotated(Vector3.BACK,PI*j/3.0)*0.18
			_rod(p+Vector3(0,0.33,0.526)-ray,p+Vector3(0,0.33,0.526)+ray,0.029,SNOW,COLD)
	else:
		_part(p+Vector3.UP*0.55,Vector3(1.79,0.069,0.91),WATER,WET)
		# A bent, copper-lined inlet lets a short stream fall onto the surface.
		_part(p+Vector3(-0.63,0.54,-0.43),Vector3(0.17,0.95,0.17),SLATE,WOOD,1)
		_rod(p+Vector3(-0.63,0.98,-0.43),p+Vector3(-0.51,0.92,0),0.134,RIM,METAL)
		_part(p+Vector3(-0.51,0.74,0),Vector3(0.055,0.38,0.055),Color("8bdafa"),WET,1)
		for j in 2:
			for i in 6:
				var z := 0.53
				var a := Vector3(-0.55+0.18*i,0.24+j*0.14+sin(i*PI*0.5)*0.045,z)
				var b := Vector3(-0.37+0.18*i,0.24+j*0.14+sin((i+1)*PI*0.5)*0.045,z)
				_rod(p+a,p+b,0.038,ICE,WET)

func _plate() -> void:
	# A low two-metre plate. Everything above ankle height stands
	# behind the northern edge so the whole test surface stays accessible.
	_part(Vector3(0,0.03,0),Vector3(2,0.07,2),SLATE)
	for s in [-1.0,1.0]:
		_part(Vector3(s*0.94,0.069,0),Vector3(0.12,0.055,2),RIM,METAL)
		_part(Vector3(0,0.069,s*0.94),Vector3(1.76,0.055,0.12),RIM,METAL)
		for t in [-1.0,1.0]:
			_part(Vector3(0.94*s,0.105,0.94*t),Vector3(0.074,0.03,0.074),GOLD,METAL,1)

func _work(i: int, done: bool) -> void:
	match i:
		0: _bake(done)
		1: _nets(done)
		2: _sled(done)
		3: _gauge(done)

func _bake(done: bool) -> void:
	if done:
		for j in 3:
			var x := 0.5*(j-1)
			_part(Vector3(x,0.17,0),Vector3(0.41,0.14,0.76),Color("e58738"),WOOD,2)
			for k in 3:
				_part(Vector3(x,0.243,(k-1)*0.11),Vector3(0.15,0.017,0.035),GOLD,WOOD,0,Basis(Vector3.UP,0.27))
		return
	_part(Vector3(0,0.081,0),Vector3(1.62,0.028,1.33),Color("9b4e38"),METAL)
	for j in 7:
		_part(Vector3((j-3)*0.22,0.1,0),Vector3(0.067,0.019,1.06),SLATE)
	for s in [-1.0,1.0]:
		_part(Vector3(0,0.113,s*0.61),Vector3(1.63,0.058,0.055),GOLD,METAL)
		_part(Vector3(s*0.78,0.11,0),Vector3(0.055,0.05,1.25),GOLD,METAL)
	# Copper lid propped against the back of the tray.
	var tilt := Basis(Vector3.RIGHT,1.12)
	_part(Vector3(0,0.52,-1.34),Vector3(1.67,0.08,1.03),RIM,METAL,0,tilt)
	_part(Vector3(0,0.61,-1.19),Vector3(0.38,0.14,0.12),OAK)

func _nets(done: bool) -> void:
	if done:
		for j in 6:
			_part(Vector3(-0.7+j*0.28,0.62+0.13*sin(j*2.0),-1.09),Vector3(0.082,0.21,0.089),SNOW,COLD,2)
		_part(Vector3(0,0.086,0),Vector3(1.47,0.028,1.47),WATER,WET,1)
		return
	for s in [-1.0,1.0]:
		_part(Vector3(s*0.94,0.93,-1.17),Vector3(0.094,1.87,0.094),OAK)
		_part(Vector3(s*0.94,1.86,-1.17),Vector3(0.16,0.11,0.16),GOLD,METAL,1)
	_part(Vector3(0,1.78,-1.17),Vector3(1.99,0.08,0.08),OAK)
	# A sagging diamond net with copper floats.
	for j in 9:
		var x := 0.225*(j-4)
		var dip := 0.19*(1.0-x*x)
		_part(Vector3(x,1.75-dip,-1.17),Vector3(0.089,0.15,0.089),GOLD,METAL,1)
		for side in [-1.0,1.0]:
			var dx: float = minf(0.94-side*x,1.12)
			var a := Vector3(x,1.77-dip,-1.17)
			_rod(a,a+Vector3(dx*side,-dx,0.014*side),0.021,Color("d9b786"))
	for j in 5:
		_part(Vector3((j-2)*0.3,0.078,0),Vector3(0.05,0.022,1.49),Color("37898d"),METAL)

func _sled(done: bool) -> void:
	if done:
		_part(Vector3(0,0.082,0),Vector3(1.65,0.03,1.63),ICE,COLD)
		for s in [-1.0,1.0]:
			_part(Vector3(s*0.51,0.14,0),Vector3(0.083,0.031,1.64),SNOW,COLD)
		return
	for s in [-1.0,1.0]:
		_part(Vector3(s*0.51,0.097,0),Vector3(0.12,0.057,1.85),GOLD,METAL)
		_rod(Vector3(s*0.51,0.1,-0.92),Vector3(s*0.51,0.21,-1.09),0.087,RIM,METAL)
		_rod(Vector3(s*0.51,0.21,-1.09),Vector3(s*0.51,0.44,-1.16),0.087,RIM,METAL)
		_rod(Vector3(s*0.51,0.44,-1.16),Vector3(s*0.51,0.61,-1.03),0.087,GOLD,METAL)
	_part(Vector3(0,0.58,-1.06),Vector3(1.19,0.082,0.078),OAK)
	for j in 5:
		_part(Vector3(0,0.074,0.33*(j-2)),Vector3(1.42,0.015,0.09),Color("90624c"))

func _gauge(done: bool) -> void:
	if done:
		_part(Vector3(0,0.61,-1.13),Vector3(0.36,1.07,0.19),WATER,WET,1)
		for j in 4:
			_part(Vector3((j-1.5)*0.34,0.081,0),Vector3(0.23,0.028,1.43),ICE,WET)
		return
	_part(Vector3(0,0.74,-1.31),Vector3(0.42,1.48,0.33),SLATE)
	for s in [-1.0,1.0]:
		_part(Vector3(s*0.29,0.77,-1.21),Vector3(0.092,1.54,0.23),RIM,METAL)
	for j in 7:
		_part(Vector3(0.23,0.2+0.17*j,-1.065),Vector3(0.21 if j%2==0 else 0.12,0.04,0.035),GOLD,METAL)
	_part(Vector3(0,1.55,-1.39),Vector3(0.76,0.38,0.76),RIM,METAL,2,Basis(Vector3.RIGHT,PI))
	_part(Vector3(0,1.752,-1.39),Vector3(0.65,0.032,0.65),SLATE,WOOD,1)
	for j in 4:
		_part(Vector3((j-1.5)*0.34,0.076,0),Vector3(0.28,0.02,1.53),Color("8b503b"),METAL)

# The homes share an existing circle of nine buildings. Keep paving flush,
# tie every overhead line to those roofs and leave the fire unobstructed.
const TAR := Color("493041")
const REED := Color("f1d89d")
const RED := Color("ca3f2a")
const TEAL := Color("327879")
const ASH := Color("54465b")
const DUSK := Color("8c7e83")
const LAMP := Color("ffbf5d")

func _square(home: int, centre: Vector3) -> void:
	var summit := centre+Vector3.UP*7.9
	var lines: Array[Vector3] = []
	_paving(home,centre)
	for n in 9:
		var angle := TAU*n/9.0+0.35
		var axis := Basis(Vector3.UP,-angle-PI*0.5)
		var house := centre-axis.z*27.0
		var rise: float = [4.1,5.75,4.7,6.45,3.8,5.4,7.6,4.85,6.1][n]
		if home == 2:
			rise += 1.38
		_roofline(home,house,axis,rise,n)
		var anchor := house+Vector3.UP*rise
		lines.append(anchor)
		var line := 1.37 if n%2 else 1.05
		for j in 15:
			var a := _sag(summit,anchor,j/15.0,line)
			var b := _sag(summit,anchor,(j+1)/15.0,line)
			_rod(a,b,0.038,REED)
			if j < 1:
				continue
			if home == 3:
				if j in [3,13]: _lamp(a,0.34)
				continue
			if home == 2:
				# Watch crews hoist short red wind tails in pairs.
				if j in [4,11]:
					_lamp(a,0.29)
				elif j in [6,7,8]:
					var stripe := Basis(Vector3.UP,-angle)
					var length := 1.95 if j == 7 else 1.27
					_part(a-Vector3.UP*length*0.5,Vector3(0.34,length,0.06),RED if j == 7 else SNOW,CLOTH,0,stripe)
				continue
			if (j+n)%5 == 0:
				_lamp(a,0.33)
			elif n%3 != 1 or j < 5 or j > 11:
				var sizes := Vector3(0.94,1.02 if j%3 else 0.63,0.036)
				var tint: Color = [TEAL,REED,Color("7abfc7"),Color("ed9a46"),TEAL][(j+n*2)%5]
				var cloth_axis := Basis(Vector3.UP, -angle)
				_part(a-Vector3.UP*sizes.y*0.5,sizes,tint,CLOTH,0,cloth_axis)
				for side in [-1.0,1.0]:
					_part(a+cloth_axis.x*0.36*side,Vector3(0.047,0.156,0.072),OAK,WOOD,0,cloth_axis)
		if home == 1 and n%3 == 1:
			_drying_net(summit,anchor,line)
	if home == 3:
		for n in [0,2,4,6,8]:
			_shade(summit,lines[n],lines[(n+1)%9],n)
	match home:
		1: _skiff(summit)
		2: _rescue_beacon(summit)
		3: _wind_chime(summit)

# Alternating high sails leave open strips of sky between the market stalls.
# The copper eyelets hang from the same ropes that carry the village chimes.
func _shade(hub: Vector3, left: Vector3, right: Vector3, n: int) -> void:
	var slope := 1.05 if n == 8 else 1.37
	var strips := 12
	var z := (left+right)*0.5-hub
	z.y = 0.
	z = z.normalized()
	var x := Vector3.UP.cross(z)
	var a := _sag(hub,left,0.36,1.05)
	var b := _sag(hub,right,0.36,slope)
	for j in strips:
		var t := 0.36+0.49*(j+1)/strips
		var p := _sag(hub,left,t,1.05)
		var q := _sag(hub,right,t,slope)
		var span := ((b-a)+(q-p))*0.5
		var along := ((p-a)+(q-b))*0.5
		var normal := along.cross(span).normalized()
		if normal.y < 0.: normal = -normal
		var frame := Basis(span*signf(span.dot(x)),normal,along)
		var dye := Color("bd4629") if n%4 == 0 else Color("835071")
		if j in [0,3,10]: dye = Color("ffcb77")
		_part((a+b+p+q)*0.25,Vector3(1.,0.035,1.01),dye,6,0,frame,(0.49/strips)/(t-0.245/strips))
		a = p
		b = q
	for j in 17:
		var hook := a.lerp(b,(j+0.5)/17.)
		var h := 0.5 if j%4 else 0.86
		_part(hook-Vector3.UP*h*0.5,Vector3(a.distance_to(b)/18.,h,0.04),GOLD if j%4 else REED,CLOTH,0,Basis(x,Vector3.UP,z))
		if j%4 == 0: _lamp(hook-Vector3.UP*h,0.21)

func _drying_net(hub: Vector3, end: Vector3, sag: float) -> void:
	var last := Vector3.ZERO
	for j in 25:
		var hook := _sag(hub,end,(5.+j*0.25)/15.,sag)
		var low := hook-Vector3.UP*(0.6+1.48*sin(PI*j/24.))
		if j > 0:
			_rod(last,low,0.046,TEAL)
			_rod(last,hook,0.029,TAR)
		_rod(hook,low,0.032,REED)
		if j%3 == 0:
			_part(low,Vector3(0.24,0.37,0.24),RIM if j%2 else REED,WOOD,1)
		last = low

func _sag(a: Vector3, b: Vector3, t: float, drop: float) -> Vector3:
	return a.lerp(b,t)-Vector3.UP*(4.0*drop*t*(1.0-t))

func _lamp(hook: Vector3, size: float) -> void:
	var p := hook-Vector3.UP*size
	_rod(hook,p,0.034,TAR)
	_part(p,Vector3(0.88,1.31,0.88)*size,LAMP,LIGHT,1)
	_part(p+Vector3.UP*size*0.72,Vector3(1.19,0.46,1.19)*size,RIM,METAL,2)
	_part(p-Vector3.UP*size*0.68,Vector3(0.89,0.17,0.89)*size,TAR,WOOD,1)

func _paving(home: int, c: Vector3) -> void:
	var palette: Array = [
		[],[Color("b07653"),Color("98684e"),Color("9e775d"),Color("825540")],
		[Color("817d87"),Color("908b94"),Color("827983"),Color("8a8482")],
		[Color("ce8361"),Color("c8764f"),Color("e29f68"),Color("c98057")]
	][home]
	# Tarred planks on the quay, big frost-stained flags in the watch
	# yard, sun-dried pavers and chevrons around the eastern fire.
	for r in 15:
		var radius := 1.86+r*1.45
		if home == 1 and r>3 and r not in [6,10,14]:
			continue
		var count := maxi(9,roundi(TAU*radius/(2.32 if home==1 else 1.92)))
		for j in count:
			var a := TAU*(j+0.5*(r%2))/count
			var axis := Basis(Vector3.UP,a)
			var tint: Color = palette[(7*j+5*r+int(absf(sin(a*7))*5))%4]
			if home == 2 and r in [2,8,13]:
				tint = Color("d2e0e1") if j%3 else Color("7794ae")
			if home == 3 and r in [2,6,12]:
				tint = Color("884032") if j%2 else Color("efc584")
			var q := c+axis.z*radius
			var size := Vector3(2.*tan(PI/count)*radius-0.032,0.071,1.412)
			q.y += 0.002*(j%3)
			_part(q,size,tint,WOOD,0,axis,size.z/radius)
			if r in [1,4,9] and home != 1 and j%2 == 0:
				_part(q+Vector3.UP*0.037,Vector3(0.52,0.015,0.52),GOLD if home==3 else ASH,METAL,0,axis*Basis(Vector3.UP,0.7854))
	if home == 1:
		# Nine piers leave gaps of packed earth between the inner quay
		# and the doorsteps. Double seams and pins pick out the path.
		for n in 9:
			var axis := Basis(Vector3.UP,PI*0.5-TAU*n/9.0-0.35)
			for j in 31:
				var q := c+axis.z*(6.79+0.56*j)
				var tint: Color = palette[(n+j*3)%4]
				_part(q+Vector3.UP*0.016,Vector3(3.43,0.062,0.528),tint,WOOD,0,axis)
			for s in [-1.0,1.0]:
				var q: Vector3 = c+axis.x*1.53*s
				_part(q+axis.z*15.25+Vector3.UP*0.05,Vector3(0.115,0.016,17.4),TAR,WOOD,0,axis)
				for k in 6:
					_part(q+axis.z*(7.6+k*3.1)+Vector3.UP*0.061,Vector3(0.113,0.017,0.094),GOLD,METAL,0,axis)
	elif home == 2:
		# Four dark inlaid pairs of sledge tracks cut the snow bands.
		for n in 4:
			var axis := Basis(Vector3.UP,TAU*n/4.0)
			for side in [-1.0,1.0]:
				_part(c+axis.z*13.+axis.x*side*0.69+Vector3.UP*0.04,Vector3(0.15,0.012,19.),ASH,WOOD,0,axis)
	else:
		for n in 18:
			var axis := Basis(Vector3.UP,TAU*n/18.)
			var q := c+axis.z*9.38+Vector3.UP*0.049
			for side in [-1.0,1.0]:
				_rod(q+axis.z*0.68,q-axis.z*0.63+axis.x*side*0.71,0.036,REED)

# A board along AB. The width axis is orthogonal to the span.
func _panel(a: Vector3, b: Vector3, across: Vector3, width: float, depth: float, tint: Color) -> void:
	var span := b-a
	var y := span.normalized()
	var z := across.cross(y).normalized()
	_part((a+b)*0.5,Vector3(width,span.length(),depth),tint,WOOD,0,Basis(y.cross(z),y,z))

func _roofline(home: int, p: Vector3, axis: Basis, h: float, n: int) -> void:
	var mast := p+Vector3.UP*h
	var width := axis.x
	var front := axis.z
	var timber := TAR if home==1 else OAK
	_rod(p+Vector3.UP*2.7,mast+Vector3.UP*0.36,0.171,timber)
	_part(mast,Vector3(0.32,0.33,0.32),GOLD,METAL,1)
	if home == 3:
		# Four cloth panels rise towards a wind pipe on the flat roof.
		var top := mast-Vector3.UP*0.53
		_part(mast+Vector3.UP*0.43,Vector3(0.39,0.37,0.39),RIM,METAL,2)
		for j in 4:
			var frame := axis*Basis(Vector3.UP,j*PI*0.5)
			var base := p+frame.z*1.83+Vector3.UP*2.97
			_panel(base,top,frame.x,2.38,0.063,Color("dc5e31") if j%2 else Color("fbaf56"))
			_rod(base-frame.x*1.19,top-frame.x*1.19,0.055,GOLD,METAL)
		return
	var ridge := mast-Vector3.UP*0.32
	var roof := Color("42767d") if home==1 else Color("e6f4fb")
	var beam := ridge+front*1.89
	for s in [-1.0,1.0]:
		var edge: Vector3 = p+width*2.18*s+Vector3.UP*2.68
		_panel(edge,ridge,front,3.82,0.157,roof)
		_rod(edge+front*1.95,beam+Vector3.UP*0.19,0.19,timber)
		_rod(edge+front*1.91,edge-front*1.91,0.2,timber)
		for j in 4:
			var line := edge.lerp(ridge,0.08+j*0.22)+Vector3.UP*0.126
			_rod(line-front*1.95,line+front*1.95,0.092,Color("90aeb7") if home==2 else TEAL)
	# Step the front gable up to the ridge around the lookout window.
	var loft := h-3.13
	for j in 6:
		var point := p+front*1.745+Vector3.UP*(2.76+loft*(j+0.5)/6.)
		_part(point,Vector3(3.97*(1.-(j+0.5)/6.),loft/6.+0.016,0.18),timber,WOOD,0,axis)
	if h > 5.0:
		var window := p+front*1.869+Vector3.UP*(3.09+0.25*loft)
		_part(window,Vector3(1.11,loft*0.42,0.06),LAMP,LIGHT,0,axis)
		_part(window+front*0.05,Vector3(0.093,loft*0.5,0.08),timber,WOOD,0,axis)
		_part(window+front*0.06,Vector3(1.16,0.095,0.09),timber,WOOD,0,axis)
	if home == 2:
		for s in [-1.,1.]:
			_rod(beam,beam+width*0.41*s+Vector3.UP*0.56,0.106,GOLD,METAL)
		if n%2==0:
			_rod(mast,mast+Vector3.UP*1.31,0.073,timber)
			_part(mast+Vector3(0.89,0.89,0),Vector3(1.8,0.72,0.051),RED,CLOTH)

func _skiff(top: Vector3) -> void:
	# Salvaged hull overhead. Its ridge and keel stay visible from the path.
	var keel := top-Vector3.UP*3.57
	for s in [-1.0,1.0]:
		var tip := keel+Vector3(2.73*s,1.39,0)
		_rod(tip,top,0.071,REED)
		_rod(tip,keel+Vector3(1.44*s,0,0),0.17,TAR)
		for side in [-1.0,1.0]:
			for j in 4:
				var end := keel+Vector3(1.51*s,0.19*j,side*(0.39+0.156*j))
				var middle := keel+Vector3(0,0.19*j-0.04,side*(0.39+0.156*j))
				var far := tip+Vector3(0,-0.23*(3-j),0)
				var tone: Color = [TAR,Color("a96643"),Color("cc7048"),TEAL][j]
				_rod(middle,end,0.211,tone)
				_rod(end,far,0.211,tone)
			_rod(top,keel+Vector3(1.51*s,0.57,0.85*side),0.045,REED)
	_part(keel,Vector3(3.12,0.143,0.763),TAR)
	_lamp(keel,0.6)
	for j in [-1.,1.]:
		_lamp(keel+Vector3(j*1.51,0.11,0),0.39)

func _rescue_beacon(top: Vector3) -> void:
	var hub := top-Vector3.UP*3.31
	for j in 8:
		var ray := Vector3(sin(TAU*j/8.0),0,cos(TAU*j/8.0))
		var eave := hub+ray*1.51+Vector3.UP*1.18
		_rod(eave,top,0.15,ASH)
		_rod(hub+ray*1.05,eave,0.15,TAR)
		_rod(hub+ray*0.57-Vector3.UP*1.01,hub+ray*1.05,0.115,GOLD,METAL)
	_part(top-Vector3.UP*2.,Vector3(3.4,1.2,3.4),SNOW,WOOD,2)
	_part(hub+Vector3.UP*0.46,Vector3(1.84,1.81,1.84),LAMP,LIGHT,1)
	_part(hub-Vector3.UP*0.44,Vector3(2.17,0.221,2.17),TAR,WOOD,1)
	_part(hub-Vector3.UP*0.97,Vector3(1.25,0.17,1.25),GOLD,METAL,1)

func _wind_chime(top: Vector3) -> void:
	for j in 11:
		var a := TAU*j/11.
		var axis := Vector3(sin(a),0,cos(a))
		var link := top-Vector3.UP*1.33+axis*1.84
		var next := top-Vector3.UP*1.33+axis.rotated(Vector3.UP,TAU/11.)*1.84
		_rod(link,next,0.116,GOLD,METAL)
		if j%2==0:
			_rod(top,link,0.056,TAR)
		var pipe := link-Vector3.UP*0.44
		var length := 1.23+0.77*(0.5+0.5*sin(a*3.0))
		var end := pipe-Vector3.UP*length
		_rod(link,pipe,0.045,TAR)
		_part(pipe-Vector3.UP*length*0.5,Vector3(0.262,length,0.262),RIM,METAL,1)
		for t in [0.07,0.78,0.94]:
			_part(pipe.lerp(end,t),Vector3(0.271,0.065,0.271),GOLD,METAL,1)
		_rod(end,end-Vector3.UP*0.38,0.029,TAR)
		_part(end-Vector3.UP*0.5,Vector3(0.17,0.32,0.17),GOLD,METAL,2)
	_lamp(top-Vector3.UP*1.18,0.93)
