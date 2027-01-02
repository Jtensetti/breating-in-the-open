extends Node3D
## Fixed forms are grouped by place and mesh, not by colour.
## Movements of the clapper and stones come only from the server.
const BRASS := Color("e4a247")
const SHADE := Color("733929")
const STONE := Color("f5e1ba")
const TILE := Color("c64326")
const BLUE := Color("286c79")
const IVORY := Color("fff3cd")
const O := Vector3.ZERO
const Y := Vector3.UP
const X := Vector3.RIGHT
const Z := Vector3.BACK
var rand := RandomNumberGenerator.new()
var varld: Varldsvy
var material := ShaderMaterial.new()
var former := {}
var rader := {}
var ort := Transform3D.IDENTITY
var klapp := Node3D.new()
var stenar: Array[MeshInstance3D] = []
var slag := -1
var blad := CPUParticles3D.new()
var sken := OmniLight3D.new()
# In front of each open doorway, for the light that spills onto the path at night.
var windows := PackedVector3Array()

# A fold along the midrib gives two different reflections when the leaf turns in the wind.
# The same ten triangles are used in the crown, on the path and by the leaf fall.
func _lov(langd := 1.0, bredd := 1.0) -> ArrayMesh:
	var yta := SurfaceTool.new()
	yta.begin(Mesh.PRIMITIVE_TRIANGLES)
	for sida in [-1.0,1.0]:
		# A round belly and a blunt tip, so it reads as a leaf or a petal and not a splinter.
		var kant := [Vector3(-1,0,0),Vector3(-0.66,0.04,sida*0.58),Vector3(-0.12,0.10,sida*0.96),
			Vector3(0.44,0.02,sida*0.80),Vector3(0.84,-0.05,sida*0.36),Vector3(1.0,0.04,0)]
		var punkter := []
		for i in 5: punkter.append_array([Vector3(-0.1,0.71,0),kant[i],kant[i+1]])
		if sida < 0: punkter.reverse()
		for q in punkter: yta.add_vertex(Basis(X,0.84 if langd < 1.0 else 0.0)*(q*Vector3(langd,bredd,bredd)))
	yta.generate_normals()
	yta.index()
	return yta.commit()

func _form(namn: String) -> Mesh:
	if former.has(namn): return former[namn]
	var form: Mesh
	match namn:
		"box": form = BoxMesh.new()
		"lov": form = _lov()
		"klot", "sten":
			var m := SphereMesh.new()
			m.radial_segments = 8 if namn == "klot" else 6
			m.rings = 4 if namn == "klot" else 2
			m.radius = 1.0
			m.height = 2.0
			form = m
		"ring":
			var m := TorusMesh.new()
			m.inner_radius = 0.88
			m.outer_radius = 1.0
			m.rings = 28
			m.ring_segments = 6
			form = m
		_:
			var m := CylinderMesh.new()
			m.radial_segments = 20 if namn == "rund" else 8
			m.rings = 0   # straight sides; thousands of these stand in the shadow map
			m.top_radius = 0.0 if namn == "spets" else (0.62 if namn == "gren" else 1.0)
			m.bottom_radius = 1.0
			m.height = 1.0
			form = m
	former[namn] = form
	return form

func bit(n: String, p: Vector3, s: Vector3, c: Color, b := Basis.IDENTITY, typ := 0, vind := 0.0) -> void:
	if not rader.has(n): rader[n] = []
	rader[n].append([ort * Transform3D(b.scaled_local(s), p), c, Color(typ, vind, 0.0, 0.0)])

func stav(a: Vector3, b: Vector3, r: float, c: Color, n := "stav", typ := 0) -> void:
	var d := b - a
	var rot := Basis(Quaternion(Y, d.normalized()))
	bit(n, (a+b)*0.5, Vector3(r,d.length(),r), c, rot, typ)

func ring(p: Vector3, r: float, c := BRASS, b := Basis.IDENTITY) -> void:
	bit("ring",p,Vector3(r,r,r),c,b,2)

func bygg_del(namn: String, avst := 230.0, skugga := true) -> void:
	for n in rader:
		var r: Array = rader[n]
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.use_custom_data = true
		mm.mesh = _form(n)
		mm.instance_count = r.size()
		for i in r.size():
			mm.set_instance_transform(i, r[i][0])
			mm.set_instance_color(i, r[i][1])
			mm.set_instance_custom_data(i, r[i][2])
		var nod := MultiMeshInstance3D.new()
		nod.name = namn + n
		nod.multimesh = mm
		nod.material_override = material
		nod.visibility_range_end = avst
		# Loose leaves and paving lie flat. Their shadows cost more than they show.
		if not skugga or n in ["lov", "gatsten"] or namn == "Vad" and n == "sten": nod.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(nod)
	rader.clear()

func last(n: String, p := O, a := 0.0, s := 1.0) -> Node3D:
	var modell: Node3D = load("res://verkstad/" + n + ".glb").instantiate()
	add_child(modell)
	modell.transform = ort * Transform3D(Basis(Y,a).scaled(Vector3.ONE*s), p)
	for m in modell.find_children("*","MeshInstance3D",true,false):
		m.visibility_range_end = 80.0
	return modell

func plats(p: Vector3, a := 0.0, s := 1.0) -> void:
	ort = Transform3D(Basis(Y,a).scaled(Vector3.ONE*s),p)

func radie(a: float) -> Vector3:
	return Vector3(cos(a),0,sin(a))

func f(minsta: float, storsta: float) -> float:
	return rand.randf_range(minsta,storsta)

var _lund := preload("res://skript/lund.gd").new()

func trad(nr: int) -> void:
	_lund.bygg(self,ort,nr)

# The two raised roof slopes leave room for light in the loft.
# One shared mesh with a curved tile edge, eaves, soffit and plaster.
# The edge at u = 0.28 meets the 2.42 m radius of the bearing wall. The roof levels
# out at u = 0.56 above the upper frame with a radius of 1.48 m (karna/src/gard.rs).
func _takpunkt(a: float, u: float) -> Vector3:
	var gavel := 1.44*pow(cos(a),10.0)+0.33*pow(sin(a),8.0)
	var hojd := 3.37 + gavel*pow(1.0-u,1.8) + u + 1.46*smoothstep(0.13,0.7,u)
	return Vector3(sin(a),0,cos(a))*3.36*(1.0-u) + Y*hojd

func _takfalt(m: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d: Vector3, ton: Color) -> void:
	m.set_color(ton)
	for p in [a,b,c,a,c,d]:
		m.add_vertex(p)

func _tegeltak() -> ArrayMesh:
	var m := SurfaceTool.new()
	m.begin(Mesh.PRIMITIVE_TRIANGLES)
	var antal := 48
	for i in antal:
		var a := TAU*i/antal
		var b := TAU*(i+1)/antal
		var fot := _takpunkt(a,0.0)
		var kant := _takpunkt(b,0.0)
		var inre := _takpunkt(a,0.28)
		var granne := _takpunkt(b,0.28)
		_takfalt(m,fot,kant,kant-Y*0.16,fot-Y*0.16,Color("88432a"))
		_takfalt(m,fot-Y*0.16,kant-Y*0.16,granne-Y*0.12,inre-Y*0.12,Color("a5653d"))
		_takfalt(m,inre-Y*0.12,granne-Y*0.12,granne.slide(Y)*0.98+Y*3.1,inre.slide(Y)*0.98+Y*3.1,STONE)
		for j in 9:
			# The lower lip of the tile shades the row below. The same corners sideways
			# give a tight surface even where the roof bends steeply over the gable.
			var u := 0.106*j
			var v := 0.106*(j+1)
			var p := _takpunkt(a,u)
			var q := _takpunkt(b,u)
			var r := _takpunkt(a,v)
			var s := _takpunkt(b,v)
			var mitt := _takpunkt((a+b)*0.5,u)+Y*0.106
			var topp := _takpunkt((a+b)*0.5,v)+Y*0.027
			var c := TILE.lerp(Color("ff9c59"),f(-0.19,0.46))
			_takfalt(m,p+Y*0.065,r,topp,mitt,c)
			_takfalt(m,mitt,topp,s,q+Y*0.065,c.darkened(0.08))
			_takfalt(m,p+Y*0.065,mitt,mitt-Y*0.085,p-Y*0.01,c.darkened(0.24))
			_takfalt(m,mitt,q+Y*0.065,q-Y*0.01,mitt-Y*0.085,c.darkened(0.3))
	m.generate_normals()
	m.index()
	return m.commit()

