extends "res://skript/worksites.gd"
## A pie for nobody. Reuse the worksite material and batched primitives.
## Both scenes are scenery. Discovery and observation belong to the server.
const BERRY := Color("3946ab")
const JAM := Color("652372")
const CREAM := Color("fff0ca")
const LINEN := Color("dc6841")
const TWIG := Color("a9673e")
const QUILL := Color("f8fcff")

func tick(game: Node3D, p: Vector3) -> void:
	if not game.inne or not visible:
		if _site:
			_unload()
			_last = Vector3.INF
		return
	if p.distance_squared_to(_last) < 4.0:
		return
	_last = p
	if _site and p.distance_squared_to(_site.position) > 85.0 * 85.0:
		_unload()
	if _site or p.y < 120.0:
		return
	if _places.is_empty():
		_places = game.varld.picnic_spots()
	for i in _places.size():
		if p.distance_squared_to(_places[i]) > 69.0 * 69.0:
			continue
		_site = Node3D.new()
		_site.name = "Breadboard" if i == 0 else "BriarHook"
		_site.position = _places[i]
		add_child(_site)
		if i == 0:
			_table()
		else:
			_roost()
		_flush(_site)
		break

func _feather(p: Vector3, direction: Vector3) -> void:
	var side := direction.cross(Vector3.UP).normalized() * direction.length() * 0.125
	_rod(p,p+direction,0.013,Color("d6ad77"))
	for sign_ in [-1.0,1.0]:
		var shoulder: Vector3 = p+direction*0.52+side*sign_
		_rod(p+direction*0.22,shoulder,0.031,QUILL)
		_rod(shoulder,p+direction*0.95,0.034,SNOW if sign_ < 0 else QUILL)

func _crumbs(p: Vector3, length_x: float) -> void:
	for i in 12:
		var x := i*length_x/12.0
		var point := p+Vector3(x,0.011,sin(i*7.7)*0.07)
		_part(point,Vector3(0.038,0.026,0.027),BERRY if i%4 else GOLD,WOOD,0,Basis(Vector3.UP,i*1.7))

func _table() -> void:
	# Splayed legs, a short bench and a striped cloth draped over one end.
	for s in [-1.0,1.0]:
		for t in [-1.0,1.0]:
			_rod(Vector3(s*0.78,-0.1,t*0.55),Vector3(s*0.78,0.76,-t*0.31),0.097,OAK)
		_part(Vector3(s*0.78,0.39,0.15),Vector3(0.1,0.1,1.41),OAK)
	_part(Vector3(0,0.454,0.752),Vector3(2.07,0.09,0.28),TWIG)
	for j in 5:
		_part(Vector3(0,0.745,(j-2)*0.224),Vector3(2.25,0.11,0.215),TWIG.lightened(0.041*j))
	_part(Vector3(0.61,0.808,0),Vector3(0.74,0.015,1.143),LINEN)
	for s in [-1.0,1.0]:
		_part(Vector3(0.61,0.66,s*0.566),Vector3(0.74,0.31,0.019),LINEN)
		for y in [0.54,0.595]:
			_part(Vector3(0.61,y,s*0.578),Vector3(0.733,0.018,0.01),CREAM)
	# A single setting, knife, empty cup and the missing wedge.
	_part(Vector3(0.55,0.836,0.11),Vector3(0.44,0.04,0.44),CREAM,WOOD,1)
	_part(Vector3(0.55,0.86,0.11),Vector3(0.35,0.014,0.35),Color("ebc696"),WOOD,1)
	_part(Vector3(0.856,0.834,0.04),Vector3(0.031,0.021,0.25),SNOW,METAL)
	_part(Vector3(0.856,0.84,0.23),Vector3(0.045,0.036,0.16),OAK)
	_part(Vector3(0.67,0.927,-0.285),Vector3(0.19,0.221,0.19),CREAM,WOOD,1)
	_part(Vector3(0.67,1.041,-0.285),Vector3(0.15,0.009,0.15),OAK,WOOD,1)
	_part(Vector3(0.77,0.938,-0.285),Vector3(0.088,0.108,0.047),CREAM)
	var pie := Vector3(-0.4,0.831,-0.085)
	_part(pie,Vector3(0.812,0.053,0.812),Color("27787a"),WOOD,1)
	for j in range(1,11):
		var angle := TAU*j/12.0
		var ray := Vector3(sin(angle),0,cos(angle))
		var axes := Basis(Vector3.UP,angle)
		_part(pie+ray*0.177+Vector3.UP*0.083,Vector3(0.121,0.097,0.32),JAM,WOOD,0,axes)
		_part(pie+ray*0.307+Vector3.UP*0.091,Vector3(0.168,0.135,0.081),Color("dc813a"),WOOD,0,axes)
		_part(pie+ray*0.172+Vector3.UP*0.139,Vector3(0.047,0.026,0.31),GOLD,WOOD,0,axes)
		_part(pie+ray*0.253+Vector3.UP*0.139,Vector3(0.13,0.028,0.052),BERRY,WOOD,0,axes)
	_crumbs(Vector3(-0.48,0.804,0.396),-0.58)
	for i in 3:
		var heel := Vector3(-0.73-i*0.15,0.811,0.19-0.12*i)
		for toe in [-1.0,0.0,1.0]:
			_rod(heel,heel+Vector3(-0.063+0.046*toe,0,-0.075-0.042*toe),0.021,BERRY)
	_feather(Vector3(-0.02,0.824,-0.12),Vector3(0.199,0.026,-0.329))

