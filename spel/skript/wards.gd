extends Node3D
## Street-facing side is local +Z. One opaque surface per shell, shutter and
## furnished room. The same server lots supply both the plan and the hinges.
const FAR := 360.0
const LANDMARK := 580.0
const INSIDE := 72.0
const X := Vector3.RIGHT
const Y := Vector3.UP
const Z := Vector3.BACK
const BRASS := Color("e6ad58")
const SALT := Color("fff0ca")
const GLASS := Color("ffc16978")
const FIRE := Color("ff9c3730")
const IRON := Color("363342")
const CORD := Color("b58051")
const BOARDS := Color("a47252")
const DARK := Color("342535")
const SIGNS := ["Hall", "Shop", "Forge", "Stable", "Hut", "Pavilion", "Inn"]
# Masonry, carpentry, roof, heraldry. W-09 clockwise, then the four homelands.
const DYERS := [
	["b5cfda","354966","47667c","ae4237"], # Hullfast, whalebone and ice
	["cebf83","4d4536","58806a","b5503b"], # Pillowbank
	["b97c58","463349","384b60","e38f39"], # Easting
	["efbf81","8e4635","b55538","227b78"], # Salt Hoof
	["ae9a8a","47363b","575568","aa3932"], # Vesper Gate
	["f2dfbd","334961","316fb0","b8463b"], # Kilnsea
	["925147","362d37","474455","df7431"], # Greasewater
	["e5ba75","724735","438283","bd4b2f"], # Ladles
	["e7c696","693c32","557451","c94734"], # White Pippin
	["c7bd92","3d4b52","387572","9b3544"], # Fenmarket
	["f1d8a4","5c4034","466c88","da7f20"], # Needle Port
	["9ebac8","553c41","3d6178","bd4b44"], # Winter Ferry
	["ca8251","502f30","763d38","bd3929"], # Kharoven
	["d3d9bf","304552","287474","307bc1"], # Merrowen
	["a07963","443741","465872","83b9eb"], # Skeld
	["f3c383","8a4033","b35e3a","78396b"], # Tavara
]
# Colour alpha carries the lamp mask below 0.7. Only the free ends of
# sign ribbons use the 0.8 tag. The building stays one opaque draw.
const PLASTER := """
shader_type spatial;
render_mode cull_disabled;
global uniform float andning;
global uniform float rorelse;
varying vec3 local;
varying float lamp;
void vertex() {
	local = VERTEX;
	lamp = COLOR.a < 0.7 ? 1.0 - COLOR.a : 0.0;
	if (COLOR.a > 0.75 && COLOR.a < 0.85 && rorelse > 0.5) {
		// Read the radial pressure at the pole, even when the camera is aloft.
		vec2 wind = normalize(MODEL_MATRIX[3].xz) * andning;
		float bend = 0.27 + 0.043 * sin(TIME * 3.2 + local.z * 6.0);
		vec2 offset = wind * bend;
		vec3 swing = vec3(offset.x, dot(offset,offset), offset.y);
		VERTEX += transpose(mat3(MODEL_MATRIX)) * swing;
	}
}
void fragment() {
	vec2 cell = floor((local.xz + local.y * vec2(0.37,0.64)) * vec2(14.0,39.0));
	vec3 q = fract(cell.xyx * vec3(0.1031,0.103,0.0973));
	q += dot(q, q.yzx + 33.33);
	float grit = fract((q.x + q.y) * q.z);
	float fade = 1.0 - smoothstep(13.0,54.0,length(VERTEX));
	vec3 ink = COLOR.rgb * (1.0 + fade * (grit - 0.5) * 0.082);
	vec3 dye = OUTPUT_IS_SRGB ? ink : pow(max(ink,vec3(0.0)),vec3(2.2));
	ALBEDO = dye;
	EMISSION = dye * (0.095 + 0.83 * lamp);
	ROUGHNESS = 0.93;
	SPECULAR = 0.04;
}
"""

class House extends MeshInstance3D:
	var shutter: MeshInstance3D
	var inside: MeshInstance3D
	var lift := 0.0

class Batch:
	var points := PackedVector3Array()
	var normals := PackedVector3Array()
	var colours := PackedColorArray()
	var index := PackedInt32Array()

	# Vertices follow the outside normal. Godot draws clockwise triangles.
	func face(a: Vector3, b: Vector3, c: Vector3, d: Vector3, dye: Color) -> void:
		var n := (b - a).cross(c - a).normalized()
		var i := points.size()
		points.append(a)
		points.append(b)
		points.append(c)
		points.append(d)
		for j in 4:
			normals.append(n)
			colours.append(dye)
		index.append(i)
		index.append(i + 2)
		index.append(i + 1)
		index.append(i)
		index.append(i + 3)
		index.append(i + 2)

	func panel(p: Vector3, u: Vector3, v: Vector3, dye: Color) -> void:
		face(p-u-v, p+u-v, p+u+v, p-u+v, dye)

	func block(p: Vector3, u: Vector3, v: Vector3, w: Vector3, dye: Color) -> void:
		panel(p+w, u, v, dye)
		panel(p-w, -u, v, dye)
		panel(p+u, -w, v, dye)
		panel(p-u, w, v, dye)
		panel(p+v, u, -w, dye.lightened(0.065))
		panel(p-v, u, w, dye.darkened(0.16))

	# All dimensions are half extents, just as on the server.
	func box(p: Vector3, x: float, y: float, z: float, dye: Color) -> void:
		block(p, Vector3.RIGHT*x, Vector3.UP*y, Vector3.BACK*z, dye)

	func beam(a: Vector3, b: Vector3, radius: float, dye: Color) -> void:
		var v := (b-a)*0.5
		var u := v.cross(Vector3.RIGHT if absf(v.normalized().y) > 0.95 else Vector3.UP).normalized()
		block((a+b)*0.5, u*radius, v, u.cross(v).normalized()*radius, dye)

	# Open moulding between two polygonal courses. Successive radii make
	# domes, splayed eaves, brass ferrules, vessels and lantern chimneys.
	func course(p: Vector3, r: float, top: float, height: float, dye: Color, sides := 10) -> void:
		var a := Vector3.RIGHT
		for i in sides:
			var angle := TAU*(i+1)/sides
			var b := Vector3(cos(angle),0,sin(angle))
			var up := Vector3.UP*height
			face(p+b*r,p+a*r,p+a*top+up,p+b*top+up,dye)
			a = b

	func finish(mat: Material) -> ArrayMesh:
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = points
		arrays[Mesh.ARRAY_NORMAL] = normals
		arrays[Mesh.ARRAY_COLOR] = colours
		arrays[Mesh.ARRAY_INDEX] = index
		var result := ArrayMesh.new()
		result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		result.surface_set_material(0,mat)
		return result

var _lots: Array[Array] = []
var _reins: Dictionary = {}
var _live: Dictionary[int, House] = {}
var _material: ShaderMaterial
# Current local drawing frame, discarded after each surface.
var _b: Batch
var _w: float
var _d: float
var _h: float
var _theme: int
var _kind: int
var _stone: Color
var _wood: Color
var _tile: Color
var _flag: Color
var _snow: bool
var _sun: bool
var _keep: bool

