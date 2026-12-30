extends RefCounted
## One opt-in controller per portrait. The pre-existing skinned geometry, animations,
## mesh material, imported atlas and shared material coefficients remain untouched.
const FIBRE_SHADER = preload("portrait_fibres.gdshader")
const MAX_BEND_M := 0.003
const FAMILIES := {"Foxfolk":"fur_fox", "Bearfolk":"fur_bear", "Birdfolk":"feather",
	"Elves":"hair", "Hornfolk":"hair", "Wingfolk":"hair"}
const WET := 2
const FROZEN := 4

var _mesh: MeshInstance3D
var _material: ShaderMaterial
var _profile: Dictionary
var _weather := Vector4.ZERO
var _wear := Vector2.ZERO
var _bend := Vector3.ZERO
var _original_margin := 0.0
var _bound := false
var _has_cards := false

## Verify the manifest record against the portrait GLB bytes, not its source rig hash.
## Cardless portraits are accepted as no-ops when the manifest agrees.
func bind(actor: Node, record: Dictionary, portrait_sha: String, library: RefCounted) -> bool:
	if _bound or not is_instance_valid(actor) or not is_instance_valid(library):
		return false
	if portrait_sha.length()!=64 or record.get("sha256")!=portrait_sha:
		return false
	var count := int(record.get("cards",-1))
	var found := actor.find_children("Portrait fibres","MeshInstance3D",true,false)
	if count==0 and found.is_empty():
		_bound=true
		return true
	if count<1 or found.size()!=1 or not FAMILIES.has(record.get("people")):
		return false
	var m:=found[0] as MeshInstance3D
	if m.skin==null or m.mesh==null or m.mesh.get_surface_count()!=1:
		return false
	if m.material_override!=null or m.get_surface_override_material(0)!=null:
		return false
	var src:=m.mesh.surface_get_material(0) as StandardMaterial3D
	if not src or src.resource_name!="Combed fibres" or src.albedo_texture==null:
		return false
	if src.transparency!=BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR or src.cull_mode!=BaseMaterial3D.CULL_DISABLED:
		return false
	if not src.vertex_color_use_as_albedo or src.vertex_color_is_srgb or src.albedo_color!=Color.WHITE:
		return false
	if not library.has_method("response_profile"):
		return false
	var profile: Dictionary = library.response_profile(FAMILIES[record.people])
	for key in ["absorbency","water_film","frost_affinity","char_affinity","flexibility","damping"]:
		if not profile.has(key) or not (profile[key] is int or profile[key] is float):
			return false
		var coefficient:=float(profile[key])
		if not is_finite(coefficient) or coefficient<0.0 or coefficient>1.0:
			return false
	var arrays := m.mesh.surface_get_arrays(0)
	var positions: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var uv: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var has_lengths := arrays[Mesh.ARRAY_TEX_UV2]!=null
	var uv2: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV2] if has_lengths else PackedVector2Array()
	if positions.size()!=count*6 or uv.size()!=positions.size() or (has_lengths and uv2.size()!=uv.size()):
		return false
	var minimum:=1.0
	# Portrait builder emits two vertices per UV row, without seam welding.
	# Legacy cards share the shortest safe scale. Reject unrelated UV2 layouts.
	for i in range(0,positions.size(),6):
		var shortest:=0.01
		for j in 6:
			var v:=uv[i+j].y
			if not is_finite(v) or absf(v-[0.002,0.5,0.998][j/2])>0.0009: return false
			if not positions[i+j].is_finite(): return false
			if j>=2:
				shortest=minf(shortest,positions[i+j].distance_to(positions[i+j-2]))
		var scale:=shortest/0.01
		if scale<=0.0 or not is_finite(scale): return false
		if has_lengths:
			for j in 6:
				var attr:=uv2[i+j]
				if not attr.is_finite() or absf(attr.y)>.001 or attr.x<0.0 or attr.x>1.0 or absf(attr.x-scale)>.003:
					return false
		minimum=minf(minimum,scale)
	_profile=profile
	_mesh=m
	_material=ShaderMaterial.new()
	_material.resource_name="Veyr portrait fibre response"
	_material.shader=FIBRE_SHADER
	_material.set_shader_parameter("fibre_atlas",src.albedo_texture)
	_material.set_shader_parameter("alpha_cutoff",src.alpha_scissor_threshold)
	_material.set_shader_parameter("dry_roughness",src.roughness)
	_material.set_shader_parameter("response",Vector4(profile.absorbency,profile.water_film,profile.frost_affinity,profile.char_affinity))
	_material.set_shader_parameter("per_card_scale",has_lengths)
	_material.set_shader_parameter("fallback_scale",minimum)
	_material.set_shader_parameter("wind_offset_world",Vector3.ZERO)
	_material.set_shader_parameter("veyr_weather",Vector4.ZERO)
	_material.set_shader_parameter("dirt",0.0)
	_original_margin=m.extra_cull_margin
	m.extra_cull_margin=_original_margin+MAX_BEND_M
	m.set_surface_override_material(0,_material)
	_bound=true
	_has_cards=true
	return true

