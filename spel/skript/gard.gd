extends Node3D
## Fasta former grupperas efter plats och nät, inte efter färg.
## Förflyttningar av kläpp och stenar kommer uteslutande från servern.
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

# Ett veck längs mittnerven ger två olika reflexer när lövet vänder i vinden.
# Samma sex trianglar används i kronan, på stigen och av lövregnet.
func _lov(langd := 1.0, bredd := 1.0) -> ArrayMesh:
	var yta := SurfaceTool.new()
	yta.begin(Mesh.PRIMITIVE_TRIANGLES)
	for sida in [-1.0,1.0]:
		var fot := Vector3(-1,0,0)
		var kant := Vector3(-0.41,0.12,sida*0.94)
		var rygg := Vector3(-0.1,0.71,0)
		var falt := Vector3(0.48,-0.05,sida*0.68)
		var spets := Vector3(1.0,0.04,0)
		var punkter := [fot,kant,rygg,rygg,kant,falt,rygg,falt,spets]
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
		if not skugga: nod.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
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

func trad(nr: int) -> void:
	var bark := Color("643826")
	var topp := Vector3(-0.49,3.8,0.2)
	stav(O-Y*0.1, Y*1.95+X*0.18, 0.54, bark,"gren")
	stav(Y*1.78+X*0.18,topp,0.39,bark,"gren")
	var lov := Color("ffbe28") if nr % 3 != 1 else Color("f27926")
	for i in 7:
		var a := i*2.4
		var rikt := radie(a)
		stav(Y*0.6,rikt*f(0.83,1.35),0.23,bark,"spets")
		var q := topp.lerp(Y*2.1, f(0.1,0.9))
		var led := q+rikt*f(0.9,1.4)+Y*0.78
		var yttre := led+rikt*f(0.65,1.5)+Y*f(0.4,1.5)
		stav(q,led,0.225,bark,"gren")
		stav(led,yttre,0.165,bark,"gren")
		for j in 3:
			var gren := yttre+radie(a+j*2.)*f(0.4,1.2)+Y*f(0.2,0.9)
			stav(led,gren,0.095,bark,"spets")
			var ton := lov.lerp(Color("ffde54"),f(-0.2,0.7))
			bit("sten",gren,Vector3(f(1.0,1.77),0.89,1.38),ton.darkened(0.18),Basis(Y,f(0,6)),1,0.045)
			for k in 17:
				var v := radie(k*2.41)
				var h := f(-0.7,0.92)
				var bladpos := gren+v*f(0.88,1.64)*sqrt(1.0-h*h)+Y*h
				var vrid := Basis(Y,k*2.2)*Basis(Z,f(-0.79,0.8))
				var c := ton.lerp(Color("b34119"),clampf(0.22-h*0.44+f(-0.4,0.35),0.0,0.74))
				bit("lov",bladpos,Vector3(f(0.34,0.65),0.19,f(0.21,0.38)),c,vrid,1,0.12)
				bit("lov",bladpos+v*0.32,Vector3(0.27,0.072,0.13),c,vrid*Basis(X,0.62)*Basis(Y,0.95),1,0.17)
				if k % 2 == 0: bit("lov",bladpos+v*0.45-Y*0.14,Vector3(0.24,0.075,0.14),ton,vrid*Basis(Y,1.46),1,0.17)

