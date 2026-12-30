extends SceneTree
## Actual GLB imports and CPU/material state only. The dummy backend cannot verify pixels.
const Fibres=preload("portrait_fibres.gd")
const Overlay=preload("portrait_actor.gd")
var replaced:=0
var preserved:=0
var checks:=0
var failures:=0
var cards:=0
var portraits:=0
var with_lengths:=0
var cardless:=0
var library: RefCounted

func check(ok: bool, label: String) -> bool:
	checks+=1
	if not ok:
		printerr("FAIL ",label)
		failures+=1
	return ok

func _initialize():
	await process_frame
	var args:=OS.get_cmdline_user_args()
	if args.size()<2:
		printerr("Usage: output-directory materials-directory [plate ...]")
		quit(2)
		return
	var dir:=args[0]
	var library_script:=load(args[1].path_join("library.gd")) as Script
	if not library_script:
		quit(2)
		return
	library=library_script.new(args[1])
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
	var doc: Dictionary=JSON.parse_string(FileAccess.get_file_as_string(dir.path_join("portrait.json")))
	var seen:={}
	for record: Dictionary in doc.models:
		var code:=String(record.code)
		if args.size()>2 and not code in args.slice(2): continue
		check(not seen.has(code),"duplicate plate "+code)
		seen[code]=true
		var path:=dir.path_join(code+".glb")
		var gltf:=GLTFDocument.new()
		var state:=GLTFState.new()
		if not check(gltf.append_from_file(path,state)==OK,"load "+code): continue
		var actor:=gltf.generate_scene(state)
		if not check(actor!=null,"scene "+code): continue
		root.add_child(actor)
		exercise(actor,record,FileAccess.get_sha256(path))
		full(actor,record,FileAccess.get_sha256(path))
		actor.free()
	check(seen.size()==(213 if args.size()==2 else args.size()-2),"roster size")
	print("FIBRE_CHECK ",JSON.stringify({"checks":checks,"failures":failures,"portraits":portraits,
		"replaced":replaced,"preserved":preserved,"cardless":cardless,"cards":cards,"per_card_uv2":with_lengths,"scope":"headless import and controller state"}))
	quit(1 if failures>0 else 0)

func exercise(actor: Node, record: Dictionary, digest: String):
	var id:=String(record.code)
	var controller:=Fibres.new()
	var node:=actor.find_child("Portrait fibres",true,false) as MeshInstance3D
	var margin:=node.extra_cull_margin if node else 0.0
	check(not controller.bind(actor,record,"stale",library),"stale hash "+id)
	if not check(controller.bind(actor,record,digest,library),"bind "+id):
		return
	if not node:
		cardless+=1
		check(record.cards==0 and controller.step(0.1,Vector3.UP,Vector3.ZERO),"cardless "+id)
		controller.unbind()
		return
	portraits+=1
	cards+=int(record.cards)
	var src:=node.mesh.surface_get_material(0) as StandardMaterial3D
	var mat:=node.get_surface_override_material(0) as ShaderMaterial
	if not check(mat!=null and mat.shader==Fibres.FIBRE_SHADER,"shader "+id): return
	check(mat.get_shader_parameter("fibre_atlas")==src.albedo_texture,"same atlas")
	check(is_equal_approx(mat.get_shader_parameter("alpha_cutoff"),.42),"coverage threshold")
	var scale: float=mat.get_shader_parameter("fallback_scale")
	check(scale>0.0 and scale<=1.0,"bounded mesh fallback")
	if mat.get_shader_parameter("per_card_scale"): with_lengths+=1
	check(not Fibres.new().bind(actor,record,digest,library),"reject existing override")
	var air:=Vector3(10,4,-2)
	check(controller.step(.1,air,air) and controller._bend==Vector3.ZERO,"matching carrier")
	for i in 12: check(controller.step(.1,air,Vector3.ZERO),"dry wind")
	var dry:=controller._bend
	check(dry.length()>0.0 and dry.length()<=Fibres.MAX_BEND_M and dry.dot(air)>0.0,"dry cap")
	check(controller.set_kemi_flags(2,0.2,.3,.4,.8),"wet")
	for i in 12: check(controller.step(.1,air,Vector3.ZERO),"wet wind")
	var wet:=controller._bend
	check(wet.length()<dry.length() and wet.length()>0.0,"wet response")
	check(controller.set_kemi_flags(6,1.3,-1,0,0),"freeze")
	check(controller.step(.2,-air,Vector3.ZERO) and controller._bend==wet,"frozen reversal")
	check(mat.get_shader_parameter("veyr_weather")==Vector4(1,1,1,0),"clamped state")
	check(not controller.set_state(Vector4(0,NAN,0,0),Vector2.ZERO),"reject invalid weather")
	check(not controller.step(.1,Vector3(INF,0,0),Vector3.ZERO),"reject invalid wind")
	check(not controller.step(.3,air,Vector3.ZERO),"reject hitch")
	check(controller.set_state(Vector4.ZERO,Vector2.ZERO),"thaw")
	for i in 12: check(controller.step(.1,-air,Vector3.ZERO),"reverse wind")
	check(controller._bend.dot(air)<0.0 and controller._bend.length()<=Fibres.MAX_BEND_M,"thaw reversal")
	check(mat.get_shader_parameter("wind_offset_world")==controller._bend,"uniform upload")
	controller.reset_motion()
	check(mat.get_shader_parameter("wind_offset_world")==Vector3.ZERO,"reset")
	controller.unbind()
	check(node.get_surface_override_material(0)==null and node.mesh.surface_get_material(0)==src,"restored material")
	check(is_equal_approx(node.extra_cull_margin,margin),"restored bounds")
	check(not controller.step(.1,air,Vector3.ZERO),"inactive")

func full(actor:Node,record:Dictionary,digest:String):
	var overlay:=Overlay.new()
	var id:=String(record.code)
	var stale:=record.duplicate()
	stale.source_sha256="bad"
	check(not overlay.bind(actor,stale,digest,library),"stale parent "+id)
	check(not overlay.bind(actor,record,"bad",library),"stale portrait "+id)
	var ok:=overlay.bind(actor,record,digest,library)
	if not check(ok,"full portrait "+id+" "+overlay.last_error):return
	check(not overlay.bind(actor,record,digest,library),"duplicate "+id)
	replaced+=overlay.surfaces.replaced
	preserved+=overlay.surfaces.preserved
	check(overlay.set_kemi_flags(6,.5,.75,.22,.33),"frost "+id)
	check(overlay.surfaces.weather.x==1.0 and overlay.surfaces.weather.y==1.0,"flag decode "+id)
	check(not overlay.set_state(Vector4(NAN,0,0,0),Vector2.ZERO),"invalid state "+id)
	if record.cards>0: check(overlay.surfaces.weather==overlay.fibres._weather,"weather consistency "+id)
	overlay.unbind()
	for mi in actor.find_children("*","MeshInstance3D",true,false):
		for i in mi.mesh.get_surface_count(): check(mi.get_surface_override_material(i)==null,"restore "+id)