func _kvarnlykta() -> void:
	var p := Vector3(-1.09,2.24,2.56)
	stav(p+Y*0.44-Z*0.54,p+Y*0.44+Z*0.1,0.04,SHADE)
	stav(p+Y*0.22-Z*0.54,p+Y*0.44-Z*0.1,0.027,SHADE)
	ring(p+Y*0.35,0.108,BRASS,Basis(X,PI/2))
	bit("spets",p+Y*0.22,Vector3(0.19,0.14,0.19),SHADE)
	bit("stav",p,Vector3(0.13,0.34,0.13),Color("ffb544"),Basis.IDENTITY,3)
	for j in 4:
		var kant := p+radie(j*PI*0.5+0.78)*0.132
		stav(kant-Y*0.18,kant+Y*0.18,0.017,SHADE)
	bit("stav",p-Y*0.19,Vector3(0.16,0.064,0.16),BRASS,Basis.IDENTITY,2)
	bit("spets",p-Y*0.31,Vector3(0.043,0.22,0.043),Color("ac3524"))

func _kvarnranka(a: float, hojd: float, langd: float, blom: Color) -> void:
	var antal := ceili(langd/0.125)
	var fas := f(0.0,TAU)
	var gren := Basis(Y,a).z*2.36 + Y*hojd
	for j in antal:
		var b := Basis(Y,a+0.035*sin(j*0.91+fas))
		var led := b.z*2.55 + Y*(hojd-0.125*j)
		stav(gren,led,0.017,Color("595133"))
		gren = led
		for sida in [-1,1]:
			var p: Vector3 = led+b.x*sida*f(0.045,0.13)
			var blad := Color("49602a").lerp(Color("acbe48"),f(0.0,1.0))
			var vinkel := b*Basis(Z,-0.65*sida)*Basis(X,0.83)
			bit("lov",p,Vector3(0.18,0.044,0.102),blad,vinkel,1,0.032)
		if (j%3) != 0:
			var knopp := led + b.z*0.102
			for i in 4:
				var v := b*Basis(Z,PI*0.5*i+fas)
				bit("lov",knopp+v.x*0.065,Vector3(0.081,0.023,0.064),blom,v*Basis(X,PI/2),1,0.022)
			bit("sten",knopp+b.z*0.021,Vector3.ONE*0.046,BRASS)

func hus() -> void:
	if not former.has("tegeltak"): former["tegeltak"] = _tegeltak()
	var accent := Color("ae4238").lerp(Color("e3923b"),f(0.0,0.94))
	var fog := Color("9a7962")
	windows.append(ort*Vector3(0,1.9,3.5))
	var puts := STONE.lerp(IVORY,f(0.0,0.86))
	# Match the 20-sided shell in karna/src/gard.rs. Keep the three
	# street-facing facets open between the jambs and below the lintel.
	bit("rund",Y*0.06,Vector3(2.45,0.24,2.45),fog)
	bit("rund",Y*3.23,Vector3(2.42,0.22,2.42),SHADE)
	for i in range(2,19):
		var face := Basis(Y,TAU*i/20.0)
		bit("box",face.z*2.30+Y*1.65,Vector3(0.76,2.94,0.24),puts,face)
		bit("box",face.z*2.17+Y*0.36,Vector3(0.72,0.22,0.06),SHADE,face)
	for side in [-1,1]:
		bit("box",Vector3(1.05*side,1.65,2.26),Vector3(0.24,2.94,0.48),puts)
	bit("box",Vector3(0,2.83,2.26),Vector3(1.86,0.58,0.48),puts)
	bit("box",Vector3(0,2.63,2.51),Vector3(1.9,0.18,0.08),SHADE)
	bit("box",Vector3(0,0.185,2.22),Vector3(1.86,0.018,0.18),BRASS,Basis.IDENTITY,2)
	# Staggered courses leave the threshold clear.
	for j in 2:
		for i in 24:
			var b := Basis(Y,0.50+(TAU-1.0)*(i+0.5)/24.0+0.039*j)
			var ton := Color("b18c74").lerp(Color("e7ccab"),f(0.0,1.0))
			bit("box",b.z*2.43+Y*(0.14+j*0.29),Vector3(0.55,0.275,0.15),ton,b)
	for i in 8:
		var a := i*PI/4.0
		var b := Basis(Y,a)
		var d := b.z
		var w := 0.48 if i > 0 else 1.05
		var sill := 1.17 if i > 0 else 0.18
		var glas := Color("383540") if i%3 else Color("503637")
		if i > 0:
			bit("box",d*2.37+Y*(1.15+sill*0.5),Vector3(w*2.,2.3-sill,0.19),SHADE,b)
			bit("box",d*2.46+Y*(1.15+sill*0.5),Vector3(w*1.74,2.16-sill,0.08),glas,b)
			bit("rund",d*2.425+Y*2.21,Vector3(w*0.92,0.08,w*0.9),glas,b*Basis(X,PI/2))
			for j in 5:
				var v := (j+1)*PI/6
				var nedre := d*2.49+Y*2.22
				stav(nedre,nedre+(b.x*cos(v)+Y*sin(v))*w*0.94,0.022,BRASS,"stav",2)
			bit("box",d*2.49+Y*2.22,Vector3(1.96*w,0.093,0.115),SHADE,b)
			bit("box",d*2.15+Y*1.76,Vector3(0.98,1.19,0.085),SHADE,b)
			bit("box",d*2.09+Y*1.76,Vector3(0.78,1.01,0.052),Color("ffcc83"),b,3)
			bit("box",d*2.05+Y*1.76,Vector3(0.055,1.01,0.05),SHADE,b)
			bit("box",d*2.05+Y*1.76,Vector3(0.83,0.055,0.05),SHADE,b)
		for j in 11:
			var t := j*PI/10.
			var c := puts.lerp(fog,f(0.01,0.32))
			var bredd := 0.26 if j==5 else 0.195
			bit("box",d*2.43+b.x*(cos(t)*w)+Y*(2.25+sin(t)*w),Vector3(bredd,w*0.36,0.26),c,b*Basis(Z,t))
		var n := 3 if i>0 else 6
		var h := (2.25-sill)/n
		for s in [-1,1]:
			for j in n:
				var c := puts.lerp(fog,f(0.06,0.33))
				bit("box",d*2.43+b.x*w*s+Y*(sill+h*(j+0.5)),Vector3(f(0.177,0.209),h-0.012,0.246),c,b)
		if i > 0:
			bit("box",d*2.49+Y*1.73,Vector3(0.075,1.12,0.11),Color("bc7e46"),b)
			bit("box",d*2.49+Y*1.87,Vector3(0.96,0.075,0.11),Color("bc7e46"),b)
			bit("box",d*2.5+Y*1.12,Vector3(1.32,0.15,0.39),SHADE,b)
			if i%2:
				bit("box",d*2.58+Y*1.24,Vector3(1.13,0.18,0.23),Color("a45b37"),b)
				for k in 8:
					var punkt := d*2.61+b.x*f(-0.53,0.53)+Y*f(1.29,1.42)
					bit("sten",punkt,Vector3(0.14,0.11,0.14),Color("688036"))
					if k%2: bit("sten",punkt+Y*0.095,Vector3.ONE*0.094,accent)
		else:
			# Reuse the seven seeded oak boards inside. Later flowers and
			# chimney placements retain the original random sequence.
			for j in 7:
				var ek := Color("683822").lerp(Color("a46232"),f(0.25,1.0))
				bit("box",Z*0.28+X*(j-3.0)*0.4+Y*0.186,Vector3(0.39,0.018,3.18),ek)
			bit("box",Vector3(0,0.205,0.64),Vector3(1.19,0.018,2.42),accent)
			for side in [-1,1]:
				bit("box",Vector3(side*0.49,0.22,0.64),Vector3(0.04,0.012,2.42),IVORY)
			bit("box",Vector3(0,0.58,-1.60),Vector3(1.9,0.80,0.76),SHADE)
			bit("box",Vector3(0,0.96,-1.60),Vector3(1.98,0.08,0.80),Color("bd7650"))
			for k in 3:
				var jar := Vector3((k-1)*0.51,1.14,-1.60)
				bit("rund",jar,Vector3(0.16,0.28,0.16),BLUE if k==1 else accent)
				bit("rund",jar+Y*0.16,Vector3(0.11,0.07,0.11),BRASS,Basis.IDENTITY,2)
			ring(Z*2.56+Y*2.9,0.18,BRASS,Basis(X,PI/2))
		# A short strut at each rafter, anchored between the windows.
		var sparre := Basis(Y,a+PI/8.0)
		var takfot := _takpunkt(a+PI/8.0,0.025)-Y*0.16
		stav(sparre.z*2.39+Y*2.7,takfot,0.074,SHADE)
		stav(_takpunkt(a+PI/8.0,0.29)-Y*0.15,takfot+sparre.z*0.17,0.097,Color("864426"))
	for sida in [-1,1]:
		var ljus: Vector3 = Z*2.44*sida+Y*3.715
		var runt := Basis(X,PI/2)
		bit("rund",ljus,Vector3(0.378,0.12,0.378),Color("3b3040"),runt)
		bit("ring",ljus,Vector3(0.425,0.96,0.425),Color("97542e"),runt)
		for v in [X,Y]:
			stav(ljus-v*0.37+Z*sida*0.07,ljus+v*0.37+Z*sida*0.07,0.03,Color("bf7840"))
	bit("tegeltak",O,Vector3.ONE,Color.WHITE.lerp(Color("ffd292"),f(0.03,0.61)))
	bit("spets",Y*5.96,Vector3(0.48,0.87,0.48),TILE)
	stav(Y*6.28,Y*6.75,0.056,BRASS)
	ring(Y*6.64,0.16,BRASS,Basis(X,PI/2))
	var skorsten := Vector3(-1.47 if f(0.0,1.0)>0.5 else 1.47,f(4.23,4.93),-0.4)
	bit("box",skorsten,Vector3(0.68,2.68,0.68),puts)
	bit("box",skorsten+Y*1.24,Vector3(0.8,0.11,0.8),SHADE)
	bit("box",skorsten+Y*1.36,Vector3(0.88,0.15,0.88),TILE)
	_kvarnlykta()
	for a in [0.425,1.19,4.4,5.75]:
		_kvarnranka(a,3.17,f(1.16,2.35),IVORY if a>3.0 else accent)

