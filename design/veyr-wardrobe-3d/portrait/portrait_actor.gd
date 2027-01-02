extends RefCounted
## One optional overlay per authenticated portrait. Keep the material library shared.
const Fibres = preload("portrait_fibres.gd")
var fibres := Fibres.new()
var surfaces: Dictionary = {}
var _lib: RefCounted
var _ops: Array[Dictionary] = []
var last_error := ""

func bind(actor: Node, record: Dictionary, digest: String, library: RefCounted) -> bool:
	if not surfaces.is_empty() or not is_instance_valid(actor) or not is_instance_valid(library):
		return false
	if digest.length()!=64 or digest!=record.get("sha256"):
		return false
	var entry: Dictionary = library.roster(String(record.code),"close")
	if entry.is_empty() or entry.sha256!=record.get("source_sha256") or entry.people!=record.get("people"):
		return false
	var planned: Array[Dictionary] = []
	var affected: Array[MeshInstance3D] = []
	var seen: Dictionary = {}
	var preserved:=0
	for raw in actor.find_children("*","MeshInstance3D",true,false):
		var mi:=raw as MeshInstance3D
		var label:=String(mi.name)
		if label=="Portrait fibres": continue
		var rows: Array=entry.meshes.get(label,[])
		if rows.is_empty() or seen.has(label) or mi.mesh==null or rows.size()!=mi.mesh.get_surface_count() or mi.material_override!=null:
			last_error="mesh identity "+label
			return false
		seen[label]=true
		var changed:=false
		for i in rows.size():
			var row:Array=rows[i]
			var src:=mi.mesh.surface_get_material(i) as StandardMaterial3D
			if not src or mi.get_surface_override_material(i)!=null: return false
			# Preserve specialty shaders and untouched morph surfaces exactly as imported.
			if src.resource_name==row[0]:
				preserved+=1
				continue
			var key:="Portrait %s %d" % [row[1],int(row[2])]
			if src.resource_name!=key or row[3]=="preserve-authored" or not src.vertex_color_use_as_albedo or src.albedo_texture!=null or src.transparency!=BaseMaterial3D.TRANSPARENCY_DISABLED:
				last_error="surface "+label+"/"+src.resource_name+" expected "+key
				return false
			if int(row[2])>0:
				var arrays:=mi.mesh.surface_get_arrays(i)
				if arrays[Mesh.ARRAY_TANGENT]==null or arrays[Mesh.ARRAY_TEX_UV]==null:
					last_error="missing tangent/uv "+label
					return false
			var mat:ShaderMaterial=library._material(String(row[1]),int(row[2]),0)
			if not mat: return false
			planned.append({"mesh":mi,"slot":i,"mat":mat})
			changed=true
		if changed: affected.append(mi)
	if seen.size()!=entry.meshes.size() or not fibres.bind(actor,record,digest,library): return false
	for op in planned: op.mesh.set_surface_override_material(op.slot,op.mat)
	_lib=library
	_ops=planned
	surfaces={"meshes":affected,"preserved":preserved,"replaced":planned.size(),
		"weather":Vector4(-1,-1,-1,-1),"wear":Vector2(-1,-1)}
	return set_state(Vector4.ZERO,Vector2.ZERO)

func set_state(weather:Vector4,wear:Vector2)->bool:
	if surfaces.is_empty() or not fibres._active() or not _lib.set_state(surfaces,weather,wear):
		return false
	return fibres.set_state(surfaces.weather,surfaces.wear)

func set_kemi_flags(flags:int,snow:float,char_amount:float,dirt:float,corrosion:float)->bool:
	return set_state(Vector4(float(bool(flags&2)),float(bool(flags&4)),snow,char_amount),Vector2(dirt,corrosion))

func unbind()->void:
	fibres.unbind()
	for op in _ops:
		if is_instance_valid(op.mesh) and op.mesh.get_surface_override_material(op.slot)==op.mat:
			op.mesh.set_surface_override_material(op.slot,null)
	for node in surfaces.get("meshes",[]):
		if is_instance_valid(node):
			node.set_instance_shader_parameter("veyr_weather",null)
			node.set_instance_shader_parameter("veyr_wear",null)
	_ops.clear()
	surfaces={}
	_lib=null