func hus() -> void:
	bit("rund",Y*1.75,Vector3(2.42,3.6,2.42),STONE)
	bit("rund",Y*0.28,Vector3(2.54,0.58,2.54),Color("b09176"))
	for h in [0.55,2.87,3.28]:
		bit("rund",Y*h,Vector3(2.5,0.11,2.5),Color("aa6941"))
	for i in 8:
		var a := i*PI/4.0
		var b := Basis(Y,a)
		var d := b.z
		var w := 0.51 if i > 0 else 0.79
		var sill := 1.27 if i > 0 else 0.0
		bit("box",d*2.37+Y*(1.15+sill*0.5),Vector3(w*2.,2.3-sill,0.19),SHADE,b)
		bit("box",d*2.46+Y*(1.15+sill*0.5),Vector3(w*1.74,2.16-sill,0.08),BLUE if i==0 else Color("382f3e"),b)
		# Mörkt lunettfönster, fem solstrålar och en eklist ovanför varje öppning.
		bit("rund",d*2.425+Y*2.21,Vector3(w*0.92,0.08,w*0.9),Color("343540"),b*Basis(X,PI/2))
		for j in 5:
			var v := (j+1)*PI/6
			var nedre := d*2.49+Y*2.22
			stav(nedre,nedre+(b.x*cos(v)+Y*sin(v))*w*0.94,0.022,BRASS,"stav",2)
		bit("box",d*2.49+Y*2.22,Vector3(1.96*w,0.093,0.115),SHADE,b)
		for j in 11:
			var t := j*PI/10.
			bit("box",d*2.43+b.x*(cos(t)*w)+Y*(2.25+sin(t)*w),Vector3(0.19,w*0.37,0.23),IVORY,b*Basis(Z,t))
		for s in [-1,1]:
			bit("box",d*2.43+b.x*w*s+Y*(1.13+sill*0.5),Vector3(0.18,2.25-sill,0.23),IVORY,b)
		if i > 0:
			bit("box",d*2.49+Y*1.78,Vector3(0.07,1.16,0.11),BRASS,b)
			bit("box",d*2.49+Y*1.87,Vector3(0.96,0.07,0.11),BRASS,b)
			bit("box",d*2.5+Y*1.17,Vector3(1.39,0.17,0.41),SHADE,b)
			for k in 9:
				bit("sten",d*2.65+b.x*f(-0.58,0.58)+Y*f(1.22,1.45),Vector3(0.16,0.18,0.18),Color("ca4131") if k%3==0 else Color("678441"))
		else:
			ring(d*2.55+b.x*0.32+Y*1.07,0.12,BRASS,b*Basis(X,PI/2))
			for j in 5:
				bit("box",d*2.505+b.x*(j-2.0)*0.243+Y*1.12,Vector3(0.014,2.1,0.012),Color("1a4550"),b)
			for h in [0.24,1.96]:
				bit("box",d*2.52-b.x*0.37+Y*h,Vector3(0.59,0.059,0.045),BRASS,b,2)
	bit("spets",Y*4.44,Vector3(3.28,2.17,3.28),SHADE)
	for j in 8:
		var r := 3.2-j*0.39
		var n := maxi(9,int(r*15.0))
		for i in n:
			var a := TAU*(i+0.5*(j%2))/n
			var b := Basis(Y,a)
			var c := TILE.lerp(Color("f59642"),f(-0.21,0.35))
			bit("box",b.z*r+Y*(3.46+j*0.283),Vector3(TAU*r/n*1.15,0.12,0.56),c,b*Basis(X,0.54))
			if j==0 and i%3==0: bit("box",b.z*2.79+Y*3.23,Vector3(0.17,0.19,1.18),SHADE,b*Basis(X,0.18))
	bit("spets",Y*5.96,Vector3(0.69,1.14,0.69),TILE)
	stav(Y*6.28,Y*6.92,0.073,BRASS)
	ring(Y*6.84,0.23,BRASS,Basis(X,PI/2))
	var skorsten := Vector3(-1.5,4.52,-0.4)
	bit("box",skorsten,Vector3(0.72,2.68,0.72),STONE)
	bit("box",skorsten+Y*1.34,Vector3(0.89,0.19,0.89),TILE)

