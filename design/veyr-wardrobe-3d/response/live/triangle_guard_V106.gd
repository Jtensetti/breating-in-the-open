extends RefCounted
## V106-local triangle separating-axis test. A two-micron conservative
## interval margin includes edge and tangent contacts.

static func separate(axis: Vector3, a: PackedVector3Array, b: PackedVector3Array) -> bool:
	if axis.length_squared() < 1e-18: return false
	axis = axis.normalized()
	var a0 := axis.dot(a[0]); var a1 := axis.dot(a[1]); var a2 := axis.dot(a[2])
	var b0 := axis.dot(b[0]); var b1 := axis.dot(b[1]); var b2 := axis.dot(b[2])
	return maxf(maxf(a0, a1), a2) + 0.000002 < minf(minf(b0, b1), b2) or maxf(maxf(b0, b1), b2) + 0.000002 < minf(minf(a0, a1), a2)

static func overlaps(a: PackedVector3Array, b: PackedVector3Array) -> bool:
	for axis in [Vector3.RIGHT, Vector3.UP, Vector3.BACK]:
		if separate(axis, a, b): return false
	var ea := [a[1] - a[0], a[2] - a[1], a[0] - a[2]]
	var eb := [b[1] - b[0], b[2] - b[1], b[0] - b[2]]
	var na: Vector3 = ea[0].cross(ea[1]); var nb: Vector3 = eb[0].cross(eb[1])
	if separate(na, a, b) or separate(nb, a, b): return false
	for i in 3:
		if separate(na.cross(ea[i]), a, b) or separate(nb.cross(eb[i]), a, b): return false
		for j in 3:
			if separate(ea[i].cross(eb[j]), a, b): return false
	return true