# The gate is drawn in its own metres and stands this much larger on the brow.
# The axle, the pull line and the obstacles in karna follow the same size.
const GATE := 1.5

func _floor(x: float, z: float) -> Vector3:
	return Vector3(x,varld.garden_floor(x,z),z)

# Sweep a hewn cross section along the fork. The same mesh is turned half
# round for the other side. Obstacles and the axle of the bell stay where they are.
func _klockbage() -> ArrayMesh:
	# X, height and radius. Put the waist outside the ring of the pull line.
	var profil := PackedVector3Array([
		Vector3(2.0,0.12,0.56),Vector3(2.02,0.49,0.48),
		Vector3(2.075,0.8,0.429),Vector3(2.092,1.08,0.403),
		Vector3(2.05,1.46,0.392),Vector3(2.045,1.72,0.388),
		Vector3(2.112,2.1,0.392),Vector3(2.155,2.44,0.396),
		Vector3(2.148,2.77,0.387),Vector3(2.084,3.10,0.375),
		Vector3(1.973,3.44,0.36),Vector3(1.83,3.78,0.345),
		Vector3(1.68,4.1,0.332),Vector3(1.52,4.39,0.31),
		Vector3(1.344,4.69,0.278),Vector3(1.14,4.97,0.241),
		Vector3(0.905,5.25,0.198),Vector3(0.676,5.52,0.148),
		Vector3(0.497,5.76,0.102),Vector3(0.375,5.98,0.059),
		Vector3(0.321,6.15,0.012)])
	var m := SurfaceTool.new()
	m.begin(Mesh.PRIMITIVE_TRIANGLES)
	var forra := PackedVector3Array()
	for i in profil.size():
		var p := profil[i]
		var rikt := profil[mini(i+1,profil.size()-1)]-profil[maxi(i-1,0)]
		var ram := Basis(Quaternion(Y,rikt.slide(Z).normalized()))
		var rad := PackedVector3Array()
		for j in 20:
			var a := TAU*j/20.0
			# The hollow ends in a point on both sides of the foot.
			var spar := 0.39*(1.0-smoothstep(1.18,2.22,p.y)) if j%10==5 else 0.0
			var r := p.z*(1.0-spar+0.013*sin(j*4.18+i*0.79))
			rad.append(p.slide(Z)+ram*radie(a)*r)
		if i>0:
			for j in 20:
				var k := (j+1)%20
				var ton := 0.55+0.17*cos(j*2.7)+0.085*sin(j*4.9+i*1.89)
				var sten := Color("ab9689").lerp(Color("e6d6ba"),ton)
				if j%10 in [4,5]:
					sten = sten.lerp(Color("584649"),0.84*(1.0-smoothstep(1.16,2.18,p.y)))
				m.set_color(sten)
				for q in [forra[j],forra[k],rad[j],rad[j],forra[k],rad[k]]:
					m.add_vertex(q)
		forra = rad
	m.generate_normals()
	m.index()
	return m.commit()

func _klockbeslag(p: Vector3, b: Basis, r: float) -> void:
	var brons := Color("9b592d")
	bit("rund",p,Vector3(r,0.222,r),brons,b,2)
	for sida in [-1,1]:
		ring(p+b.y*0.105*sida,r+0.035,BRASS,b)
	for j in 10:
		var q := p+b*radie(j*TAU/10.0)*r
		bit("sten",q,Vector3.ONE*0.043,Color("ebbf6f"),b,2)

