extends RefCounted
## Three wind kites on a shared line. Everything is sewn into the same mesh.
## U measures metres from the tip of the boom, V metres along both bands of the tail.
const DUK := Color("fff3cf")
const SOL := Color("ec5736")
const GULD := Color("ffaf3a")
const TRA := Color("7a4231")
const BOM := Vector3(-1.48,1.52,0)
const DELNING := 1.86
var tyg := SurfaceTool.new()

func _stygn(p: Vector3, u: float, v: float, c: Color) -> void:
	tyg.set_uv(Vector2(u,v))
	tyg.set_normal(Vector3.BACK)
	tyg.set_color(c)
	tyg.add_vertex(p)

func _bom() -> void:
	var b := Basis(Quaternion(Vector3.UP,BOM.normalized()))
	for i in 6:
		var a := b*Basis(Vector3.UP,TAU*i/6.0).x
		var d := b*Basis(Vector3.UP,TAU*(i+1)/6.0).x
		var rot := Vector3.DOWN*0.1
		var p := rot+a*0.064
		var q := rot+d*0.064
		var r := BOM+a*0.032
		var s := BOM+d*0.032
		for h in [p,q,r,r,q,s]: _stygn(h,-1,0,TRA if i%2==0 else TRA.lightened(0.13))

func _drake(u: float, ton: Color, skala: float) -> void:
	var topp := Vector3(0,0.49,0)*skala
	var spets := Vector3(0,-0.61,0)*skala
	var nav := Vector3(0,0,0.145)*skala
	for sida: int in [-1,1]:
		var vinge := Vector3(sida*0.56,0.08,-0.064)*skala
		var kant := vinge.lerp(nav,0.22)
		for p in [topp,nav,kant]: _stygn(p,u,0,DUK)
		for p in [spets,nav,kant]: _stygn(p,u,0,ton if sida<0 else DUK.darkened(0.12))
		for p in [topp,kant,vinge,spets,kant,vinge]:
			_stygn(p,u,0,GULD if sida>0 else SOL)
		# Narrow the bands towards the end. The first edge sits in the lower seam.
		for i in 12:
			for k: int in [0,1,2,2,1,3]:
				var t := float(i+(k>>1))/12.0
				var w := (0.036-0.017*t)*(-1 if k%2==0 else 1)
				_stygn(spets+Vector3.RIGHT*w,u,sida*t,DUK if sida>0 else ton)

func bygg(gard: Node3D, v: Varldsvy) -> void:
	var mast := Vector3.ZERO
	for rad in v.gard():
		if rad[0] != "sail": continue
		var fot := Vector3(rad[1],330,rad[2])
		var topp := fot+Vector3.UP*(3.54*float(rad[4]))
		if topp.y > mast.y: mast = topp
	if mast == Vector3.ZERO: return
	tyg.begin(Mesh.PRIMITIVE_TRIANGLES)
	_bom()
	for i in 24:
		for k: int in [0,1,2,2,1,3]:
			var u := DELNING*(i+(k>>1))/8.0
			_stygn(Vector3.RIGHT*(0.012 if k%2==0 else -0.012),u,0,Color("d9a660"))
	_drake(DELNING,DUK,0.92)
	_drake(DELNING*2,SOL,0.98)
	_drake(DELNING*3,DUK,1.10)
	tyg.index()
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://skuggor/drakar.gdshader")
	mat.set_shader_parameter("bom",BOM)
	var n := MeshInstance3D.new()
	n.name = "Vinddrakar"
	n.position = mast
	n.mesh = tyg.commit()
	n.material_override = mat
	n.custom_aabb = AABB(BOM-Vector3.ONE*7.6,Vector3.ONE*15.2)
	n.visibility_range_end = 145.0
	gard.add_child(n)
