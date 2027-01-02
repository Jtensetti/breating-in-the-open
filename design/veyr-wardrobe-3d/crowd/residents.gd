extends "../materials/library.gd"
## Optional shared close material library. One instance for the whole population.
## Inputs are caller-assigned immutable IDs. Never use spawn order or scene IDs.
const RESIDENT_SHADER = preload("resident.gdshader")
const LAYERS := {
	"linen": 1, "wool": 1, "canvas": 1, "silk": 1,
	"leather": 2, "embroidery": 2, "cordage": 2, "fur_trim": 2, "hair": 3
}
# Separate decorative meshes only. Mixed face, eye or ear sections never qualify.
const MARKINGS := {
	"Cheek paint": ["111","112","121","122","131","132","141","142","S101","S301","S401","V101","V118","V201","V218","V301","V318","V401","V418"],
	"Freckles": ["S304","S404","V104","V204","V212","V221","V404","V421"]
}
const PARAMETERS := [&"resident_cloth", &"resident_trim", &"resident_hair"]
# In linear light. The hue bias is bounded to keep the original faction dye.
const CASTS := [
	Vector3(1, 1, 1), Vector3(1.13, 0.96, 0.82), Vector3(0.83, 1.01, 1.16),
	Vector3(1.11, 0.89, 0.99), Vector3(0.83, 1.11, 0.98), Vector3(1.04, 1.05, 0.79),
	Vector3(0.97, 0.91, 1.17), Vector3(1.17, 0.92, 0.76)
]
const VALUES := [0.52, 0.63, 0.74, 0.86, 0.96, 1.06, 1.18, 1.32]
var _shared := {}

func _init(path: String = "") -> void:
	super(path if not path.is_empty() else get_script().resource_path.get_base_dir().path_join("../materials").simplify_path())

func _material(family: String, repeats: int, tier: int) -> ShaderMaterial:
	var source := super._material(family, repeats, tier)
	if source == null or tier != 0 or not LAYERS.has(family):
		return source
	if not _shared.has(source):
		# Transfer all original shader inputs, including the same texture references.
		var variant := ShaderMaterial.new()
		variant.shader = RESIDENT_SHADER
		variant.resource_name = source.resource_name + "/resident"
		for field in source.shader.get_shader_uniform_list():
			var value: Variant = source.get_shader_parameter(field.name)
			if value != null:
				variant.set_shader_parameter(field.name, value)
		variant.set_shader_parameter(&"resident_layer", LAYERS[family])
		_shared[source] = variant
	return _shared[source]

func bind(actor: Node, plate: String, tier: String, source_sha: String) -> Dictionary:
	var entry := roster(plate, tier)
	if not entry.is_empty() and tier == "close":
		for rows in entry.meshes.values():
			for row in rows:
				if LAYERS.has(row[1]) and row[3] not in ["semantic", "source-reviewed"]:
					last_error = "unreviewed resident dye: " + plate
					return {}
	var bound := super.bind(actor, plate, tier, source_sha)
	if bound.is_empty():
		return {}
	var targets: Array[MeshInstance3D] = []
	var marks: Array[MeshInstance3D] = []
	for mesh: MeshInstance3D in bound.meshes:
		if tier == "close" and plate in MARKINGS.get(String(mesh.name), []) and mesh.visible and mesh.get_child_count() == 0:
			var rows: Array = entry.meshes[mesh.name]
			if rows.size() == 1 and rows[0][1] == "skin" and rows[0][3] == "semantic":
				marks.append(mesh)
		for i in mesh.mesh.get_surface_count():
			var material := mesh.get_surface_override_material(i) as ShaderMaterial
			if material != null and material.shader == RESIDENT_SHADER:
				targets.append(mesh)
				break
	bound["resident_targets"] = targets
	bound["resident_marks"] = marks
	return bound

static func recipe(resident_id: String) -> Dictionary:
	if resident_id.is_empty():
		return {}
	var bytes := ("veyr/resident/1/" + resident_id).sha256_buffer()
	var gains: Array[Vector3] = []
	for i in 3:
		var gain: Vector3 = CASTS[bytes[i] & 7] * VALUES[(bytes[i] >> 3) & 7]
		gains.append(gain)
	return {"gains": gains, "marks": bool(bytes[5] & 1), "phase": bytes.decode_u16(3) / 65536.0}

## Assign once after binding. Reapply on an LOD swap, not on every frame.
func assign(binding: Dictionary, resident_id: String, vary_marks: bool = true) -> bool:
	var data := recipe(resident_id)
	if data.is_empty() or not binding.has("resident_targets") or binding.has("_veyr_batch"):
		return false
	data.marks = data.marks or not vary_marks
	binding["resident"] = data
	return fade(binding, 0.0)

## Optional presentation fade before swapping to the merged neutral distance cuts.
## Calls beyond 32 m or within 16 m make no repeated writes.
static func fade(binding: Dictionary, distance_m: float) -> bool:
	if not binding.has("resident") or binding.has("_veyr_batch") or not is_finite(distance_m) or distance_m < 0:
		return false
	var state: Dictionary = binding.resident
	var weight := roundf((1.0 - smoothstep(16.0, 32.0, distance_m)) * 64.0) / 64.0
	if state.get("weight", -1.0) == weight:
		return true
	for mesh in binding.resident_targets:
		if not is_instance_valid(mesh):
			return false
	for mesh in binding.resident_marks:
		if not is_instance_valid(mesh):
			return false
	for mesh: MeshInstance3D in binding.resident_marks:
		mesh.visible = state.marks or weight == 0.0
	for mesh: MeshInstance3D in binding.resident_targets:
		for i in 3:
			mesh.set_instance_shader_parameter(PARAMETERS[i], Vector3.ONE.lerp(state.gains[i], weight))
	state.weight = weight
	return true

## Called once on entry to a loop. Never change time scale or shared clip resources.
static func stagger(binding: Dictionary, player: AnimationPlayer, loop: StringName) -> bool:
	if not binding.has("resident") or not is_instance_valid(player) or loop not in [&"idle-loop", &"walk-loop", &"run-loop"] or not player.has_animation(loop):
		return false
	player.play(loop)
	player.seek(binding.resident.phase * player.get_animation(loop).length, true)
	return true