func _faste() -> void:
	plats(_floor(115,297),0.0,GATE)
	former["klockbage"] = _klockbage()
	for s in [-1,1]:
		var fot: Vector3 = X*s*2.0
		var ram := Basis(Y,PI if s<0 else 0.0)
		bit("klockbage",O,Vector3.ONE,Color.WHITE,ram)
		bit("rund",fot+Y*0.086,Vector3(0.695,0.20,0.695),Color("ae9080"))
		bit("rund",fot+Y*0.255,Vector3(0.606,0.162,0.606),Color("d4bd9b"))
		ring(fot+Y*0.34,0.56,Color("a57243"))
		_klockbeslag(ram*Vector3(1.83,3.78,0),ram*Basis(Z,0.436),0.364)
		# The wooden yoke rests in two metal shoes. The band goes over the pin.
		bit("rund",ram*Vector3(1.14,4.39,0),Vector3(0.171,0.213,0.171),Color("ad6b35"),ram*Basis(Z,PI/2),2)
		for h in [1.04,1.24]:
			ring(ram*Vector3(h,4.39,0),0.19,BRASS,ram*Basis(Z,PI/2))
	stav(Vector3(-1.64,4.39,0),Vector3(1.64,4.39,0),0.131,SHADE)
	stav(Y*3.23,Y*4.4,0.091,BRASS,"rund",2)
	ring(Y*4.01,0.22,BRASS,Basis(X,PI/2))
	# A hollow bell. The inner radius at the striking band matches the pendulum at its widest.
	var lathe := SurfaceTool.new()
	lathe.begin(Mesh.PRIMITIVE_TRIANGLES)
	var profil := PackedVector2Array([
		Vector2(0.04,3.63),Vector2(0.24,3.60),Vector2(0.50,3.49),
		Vector2(0.611,3.38),Vector2(0.67,3.24),Vector2(0.691,3.08),
		Vector2(0.718,2.64),Vector2(0.78,2.13),Vector2(0.813,2.01),
		Vector2(0.90,1.81),Vector2(1.02,1.62),Vector2(0.905,1.59),
		Vector2(0.65,2.12),Vector2(0.54,3.16),Vector2(0.03,3.4)])
	# Darker cast skin under the beads, polished bronze along the striking band.
	var toner := PackedColorArray([
		Color("87512a"),Color("c58545"),Color("ce934e"),Color("b87836"),
		Color("a9612a"),Color("904823"),Color("c68237"),Color("dea350"),
		Color("c48438"),Color("a05929"),Color("d48d44"),Color("edaf58"),
		Color("74452d"),Color("593326"),Color("492c21")])
	for j in profil.size()-1:
		for i in 48:
			for ij in [Vector2i(0,0),Vector2i(0,1),Vector2i(1,0),Vector2i(0,1),Vector2i(1,1),Vector2i(1,0)]:
				var a: float = TAU*(i+ij.x)/48.0
				var p: Vector2 = profil[j+ij.y]
				lathe.set_color(toner[j+ij.y])
				lathe.add_vertex(radie(a)*p.x+Y*p.y)
	lathe.generate_normals()
	lathe.index()
	var husk := MeshInstance3D.new()
	husk.mesh = lathe.commit()
	var brons := _metall(Color.WHITE,0.31,0.72)
	brons.vertex_color_use_as_albedo = true
	brons.vertex_color_is_srgb = true
	husk.material_override = brons
	husk.transform = ort
	add_child(husk)
	for v in [Vector2(1.61,1.05),Vector2(1.79,0.98),Vector2(3.15,0.71),Vector2(3.28,0.70)]: ring(Y*v.x,v.y)
	for i in 12:
		var d := Basis(Y,i*PI/6.0)
		bit("box",d.z*0.756+Y*2.41,Vector3(0.16,0.16,0.064),BRASS,d*Basis(Z,PI/4),2)
		stav(d.z*0.692+Y*3.1,d.z*0.756+Y*2.47,0.021,BRASS,"stav",2)
	stav(Vector3(1.5,1.17,0),Vector3(1.5,4.39,0),0.039,SHADE)
	ring(Vector3(1.5,1,0),0.2,BRASS,Basis(X,PI/2))
	add_child(klapp)
	klapp.position = ort*(Y*2.9)
	klapp.scale = Vector3.ONE*GATE
	for i in 2:
		var nod := MeshInstance3D.new()
		klapp.add_child(nod)
		nod.mesh = _form("rund" if i==0 else "klot")
		nod.scale = Vector3(0.047,1.5,0.047) if i==0 else Vector3(0.165,0.195,0.165)
		nod.position = -Y*(0.75 if i==0 else 1.5)
		nod.material_override = _metall(Color("6e3523") if i==0 else BRASS,0.3,0.57)
	add_child(sken)
	sken.position = ort*(Y*1.42)
	sken.light_color = Color("ffc167")
	sken.omni_range = 5.2*GATE
	sken.light_energy = 0.0
	for i in 6:
		var n := MeshInstance3D.new()
		n.mesh = _form("klot")
		n.material_override = _metall(Color("344eb8") if i<3 else IVORY,0.39,0.08)
		n.scale = Vector3(0.145,0.068,0.115) if i<3 else Vector3(0.121,0.101,0.118)
		n.hide()
		add_child(n)
		stenar.append(n)

func _metall(c: Color, rough: float, metal: float) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.roughness = rough
	m.metallic = metal
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	return m

# Kite's End is the first 34 m island in OAR. Use the same 25 cross
# sections for the gravel, the water sheet and both waterfall curtains.
const BROOK_EYE := Vector3(120.0,330.12,307.0)
# Still water levels in rivers::plunge. Extend the curtain a handspan
# beneath either surface so the last row cannot expose daylight.
func _pool_level(side: int) -> float:
	return 11.3 if side < 0 else 13.5

func _brook_lip(z: float) -> float:
	var offset := z - 300.0
	return sqrt(34.0 * 34.0 - offset * offset)

func _brook_mesh(side: int, bed := false) -> ArrayMesh:
	var curtain := side != 0
	var drop := BROOK_EYE.y - _pool_level(side) + 0.18
	var plane := PlaneMesh.new()
	plane.size = Vector2(drop if curtain else 2.0,3.0)
	plane.subdivide_width = 127 if curtain else (0 if bed else 223)
	plane.subdivide_depth = 23
	var data := plane.get_mesh_arrays()
	var points: PackedVector3Array = data[Mesh.ARRAY_VERTEX]
	var mid := _brook_lip(BROOK_EYE.z)
	for i in points.size():
		var v := points[i]
		var lip := _brook_lip(BROOK_EYE.z + v.z)
		if curtain:
			# The local -Y axis points east after rotation. Space the rows
			# evenly in flight time to resolve the curve at the crest.
			var elapsed := 0.5 - v.x / drop
			v.x = drop * (0.5 - elapsed * elapsed)
			v.y = side * (mid - lip)
		else:
			v.x *= lip - (0.025 if bed else 0.0)
		points[i] = v
	data[Mesh.ARRAY_VERTEX] = points
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,data)
	return mesh

func _vatten(side: int) -> void:
	var nod := MeshInstance3D.new()
	nod.mesh = _brook_mesh(side)
	nod.position = BROOK_EYE
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://skuggor/back.gdshader")
	mat.set_shader_parameter("fall",side != 0)
	if side != 0:
		var level := _pool_level(side)
		var drop := BROOK_EYE.y - level + 0.18
		var lip := _brook_lip(BROOK_EYE.z)
		nod.position += Vector3(side * lip,-drop * 0.5,0.0)
		nod.rotation.z = PI/2
		nod.extra_cull_margin = 9.0
		# Only the spreading foam is drawn here. Terrain tiles own the
		# permanent pool, including its shore, depth and outgoing current.
		var foam := MeshInstance3D.new()
		var patch := PlaneMesh.new()
		patch.size = Vector2(9.0,9.0)
		foam.mesh = patch
		var flight := sqrt(2.0 * (BROOK_EYE.y - level) / 23.0)
		foam.position = Vector3(BROOK_EYE.x + side * (lip + 1.15 * flight),level + 0.07,BROOK_EYE.z)
		var spray := ShaderMaterial.new()
		spray.shader = mat.shader
		spray.set_shader_parameter("plunge",true)
		foam.material_override = spray
		foam.extra_cull_margin = 2.0
		foam.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(foam)
	nod.material_override = mat
	nod.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(nod)

# Bevelled edges with chips of different sizes. Turn the same slab half round
# to get the large bevel on the other side without another mesh.
func _gatsten() -> ArrayMesh:
	var m := SurfaceTool.new()
	m.begin(Mesh.PRIMITIVE_TRIANGLES)
	var form := PackedVector3Array([
		Vector3(-0.49,0,-0.26),Vector3(-0.31,0,-0.48),Vector3(0.39,0,-0.50),
		Vector3(0.49,0,-0.37),Vector3(0.50,0,0.22),Vector3(0.44,0,0.41),
		Vector3(0.21,0,0.5),Vector3(-0.41,0,0.47),Vector3(-0.5,0,0.36)])
	for i in form.size():
		var a := form[i]
		var b := form[(i+1)%form.size()]
		var p := a*0.95
		var q := b*0.95
		var v := a-Y*(0.012+0.02*absf(a.x+a.z))
		var w := b-Y*(0.012+0.02*absf(b.x+b.z))
		m.set_color(Color.WHITE)
		for punkt in [O,p,q]:
			m.add_vertex(punkt)
		m.set_color(Color("f0dfc8"))
		for punkt in [p,v,w,p,w,q]:
			m.add_vertex(punkt)
		m.set_color(Color("b2a397"))
		for punkt in [v,a-Y*0.094,b-Y*0.094,v,b-Y*0.094,w]:
			m.add_vertex(punkt)
	m.generate_normals()
	m.index()
	return m.commit()

# A fallen sun leaf with the same middle cleft as the leaves on the trees.
func _solblad() -> ArrayMesh:
	var m := SurfaceTool.new()
	m.begin(Mesh.PRIMITIVE_TRIANGLES)
	var kant := PackedFloat32Array([0.71,0.94,1.0,0.91,0.98,0.62,0.95,0.99,0.94,0.88,0.70])
	var fran := O
	for i in kant.size():
		var v := (i-5.0)*0.17
		var till := radie(v)*kant[i]+Y*(0.04*(i%2)+0.13*absf(v))
		if i>0:
			m.set_color(Color.WHITE.darkened(0.08*(i%2)))
			for p in [O,fran,till]:
				m.add_vertex(p)
		fran = till
	m.set_color(Color("a56a45"))
	for p in [-X*0.53, X*0.15-Z*0.036, X*0.15+Z*0.036]:
		m.add_vertex(p)
	m.generate_normals()
	m.index()
	return m.commit()