func setup(atlas: Dictionary) -> void:
	_clear()
	_lots.clear()
	_reins.clear()
	for gate: Array in atlas.get("bridle_posts", []):
		var theme := int(gate[0])
		# The new stable at the end of each coastal district tends the line.
		var keeper := -1
		for lot: Array in atlas.estates[theme]:
			if int(lot[2]) == 3: keeper = int(lot[0])
		if keeper >= 0:
			if not _reins.has(keeper): _reins[keeper] = []
			_reins[keeper].append(gate)
	for district: Array in atlas.get("estates", []):
		for lot: Array in district:
			_lots.append(lot)
	if not _material:
		var shader := Shader.new()
		shader.code = PLASTER
		_material = ShaderMaterial.new()
		_material.shader = shader

func _clear() -> void:
	for house: House in _live.values():
		house.hide()
		house.queue_free()
	_live.clear()

func step(dt: float, outdoors: bool, p: Vector3, still: bool, world: Object) -> void:
	if not outdoors:
		if not _live.is_empty(): _clear()
		return
	# Stage distant silhouettes over successive frames, nearest first.
	# An arrival inside a building must never see a frame without its room.
	var nearest := INF
	var pending: Array = []
	for lot: Array in _lots:
		var id: int = lot[0]
		var distance := p.distance_squared_to(lot[3])
		var reach := LANDMARK if int(lot[2]) == 0 else FAR
		var house: House = _live.get(id)
		if house and distance > (reach+44.0)*(reach+44.0):
			house.hide()
			house.queue_free()
			_live.erase(id)
			continue
		if not house:
			if distance > reach*reach: continue
			if distance > 25.0*25.0:
				if distance < nearest:
					pending = lot
					nearest = distance
				continue
			house = _build(lot)
		_update(house, lot, distance, dt, still, world)
	if not pending.is_empty():
		_update(_build(pending), pending, nearest, dt, still, world)

func _update(house: House, lot: Array, distance: float, dt: float, still: bool, world: Object) -> void:
	if distance < INSIDE * INSIDE and not house.inside:
		_prepare(lot)
		_room()
		house.inside = _part(house, "Interior")
	if house.inside:
		house.inside.visible = distance < (INSIDE+12.0)*(INSIDE+12.0)
	var open := bool(world.call("ward_door_open", int(lot[0])))
	var target := 1.0 if open else 0.0
	house.lift = target if still else move_toward(house.lift, target, dt*4.0)
	var rise := 3.6 * smoothstep(0.0, 1.0, house.lift)
	house.shutter.position.y = rise
	# The rolling leaf telescopes inside short lintels, below the roof plane.
	house.shutter.scale.y = minf(1.0, (float(lot[7])-rise)/3.6)
	house.shutter.visible = house.lift < 1.0

func _prepare(lot: Array) -> void:
	_theme = int(lot[1])
	_kind = int(lot[2])
	_w = float(lot[5])
	_d = float(lot[6])
	_h = float(lot[7])
	_stone = Color(DYERS[_theme][0])
	_wood = Color(DYERS[_theme][1])
	_tile = Color(DYERS[_theme][2])
	_flag = Color(DYERS[_theme][3])
	_snow = _theme in [0,11,14]
	_sun = _theme in [3,5,7,15]
	_keep = _theme in [4,6,12]
	_b = Batch.new()

func _build(lot: Array) -> House:
	_prepare(lot)
	var house := House.new()
	var back: Vector2 = lot[4]
	house.transform = Transform3D(Basis(Vector3(back.y,0,-back.x),Y,Vector3(back.x,0,back.y)),lot[3])
	house.name = "%s%d" % [SIGNS[_kind], lot[0]]
	_shell()
	_roof()
	house.mesh = _b.finish(_material)
	if _reins.has(int(lot[0])):
		_b = Batch.new()
		for gate: Array in _reins[int(lot[0])]:
			_bridle_gate(house.transform.affine_inverse() * gate[1], house.transform.affine_inverse() * gate[2])
		_part(house, "DroversCloths")
	_b = Batch.new()
	_gate()
	house.shutter = _part(house,"Shutter")
	house.shutter.position.z = _d
	_live[int(lot[0])] = house
	add_child(house)
	return house

func _part(house: House, label: String) -> MeshInstance3D:
	var piece := MeshInstance3D.new()
	piece.name = label
	piece.mesh = _b.finish(_material)
	house.add_child(piece)
	_b = null
	return piece

func _shell() -> void:
	var wall := _stone
	if _kind == 5: wall = SALT.lerp(_stone,0.42)
	if _kind == 2: wall = _stone.darkened(0.25)
	_b.box(Vector3(0,_h*0.5,-_d),_w+0.16,_h*0.5,0.16,wall)
	for s: float in [-1.0,1.0]:
		_b.box(Vector3(s*_w,_h*0.5,0),0.16,_h*0.5,_d-0.16,wall)
		_b.box(Vector3(s*(_w+1.76)*0.5,_h*0.5,_d),(_w-1.44)*0.5,_h*0.5,0.16,wall)
	_b.box(Vector3(0,(_h+3.6)*0.5,_d),1.6,(_h-3.6)*0.5,0.16,wall)
	_b.box(Vector3(0,_h+0.18,0),_w+0.16,0.18,_d+0.16,_tile)
	# Thin, flush floor facing over the graded ground, no raised doorstep.
	_b.panel(Y*0.016,X*(_w-0.15),-Z*(_d-0.15),_wood.lightened(0.15))
	for s: float in [-1.0,1.0]:
		_wall(X*s,_d,_w,false)
		_wall(Z*s,_w,_d,s>0.0)
		for t: float in [-1.0,1.0]:
			var foot := Vector3(s*_w,0,t*_d)
			_b.box(foot+Y*(_h*0.5),0.245,_h*0.5,0.245,_wood)
			_b.box(foot+Y*0.34,0.28,0.34,0.28,_tile)
			_b.box(foot+Y*(_h-0.47),0.29,0.21,0.29,BRASS)
	# The inside edges of both jambs stop exactly at the 3.2 m opening.
	var gate := Z*_d
	for s: float in [-1.0,1.0]:
		var post := gate+X*(s*1.78)
		_b.box(post+Y*1.8,0.18,1.8,0.26,_wood)
		for y: float in [0.27,3.33]:
			_b.box(post+Y*y,0.18,0.12,0.29,BRASS)
		_lamp(post+Vector3(s*0.31,2.51,0.39))
	_b.box(gate+Y*3.79,2.15,0.19,0.3,_wood)
	_b.box(gate+Y*3.96,2.27,0.06,0.34,BRASS)
	_sign(gate+Vector3(0,4.145,0.45),0.49)
	if _kind == 0:
		_hall_entry()

