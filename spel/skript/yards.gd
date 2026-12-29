extends Node3D
## A single opaque load per work yard. Each uses the position, axes and
## occluding height of its collision box. The two open ends are for riders.
const Wards := preload("res://skript/wards.gd")
const X := Vector3.RIGHT
const Y := Vector3.UP
const Z := Vector3.BACK
const BRASS := Color("e6ad58")
const SALT := Color("fff0ca")
const CORD := Color("b58051")
const IRON := Color("363342")
var _sites: Array
var _active := -1
var _piece: MeshInstance3D
var _paint := StandardMaterial3D.new()

func setup(atlas: Dictionary) -> void:
	_sites = atlas.yards
	_paint.vertex_color_use_as_albedo = true
	_paint.roughness = 0.87
	_paint.cull_mode = BaseMaterial3D.CULL_DISABLED
	if not _piece:
		_piece = MeshInstance3D.new()
		add_child(_piece)
	_active = -1
	_piece.mesh = null

func step(outdoors: bool, p: Vector3) -> void:
	# The nearest two yards are more than a kilometre apart.
	if outdoors and _active >= 0 and p.distance_squared_to(_piece.position) < 198.0*198.0:
		return
	if _active >= 0:
		_active = -1
		_piece.mesh = null
	if not outdoors or p.y > 300.0 or p.y < -20.0:
		return
	for i in _sites.size():
		var a: Dictionary = _sites[i]
		if p.distance_squared_to(a.site) > 168.0*168.0:
			continue
		var b: Vector2 = a.back
		_piece.transform = Transform3D(Basis(Vector3(b.y,0,-b.x),Y,Vector3(b.x,0,b.y)),a.site)
		_piece.mesh = _load_mesh(i,a.screen,a.height)
		_active = i
		return

func _load_mesh(i: int, shape: String, h: float) -> ArrayMesh:
	var batch := Wards.Batch.new()
	var stone := Color(Wards.DYERS[i][0])
	var oak := Color(Wards.DYERS[i][1])
	var trim := Color(Wards.DYERS[i][2])
	var flag := Color(Wards.DYERS[i][3])
	# A plank under the load, sunk below the high side of the terrace.
	batch.box(Y*0.04,3.8,0.12,0.82,oak)
	match shape:
		"Log":
			# The orchard graft grew sideways. Fresh cuts show pale heartwood.
			for j in 3:
				var p := Y*(0.39+0.39*int(j==2)) + Z*0.32*(-1.0 if j==0 else (1.0 if j==1 else 0.0))
				batch.box(p,3.7,0.24,0.29,oak.lightened(0.06*j))
				for end: float in [-1,1]:
					batch.box(p+X*3.71*end,0.02,0.2,0.24,stone)
					batch.box(p+X*3.74*end,0.012,0.11,0.13,CORD)
			for j in 6:
				var root := X*(-3.12+j*1.17)+Y*(h-0.09)
				var tip := root+Vector3(0.07,0.21+0.075*sin(j*2.7),0.08)
				batch.beam(root,tip,0.035,oak)
				for s: float in [-1,1]:
					batch.beam(tip,tip+Vector3(0.18*s,0.09,0),0.073,trim.lightened(0.24))
			batch.box(Y*0.56,3.62,0.43,0.48,oak)
		"Sled", "Canopy":
			# Wrapped sailcloth ties to the runners. Sun cloth hangs further
			# down the stack, with the lacing and loaded ends left exposed.
			var snow := shape == "Sled"
			batch.box(Y*(0.15+h*0.38),3.49,h*0.38,0.69,trim)
			for sign_at: float in [-1,1]:
				var side := Z*sign_at
				batch.beam(side*0.68+X*(-3.57)+Y*0.18,side*0.68+X*3.47+Y*0.18,0.092,oak)
				batch.beam(side*0.68+X*3.47+Y*0.18,side*0.68+X*3.78+Y*0.47,0.091,oak)
				for n in 9:
					var lo := X*(n-4.5)*0.8
					var hi := lo+X*0.8
					var hem := Y*h*0.85+side*0.76
					var ridge := Y*h
					var drop := Y*h*(0.35 if snow else 0.61)
					var dye := (stone if n%3 else trim) if snow else (stone if n%3==0 else flag)
					batch.face(lo+ridge,hi+ridge,hi+hem,lo+hem,dye)
					batch.face(lo+hem,hi+hem,hi+hem-drop,lo+hem-drop,dye.darkened(0.09))
					batch.box(lo+hem-drop*0.22,0.034,drop.y*0.77,0.028,CORD)
					batch.box(lo+X*0.4+hem-drop+side*0.02,0.4,0.031,0.02,SALT)
		"Stone":
			for j in 3:
				for n in 5:
					var base := X*((n-2)*1.48)+Y*(0.15+(j+0.5)*(h-0.15)/3.0)
					batch.box(base,0.726,(h-0.15)/6.0-0.01,0.74,stone.darkened((j+n)%4*0.064))
					if (j+n)%3==0:
						batch.box(base+Z*0.748,0.045,0.084,0.019,flag)
			for sign_at: float in [-1,1]:
				batch.box(X*sign_at*2.1+Y*0.65,0.082,0.68,0.77,IRON)
		"Spool":
			for j in 5:
				var base := X*(j-2)*1.46+Y*0.16
				batch.course(base,0.73,0.73,0.14,oak,12)
				for n in 7:
					batch.course(base+Y*(0.14+n*0.15),0.65,0.625,0.15,flag if n==j else CORD,14)
				batch.course(base+Y*1.19,0.71,0.71,0.12,oak)
				batch.course(base+Y*1.31,0.2,0.2,0.09,BRASS)
				batch.box(base+Y*1.28,0.45,0.045,0.46,oak)
		"Creel", "Kiln", "Cask":
			for j in 6:
				var p := X*(j-2.5)*1.24+Y*0.16
				var tint := CORD if shape=="Creel" else (stone if shape=="Kiln" else oak)
				batch.course(p,0.53,0.635,h*0.43,tint)
				batch.course(p+Y*h*0.43,0.635,0.535,h*0.44,tint.lightened(0.065))
				for n in (7 if shape=="Creel" else 3):
					var t := n/7.0 if shape=="Creel" else n*0.33
					var radius := 0.597+0.066*sin(PI*t)
					batch.course(p+Y*(t*(h-0.24)+0.06),radius,radius,0.046,trim if shape=="Kiln" else IRON)
				batch.box(p+Y*(h-0.23),0.38,0.037,0.38,IRON)
				batch.course(p+Y*(h-0.21),0.52,0.56,0.05,flag if shape=="Kiln" else CORD)
				if shape=="Creel":
					for k in 8:
						var r := Vector3(cos(PI*k/4),0,sin(PI*k/4))
						batch.beam(p+r*0.55,p+r*0.56+Y*(h-0.16),0.025,SALT)
	return batch.finish(_paint)