func _vagren(p: Vector3, ut: Vector3) -> void:
	var fot := p+ut*f(0.03,0.22)
	var ton := Color("967762").lerp(Color("d4b28b"),f(0.0,1.0))
	if f(0.0,1.0)<0.55:
		for j in 3:
			var r := f(0.044,0.128)
			bit("sten",fot+radie(j*2.4)*f(0.02,0.23),Vector3(r*1.48,r*0.72,r),ton,Basis(Y,j))
	if f(0.0,1.0)<0.68:
		var rot := fot+ut*0.112
		for j in 8:
			var b := Basis(Y,j*2.4)*Basis(Z,f(0.45,1.29))
			var h := f(0.062,0.193)
			var c := Color("878b32").lerp(Color("ffd875"),f(0.12,0.76))
			bit("lov",rot+b.x*h,Vector3(h,0.018,0.034),c,b,1,0.023)
		if f(0.0,1.0)<0.24:
			var topp := rot+Y*0.31
			stav(rot,topp,0.012,Color("79803b"))
			for j in 4:
				bit("sten",topp-Y*j*0.034+radie(j*2.4)*0.024,Vector3(0.032,0.045,0.032),Color("bc98dc"))

func _stig(row: PackedVector3Array, bredd: int) -> void:
	if not former.has("gatsten"):
		former["gatsten"] = _gatsten()
		former["solblad"] = _solblad()
	var steg := 0.64
	var halv := bredd*0.405
	for i in row.size():
		var p := row[i]
		# The slabs turn and tilt with the ground between their neighbours.
		var d := (row[mini(i+1,row.size()-1)]-row[maxi(i-1,0)]).normalized()
		var sida := Y.cross(d).normalized()
		var bas := Basis(sida,d.cross(sida),d)
		if absf(p.z-307.)<1.78: continue
		# Packed sand shows between the slabs. The bearing ground heights are unchanged.
		bit("box",p+Y*f(0.006,0.012),Vector3(2.0*halv-0.18,0.042,steg+0.16),Color("bc9874"),bas)
		var antal := bredd+(i%2)
		var vanster := -halv+f(-0.103,0.083)
		for j in antal:
			var hoger := halv*(2.0*(j+1)/antal-1.0)+f(-0.14,0.14)
			var mitt := 0.5*(vanster+hoger)
			# A slightly curved joint follows the row into the next slab. Each row
			# gets its own direction, so straight seams end at the next joint.
			var vag := i*1.38+mitt*1.72
			var q := p+sida*mitt+d*(0.071*sin(vag))+Y*f(0.056,0.071)
			var vrid := bas*Basis(Y,-0.12*cos(vag)+f(-0.038,0.038)+(PI if (i+j)%3==0 else 0.0))
			var kant := (j==0 or j==antal-1)
			var c := Color("f7e3bd").lerp(Color("cda276"),f(0.03,0.58))
			if kant: c = c.lerp(Color("a98a68"),f(0.05,0.32))
			bit("gatsten",q,Vector3(hoger-vanster+0.019,1.0,steg+0.023),c,vrid)
			if kant:
				var rikt := sida*(-1.0 if j==0 else 1.0)
				_vagren(p+rikt*halv,rikt)
			# The wind gathers most leaves beside the walking line.
			if f(0.0,1.0)<(0.51 if kant else 0.19):
				var hog := q+sida*mitt*0.094+Y*0.006
				for k in (3 if kant else 1):
					var r := f(0.081,0.173)
					var lov := Color("df4420").lerp(Color("ffce32"),f(0.,1.0))
					bit("solblad",hog+radie(k*2.4)*f(0.,0.19)+Y*0.002*k,Vector3.ONE*r,lov,Basis(Y,f(0.0,TAU)))
			vanster = hoger

# A weathered boulder, broad at the foot and level on top where its collider
# ends. Moss holds on the faces that look up.
func _boulder() -> ArrayMesh:
	var ball := SphereMesh.new()
	ball.radial_segments = 11
	ball.rings = 5
	ball.radius = 1.0
	ball.height = 2.0
	var m := SurfaceTool.new()
	m.begin(Mesh.PRIMITIVE_TRIANGLES)
	var points := ball.get_faces()
	for i in points.size():
		var p := points[i]
		p *= 1.0+0.10*sin(p.x*5.1+p.z*3.3)+0.07*sin(p.z*7.3-p.y*4.0)
		points[i] = Vector3(p.x,clampf(p.y*0.8,-0.5,0.60+0.10*p.x-0.07*sin(p.z*4.0+p.x*2.0)),p.z*0.86)
	for i in range(0,points.size(),3):
		var n := (points[i+2]-points[i]).cross(points[i+1]-points[i]).normalized()
		var tone := Color(1.0,0.90,0.68).darkened(0.16*absf(sin(i*1.7)))   # warm stone, or blue shade turns it violet
		for k in 3:
			var p := points[i+k]
			var moss := smoothstep(0.35,0.75,n.y)*smoothstep(0.35,0.62,0.5+0.3*sin(p.x*4.1+1.0)+0.3*sin(p.z*5.3-p.x*2.0))
			m.set_color(tone.lerp(Color(0.72,0.90,0.34),moss*0.85))
			m.add_vertex(p)
	m.generate_normals()
	m.index()
	return m.commit()

# What grows in the lee of a boulder: a red or gold sun-leaf shrub and a few
# spikes of lavender.
func _bed(nr: int) -> void:
	var tone := Color("d8402a") if nr%3==0 else (Color("f2a32e") if nr%3==1 else Color("e8662b"))
	for s in 2:
		var at := ort.origin+radie(nr*2.1+s*1.9)*(1.25*ort.basis.y.length())
		at = _floor(at.x,at.z)
		if at.y<329.99 or absf(at.z-307)<1.9: continue
		var keep := ort
		plats(at)
		for j in 60:
			var a := j*2.4
			var h := f(0.08,1.0)
			var q := radie(a)*sqrt(1.0-h*h*0.8)*0.50+Y*(0.06+h*0.50)
			bit("solblad",q,Vector3.ONE*f(0.11,0.19),tone.lerp(Color("ffd257"),f(0.0,0.5)*h),Basis(Y,-a)*Basis(Z,f(0.2,1.1)),1,0.03)
		for j in 7:
			var foot := radie(j*0.9+nr)*f(0.68,0.95)
			var tip := foot+Vector3(f(-0.06,0.06),f(0.42,0.66),f(-0.06,0.06))
			stav(foot,tip,0.011,Color("6d8442"),"stav",1)
			for k in 5:
				bit("sten",foot.lerp(tip,0.55+k*0.1),Vector3(0.042-k*0.005,0.046,0.042-k*0.005),Color("8d6fd0").lerp(Color("c9a5ee"),k*0.2),Basis(Y,k),1,0.05)
		ort = keep

# Flat slabs with worn edges. The top is level so that the footing of the four
# bearing stones agrees with the server close to the edge too.
func _hall() -> ArrayMesh:
	var yta := SurfaceTool.new()
	yta.begin(Mesh.PRIMITIVE_TRIANGLES)
	var kant := PackedVector3Array()
	for i in 9:
		var a := i*TAU/9.0
		var d := radie(a+0.086*sin(a*3.0))
		kant.append(d*(1.0+0.041*cos(a*4.0)))
	for i in 9:
		var a := kant[i]
		var b := kant[(i+1)%9]
		var v := a*0.81+Y
		var w := b*0.81+Y
		var m := a+Y*(0.62+0.08*a.z)
		var n := b+Y*(0.62+0.08*b.z)
		for q in [Y,v,w, v,m,w, w,m,n, m,a-Y,n, n,a-Y,b-Y]:
			yta.add_vertex(q)
	yta.generate_normals()
	yta.index()
	return yta.commit()

