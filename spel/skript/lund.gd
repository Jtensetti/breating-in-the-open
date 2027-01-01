extends RefCounted
## The fruit trees on Kite's End, A-03. The outline and the gaps between the leaves
## are built with geometry so that both the shadow and the view from below are right.
const X := Vector3.RIGHT
const Y := Vector3.UP
const Z := Vector3.BACK
const GRENAR := 7
const KNIPPEN := 18
var _slump := RandomNumberGenerator.new()
var _yta := ShaderMaterial.new()
var _flakt := ArrayMesh.new()
var _horn := 0

func _init() -> void:
	_yta.shader = preload("res://skuggor/lund.gdshader")
	# Four pleated sun fans on one short shoot. U along the edge of the leaf,
	# V from the root to the tip. The middle cleft lets the sunlight through.
	var blad := SurfaceTool.new()
	blad.begin(Mesh.PRIMITIVE_TRIANGLES)
	var kant := [0.79,0.94,1.0,0.96,1.01,0.79,0.98,0.94,1.0,0.91,0.78]
	var grov := PackedInt32Array()
	for i in 4:
		var b := Basis(Y,i*1.57)*Basis(Z,i*0.28-0.65)*Basis(X,0.38*sin(i*2.0))
		var rot := i*(kant.size()+1)
		blad.set_normal(b.y)
		blad.set_uv(Vector2(0.5,0))
		blad.set_color(Color("c49158"))
		blad.add_vertex(Vector3.ZERO)
		for k in kant.size():
			var u := float(k)/(kant.size()-1)
			var a := (u-0.5)*1.48
			var skala := float(kant[k])*(0.62-0.036*i)
			var veck := 0.18*absf(a)-0.07*(k%2)
			blad.set_normal((b.y-b.z*veck).normalized())
			blad.set_color(Color.WHITE.lerp(Color("ffcb6b"),i*0.11+0.16*(k%2)))
			blad.set_uv(Vector2(u,1.0))
			blad.add_vertex(b*Vector3(cos(a),veck,sin(a))*skala)
			if k>0:
				blad.add_index(rot)
				blad.add_index(rot+k)
				blad.add_index(rot+k+1)
		grov.append_array(PackedInt32Array([rot,rot+1,rot+5,rot,rot+5,rot+11]))
	_flakt.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,blad.commit_to_arrays(),[],{0.12:grov})

func _f(lag: float, hog: float) -> float:
	return _slump.randf_range(lag,hog)

# Sweep a ring along the branch. The twist and the grain of the bark follow the whole bend.
func _ved(nat: SurfaceTool, vag: Array[Vector3], r: Array[float], sidor: int) -> void:
	var ram := Basis(Quaternion(Y,(vag[1]-vag[0]).normalized()))
	var langd := 0.0
	var forsta := _horn
	_horn += vag.size()*(sidor+1)
	for i in vag.size():
		var tangent := (vag[mini(i+1,vag.size()-1)]-vag[maxi(i-1,0)]).normalized()
		ram = Basis(Quaternion(ram.y,tangent))*ram
		if i>0: langd += vag[i].distance_to(vag[i-1])
		for j in sidor+1:
			var u := float(j)/sidor
			var a := u*TAU
			var rikt := ram*(X*cos(a+0.23*langd)+Z*sin(a+0.23*langd))
			var asen := sin(a*5.0+langd*0.61)
			nat.set_color(Color("593639").lerp(Color("ac7c50"),0.46+0.24*asen))
			nat.set_uv(Vector2(u*r[0]*TAU,-1.0-langd))
			nat.set_normal(rikt)
			nat.add_vertex(vag[i]+rikt*r[i]*(1.0+0.09*asen))
			if i>0 and j>0:
				var k := forsta+i*(sidor+1)+j
				var prev := k-sidor-1
				nat.add_index(prev-1)
				nat.add_index(prev)
				nat.add_index(k)
				nat.add_index(prev-1)
				nat.add_index(k)
				nat.add_index(k-1)