func _wall(n: Vector3, half: float, depth: float, front: bool) -> void:
	var u := Y.cross(n)
	var p := n*(depth+0.16)
	var facing := _flag if _kind == 5 else _tile
	for s: float in [-1.0,1.0]:
		var gap := 1.6 if front else 0.0
		var sill := p+u*(s*(half+gap)*0.5)
		_b.block(sill+Y*0.21,u*((half-gap)*0.5),Y*0.21,n*0.073,facing)
		_b.block(sill+Y*0.44,u*((half-gap)*0.5),Y*0.037,n*0.086,_wood)
	_b.block(p+Y*(_h-0.32),u*half,Y*0.19,n*0.09,_wood)
	_b.block(p+Y*(_h-0.57),u*half,Y*0.055,n*0.081,BRASS)
	var bays := maxi(1, floori((half - (2.12 if front else 0.22))/3.35))
	var start := 2.12 if front else 0.22
	var span := (half-start)/bays
	for s: float in [-1.0,1.0]:
		for i in bays:
			var at := p + u*(s*(start+(i+0.5)*span))
			var rib := p+u*(s*(start+i*span))
			if i > 0 or (not front and s > 0):
				if not front and i == 0: rib = p
				_b.block(rib+Y*(_h*0.5),u*0.105,Y*(_h*0.5),n*0.068,_wood)
			if _kind == 5:
				# Alternating tension bands in a fabric wall.
				_b.panel(at+Y*(_h*0.5)+n*0.023, u*0.19,Y*(_h*0.5),_flag)
				_b.beam(at+u*0.34+Y*0.51,at+u*0.34+Y*(_h-0.62),0.035,CORD)
				continue
			var scale := minf(1.0,span*0.31)
			_window(at+Y*2.11,n,scale,false)
			if _kind == 0 or _h >= 8.15:
				_window(at+Y*(_h-2.94),n,minf(1.29,scale*1.24),false)
			if _kind == 3 or _snow:
				for t: float in [-1.0,1.0]:
					_b.beam(at+u*(t*span*0.46)+Y*(_h-1.5)+n*0.081,
						at+u*(t*span*0.19)+Y*(_h-0.36)+n*0.081,0.082,_wood)

# Each glazed bay has a coloured fanlight, solid muntins and a deep sill.
# Draw a second reveal on the inner side rather than a hole through a collider.
func _window(p: Vector3, n: Vector3, scale: float, inner: bool) -> void:
	var u := Y.cross(n)*scale
	var y := Y*scale
	var trim := _wood.darkened(0.24)
	var pane := GLASS if inner or _kind in [2,6] else _tile.lightened(0.18)
	for border in 2:
		var r := 0.68 if border == 0 else 0.55
		var mid := p+n*(0.012+0.016*border)
		var dye := trim if border == 0 else pane
		_b.panel(mid-y*0.19,u*r,y*(0.76-0.095*border),dye)
		var arch := mid+y*(0.57-0.095*border)
		var peak := arch+y*r*(1.34 if _sun or _keep else 0.76)
		for s: float in [-1.0,1.0]:
			_b.face(arch,arch+u*(s*r),arch+u*(s*r*0.74)+y*(r*0.49),peak,dye)
	_b.panel(p+n*0.049+y*0.046,u*0.049,y*0.956,trim)
	_b.panel(p+n*0.054+y*0.41,u*0.611,y*0.044,trim)
	_b.block(p+n*0.033-y*0.94,u*0.795,y*0.087,n*0.094,_wood)
	if inner or _sun:
		for s: float in [-1.0,1.0]:
			_b.panel(p+n*0.046+u*(s*0.28)-y*0.21,u*0.024,y*0.626,trim)

func _gate() -> void:
	_b.box(Y*1.8,1.59,1.80,0.082,_wood.darkened(0.2))
	for s: float in [-1.0,1.0]:
		for i in 8:
			var dye := _flag if _kind == 5 else _wood.lightened(0.11+0.035*(i%3))
			_b.panel(Vector3((i-3.5)*0.393,1.8,s*0.088),X*0.183,Y*1.77,dye)
		for y: float in [0.39,1.63,3.19]:
			_b.box(Vector3(0,y,s*0.097),1.56,0.09,0.019,_tile)
			for edge: float in [-1.0,1.0]:
				_b.box(Vector3(edge*1.32,y,s*0.123),0.051,0.051,0.014,BRASS)
		_b.box(Vector3(0,1.87,s*0.113),0.108,0.165,0.027,BRASS)
		_b.box(Vector3(0,1.832,s*0.144),0.035,0.06,0.009,IRON)

func _lamp(p: Vector3) -> void:
	_b.box(p,0.135,0.196,0.127,GLASS)
	_b.box(p+Y*0.238,0.219,0.05,0.21,_wood)
	_b.box(p-Y*0.225,0.165,0.045,0.157,BRASS)
	_b.box(p+Y*0.31-Z*0.16,0.046,0.061,0.24,_wood)
	for s: float in [-1.0,1.0]:
		_b.box(p+X*(s*0.136),0.022,0.204,0.129,_wood)

# The trade is readable above a raised or closed gate and again at the desk.
# Geometry rather than lettering keeps these signs legible at grazing angles.
func _sign(p: Vector3, r: float) -> void:
	var u := X*r
	var v := Y*r
	_b.box(p,r*1.44,r*0.855,0.065,_wood)
	_b.panel(p+Z*0.073,u*1.31,v*0.74,_flag)
	_glyph(p+Z*0.098,u,v)

func _glyph(c: Vector3, u: Vector3, v: Vector3) -> void:
	for s: float in [-1.0,1.0]:
		_b.panel(c+u*s*1.13,u*0.049,v*0.69,BRASS)
	match _kind:
		0: # Three towers
			for i in range(-1,2):
				_b.panel(c+u*(i*0.44)-v*(abs(i)*0.12),u*0.15,v*(0.55-abs(i)*0.12),SALT)
		1: # A balance
			_b.panel(c,u*0.057,v*0.53,SALT)
			_b.panel(c+v*0.28,u*0.77,v*0.067,SALT)
			for s: float in [-1.0,1.0]:
				var pan := c+u*(0.55*s)
				_b.face(pan-u*0.29-v*0.33,pan+u*0.29-v*0.33,pan+u*0.04+v*0.25,pan-u*0.04+v*0.25,BRASS)
		2: # A hammer
			_b.panel(c,u*0.066-v*0.057,v*0.421+u*0.401,SALT)
			_b.panel(c+(u+v)*0.312,u*0.29-v*0.248,v*0.112+u*0.104,BRASS)
		3: # A horseshoe
			for i in 8:
				var a := PI*(-0.15+i*0.1625)
				var d := a+PI*0.1625
				var j := u*cos(a)-v*sin(a)
				var k := u*cos(d)-v*sin(d)
				_b.face(c+j*0.4,c+j*0.62,c+k*0.62,c+k*0.4,SALT)
		4: # A thatched roof
			for s: float in [-1.0,1.0]:
				_b.face(c+v*0.52,c+u*s*0.81-v*0.13,c+u*s*0.81-v*0.39,c+v*0.234,SALT)
			_b.panel(c-v*0.24,u*0.314,v*0.219,BRASS)
		5: # A split sail
			for s: float in [-1.0,1.0]:
				_b.face(c+u*s*0.1+v*0.59,c+u*s*0.16+v*0.58,c+u*s*0.788-v*0.39,c+u*s*0.1-v*0.52,SALT)
		6: # A tankard
			_b.panel(c-u*0.08-v*0.091,u*0.426,v*0.41,SALT)
			_b.panel(c-u*0.08+v*0.39,u*0.472,v*0.075,BRASS)
			_b.panel(c+u*0.49,u*0.172,v*0.228,BRASS)