func _backbotten() -> void:
	# The dark sand follows the same shoreline as the sheet above it.
	former["streambed"] = _brook_mesh(0,true)
	bit("streambed",BROOK_EYE - Y * 0.078,Vector3.ONE,Color("355955"))
	bygg_del("Sand",320,false)
	# A broken rim of embedded stone identifies the spring. Leave both
	# channels open and preserve the seeded layout of Pibble's shore.
	for side: int in [-1,1]:
		for i in 6:
			var a := 0.72 + i * 0.34 + side * 0.08
			var offset := Vector3(0.65*cos(a),-0.058,side*0.49*sin(a))
			var r := 0.13 + 0.04*sin(i*3.1+side)
			bit("sten",BROOK_EYE+offset,Vector3(r,0.078,r*0.74),Color("597975"),Basis(Y,-side*a))
	for i in 1580:
		var x := f(87.55,152.45)
		var z := f(-1.39,1.39)
		var r := f(0.055,0.20)*(0.83+0.22*sin(1.7*x+z))
		var c := Color("244348").lerp(Color("ac995c"),f(0.03,0.94))
		bit("sten",Vector3(x,330.045,307.+z),Vector3(r,0.024+r*0.15,r*0.69),c,Basis(Y,f(-0.88,0.88)))
	bygg_del("Backbotten",82,false)

func _vass(p: Vector3) -> void:
	var farg := Color("73903a").lerp(Color("e5bd45"),f(0.0,0.84))
	for i in 12:
		var a := i*2.4
		var h := f(0.19,0.46)
		var rot := Basis(Y,-a)*Basis(Z,f(0.68,1.35))
		var fot := p+radie(a)*f(0.0,0.18)
		bit("lov",fot+rot.x*h*0.47,Vector3(h*0.53,0.017,f(0.021,0.037)),farg,rot,1,0.037)
	if f(0.,1.) < 0.36:
		var topp := p+Y*f(0.45,0.69)+X*f(-0.19,0.19)
		stav(p,topp,0.012,Color("79803b"),"gren")
		stav(topp,topp+(topp-p)*0.20,0.024,Color("9d562d"))

# Hollis's sight laid into the market bridge. The red notch faces true north (-Z).
# Keep the brass and the two enamel colours in one surface. No collision or light.
func _bridge_sight() -> ArrayMesh:
	var mesh := SurfaceTool.new()
	mesh.begin(Mesh.PRIMITIVE_TRIANGLES)
	var facet := func(a: Vector3, b: Vector3, c: Vector3, tint: Color):
		mesh.set_color(tint)
		var reverse := (b - a).cross(c - a).y > 0
		mesh.add_vertex(a)
		mesh.add_vertex(c if reverse else b)
		mesh.add_vertex(b if reverse else c)
	var face := Y * 0.008
	for i in 32:
		var a := radie((i - 8) * TAU / 32.0)
		var b := radie((i - 7) * TAU / 32.0)
		var inner := face + a * 0.53
		var next := face + b * 0.53
		var edge := a * 0.59
		var end := b * 0.59
		facet.call(face, inner, next, Color("133b43"))
		var north := i == 0 or i == 31
		var left := Y * 0.014 + a * 0.565
		var right := Y * 0.014 + b * 0.565
		var tint := TILE if north else BRASS
		facet.call(inner, left, right, tint)
		facet.call(inner, right, next, tint)
		facet.call(left, edge, end, SHADE)
		facet.call(left, end, right, SHADE)
	for i in 8:
		var d := radie((i - 2) * PI / 4.0)
		var rim := Y * 0.011 + d * 0.52
		var half := Y.cross(d) * (0.05 if i == 0 else 0.026)
		facet.call(rim - half, rim + half, rim - d * (0.065 if i % 2 else 0.105), TILE if i == 0 else BRASS)
	var tip := -Z * 0.385 + Y * 0.011
	var tail := Z * 0.23 + Y * 0.011
	var pin := Y * 0.018
	for side: int in [-1,1]:
		var shoulder := X * (0.156 * side) + Y * 0.011
		var enamel := IVORY if side < 0 else Color("4cccbc")
		facet.call(tip, shoulder, pin, enamel)
		facet.call(pin, shoulder, tail, enamel.darkened(0.18))
	facet.call(tail + X * 0.023, tail - X * 0.023, tail + Z * 0.136, BRASS)
	mesh.generate_normals()
	mesh.index()
	return mesh.commit()

func _strand() -> void:
	plats(O)
	former["hall"] = _hall()
	_backbotten()
	_vatten(0)
	for sida: int in [-1,1]:
		_vatten(sida)
		for i in 112:
			var x := 87.9+i*0.577+f(-0.10,0.10)
			if x>108.4 and x<111.6: continue
			var vad := (x>116.3 and x<117.95) or (x>123. and x<126.)
			var bo := sida==1 and x>112.8 and x<116.3
			var p := Vector3(x,330.016,307+sida*(1.53+sin(x*1.9)*0.085))
			var c := Color("746363").lerp(STONE,f(0.06,0.76))
			var h := f(0.1,0.32)*(0.77+0.36*sin(x*1.72))
			if vad or bo: h = f(0.044,0.078)
			bit("hall",p,Vector3(f(0.38,0.61),h,f(0.31,0.45)),c,Basis(Y,f(-0.38,0.38)))
			for j in 3:
				var r := f(0.057,0.19)
				var q := p+X*f(-0.39,0.39)-Z*sida*f(0.27,0.55)
				bit("sten",q,Vector3(r*1.2,r*0.72,r),c.darkened(f(0.2,0.5)),Basis(Y,f(0,6)))
			if vad or bo: continue
			if i%3==0:
				_vass(p+Z*sida*0.32+X*0.23)
			if h>0.17 and i%2==0:
				for j in 4:
					var q := p+Y*(h-0.017)+radie(j*2.4)*0.14
					bit("sten",q,Vector3(0.18,0.062,0.13),Color("83913a").darkened(f(0.,0.36)))
	for i in 4:
		var q := Vector3(117.+0.21*(i%2),330.09,305.8+i*0.8)
		var b := Basis(Y,f(-0.18,0.18))
		bit("hall",q,Vector3(0.52,0.15,0.46),STONE.lerp(Color("b29473"),f(0.14,0.38)),b)
		bit("hall",q-Y*0.027,Vector3(0.536,0.073,0.485),Color("746038"),b)
	for i in 12:
		var p := Vector3(110,330.23,305.04+i*0.355)
		bit("box",p,Vector3(f(2.4,2.64),0.18,0.34),Color("975833").lerp(BRASS,f(0.,0.28)))
		for s in [-1,1]:
			bit("stav",p+X*s*0.95+Y*0.092,Vector3(0.032,0.013,0.032),Color("53322c"))
	for s in [-1,1]:
		for z in [305.1,308.9]:
			var p := Vector3(110.+s*1.19,330.,z)
			stav(p,p+Y*0.98,0.091,SHADE)
			ring(p+Y*0.88,0.113)
			bit("gren",p+Y*1.015,Vector3(0.13,0.081,0.13),BRASS,Basis.IDENTITY,2)
			for j in 3: ring(p+Y*(0.58+j*0.035),0.106,Color("ddb679"))
		stav(Vector3(110.+s*0.95,330.11,305.0),Vector3(110.+s*0.95,330.11,309.0),0.088,SHADE)
		stav(Vector3(110.+s*1.19,330.76,305.1),Vector3(110.+s*1.19,330.76,308.9),0.063,SHADE)
	for walk: Array in varld.garden_paths():
		_stig(walk[0],walk[1])
	# A row of worn slabs holds the brook back above the pool.
	for i in 11:
		var x := 116.3+i*0.71
		if absf(x-118.1)<0.5 or absf(x-120.9)<0.7: continue
		bit("hall",Vector3(x,329.82,308.72+0.1*sin(i*2.3)),Vector3(0.52,f(0.28,0.42),f(0.30,0.40)),Color("8d7a72").lerp(STONE,f(0.2,0.8)),Basis(Y,f(-0.4,0.4)))
	# Pale pebbles and a few larger stones make the bed readable through the water.
	for i in 420:
		var p := Vector3(120,0,312.2)+radie(f(0,TAU))*Vector3(5.2,0,3.2)*sqrt(f(0,1))
		if p.z<309.1: continue
		var r := f(0.06,0.17) if i%9 else f(0.24,0.42)
		bit("sten",_floor(p.x,p.z)+Y*0.02,Vector3(r,r*0.55,r*0.78),Color("7f8f86").lerp(Color("e9d3ab"),f(0,1)),Basis(Y,f(0,6)))
	bygg_del("Vad")
	former["Sight"] = _bridge_sight()
	bit("Sight",Vector3(110,330.32,307),Vector3.ONE,Color.WHITE,Basis.IDENTITY,2)
	bygg_del("Brook",48,false)
	# Tufts of low white flowers and fallen sun leaves on the limestone.
	for i in 228:
		var a := f(0,TAU)
		var p := Vector3(120,330,300)+radie(a)*sqrt(f(0,1))*31.5
		if i<95: p = Vector3(f(98,134),330,307+(-1 if i%2==0 else 1)*f(1.93,2.89))
		p = _floor(p.x,p.z)
		if absf(p.z-307)<1.9 or p.distance_to(Vector3(115,330,310))<2.1 or p.y<329.99: continue
		for j in 5:
			var q := p+radie(j*2.4)*f(0.15,0.54)
			var h := f(0.15,0.38)
			var c := [IVORY,IVORY,Color("eca632"),Color("dc4b30")][i%4] as Color
			for t in 3:
				bit("lov",q+Y*h*0.38,Vector3(0.19,0.072,0.068),Color("578442"),Basis(Y,j+t*2.39)*Basis(Z,h*1.5),1,0.08)
			for k in 6:
				var bladvinkel := k*TAU/6+j*1.1
				bit("lov",q+Y*h+radie(bladvinkel)*0.052,Vector3(0.062,0.026,0.036),c,Basis(Y,-bladvinkel)*Basis(Z,0.31),1,0.06)
			bit("sten",q+Y*(h+0.017),Vector3(0.044,0.038,0.044),BRASS,Basis.IDENTITY,1,0.06)
	for i in 380:
		var p := _floor(f(104,123),f(292,323))+Y*0.082
		if absf(p.z-307)>1.65 and p.y>330.05: bit("lov",p,Vector3(0.068,0.014,0.037),BRASS.lerp(TILE,f(0,1)),Basis(Y,f(0,6)))
	bygg_del("Blommor",68,false)

