extends RefCounted
## Model-space units are metres. +Y up, the animal faces +Z.
## All profiles use [height, radius X, radius Z, centre X, centre Z].

static func material(hex: String) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(hex)
	m.roughness = 0.84
	if hex in ["be7e39", "efb85b"]:
		m.metallic = 0.48
		m.roughness = 0.34
	return m

static func ring(row: Array, angle: float) -> Vector3:
	return Vector3(row[3] + row[1] * cos(angle), row[0], row[4] + row[2] * sin(angle))

static func part(parent: Node3D, label: String, hex: String, rows: Array, sides := 12) -> MeshInstance3D:
	var mesh := SurfaceTool.new()
	mesh.begin(Mesh.PRIMITIVE_TRIANGLES)
	mesh.set_material(material(hex))
	mesh.set_smooth_group(-1)
	for j in range(rows.size() - 1):
		for k in sides:
			var a := TAU * k / sides
			var b := TAU * (k + 1) / sides
			var p := ring(rows[j], a)
			var q := ring(rows[j], b)
			var u := ring(rows[j + 1], a)
			var v := ring(rows[j + 1], b)
			if not p.is_equal_approx(q):
				for pt in [p, q, u]: mesh.add_vertex(pt)
			if not u.is_equal_approx(v):
				for pt in [q, v, u]: mesh.add_vertex(pt)
	mesh.generate_normals()
	var node := MeshInstance3D.new()
	node.mesh = mesh.commit()
	node.name = label
	parent.add_child(node)
	return node

static func oval(parent: Node3D, label: String, hex: String, centre: Vector3, r: Vector3, sides := 12) -> MeshInstance3D:
	var rows := []
	for i in 9:
		var lat := PI * (i / 8.0 - 0.5)
		var radius := 0.0 if i == 0 or i == 8 else cos(lat)
		rows.append([r.y * sin(lat), r.x * radius, r.z * radius, 0, 0])
	var n := part(parent, label, hex, rows, sides)
	n.position = centre
	return n

static func pibble() -> Node3D:
	var root := Node3D.new()
	root.name = "Pibble"
	var trunk := Node3D.new()
	trunk.name = "Chest"
	root.add_child(trunk)
	part(trunk, "Coat", "bc5529", [[0.014,0,0,0,0],[0.033,0.115,0.10,0,0],[0.100,0.173,0.144,0,0],[0.18,0.166,0.142,0,0],[0.24,0.129,0.113,0,0.012],[0.294,0.072,0.065,0,0.009],[0.308,0,0,0,0]], 16)
	oval(trunk,"Bib","ffdfa2",Vector3(0,0.133,0.083),Vector3(0.127,0.123,0.083))
	oval(trunk,"Muzzle","ffe5bb",Vector3(0,0.206,0.12),Vector3(0.079,0.046,0.038))
	oval(trunk,"Nose","382224",Vector3(0,0.222,0.157),Vector3(0.012,0.008,0.007),8)
	oval(trunk,"Tail","ffd290",Vector3(0,0.086,-0.139),Vector3.ONE * 0.035,9)
	oval(trunk,"Stone","586779",Vector3(0,0.145,0.18),Vector3(0.057,0.05,0.029),10)
	for side in [-1,1]:
		var x := float(side)
		var tag := "L" if side < 0 else "R"
		oval(root,"Foot"+tag,"512e26",Vector3(x*0.088,0.024,0.047),Vector3(0.04,0.024,0.052),8)
		oval(trunk,"Paw"+tag,"633226",Vector3(x*0.068,0.144,0.174),Vector3(0.041,0.031,0.027),8)
		oval(trunk,"Eye"+tag,"291819",Vector3(x*0.061,0.238,0.115),Vector3(0.014,0.021,0.015),9)
		oval(trunk,"Light"+tag,"fff4db",Vector3(x*0.061-0.003,0.245,0.128),Vector3.ONE*0.004,6)
		part(trunk,"Ear"+tag,"a84522",[[0.25,0,0,x*0.085,0.01],[0.272,0.044,0.031,x*0.085,0.01],[0.33,0,0,x*0.114,0.016]],6)
		for j in 3:
			var h := 0.22 - j*0.04
			var d := x * (0.127+j*0.013)
			part(trunk,"Tuft"+tag+str(j),"d47236",[[h-0.043,0,0,d+x*0.03,0.052],[h,0.031,0.048,d,0.048],[h+0.03,0,0,d-x*0.024,0.043]],6)
	return root

static func gate() -> Node3D:
	var root := Node3D.new()
	root.name = "TheTuningGate"
	for side in [-1,1]:
		var x := float(side)
		var tag := "L" if side < 0 else "R"
		part(root,"Pier"+tag,"f2dfb6",[[0,0,0,3*x,0],[0,0.74,0.88,3*x,0],[1,0.58,0.67,3*x,0],[4,0.36,0.46,3.43*x,0],[5.3,0.43,0.52,3.08*x,0],[6.8,0.31,0.37,2.1*x,0],[8.2,0.2,0.3,0.64*x,0],[9,0,0,0.34*x,0]],8)
		for band in [[0.4,3.0,0.75],[4.0,3.43,0.44],[6.8,2.1,0.40]]:
			var h: float = band[0]
			var a: float = x*band[1]
			var r: float = band[2]
			part(root,"Collar"+tag+str(int(h)),"be7e39",[[h-0.09,0,0,a,0],[h-0.09,r,r+0.13,a,0],[h+0.09,r,r+0.13,a,0],[h+0.09,0,0,a,0]],8)
	oval(root,"Axle","76452c",Vector3(0,7.56,0),Vector3(1.71,0.14,0.15))
	var bell := Node3D.new()
	bell.name = "Bell"
	root.add_child(bell)
	bell.position.y = 7.56
	part(bell,"Bronze","be7e39",[[-2.25,1.22,1.22,0,0],[-2.06,1.05,1.05,0,0],[-1.71,0.85,0.85,0,0],[-0.66,0.64,0.64,0,0],[-0.37,0.47,0.47,0,0],[-0.28,0.18,0.18,0,0],[0,0.14,0.14,0,0],[0,0,0,0,0]],24)
	part(bell,"Rim","efb85b",[[-2.27,1.12,1.12,0,0],[-2.27,1.26,1.26,0,0],[-2.14,1.2,1.2,0,0],[-2.14,1.1,1.1,0,0]],24)
	part(bell,"Inside","663623",[[-2.15,0,0,0,0],[-2.15,1.15,1.15,0,0]],24)
	oval(bell,"Clapper","563029",Vector3(0,-2.36,0),Vector3(0.17,0.47,0.17))
	return root