# The gate can be read from the square. A second copy hangs crosswise so
# a traveller coming down the street sees the trade before turning in.
func _blade() -> void:
	var post := Vector3(_w-0.44,_h+0.78,_d+1.23)
	_b.beam(post-Y*1.52-Z*1.06,post-Y*1.08,0.09,_wood)
	_b.beam(post-Y*1.08,post+Y*0.11,0.096,_wood)
	_b.box(post+Z*0.94,0.085,0.081,1.16,_wood)
	_b.box(post+Z*2.08,0.12,0.12,0.14,BRASS)
	var centre := post+Z*1.013-Y*0.85
	_b.box(centre,0.072,0.543,0.933,_wood)
	for s: float in [-1.0,1.0]:
		_b.box(centre+Z*s*0.73+Y*0.675,0.037,0.187,0.037,BRASS)
		_b.panel(centre+X*s*0.085,-Z*s*0.849,Y*0.478,_tile.darkened(0.39))
		_glyph(centre+X*s*0.102,-Z*s*0.69,Y*0.69)
	# The tag is confined to the hem. Neither the sign nor the glyph bends.
	for i in 3:
		var top := centre-Y*0.54+Z*(i-1)*0.45
		var point := top-Y*(0.62 if i==1 else 0.46)
		var thread := _flag if i==1 else SALT
		_b.face(top-Z*0.166,top+Z*0.166,point+Z*0.084,point-Z*0.084,thread)
		_b.colours[-2] = Color(thread,0.8)
		_b.colours[-1] = Color(thread,0.8)

# Low parapets rise at the street edge only. The rear roof stays clear.
func _gable() -> void:
	var base := Vector3(0,_h+0.37,_d-0.03)
	var span := minf(4.35,_w-1.42)
	var height := 1.12 if _kind==4 else 1.82
	if _kind==6: height += 0.45
	if _theme in [4,5,6,9,12]:
		# Each stair is a single course with a projecting glazed cap.
		var count := 3 if _theme in [5,9] else 4
		for i in count:
			var width := span*(1.0-float(i)/count)
			var r := height/(2.0*count)
			var at := base+Y*r*(2*i+1)
			_b.box(at,width,r+0.012,0.18,_stone)
			_b.box(at+Y*r,width+0.14,0.068,0.223,_tile)
	elif _sun:
		# The well towns set a pierced arch over each account book.
		for s: float in [-1.0,1.0]:
			var foot := base+X*s*span*0.69
			var knee := foot+Y*height*0.44
			var joint := base+X*s*span*0.42+Y*height*0.92
			_b.beam(foot,knee,0.229,_stone)
			_b.beam(knee,joint,0.23,_stone)
			_b.beam(joint,base+Y*height,0.23,_stone)
		_b.box(base+Y*height,0.213,0.345,0.27,BRASS)
	else:
		# The colder houses shed snow from a high ridge. The boatyards
		# reuse a keel cut, with raised ends and a second line of shadow.
		var high := height*(1.55 if _snow else 1.0)
		var top := base+Y*high
		for s: float in [-1.0,1.0]:
			var end := base+X*s*span
			var fold := end.lerp(top,0.31)-Y*(0.0 if _snow else high*0.195)
			_b.face(base,end,fold,top,_wood)
			_b.beam(top,fold,0.132,_tile)
			_b.beam(fold,end,0.132,_tile)
			if not _snow:
				var beak := end+X*s*0.76+Y*0.63
				_b.beam(end,beak,0.13,_tile)
				_b.box(beak,0.143,0.192,0.144,BRASS)
			_b.beam(top+Y*0.19,top-Y*high*0.78+X*s*span*0.28,0.084,CORD)

func _roof() -> void:
	if _kind in [1,2,3,5,6]: _blade()
	if _kind in [1,4,6]: _gable()
	for s: float in [-1.0,1.0]:
		_eave(X*s,_d,_w)
		_eave(Z*s,_w,_d)
	match _kind:
		0: _palace()
		1: _awning(2.22,7)
		2:
			_chimney(-_w+0.38,1.22,3.83)
			_chimney(-_w+0.38,-0.97,2.52)
			_awning(1.13,5)
		3:
			_awning(2.44,9)
			# A hay loft with crossed outriggers over the hinged hatch.
			for s: float in [-1.0,1.0]:
				_b.beam(Vector3(s*2.86,_h+0.31,_d),Vector3(-s*0.68,_h+2.35,_d),0.118,_wood)
				_b.beam(Vector3(s*2.86,_h+0.31,-_d),Vector3(-s*0.68,_h+2.35,-_d),0.118,_wood)
				_b.face(Vector3(s*2.9,_h+0.36,-_d),Vector3(s*2.9,_h+0.36,_d),
						Vector3(0,_h+2.03,_d),Vector3(0,_h+2.03,-_d),CORD)
		4:
			_chimney(_w-0.31,-_d*0.61,1.35)
			_awning(1.02,3)
		5: _tent()
		6:
			_awning(1.88,5)
			_chimney(-_w+0.34,-_d*0.62,2.4)
			for s: float in [-1.0,1.0]:
				var head := Vector3(s*(_w-0.11),_h+0.43,_d-0.45)
				_b.course(head,0.64,0.44,0.55,_tile)
				_b.course(head+Y*0.55,0.44,0.39,0.79,GLASS)
				_b.course(head+Y*1.35,0.71,0.04,0.68,_wood)
				_b.box(head+Y*2.02,0.086,0.29,0.086,BRASS)

func _eave(n: Vector3, half: float, depth: float) -> void:
	var u := Y.cross(n)
	var offset := 0.94 if _kind != 5 else 0.51
	var dye := Color("e1edf0") if _snow else _tile
	if _kind == 5: dye = _flag
	var edge := n*(depth+offset)+Y*(_h-0.03)
	_b.block(edge,u*(half+offset),Y*0.126,n*0.112,_wood)
	_b.block(edge+Y*0.11,u*(half+offset),Y*0.042,n*0.134,BRASS if _sun else CORD)
	var count := ceili(half*1.15)
	for i in count:
		var a := 2.0*i/count-1.0
		var b := 2.0*(i+1)/count-1.0
		var top := n*(depth-0.18)+Y*(_h+0.47)
		_b.face(edge+u*(half+offset)*a+Y*0.16,edge+u*(half+offset)*b+Y*0.16,
			top+u*(half-0.18)*b,top+u*(half-0.18)*a,dye.lightened(0.048*((i+_theme)%3)))
		if i%2 == 0:
			var start := u*(a*(half-0.25))+n*depth
			_b.beam(start+Y*(_h-0.89),start+n*offset+Y*(_h-0.05),0.095,_wood)

func _awning(length: float, strips: int) -> void:
	var width := minf(_w-0.28, 2.64 if _kind == 4 else 4.12)
	var hi := Vector3(0,minf(_h-0.08,5.25),_d+0.2)
	var lo := Vector3(0,4.14,_d+length)
	var mid := hi.lerp(lo,0.55)-Y*0.22
	_b.box(lo,width+0.19,0.078,0.08,_wood)
	for s: float in [-1.0,1.0]:
		_b.beam(hi+X*s*width,lo+X*s*width,0.082,_wood)
		_b.beam(Vector3(s*width,3.08,_d+0.17),lo+X*s*width,0.075,_wood)
	for i in strips:
		var l := X*width*(2.0*i/strips-1.0)
		var r := X*width*(2.0*(i+1)/strips-1.0)
		var dye := _flag if i%2==0 else SALT
		if _kind in [2,3,4]: dye = _tile.lightened(0.08*(i%2))
		_b.face(hi+l,hi+r,mid+r,mid+l,dye)
		_b.face(mid+l,mid+r,lo+r,lo+l,dye)
		var edge := lo+Z*0.087+Y*0.061
		_b.face(edge+l,edge+l-Y*0.23,edge+(l+r)*0.5-Y*0.367,edge+(l+r)*0.5,dye)
		_b.face(edge+(l+r)*0.5,edge+(l+r)*0.5-Y*0.367,edge+r-Y*0.23,edge+r,dye)

