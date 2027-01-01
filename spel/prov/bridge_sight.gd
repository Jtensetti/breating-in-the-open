extends Node
## Measure the dial against the submitted bridge boards, before MultiMesh upload.
const Yard := preload("res://skript/gard.gd")
class Survey extends Yard:
	var boards := []
	var sights := []
	func bygg_del(label: String, distance := 230.0, shadows := true) -> void:
		if label == "Vad":
			for row in rader.box:
				var p: Vector3 = row[0].origin
				if is_equal_approx(p.x,110.0) and is_equal_approx(p.y,330.23):
					boards.append(row[0])
		if label == "Brook": sights = rader.Sight.duplicate()
		super.bygg_del(label,distance,shadows)

var checks := 0
var failures := 0
func check(ok: bool, message: String) -> void:
	checks += 1
	if not ok:
		failures += 1
		push_error(message)

func _ready() -> void:
	var yard := Survey.new()
	yard.rand.seed = 5729
	yard.varld = Varldsvy.new()
	add_child(yard.varld)
	add_child(yard)
	yard._strand()
	var dial := yard.get_node("BrookSight") as MultiMeshInstance3D
	check(yard.boards.size() == 12, "All deck planks")
	check(yard.sights.size() == 1 and dial.multimesh.instance_count == 1, "Single dial")
	check(dial.visibility_range_end == 48 and dial.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF, "Near detail")
	var mesh := dial.multimesh.mesh
	var base: Transform3D = yard.sights[0][0]
	var bounds := base * mesh.get_aabb()
	check(bounds.size.y <= 0.019, "Low profile")
	check(bounds.position.x > 109.2 and bounds.end.x < 110.8, "Clear of rails and nails")
	var supports := 0
	for board: Transform3D in yard.boards:
		var plank := board * AABB(-Vector3.ONE * 0.5,Vector3.ONE)
		if plank.end.z < bounds.position.z or plank.position.z > bounds.end.z: continue
		check(absf(plank.end.y - bounds.position.y) < 0.0001, "Ring flush with deck")
		supports += 1
	check(supports >= 3, "Spans the seam")
	var faces := mesh.get_faces()
	check(mesh.get_surface_count() == 1 and faces.size() / 3 <= 180, "One low-cost surface")
	for i in range(0,faces.size(),3):
		check((faces[i+2]-faces[i]).cross(faces[i+1]-faces[i]).y > 0.000001, "Upward winding")
	var arrays := mesh.surface_get_arrays(0)
	var north := 0
	for i in arrays[Mesh.ARRAY_VERTEX].size():
		var vertex: Vector3 = arrays[Mesh.ARRAY_VERTEX][i]
		var colour: Color = arrays[Mesh.ARRAY_COLOR][i]
		if colour.r > 0.71 and colour.g < 0.30:
			north += 1
			check(vertex.z < -0.4 and absf(vertex.x) < 0.12, "Red enamel aligned with map north")
	check(north >= 3, "North enamel present")
	print("Bridge sight · %d triangles · %d planks · %d checks, %d failures" % [faces.size()/3,supports,checks,failures])
	for node in [yard.klapp,yard.blad,yard.sken]: node.free()
	yard.free()
	await Ljud.stoppa()
	await get_tree().create_timer(0.4).timeout
	get_tree().quit(1 if failures else 0)