func _faste() -> void:
	plats(Vector3(115,330,297))
	for s in [-1,1]:
		var fot: Vector3 = X*s*2.0
		var kna := fot*1.12+Y*2.53
		var boj := Vector3(s*1.48,4.42,0)
		var spets := Vector3(1.13*s,6.15,0)
		stav(fot-Y*0.1,kna,0.57,STONE,"gren")
		stav(kna-Y*0.23,boj,0.41,STONE,"gren")
		stav(boj-Y*0.23,spets,0.31,IVORY,"spets")
		for h in [0.08,0.55,2.45]:
			stav(fot.lerp(kna,h/2.53),fot.lerp(kna,(h+0.14)/2.53),0.59-h*0.08,BRASS,"stav",2)
		for side in [-1,1]:
			var band: Vector3 = Z*side
			stav(fot.lerp(kna,0.245)+band*0.53,kna+band*0.36,0.042,BRASS,"gren",2)
			stav(kna+band*0.36,boj+band*0.265,0.035,BRASS,"gren",2)
			bit("box",kna+band*0.39,Vector3(0.36,0.36,0.089),BLUE,Basis(Z,PI/4))
			bit("box",kna+band*0.442,Vector3(0.2,0.2,0.03),BRASS,Basis(Z,PI/4),2)
		for h in [0.18,0.33]:
			bit("rund",fot+Y*h,Vector3(0.72-h*0.2,0.23,0.72-h*0.2),STONE)
		ring(boj,0.32,BRASS,Basis(Z,-s*0.28))
	stav(Vector3(-1.64,4.39,0),Vector3(1.64,4.39,0),0.131,SHADE)
	stav(Y*3.23,Y*4.4,0.091,BRASS,"rund",2)
	ring(Y*4.01,0.22,BRASS,Basis(X,PI/2))
	# Ihålig klocka. Innerradien vid slagbandet matchar pendelns ytterläge.
	var lathe := SurfaceTool.new()
	lathe.begin(Mesh.PRIMITIVE_TRIANGLES)
	var profil := [Vector2(0.04,3.63),Vector2(0.50,3.49),Vector2(0.67,3.24),Vector2(0.78,2.13),Vector2(1.02,1.62),Vector2(0.905,1.59),Vector2(0.65,2.12),Vector2(0.54,3.16),Vector2(0.03,3.4)]
	for j in profil.size()-1:
		for i in 48:
			for ij in [Vector2i(0,0),Vector2i(1,0),Vector2i(0,1),Vector2i(0,1),Vector2i(1,0),Vector2i(1,1)]:
				var a: float = TAU*(i+ij.x)/48.0
				var p: Vector2 = profil[j+ij.y]
				lathe.add_vertex(radie(a)*p.x+Y*p.y)
	lathe.generate_normals()
	var husk := MeshInstance3D.new()
	husk.mesh = lathe.commit()
	husk.material_override = _metall(Color("cb8741"),0.38,0.68)
	husk.position = ort.origin
	add_child(husk)
	for v in [Vector2(1.61,1.05),Vector2(1.79,0.98),Vector2(3.15,0.71),Vector2(3.28,0.70)]: ring(Y*v.x,v.y)
	for i in 12:
		var d := Basis(Y,i*PI/6.0)
		bit("box",d.z*0.756+Y*2.41,Vector3(0.16,0.16,0.064),BRASS,d*Basis(Z,PI/4),2)
		stav(d.z*0.675+Y*3.1,d.z*0.756+Y*2.47,0.021,BRASS,"stav",2)
	stav(Vector3(1.5,1.17,0),Vector3(1.5,4.39,0),0.039,SHADE)
	ring(Vector3(1.5,1,0),0.2,BRASS,Basis(X,PI/2))
	add_child(klapp)
	klapp.position = ort.origin+Y*2.9
	for i in 2:
		var nod := MeshInstance3D.new()
		klapp.add_child(nod)
		nod.mesh = _form("rund" if i==0 else "klot")
		nod.scale = Vector3(0.047,1.5,0.047) if i==0 else Vector3(0.165,0.195,0.165)
		nod.position = -Y*(0.75 if i==0 else 1.5)
		nod.material_override = _metall(Color("6e3523") if i==0 else BRASS,0.3,0.57)
	add_child(sken)
	sken.position = ort.origin+Y*1.42
	sken.light_color = Color("ffc167")
	sken.omni_range = 5.2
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

func _vatten(p: Vector3, storlek: Vector2, lodrat := false) -> void:
	var yta := PlaneMesh.new()
	yta.size = storlek
	yta.subdivide_width = 56
	yta.subdivide_depth = 8
	var nod := MeshInstance3D.new()
	nod.mesh = yta
	nod.position = p
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://skuggor/back.gdshader")
	mat.set_shader_parameter("fall",lodrat)
	if lodrat: nod.rotation.z = PI/2
	nod.material_override = mat
	nod.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(nod)

func _stig(a: Vector3,b: Vector3,bredd: int) -> void:
	var d := (b-a).normalized()
	var sida := Y.cross(d)
	var n := int(a.distance_to(b)/0.68)
	for i in n:
		var p := a.lerp(b,float(i)/n)
		if absf(p.z-307.)<1.78: continue
		var m := 0.6*sin(i*0.25)
		for j in bredd:
			var q := p+sida*(j-bredd*0.5+0.5+m)*0.81
			var c := STONE.lerp(Color("a78166"),f(0.,0.46))
			bit("box",q+Y*f(0.,0.01),Vector3(f(0.76,0.82),0.127,f(0.66,0.71)),c,Basis(Y,atan2(d.x,d.z)+f(-0.027,0.027)))
			if j==0 or j==bredd-1:
				var pos := q+sida*(0.6 if j>0 else -0.6)
				bit("sten",pos,Vector3(f(0.12,0.3),f(0.07,0.16),0.35),c,Basis(Y,f(-0.28,0.28)))