# L-02. The same bowl by the brook and by the lifts. A moulded edge in
# green brass surrounds the water. Height counts from the foot of the bowl.
var skalvatten := ShaderMaterial.new()
var skalar: Array[MeshInstance3D] = []
func _vattenskalar() -> void:
	var profil := [Vector2(0.086,0.0), Vector2(0.112,0.0), Vector2(0.123,0.025),
		Vector2(0.092,0.049), Vector2(0.16,0.065), Vector2(0.233,0.104),
		Vector2(0.315,0.180), Vector2(0.332,0.208), Vector2(0.360,0.214),
		Vector2(0.360,0.232), Vector2(0.324,0.237), Vector2(0.305,0.19),
		Vector2(0.218,0.118), Vector2(0.070,0.062), Vector2(0.0,0.062)]
	var svarv := SurfaceTool.new()
	svarv.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 40:
		var d := radie(i * TAU / 40.0)
		for j in profil.size():
			var f: Vector2 = profil[j]
			var c := Color("54847c") if j in [3,4,7,11] else Color("da984d")
			svarv.set_color(c.lightened(0.12) if i % 10 == 0 else c)
			svarv.add_vertex(d * f.x + Y * f.y)
	for i in 40:
		for j in range(1,profil.size()):
			var a := i*profil.size()+j-1
			var b := ((i+1)%40)*profil.size()+j-1
			for k in [a,b,a+1,a+1,b,b+1]: svarv.add_index(k)
	svarv.generate_normals()
	var met := _metall(Color.WHITE,0.39,0.58)
	met.vertex_color_use_as_albedo = true
	svarv.set_material(met)
	var nat := svarv.commit()
	var vatten := PlaneMesh.new()
	vatten.size = Vector2(0.62,0.62)
	vatten.subdivide_width = 32
	vatten.subdivide_depth = 32
	# Reshape the grid to a disc with an unbroken edge.
	var ar := vatten.get_mesh_arrays()
	var punkter: PackedVector3Array = ar[Mesh.ARRAY_VERTEX]
	for i in punkter.size():
		var q := punkter[i] / 0.31
		punkter[i] = Vector3(q.x*sqrt(maxf(0.,1.-0.5*q.z*q.z))*0.31,
			0.202,q.z*sqrt(maxf(0.,1.-0.5*q.x*q.x))*0.31)
	ar[Mesh.ARRAY_VERTEX] = punkter
	nat.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar)
	skalvatten.shader = preload("res://skuggor/vattenskal.gdshader")
	nat.surface_set_material(1,skalvatten)
	plats(O)
	var fotter := [Vector3(111.19,330.98,308.9)]
	for q in varld.stationer():
		var fot: Vector3 = q + Vector3(2.0,0.96,0.62)
		bit("box",fot-Y*0.059-Z*0.31,Vector3(0.34,0.118,0.9),SHADE)
		stav(fot-Y*0.12,fot-Y*0.69-Z*0.62,0.06,BRASS,"stav",2)
		fotter.append(fot)
	for fot: Vector3 in fotter:
		var skal := MeshInstance3D.new()
		skal.mesh = nat
		skal.position = fot
		skal.visibility_range_end = 48.0
		add_child(skal)
		skalar.append(skal)
	bygg_del("Skalstod",48.0)

# Gallery walls, ceilings and the climb use the server's actual footprints.
# No map marker or pillar of light gives away a cut from the next ridge.
func _mine_cuts() -> void:
	for cut: Array in varld.mine_cuts():
		var index: int = cut[0]
		var line: Array = cut[1]
		var rock: Color = [Color("c69059"),Color("616579"),Color("503734")][index]
		var trim: Color = [Color("fff0bc"),Color("b0c7ce"),Color("c97544")][index]
		var mouth: Vector3 = line[0]
		var below := mouth.y < -340.0
		if below: rock = rock.darkened(0.35)
		for slab: Array in cut[2]:
			var size: Vector3 = slab[1]
			var centre: Vector3 = slab[0]
			plats(centre)
			bit("box",O,size,rock)
			# Sandstone ledges, slate flakes and dark clinker break the silhouette.
			for j in 3:
				var broad := size.x > size.z
				var side := Z if broad else X
				var axis := X if broad else Z
				var off := axis * ((j-1)*2.21) + Y * (0.32 - 0.28*j)
				var ledge := Vector3(1.63,0.68,1.10) if broad else Vector3(1.10,0.68,1.63)
				if size.y < 2.0:
					off += Y * 1.06
					ledge = Vector3(2.42,1.19,3.98)
				bit("klot",off,ledge,rock.lightened(0.04*j),Basis(side,0.18*(j-1)))
		for i in line.size():
			var p: Vector3 = line[i]
			var dir: Vector3 = p-line[i-1] if i>0 else line[1]-p
			dir.y = 0
			dir = dir.normalized()
			plats(p,atan2(dir.x,dir.z))
			for signum in [-1,1]:
				var foot: Vector3 = X * (1.87*signum)
				stav(foot-Y*0.55,foot+Y*4.22,0.133,SHADE)
				stav(foot+Y*2.83,foot*0.46+Y*4.04,0.103,SHADE)
				bit("box",foot+Y*2.48,Vector3(0.32,0.12,0.32),trim)
			stav(-X*2.+4.12*Y,X*2.+4.12*Y,0.19,SHADE)
			if i%2==1:
				stav(X*1.72+Y*4.04,X*1.72+Y*2.36,0.025,BRASS)
				bit("klot",X*1.72+Y*2.3,Vector3(0.11,0.19,0.11),trim,Basis.IDENTITY,3)
			if i==0:
				# The wash of shells reaches the sand. The mines have broken haul rails.
				for j in 13:
					var v := Vector3(sin(1.7*j)*0.74,0,-0.43*j)
					var w := ort*v
					v.y = (varld.cave_floor(w.x,w.z) if below else varld.survey_floor(w.x,w.z))-p.y+0.07
					if index==0:
						bit("klot",v,Vector3(0.14,0.08,0.19),trim,Basis(Y,j*0.73))
					elif j%2==0:
						bit("box",v,Vector3(1.94,0.16,0.21),SHADE,Basis(Y,j*0.012))
			if i==line.size()-1:
				for x in [-0.5,0.5]:
					stav(Vector3(x,-0.45,1.42),Vector3(x,4.7,1.87),0.074,BRASS)
				for k in 13:
					var a := Vector3(0,k*0.36,1.46+k*0.031)
					stav(a-X*0.51,a+X*0.51,0.047,trim)
				for leaf in 4:
					bit("box",Vector3(1.18,1.33+leaf*0.19,1.97),Vector3(0.53,0.12,0.12),BRASS)
		bygg_del("MineCut",380.0)