func _krona(mm: MultiMesh, ved: SurfaceTool, index: int, p: Vector3, ton: Color) -> void:
	# Spread the short shoots around a flattened oval, with outer leaves hanging down.
	var start := _f(0,TAU)
	var bredd := _f(0.78,1.14)
	var hang := _f(0.29,0.68)
	var skala := _f(0.74,1.0)
	for k in KNIPPEN:
		var a := start+k*2.4+_f(-0.25,0.25)
		var h := 2.0*(k+0.5)/KNIPPEN-1.0
		var q := p+Vector3(cos(a)*bredd,0,sin(a))*sqrt(1.0-h*h)*_f(0.42,0.94)+Y*h*hang
		_ved(ved,[p,q],[0.021,0.007],3)
		var b := Basis(Y,-a+_f(-0.56,0.56))*Basis(Z,h*0.54+_f(-0.36,0.31))*Basis(X,_f(-0.91,0.91))
		var guld := ton.lerp(Color("ffe787"),clampf(0.26*h+_f(-0.19,0.43),0.0,0.73))
		var koppar := clampf(0.02-0.33*h+_f(-0.3,0.26),0.0,0.68)
		var n := index*KNIPPEN+k
		mm.set_instance_transform(n,Transform3D(b.scaled(Vector3.ONE*skala*_f(0.68,1.13)),q))
		mm.set_instance_color(n,guld.lerp(Color("a34c29"),koppar))

func bygg(gard: Node3D, ort: Transform3D, nr: int) -> void:
	_slump.seed = 5729+nr*271
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = _flakt
	mm.instance_count = (GRENAR*3+1)*KNIPPEN
	var ved := SurfaceTool.new()
	_horn = 0
	ved.begin(Mesh.PRIMITIVE_TRIANGLES)
	var topp := Vector3(-0.28,3.8,0.19)
	var knut := Vector3(0.16,1.94,0.02)
	_ved(ved,[-0.14*Y,0.38*Y,1.14*Y-0.085*X,knut,knut.lerp(topp,0.48)+Z*0.13,topp,topp+Y*0.64],
		[0.61,0.47,0.40,0.39,0.34,0.22,0.02],14)
	var sort := Color("e58837") if nr%3==1 else Color("f4bd40")
	_krona(mm,ved,GRENAR*3,topp+Y*0.64,sort)
	for i in GRENAR:
		var a := 2.4*i+_f(-0.2,0.2)
		var ut := Vector3(cos(a),0,sin(a))
		var sida := Y.cross(ut)
		_ved(ved,[Y*0.79,ut*0.47+Y*0.23,ut*0.84+Y*0.08+sida*0.11,ut*_f(1.14,1.57)-Y*0.06],
			[0.22,0.18,0.10,0.017],6)
		var fot := knut.lerp(topp,float(i)/GRENAR)
		var armbage := fot+ut*_f(0.57,0.83)+Y*_f(0.77,1.26)
		var led := armbage+ut*_f(0.77,1.28)+sida*_f(-0.52,0.52)+Y*_f(0.12,0.54)
		var slut := led+ut*_f(0.47,1.12)+Y*_f(0.35,1.12)
		_ved(ved,[fot,armbage,armbage.lerp(led,0.52)+Y*0.19,led,slut],[0.25,0.21,0.17,0.12,0.047],8)
		var ton := sort.lerp(Color("ba4726"),_f(0.52,0.88)) if (nr+i)%5==0 else sort
		for j in 3:
			var fran := armbage if j==0 else (slut if j==1 else led)
			var rikt := ut.rotated(Y,(j-1)*1.97)
			var q := slut+rikt*_f(0.65,1.08)+Y*_f(0.03,0.86)
			_ved(ved,[fran,fran.lerp(q,0.46)+rikt*0.19-Y*0.13,q],[0.10,0.072,0.014],5)
			_krona(mm,ved,i*3+j,q,ton.lerp(Color("fac95c"),_f(-0.24,0.42)))
	var stam := MeshInstance3D.new()
	stam.mesh = ved.commit()
	stam.name = "Stam"+str(nr)
	var lov := MultiMeshInstance3D.new()
	lov.multimesh = mm
	lov.name = "Lund"+str(nr)
	lov.extra_cull_margin = 0.3
	for nod in [stam,lov]:
		nod.transform = ort
		nod.material_override = _yta
		nod.visibility_range_end = 490.0
		gard.add_child(nod)