func _chimney(x: float, z: float, height: float) -> void:
	var base := Vector3(x,_h+0.36,z)
	_b.box(base+Y*height*0.5,0.574,height*0.5,0.574,_stone.darkened(0.35))
	for k in ceili(height/0.61):
		_b.box(base+Y*(0.14+k*0.61),0.606,0.054,0.606,_wood)
	var cap := base+Y*height
	_b.box(cap,0.745,0.18,0.745,IRON)
	_b.box(cap+Y*0.195,0.505,0.021,0.505,DARK)
	if _kind == 2:
		for s: float in [-1.0,1.0]:
			_b.box(cap+Vector3(0,-0.48,s*0.586),0.33,0.08,0.02,FIRE)

func _tent() -> void:
	var height := minf(_w,_d)*0.76
	var peak := Y*(_h+height+0.41)
	# Four textile slopes meet at a rope-lashed peak. A shallow bowed seam
	# between stakes gives the canvas its shape from every approach.
	for side: Vector3 in [X,-X,Z,-Z]:
		var u := Y.cross(side)
		var half := _w if side.z != 0.0 else _d
		var depth := _d if side.z != 0.0 else _w
		var edge := side*(depth+0.56)+Y*(_h+0.12)
		for i in 8:
			var a := float(i-4)*0.25
			var b := a+0.25
			var l := edge+u*((half+0.56)*a)+Y*(0.29*a*a)
			var r := edge+u*((half+0.56)*b)+Y*(0.29*b*b)
			var m := l.lerp(peak,0.43)-Y*height*0.115
			var t := r.lerp(peak,0.43)-Y*height*0.115
			var dye := _flag if i in [1,6] else _stone
			_b.face(l,r,t,m,dye)
			_b.face(m,t,r.lerp(peak,0.992),l.lerp(peak,0.992),dye.lightened(0.08))
			_b.face(l,l-Y*0.55,r-Y*0.55,r,_flag)
			_b.face(l-Y*0.42+side*0.02,l-Y*0.49+side*0.02,r-Y*0.49+side*0.02,r-Y*0.42+side*0.02,SALT)
			if i%4==0:
				_b.beam(l,m,0.043,CORD)
				_b.beam(m,peak,0.043,CORD)
	for s: float in [-1.0,1.0]:
		_b.beam(peak+X*(s*0.48)+Y*1.06,peak-X*(s*0.49)-Y*0.91,0.077,_wood)
		var foot := Vector3(s*1.97,0.05,_d+0.34)
		_b.face(foot,foot+X*s*0.52,foot+X*s*1.36+Y*3.93,foot+Y*3.93,_flag)
		_b.box(foot+Vector3(s*0.36,1.17,0.02),0.405,0.071,0.058,BRASS)
	_b.box(peak,0.174,0.19,0.174,BRASS)

func _hall_entry() -> void:
	var front := Z*(_d+0.23)
	var arch := minf(_h-0.77,9.43)
	for s: float in [-1.0,1.0]:
		var foot := front+X*(2.29*s)
		_b.box(foot+Y*2.28,0.34,2.28,0.139,_tile)
		_b.box(foot+Y*4.43,0.496,0.127,0.253,BRASS)
		_b.beam(foot+Y*4.53,front+X*s*1.57+Y*(arch*0.77),0.31,_tile)
		_b.beam(front+X*s*1.57+Y*(arch*0.77),front+Y*arch,0.31,_tile)
		var banner := front+X*(s*_w*0.616)+Y*(_h-0.83)+Z*0.127
		_standard(banner,minf(1.28,_w*0.125),_h*0.65)
	var disc := front+Y*(arch*0.666)+Z*0.07
	_b.panel(disc,X*0.77+Y*0.77,Y*0.77-X*0.77,_flag)
	_b.panel(disc+Z*0.031,X*0.48+Y*0.48,Y*0.48-X*0.48,BRASS)
	_b.panel(disc+Z*0.049,X*0.281+Y*0.281,Y*0.281-X*0.281,_tile)

# Two willow switches with dyed reins. The tall one stands to the rider's
# left on the one-way home stretches. The brass sleeve catches the lamplight.
func _bridle_gate(left: Vector3, right: Vector3) -> void:
	var across := (right - left) * Vector3(1,0,1)
	across = across.normalized()
	for side in 2:
		var root := left if side == 0 else right
		var out := across * (-1.0 if side == 0 else 1.0)
		var lean := out * 0.18
		var tip := root + lean + Y * (2.38 if side == 0 else 1.55)
		_b.course(root-Y*0.16,0.34,0.25,0.31,_stone.darkened(0.25),6)
		_b.course(root+Y*0.15,0.25,0.05,0.14,_stone,5)
		_b.beam(root,tip,0.046,_wood)
		_b.beam(tip-Y*0.19,tip+Y*0.05,0.075,BRASS)
		_b.beam(tip-out*0.08,tip+out*0.72,0.04,_wood)
		var hem := _flag
		hem.a = 0.8
		for i in (2 if side == 0 else 1):
			var a := tip + out*(0.1+0.32*i)
			var b := a + out*0.26
			var low := Y*(0.66-0.18*i)
			_b.face(a,b,b-low,a-low,_flag)
			_b.face(a-low,b-low,b-low-Y*0.11,a-low-Y*0.11,SALT)
			_b.face(a-low-Y*0.11,b-low-Y*0.11,b-low-Y*0.36,a-low-Y*0.22,hem)

func _standard(p: Vector3, half: float, length: float) -> void:
	_b.box(p,half+0.22,0.064,0.1,BRASS)
	var low := p-Y*length+Z*0.145
	for s: float in [-1.0,1.0]:
		var outer := X*s*half
		_b.face(p,p+outer,low+outer,low+Y*(half*0.56),_flag)
		_b.face(p+outer*0.72+Z*0.028,p+outer*0.83+Z*0.028,low+outer*0.83+Z*0.028,low+outer*0.72+Z*0.028,BRASS)
	var sigil := p.lerp(low,0.38)+Z*0.05
	_b.panel(sigil,(X+Y*1.65)*half*0.31,(-X+Y*1.65)*half*0.31,SALT)
	_b.panel(sigil+Z*0.025,(X+Y)*half*0.17,(-X+Y)*half*0.17,_tile)