func _active() -> bool:
	return _bound and (not _has_cards or (is_instance_valid(_mesh) and _mesh.get_surface_override_material(0)==_material))

func set_state(weather: Vector4, wear: Vector2) -> bool:
	if not _active() or not weather.is_finite() or not wear.is_finite(): return false
	if not _has_cards: return true
	var w:=weather.clamp(Vector4.ZERO,Vector4.ONE)
	var v:=wear.clamp(Vector2.ZERO,Vector2.ONE)
	if w!=_weather: _material.set_shader_parameter("veyr_weather",w)
	if v.x!=_wear.x: _material.set_shader_parameter("dirt",v.x)
	_weather=w
	_wear=v
	return true

## Keep the shared weather convention. Corrosion does not apply to fibres.
func set_kemi_flags(flags: int, snow: float, char_amount: float, dirt: float, corrosion: float) -> bool:
	return set_state(Vector4(float(bool(flags&WET)),float(bool(flags&FROZEN)),snow,char_amount),Vector2(dirt,corrosion))

## Relative velocity in m/s including any carrier. Frozen fibres hold their last
## world-space displacement. reset_motion() clears that state on seeks/teleports.
func step(delta: float, air_world: Vector3, actor_velocity: Vector3) -> bool:
	if not _active() or not is_finite(delta) or delta<0.0 or delta>0.25: return false
	var flow:=air_world-actor_velocity
	if not flow.is_finite() or not is_finite(flow.length_squared()): return false
	if not _has_cards or _weather.y>=1.0 or delta==0.0: return true
	var water:=_weather.x*float(_profile.absorbency)
	var limit:=MAX_BEND_M*float(_profile.flexibility)*(1.0-0.5*water)
	var target:=flow.normalized()*limit*tanh(flow.length()/4.0)
	var rate:=lerpf(19.0,7.0,float(_profile.damping))*(1.0-_weather.y)/(1.0+water)
	var next:=_bend.lerp(target,1.0-exp(-rate*delta)).limit_length(MAX_BEND_M)
	if next.length_squared()<1e-16: next=Vector3.ZERO
	if next!=_bend: _material.set_shader_parameter("wind_offset_world",next)
	_bend=next
	return true

func reset_motion() -> void:
	_bend=Vector3.ZERO
	if _active() and _has_cards: _material.set_shader_parameter("wind_offset_world",_bend)

func unbind() -> void:
	if _has_cards and is_instance_valid(_mesh):
		if _mesh.get_surface_override_material(0)==_material: _mesh.set_surface_override_material(0,null)
		if is_equal_approx(_mesh.extra_cull_margin,_original_margin+MAX_BEND_M): _mesh.extra_cull_margin=_original_margin
	_mesh=null
	_material=null
	_profile={}
	_weather=Vector4.ZERO
	_wear=Vector2.ZERO
	_bend=Vector3.ZERO
	_bound=false
	_has_cards=false
