extends MultiMeshInstance3D
## Draws the dark line where walls, trunks, rocks and feet meet the ground.
## klient/src/contact.rs knows where they stand.

const ROW := 20

func _init() -> void:
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.use_colors = true
	multimesh.use_custom_data = true
	multimesh.mesh = BoxMesh.new()
	material_override = ShaderMaterial.new()
	(material_override as ShaderMaterial).shader = preload("res://skuggor/contact.gdshader")
	material_override.render_priority = -2   # before water and glass
	cast_shadow = SHADOW_CASTING_SETTING_OFF
	custom_aabb = AABB(Vector3(-60, -60, -60), Vector3(120, 120, 120))

func step(varld: Node, eye: Vector3, delta: float, people: PackedVector3Array) -> void:
	var rows: PackedFloat32Array = varld.contacts(eye, delta, people)
	var n := rows.size() / ROW
	visible = n > 0
	if n == 0: return
	global_position = eye
	if multimesh.instance_count < n: multimesh.instance_count = n + 32
	rows.resize(multimesh.instance_count * ROW)
	multimesh.buffer = rows
	multimesh.visible_instance_count = n