# The roof deck between the four corner lanterns remains open to a glider.
# The great dome or belfry sits over the gate on an airy columned drum.
func _palace() -> void:
	var deck := _h+0.36
	var parapet := _keep or _snow
	for s: float in [-1.0,1.0]:
		for t: float in [-1.0,1.0]:
			var foot := Vector3(s*_w,0,t*_d)
			var crown := foot+Y*deck
			var rise := 3.9 if t>0.0 else 6.1
			_b.box(foot+Y*(_h*0.56),0.38,_h*0.44,0.38,_stone.darkened(0.13))
			_b.course(crown-Y*2.7,0.53,1.47,1.91,_wood,8)
			_b.course(crown-Y*0.79,1.49,1.62,0.79,BRASS,8)
			if parapet:
				_keep_tower(crown,rise)
			else:
				_drum(crown,1.57,rise)
				if _sun:
					_dome(crown+Y*rise,1.87)
				else:
					_spire(crown+Y*rise,1.94,3.54)
		var bays := floori(_w/1.94)
		for j in range(-bays,bays+1):
			var p := Vector3(j*1.94,deck,_d*s)
			if absf(p.x)>_w-1.42 or (s>0.0 and absf(p.x)<4.0): continue
			if parapet:
				_b.box(p+Y*0.52,0.586,0.52,0.238,_stone)
				_b.box(p+Y*1.07,0.651,0.08,0.267,SALT if _snow else _tile)
			else:
				_b.box(p+Y*0.26,0.217,0.26,0.208,_tile)
				_b.box(p+Y*0.56,0.136,0.081,0.136,BRASS)
	var dais := Vector3(0,deck,_d-0.18)
	match _theme:
		0,11:
			# The Antler Keep and the Frost Keep carry different ridge poles.
			for s: float in [-1.0,1.0]:
				_b.beam(dais+X*s*4.44,dais-X*s*1.23+Y*4.37,0.29,_wood)
				var horn := dais+X*s*3.1+Y*3.61
				_b.beam(dais+Y*2.92,horn,0.178,SALT)
				_b.beam(horn,horn+Vector3(s*0.62,1.71,0),0.137,SALT)
				if _theme == 0:
					for k in 3:
						var fork := dais+Y*2.92+(horn-dais-Y*2.92)*(0.41+0.23*k)
						_b.beam(fork,fork+Vector3(s*0.38,1.08+0.31*k,0),0.098,SALT)
			_b.box(dais+Y*2.63,0.44,0.44,0.46,BRASS)
		1,2,9:
			# Court of the High Rope, Weavers' House and the Commons.
			var mast := dais+Y*(8.61 if _theme == 2 else 5.34)
			_b.beam(dais,mast,0.179,_wood)
			_b.box(mast-Y*0.56,2.1,0.091,0.087,BRASS)
			_standard(mast-Y*0.58,1.23,4.0)
			for s: float in [-1.0,1.0]:
				var top := Vector3(_w*s,deck+4.03,_d)
				var tuck := mast.lerp(top,0.55)-Y*2.64
				_b.beam(mast,tuck,0.071,CORD)
				_b.beam(tuck,top,0.071,CORD)
				for k in 6:
					var f := 0.21+k*0.117
					var pin := mast.lerp(tuck,f*2.0) if f<0.5 else tuck.lerp(top,f*2.0-1.0)
					_b.panel(pin+Z*0.074-Y*0.64,X*0.33,Y*0.65,SALT if k%2 else _flag)
		3,5,7:
			_drum(dais,3.52,4.63)
			_dome(dais+Y*4.63,4.17 if _theme == 3 else 3.73)
		4:
			_drum(dais,3.16,6.17)
			_spire(dais+Y*6.17,3.77,3.58)
			_b.course(dais+Y*1.54,1.554,0.82,1.71,BRASS)
			_b.course(dais+Y*3.25,0.82,0.48,0.61,BRASS)
			_b.box(dais+Y*4.88,0.193,1.13,0.193,IRON)
			_b.box(dais+Y*1.56,0.255,0.618,0.255,_wood)
		6:
			for i in range(-2,3):
				_chimney(i*1.87,_d-0.43,8.0-absf(i)*2.03)
		8:
			for s: float in [-1.0,1.0]:
				for i in 3:
					var p := dais+Y*(i*1.34)
					_b.beam(p+X*s*(6.47-i*1.43),p+Y*2.86,0.289,_tile)
			_b.beam(dais,dais+Y*7.52,0.167,_wood)
			_standard(dais+Y*5.77+Z*0.41,1.29,4.95)
		10:
			_drum(dais,2.83,6.51)
			_b.course(dais+Y*1.2,0.33,1.64,2.92,GLASS,6)
			_b.course(dais+Y*4.12,1.64,0.17,2.01,GLASS,6)
			_spire(dais+Y*6.51,3.21,9.27)

func _drum(p: Vector3, r: float, height: float) -> void:
	_b.course(p,r*1.04,r,0.41,_tile)
	for i in 8:
		var a := TAU*i/8.0
		var point := p+Vector3(cos(a),0,sin(a))*r*0.913
		_b.box(point+Y*(height*0.5),0.197,height*0.5,0.197,_stone)
		_b.box(point+Y*(height-0.62),0.316,0.237,0.316,BRASS)
	_b.course(p+Y*(height-0.52),r*0.97,r*1.11,0.52,_tile)
	_b.course(p+Y*(height-0.24),r*1.083,r*1.108,0.121,BRASS)

func _spire(p: Vector3, r: float, height: float) -> void:
	_b.course(p,r,r*0.62,height*0.236,_tile,8)
	_b.course(p+Y*height*0.236,r*0.62,0.087,height*0.764,SALT if _snow else _tile.lightened(0.1),8)
	_b.box(p+Y*height,0.067,0.52,0.067,BRASS)

func _dome(p: Vector3, r: float) -> void:
	var cap := Color("218989") if _theme in [3,7] else Color("3784b8")
	var profile := [Vector2(1.0,0.0),Vector2(1.044,0.219),Vector2(0.934,0.53),Vector2(0.71,0.78),Vector2(0.29,1.043),Vector2(0.015,1.36)]
	for i in profile.size()-1:
		var start: Vector2 = profile[i]*r
		var end: Vector2 = profile[i+1]*r
		_b.course(p+Y*start.y,start.x,end.x,end.y-start.y,BRASS if i==0 else cap.lightened(i*0.043),16)
	_b.box(p+Y*r*1.34,r*0.033,r*0.22,r*0.033,BRASS)

func _keep_tower(p: Vector3, rise: float) -> void:
	_b.box(p+Y*rise*0.5,1.41,rise*0.5,1.41,_stone.darkened(0.18))
	for n: Vector3 in [X,-X,Z,-Z]:
		_window(p+Y*rise*0.49+n*1.414,n,0.89,false)
	var rim := p+Y*rise
	_b.box(rim,1.623,0.232,1.623,_wood)
	for s: float in [-1.0,1.0]:
		for k in range(-1,2):
			_b.box(rim+Vector3(s*1.32,0.61,k*1.32),0.311,0.396,0.311,_stone)
		_b.box(rim+Vector3(0,0.61,s*1.32),0.311,0.396,0.311,_stone)
	if _snow or rise>5.0:
		_spire(rim+Y*0.274,1.73,3.76)