func _roost() -> void:
	# A storm-bent fork carries a shallow nest. The same blue stains
	# reappear on a stolen strip of table linen.
	_rod(Vector3(0.13,-0.24,0),Vector3(-0.125,0.87,0),0.196,OAK)
	_rod(Vector3(-0.125,0.77,0),Vector3(-0.45,1.69,0),0.133,TWIG)
	_rod(Vector3(-0.125,0.69,0),Vector3(0.51,1.32,0),0.123,OAK)
	_rod(Vector3(-0.87,1.23,0),Vector3(0.99,1.23,0),0.124,TWIG)
	_rod(Vector3(-0.4,1.38,0),Vector3(-0.78,1.72,0.21),0.058,OAK)
	_part(Vector3(0.22,1.3,0),Vector3(0.831,0.094,0.79),OAK,WOOD,1)
	for tier in 3:
		for j in 10:
			var angle := TAU*j/10.0+tier*0.21
			var axis := Basis(Vector3.UP,angle)
			var pos := Vector3(0.22,1.343+tier*0.057,0)+axis.z*(0.337+tier*0.047)
			_part(pos,Vector3(0.387,0.061,0.072),TWIG.lightened(0.074*((j+tier)%4)),WOOD,0,axis)
	_rod(Vector3(0.35,1.41,0.36),Vector3(0.55,1.6,0.27),0.051,GOLD)
	_part(Vector3(0.22,1.375,0),Vector3(0.59,0.07,0.59),LINEN,WOOD,1)
	_part(Vector3(0.22,1.469,0.385),Vector3(0.173,0.044,0.237),LINEN)
	_part(Vector3(0.22,1.29,0.502),Vector3(0.176,0.383,0.025),LINEN)
	for y in [1.14,1.2]:
		_part(Vector3(0.22,y,0.518),Vector3(0.176,0.022,0.012),CREAM)
	_crumbs(Vector3(0.049,1.42,0.003),0.41)
	_crumbs(Vector3(-0.85,1.296,0),0.52)
	_feather(Vector3(0.42,1.51,0.21),Vector3(0.37,0.33,0.18))
	_feather(Vector3(-0.11,1.49,-0.12),Vector3(-0.32,0.26,-0.14))
	_feather(Vector3(-0.71,1.313,0.03),Vector3(0.3,0.047,0.16))