# The two village lifts precede the ten paired freight stations. Match the
# landing to the old load with an overhead sign that leaves room on the deck.
func _freight_head(slot: int, lower: bool) -> void:
	for i in 4:
		bit("box",Vector3(-0.45+0.3*i,4.0,0.2),Vector3(0.18,0.33,0.065),BRASS,Basis(Z,PI*0.25))
	if slot < 6: return
	if lower:
		for j in 12:
			var u := radie(j*PI/6.0)*12.0
			var world := ort*u
			u.y = varld.cave_floor(world.x,world.z)-ort.origin.y+0.09
			ring(u,0.42)
	match slot:
		6:
			for z in [-0.34,0.34]:
				stav(Vector3(-2.2,4.6,z),Vector3(2.2,4.6,z),0.065,SHADE)
			for k in 6:
				bit("box",Vector3(-1.25+k*0.5,4.58,0),Vector3(0.47,0.1,0.84),IVORY)
		7:
			stav(Y*4,Y*5.2,0.08,BRASS)
			stav(Y*5-X*1.6,Y*5+X*1.6,0.06,BRASS)
			for x in [-1.4,1.4]:
				for j in [-1,1]:
					stav(Vector3(x,5,0),Vector3(x+j*0.36,4.28,0),0.02,BRASS)
				bit("rund",Vector3(x,4.26,0),Vector3(0.45,0.08,0.45),BLUE)
		8:
			for k in 11:
				var u := Vector3((k-5)*0.28,4.16+sin(k*PI/10.)*0.78,0)
				ring(u,0.23,BRASS if k%2==0 else SHADE,Basis(X,PI/2.0)*Basis(Z,0.3))
		9:
			for x in [-1.24,0.,1.24]:
				var u := Vector3(x,4.07,0.0)
				bit("gren",u+Y*0.31,Vector3(0.43,0.63,0.43),SHADE)
				for k in 4:
					ring(u+Y*(0.1+0.13*k),0.43-0.032*k,BRASS)
				for k in 5:
					bit("klot",u+radie(k*1.26)*0.18+Y*0.65,Vector3.ONE*0.13,TILE)

func _schakt() -> void:
	var stations: Array = varld.stationer()
	for number in stations.size():
		var p: Vector3 = stations[number]
		plats(p)
		for i in 3:
			ring(Y*(0.075+i*0.011),2.16-i*0.35,BRASS if i!=1 else BLUE)
		for s in [-1,1]:
			var fot: Vector3 = X*s*2.0
			stav(fot-Y*0.5,fot+Y*4.1,0.21,SHADE)
			for i in 5: ring(fot+Y*(i+0.17),0.24)
			stav(fot+Y*2.78,fot*0.54+Y*3.94,0.14,SHADE)
			stav(fot*0.65+Y*0.15,fot*0.65+Y*3.95,0.035,BRASS)
			ring(fot*0.65+Y*3.94,0.36,BRASS,Basis(X,PI/2))
			bit("klot",fot+Y*4.3,Vector3.ONE*0.19,Color("75fff6"),Basis.IDENTITY,3)
		stav(X*-2.4+Y*3.95,X*2.4+Y*3.95,0.18,SHADE)
		bit("rund",Y*0.036,Vector3(1.97,0.08,1.97),Color("59423b"))
		for i in 16:
			var b := Basis(Y,i*PI/8.)
			bit("box",b.z*1.04+Y*0.088,Vector3(0.091,0.025,0.81),Color("85dfca"),b,3)
		if number >= 4: _freight_head((number-4)>>1, p.y < -340.)
		last("RedLantern",Y*3.34)
		bygg_del("Hiss",520)
	plats(Vector3(12,-590,562))
	bit("rund",Y,Vector3(20.25,2,20.25),Color("302f47"))
	for i in 136:
		var a := f(0.,TAU)
		var q := radie(a)*f(3.,19.8)
		var h := f(0.4,5.)
		stav(q,q-Y*h,f(0.27,1.28),Color("3b4658"),"spets")
		if i%4==0:
			stav(q-Y*h*0.57,q-Y*(h+0.11),0.14,Color("69e2dd"),"spets",3)
	bygg_del("Valv",140)

func bygg(v: Varldsvy) -> void:
	varld = v
	rand.seed = 5729
	material.shader = preload("res://skuggor/gard.gdshader")
	_faste()
	bygg_del("Klocka",400)
	_strand()
	former["boulder"] = _boulder()
	var nr := 0
	for rad in v.gard():
		plats(_floor(rad[1],rad[2]),rad[3],rad[4])
		match rad[0]:
			"orchard": trad(nr)
			"mill": hus()
			"market":
				last("AppleStall")
				last("RedLantern",Vector3(1.13,1.64,0.43))
			"sail":
				stav(O,Y*3.54,0.097,SHADE)
				last("WindSail",Y*0.74)
			"boulder":
				bit("boulder",Y*-0.14,Vector3.ONE,Color("d9c8a4").lerp(Color("b5a58e"),f(0.0,0.8)))
				_bed(nr)
		nr += 1
	bygg_del("Gard",490)
	_schakt()
	_mine_cuts()
	_vattenskalar()
	preload("res://skript/drakar.gd").new().bygg(self,v)
	add_child(blad)
	blad.position = Vector3(115,334,306)
	blad.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	blad.emission_box_extents = Vector3(12,2,13)
	blad.amount = 108
	blad.lifetime = 7.0
	blad.preprocess = 4.0
	blad.gravity = Vector3(0,-0.43,0)
	blad.direction = X
	blad.spread = 32
	blad.initial_velocity_min = 0.16
	blad.initial_velocity_max = 0.52
	blad.angular_velocity_min = -109
	blad.angular_velocity_max = 144
	# Sizes in metres directly in the mesh. Billboards otherwise ignore the scale of the particle.
	var lov := _lov(0.064,0.038)
	blad.scale_amount_min = 0.63
	blad.scale_amount_max = 1.15
	blad.angle_min = -170.0
	blad.angle_max = 170.0
	var mat := _metall(Color("ef9f32"),0.87,0.0)
	mat.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_DITHER
	mat.distance_fade_min_distance = 1.15
	mat.distance_fade_max_distance = 2.5
	mat.emission_enabled = true
	mat.emission = Color("c36714")
	mat.emission_energy_multiplier = 0.11
	lov.surface_set_material(0,mat)
	blad.mesh = lov

func steg(dt: float, inne: bool, p: Vector3, tid: float, vind: Vector2) -> void:
	skalvatten.set_shader_parameter("varsel", varld.vindvarsel() if inne else 0.0)
	var nara := p.distance_squared_to(Vector3(115,330,306))<6400.0
	blad.visible = nara and not Val.v.mindre_rorelse and int(Val.v.grafik)>0
	blad.gravity = Vector3(vind.x*0.66,-0.43,vind.y*0.66)
	var data: Dictionary = varld.backen() if inne and nara else {}
	for i in 6:
		stenar[i].visible = not data.is_empty()
		if not data.is_empty(): stenar[i].position = data.stenar[i]
	sken.light_energy = move_toward(sken.light_energy,0.,dt*2.1)
	if data.is_empty():
		slag = -1
		klapp.rotation.x = 0.0
		return
	klapp.rotation.x = -data.vinkel
	if slag >= 0 and data.slag > slag and absf(tid-data.tid_slag) < 1.0:
		Ljud.spela("klang",klapp.position-Y*1.3*GATE,0.32+0.62*data.styrka)
		if not Val.v.mindre_rorelse: sken.light_energy = data.styrka*1.37
	slag = data.slag