func _room() -> void:
	var counter := Vector3(0,0,1.6-_d)
	# The central weave is flat. Even the shortest room has a clear path
	# around both ends of the counter and between the doors and its front.
	var runner := Vector3(0,0.038,1.064)
	_b.panel(runner,X*1.52,-Z*(_d-1.42),_flag.darkened(0.253))
	for s: float in [-1.0,1.0]:
		_b.panel(runner+Y*0.006+X*s*1.235,X*0.065,-Z*(_d-1.49),CORD)
		_b.panel(runner+Y*0.007+X*s*1.37,X*0.019,-Z*(_d-1.49),BRASS)
	for i in floori((_d-1.63)*1.38):
		var mark := runner+Y*0.009-Z*(_d-2.29-i*1.44)
		_b.panel(mark,(X+Z)*0.314,(X-Z)*0.314,CORD)
		_b.panel(mark+Y*0.004,(X+Z)*0.217,(X-Z)*0.217,_flag)
	var bays := maxi(2,floori((_d-0.22)/3.35)*2)
	for i in bays:
		var z := (i+0.5)*(2.0*_d-0.44)/bays-_d+0.22
		for s: float in [-1.0,1.0]:
			var foot := Vector3(s*(_w-0.16),0,z)
			if _kind != 5:
				_window(foot+Y*2.11,-X*s,1.0,true)
			else:
				_b.beam(foot+Z,Y*(_h-0.17)+foot-Z,0.054,_wood)
				_b.beam(foot-Z,Y*(_h-0.17)+foot+Z,0.054,_wood)
		var rib := Vector3(0,_h-0.19,z)
		_b.box(rib,_w-0.16,0.19,0.146,_wood)
		for s: float in [-1.0,1.0]:
			_b.beam(rib+X*s*(_w-0.18)-Y*1.28,rib+X*s*(_w-1.91),0.112,_wood)
		if _kind == 0:
			var drop := Vector3(0,5.23,z)
			_b.beam(rib,drop,0.044,BRASS)
			_b.course(drop-Y*0.33,0.62,0.863,0.329,BRASS)
			for s: float in [-1.0,1.0]: _lamp(drop+X*s*0.691+Y*0.22)
	for s: float in [-1.0,1.0]:
		_b.box(Vector3(s*(_w-0.19),0.44,0),0.066,0.18,_d-0.17,_wood)
		var banner := Vector3(s*minf(3.21,_w-0.97), minf(_h-0.61,6.83),-_d+0.235)
		if _kind==1 and s>0:
			_workrail(Vector3(_w-2.37,3.83,-_d+0.54))
		else:
			_standard(banner,0.69,banner.y-1.03)
		_lamp(Vector3(s*1.47,2.88,-_d+0.526))
		_b.box(counter+Vector3(s*1.421,0.48,0),0.14,0.48,0.48,_wood)
	_b.box(counter+Y*0.47,1.372,0.446,0.445,_tile)
	_b.box(counter+Y*0.94,1.65,0.08,0.55,BOARDS)
	_b.box(counter+Y*0.84,1.616,0.036,0.513,BRASS)
	_sign(counter+Vector3(0,0.46,0.479),0.316)
	var top := counter+Y*1.02
	var back := Vector3(0,0,-_d+0.197)
	match _kind:
		0:
			# The scales and weights of the timber exchange.
			_b.box(top+Y*0.081,0.29,0.081,0.204,_wood)
			_b.box(top+Y*0.654,0.046,0.59,0.046,BRASS)
			_b.box(top+Y*1.063,0.842,0.036,0.036,BRASS)
			for s: float in [-1.0,1.0]:
				var pan := top+X*s*0.678+Y*0.485
				_b.course(pan,0.11,0.285,0.125,BRASS)
				for k: float in [-1.0,1.0]:
					_b.beam(pan+X*k*0.261+Y*0.106,pan+Y*0.59,0.015,CORD)
				_pot(top+X*s*1.231,0.221,_tile)
			_standard(back+Y*(_h-0.81),1.473,_h-4.27)
		1:
			for i in 3:
				var ledge := back+Vector3(0,1.57+i*0.575,0.136)
				_b.box(ledge,1.25,0.048,0.211,_wood)
				for j in 6:
					_pot(ledge+Vector3((j-2.5)*0.389,0.046,0.042),0.146,[_flag,SALT,_tile][(j+i)%3])
			for i in 3:
				_bundle(top+X*(0.953*i-0.944),[_flag,_tile,CORD][i])
		2:
			# A wall furnace leaves the shop floor open to the workbench.
			_b.box(back+Y*2.07,1.18,0.844,0.093,IRON)
			_b.panel(back+Y*2.081+Z*0.103,X*0.93,Y*0.561,FIRE)
			for i in range(-4,5):
				_b.box(back+Vector3(i*0.19,1.956,0.137),0.034,0.449,0.023,IRON)
			_b.box(top+Y*0.096,0.497,0.095,0.27,IRON)
			_b.box(top+Y*0.24,0.289,0.145,0.196,IRON)
			_b.box(top+Y*0.396,0.643,0.11,0.237,IRON.lightened(0.261))
			_b.box(top+Vector3(0.958,0.057,0.078),0.458,0.051,0.05,CORD)
			_b.box(top+Vector3(1.271,0.111,0.078),0.119,0.109,0.214,IRON)
		3:
			for i in range(-1,2):
				var hook := back+Vector3(i*0.804,2.942,0.117)
				_b.box(hook,0.081,0.079,0.142,BRASS)
				for s: float in [-1.0,1.0]:
					var stirrup := hook+Vector3(s*0.203,-1.341,0.151)
					_b.beam(hook,stirrup,0.043,_wood)
					_b.beam(stirrup,stirrup-X*s*0.218,0.046,BRASS)
				_bundle(top+X*i*0.983,_flag if i==0 else CORD)
		4:
			_bundle(top-X*0.864,_tile)
			_pot(top+X*0.62,0.305,_flag)
			for i in range(-2,3):
				_b.beam(top+X*0.62+Y*0.43,top+X*(0.62+0.169*i)+Y*(1.233-0.105*absf(i)),0.052,Color("729449"))
		5:
			_b.box(top+Y*0.087,0.477,0.084,0.406,IRON)
			_b.course(top+Y*0.17,0.31,0.36,0.093,FIRE)
			_pot(top+Y*0.261,0.39,IRON)
			for s: float in [-1.0,1.0]: _pot(top+X*1.112*s,0.205,_tile)
		6:
			for i in 5:
				var shelf := back+Vector3((i-2)*0.47,1.693,0.104)
				_b.box(shelf,0.23,0.075,0.191,_wood)
				_pot(shelf+Y*0.075,0.219,_flag if i%2 else _tile)
			_pot(top-X*0.914,0.347,_tile)
			for i in 3: _pot(top+X*(0.41+i*0.387),0.153,BRASS)