func _strand() -> void:
	plats(O)
	_vatten(Vector3(120,330.12,307),Vector2(67.6,3.0))
	for sida in [-1,1]:
		_vatten(Vector3(120+sida*33.8,308.12,307),Vector2(44,3.02),true)
		for i in 108:
			var x := 87.6+i*0.605
			if (x>108.3 and x<111.6) or (x>112.8 and x<118.2) or (x>123.0 and x<126.0): continue
			var p := Vector3(x,330.04,307+sida*f(1.43,1.71))
			var c := Color("958977").lerp(STONE,f(0.0,0.82))
			bit("sten",p,Vector3(f(0.33,0.62),f(0.17,0.48),f(0.3,0.51)),c,Basis(Y,f(0,6)))
			if i%2==0:
				bit("klot",p+Y*0.22,Vector3(0.4,0.16,0.31),Color("819140"),Basis.IDENTITY,1,0.02)
	for i in 4:
		bit("stav",Vector3(117.+0.21*(i%2),330.09,305.8+i*0.8),Vector3(0.58,0.30,0.45),IVORY,Basis(Y,f(-0.25,0.25)))
	for i in 12:
		bit("box",Vector3(110,330.23,305.04+i*0.355),Vector3(f(2.4,2.64),0.18,0.34),Color("a05a32").lerp(BRASS,f(0.,0.28)))
	for s in [-1,1]:
		for z in [305.1,308.9]:
			var p := Vector3(110.+s*1.19,330.,z)
			stav(p,p+Y*0.98,0.091,SHADE)
			ring(p+Y*0.88,0.113)
		stav(Vector3(110.+s*1.19,330.76,305.1),Vector3(110.+s*1.19,330.76,308.9),0.063,SHADE)
	_stig(Vector3(112,330,330),Vector3(109.8,330,308.6),4)
	_stig(Vector3(110,330,305.3),Vector3(116,330,295),4)
	_stig(Vector3(115,330,297),Vector3(127,330,295),3)
	_stig(Vector3(112,330,317),Vector3(128,330,305),2)
	_stig(Vector3(115,330,297),Vector3(120,330,278),3)
	bygg_del("Vad")
	# Tuvor av låga vita blommor och nedfallna solblad på kalkstenen.
	for i in 228:
		var a := f(0,TAU)
		var p := Vector3(120,330,300)+radie(a)*sqrt(f(0,1))*31.5
		if i<95: p = Vector3(f(98,134),330,307+(-1 if i%2==0 else 1)*f(1.93,2.89))
		if absf(p.z-307)<1.9 or p.distance_to(Vector3(115,330,310))<2.1: continue
		for j in 5:
			var q := p+radie(j*2.4)*f(0.15,0.54)
			var h := f(0.15,0.38)
			var c := [IVORY,IVORY,Color("eca632"),Color("dc4b30")][i%4] as Color
			for t in 3:
				bit("lov",q+Y*h*0.38,Vector3(0.225,0.072,0.1),Color("578442"),Basis(Y,j+t*2.39)*Basis(Z,h*1.5),1,0.08)
			for k in 4:
				var bladvinkel := k*PI/2+j*1.1
				bit("lov",q+Y*h+radie(bladvinkel)*0.055,Vector3(0.076,0.031,0.063),c,Basis(Y,-bladvinkel)*Basis(Z,0.31),1,0.06)
			bit("sten",q+Y*(h+0.017),Vector3(0.044,0.038,0.044),BRASS,Basis.IDENTITY,1,0.06)
	for i in 380:
		var p := Vector3(f(104,123),330.082,f(292,323))
		if absf(p.z-307)>1.65: bit("lov",p,Vector3(0.068,0.014,0.037),BRASS.lerp(TILE,f(0,1)),Basis(Y,f(0,6)))
	bygg_del("Blommor",68,false)

# L-02. Samma skål vid bäcken och vid hissarna. En profilerad kant i
# ärgad mässing omger vattenytan. Höjden räknas från skålens fot.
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
	# Omforma rutnätet till en skiva med obruten kant.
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

func _schakt() -> void:
	for q in varld.stationer():
		var p: Vector3 = q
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
	var nr := 0
	for rad in v.gard():
		plats(Vector3(rad[1],330,rad[2]),rad[3],rad[4])
		match rad[0]:
			"orchard": trad(nr)
			"mill": hus()
			"market":
				last("AppleStall")
				last("RedLantern",Vector3(1.13,1.64,0.43))
			"sail":
				stav(O,Y*3.54,0.097,SHADE)
				last("WindSail",Y*0.74)
		nr += 1
	bygg_del("Gard",490)
	_schakt()
	_vattenskalar()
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
	# Mått i meter direkt i nätet. Billboards ignorerar annars partikelns skala.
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
	var data := varld.backen() if inne and nara else {}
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
		Ljud.spela("klang",klapp.position-Y*1.3,0.32+0.62*data.styrka)
		if not Val.v.mindre_rorelse: sken.light_energy = data.styrka*1.37
	slag = data.slag
