extends SceneTree
## Run with godot --headless --path spel -s res://prov/yard_animal.gd
const Animal := preload("res://skript/yard_animal.gd")
var failures := 0

func _initialize() -> void:
	_test.call_deferred()

func _check(ok: bool, why: String, ward: int) -> void:
	if not ok:
		failures += 1
		push_error("Ward %d: %s" % [ward,why])

func _test() -> void:
	var animal := Animal.new()
	root.add_child(animal)
	for ward in 12:
		animal.setup(ward)
		var rig := animal.get_child(0) as Skeleton3D
		var skin := rig.get_child(0) as MeshInstance3D
		_check(animal.get_child_count()==1 and skin.mesh.get_surface_count()==1,"Extra rig or surface",ward)
		var arrays := skin.mesh.surface_get_arrays(0)
		var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var bones: PackedInt32Array = arrays[Mesh.ARRAY_BONES]
		var bounds := AABB()
		for mode in [[0.,0.],[0.,1.],[1.,1.]]:
			for phase in 12:
				animal.pose(phase*TAU/12,mode[0],mode[1],false)
				var transforms: Array[Transform3D] = []
				for i in rig.get_bone_count():
					transforms.append(rig.get_bone_global_pose(i)*rig.get_bone_global_rest(i).affine_inverse())
				for i in verts.size():
					# Each vertex is rigidly bound to a single joint.
					bounds = bounds.expand(transforms[bones[4*i]]*verts[i])
		_check(skin.custom_aabb.encloses(bounds) and bounds.size.x < 0.4 and bounds.size.z < 1.1,"Overhang",ward)
		_check(bounds.position.y >= -0.002 and bounds.size.y > 0.2,"Ground or scale",ward)
		var paw := rig.find_bone("Foot0")
		animal.pose(0.,1.,0.,false)
		var back := rig.get_bone_global_pose(paw).origin
		animal.pose(PI/2,1.,0.,false)
		var mid := rig.get_bone_global_pose(paw).origin
		animal.pose(PI,1.,0.,false)
		var front := rig.get_bone_global_pose(paw).origin
		_check(back.z>mid.z and mid.z>front.z and mid.y>back.y and mid.y>front.y,"Reversed swing",ward)
		animal.pose(0.,0.,1.,true)
		var rest := rig.get_bone_global_pose(paw)
		animal.pose(1.7,1.,1.,true)
		_check(rig.get_bone_global_pose(paw).is_equal_approx(rest),"Reduced motion drifted",ward)
	animal.free()
	print("Yard animals: 12 wards, %d failures" % failures)
	quit(1 if failures else 0)