# The right-hand wall of each exchange shows the work described outside.
# Keep the gear above a visitor behind the desk. These belong to the shop.
func _workrail(p: Vector3) -> void:
	_b.box(p,1.56,0.069,0.064,_wood)
	for s: float in [-1.0,1.0]:
		_b.box(p+X*s*1.41-Z*0.16,0.072,0.106,0.232,BRASS)
	match _theme:
		0,13: # A red return loop at Hullfast, cork floats at Brindlewick.
			for i in 9:
				var knot := p+X*(i-4)*0.313
				_b.beam(knot,knot-Y*1.31,0.019,_tile)
				if i%2==0:
					_b.box(knot-Y*0.174,0.089,0.141,0.096,CORD if _theme==13 else SALT)
			for i in 5:
				var strand := p-Y*(0.255+i*0.262)
				_b.box(strand,1.271,0.017,0.017,CORD)
			if _theme==0:
				_hoop(p+X*0.63-Y*0.711+Z*0.063,0.241,_flag)
		1,9: # A moss mattress in Pennyreed, fresh rushes at the court.
			if _theme==1:
				_b.box(p-Y*0.75,1.219,0.715,0.169,Color("798453"))
				for i in range(-2,3):
					_b.box(p+X*i*0.484-Y*0.75,0.057,0.763,0.184,CORD)
			else:
				for i in 4:
					var sheaf := p+X*(i-1.5)*0.64
					for j in range(-2,3):
						_b.beam(sheaf+X*j*0.046,sheaf+X*j*0.124-Y*(1.63-0.089*absf(j)),0.047,
								Color("7d8747") if j%2 else CORD)
					_b.box(sheaf-Y*0.422,0.197,0.065,0.109,_flag)
		2: # Coiled ferry lines in two gauges.
			for s: float in [-1.0,1.0]:
				var pin := p+X*s*0.694
				var radius := 0.489+s*0.063
				for i in 3:
					_hoop(pin-Y*0.64,radius-i*0.097,CORD)
				_b.box(pin-Y*0.205,0.072,0.23,0.124,_flag)
		3,4,6: # Saltmirror's mending, numbered ferry stubs and ink-stained aprons.
			for i in 3:
				var start := p+X*(i-1)*0.874
				var shade := _flag if i==1 else SALT
				if _theme==6: shade = DARK
				var left := start-X*0.372
				var right := start+X*0.372
				var drop := Y*(1.337+0.118*(i%2))-Z*0.096
				_b.face(left,left-drop-X*0.036,right-drop+X*0.036,right,shade)
				var patch := start-Y*0.755+Z*0.071
				if _theme==3:
					_b.panel(patch+X*0.092,X*0.23,Y*0.186,_tile)
					_b.panel(patch-Y*0.429+Z*0.039,X*0.39,Y*0.041,CORD)
				elif _theme==4:
					_b.panel(patch,X*0.265,Y*0.13,_wood)
					for j in i+1:
						_b.panel(patch+X*(j-0.5*i)*0.127+Z*0.02,X*0.022,Y*0.079,SALT)
				else:
					_b.panel(patch-Y*0.389+Z*0.026,X*0.36,Y*0.124,IRON)
					_b.panel(patch+Y*0.383,X*0.402,Y*0.039,CORD)
		5: # Blue-handled cups kept separate until their rims have rung true.
			for i in 5:
				var rim := p+X*(i-2)*0.551
				_hoop(rim-Y*0.126,0.155,_tile)
				_b.course(rim-Y*0.744,0.173,0.222,0.523,SALT,8)
				_b.course(rim-Y*0.31,0.223,0.226,0.071,_flag if i==1 else _tile,8)
				_b.course(rim-Y*0.225,0.222,0.009,0.045,_tile,8)
		7,15: # Water pails or the copper gauges used to settle the rain bets.
			for s: float in [-1.0,1.0]:
				var ring := p+X*s*0.712
				var vessel := ring-Y*1.421+Z*0.115
				var lip := 0.423 if _theme==7 else 0.27
				_b.course(vessel,lip*0.74,lip,0.888,_tile if _theme==7 else BRASS)
				for t: float in [-1.0,1.0]:
					_b.beam(ring,vessel+Y*0.89+X*t*lip,0.034,IRON)
				if _theme==15:
					for j in 5:
						_b.box(vessel+Y*(0.13+0.131*j)+Z*(0.21+0.01*j),0.073,0.014,0.017,IRON)
				else:
					_b.course(vessel+Y*0.762,0.423,0.44,0.114,CORD)
		8: # Windfalls drying on strings at Pearwood.
			for i in 5:
				var cord := p+X*(i-2)*0.513
				var count := 3+i%2
				var half := 0.18*count
				_b.box(cord-Y*half,0.018,half,0.018,CORD)
				for j in count:
					var slice := cord-Y*(0.346+0.359*j)
					_b.course(slice,0.09,0.19,0.147,_flag,6)
					_b.course(slice+Y*0.147,0.19,0.025,0.174,_flag.lightened(0.135),6)
		10: # Pointed glass with a sailcloth wrap.
			for i in 4:
				var pane := p+X*(i-1.5)*0.554
				_b.course(pane-Y*1.56,0.007,0.281,0.676,Color("65bab1"),5)
				_b.course(pane-Y*0.884,0.281,0.038,0.887,Color("99dbe3"),5)
				_b.box(pane-Y*0.871,0.268,0.132,0.26,SALT)
		11: # The saw has a handle for each end of the ice cut.
			_b.panel(p-Y*0.77,X*1.184,Y*0.246,IRON)
			for i in 11:
				var tooth := p+X*(i-5)*0.209-Y*1.012
				_b.face(tooth-X*0.099,tooth+X*0.099,tooth+X*0.016-Y*0.135,tooth-X*0.029-Y*0.135,SALT)
			for s: float in [-1.0,1.0]:
				_b.box(p+X*s*1.168-Y*0.661,0.069,0.697,0.097,CORD)
		12: # Shallow, flour-marked bread peels by the Kettle ovens.
			for i in 4:
				var grip := p+X*(i-1.5)*0.593
				_b.box(grip-Y*0.422,0.047,0.462,0.049,_wood)
				_b.box(grip-Y*1.105,0.246,0.402,0.071,BOARDS)
				_b.panel(grip-Y*1.302+Z*0.08,X*0.183,Y*0.054,SALT)
		14: # Spare boots paired toe to toe for the next rescue party.
			for i in 4:
				var cuff := p+X*(i-1.5)*0.675
				_b.box(cuff-Y*0.528,0.152,0.526,0.195,_wood)
				_b.box(cuff-Y*0.166,0.18,0.119,0.208,SALT)
				var toe := cuff-Y*1.097+X*(0.093 if i%2==0 else -0.093)
				_b.box(toe,0.218,0.159,0.18,BOARDS)
				_b.box(toe-Y*0.152,0.23,0.052,0.192,DARK)

func _hoop(p: Vector3, radius: float, dye: Color) -> void:
	for i in 12:
		var a := TAU*i/12.0
		var b := TAU*(i+1)/12.0
		var first := X*cos(a)+Y*sin(a)
		var last := X*cos(b)+Y*sin(b)
		_b.face(p+first*(radius-0.034),p+first*(radius+0.034),
				p+last*(radius+0.034),p+last*(radius-0.034),dye)

func _pot(p: Vector3, r: float, dye: Color) -> void:
	_b.course(p,r*0.71,r,0.7*r,dye,8)
	_b.course(p+Y*0.7*r,r,0.663*r,0.766*r,dye,8)
	_b.course(p+Y*1.466*r,r*0.734,r*0.768,r*0.204,BRASS,8)
	_b.course(p+Y*1.67*r,r*0.755,0.001,-r*0.136,DARK,8)

func _bundle(p: Vector3, dye: Color) -> void:
	_b.box(p+Y*0.166,0.391,0.166,0.29,dye)
	_b.box(p+Y*0.331,0.399,0.038,0.301,SALT)
	for s: float in [-1.0,1.0]:
		_b.box(p+X*s*0.207+Y*0.193,0.041,0.195,0.307,_wood)
