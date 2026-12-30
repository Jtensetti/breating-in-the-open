extends SceneTree
const Library = preload("../library.gd")
const Masks = preload("palette_masks.gd")
const Batch = preload("../skin_batch.gd")
func _initialize():
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
	call_deferred("run")
func run():
	var root_dir := OS.get_cmdline_user_args()[0]
	var lib := Library.new()
	var masks := Masks.new()
	var uniforms := Masks.MASK_SHADER.get_shader_uniform_list().map(func(p): return p.name)
	for name in ["main_map","accent_map","dye_a","dye_b","main_surface","accent_surface","main_reaction","accent_reaction","repeats_corrosion","has_third","dye_c","dye_d","third_map","third_surface","third_reaction","third_repeats_corrosion"]:
		assert(name in uniforms)
	var batch := Batch.new()
	var replaced := 0
	var failed := 0
	var batched := 0
	var three_layer_slots:=0
	for code in masks.plates:
		var path := root_dir.path_join("rigged").path_join(code+".glb")
		var doc := GLTFDocument.new()
		var state := GLTFState.new()
		assert(doc.append_from_file(path,state)==OK)
		var actor := doc.generate_scene(state)
		root.add_child(actor)
		var sha := FileAccess.get_sha256(path)
		var binding := lib.bind(actor,code,"close",sha)
		assert(not binding.is_empty())
		assert(masks.attach(lib,binding,code,"bad")==0)
		var n := masks.attach(lib,binding,code,sha)
		if n < 1:
			print("FAIL ",code)
			failed += 1
		else:
			replaced += n
			var planned: Dictionary = binding._palette_masks
			for mi in planned:
				var spec: Dictionary=masks.plates[code].slots[String(mi.name)]
				if spec.has("third"):
					assert((code=="V106" and String(mi.name)=="Joined legs and scaled ankles") or (code=="V116" and String(mi.name).begins_with("Right lamellar row ")) or (code in ["321","541","941","V303"] and String(mi.name)=="Portrait"))
					assert(planned[mi][1].get_shader_parameter("has_third")==true)
					assert(spec.third_triangles>0)
					var wrong: Dictionary=spec.duplicate(true)
					wrong.third_triangles+=1
					assert(not masks.valid_mask(mi,wrong))
					three_layer_slots+=1
				else: assert(planned[mi][1].get_shader_parameter("has_third")==false)
			assert(lib.set_state(binding,Vector4.ONE,Vector2.ONE))
			var result := batch.attach(actor,binding)
			if not result.is_empty():
				for mi in planned:
					assert(mi.visible and mi in binding.meshes and mi.get_surface_override_material(0)==planned[mi][1])
				assert(not masks.detach(binding))
				assert(batch.detach(binding))
				batched += 1
			assert(masks.detach(binding))
			for mi in planned:
				assert(mi.get_surface_override_material(0)==planned[mi][0])
		actor.free()
	print("MASK_RESULT ",replaced," slots, ",failed," failed, ",batched," batched actors, ",three_layer_slots," three-profile slots")
	quit(1 if failed>0 or replaced!=68 or batched!=42 or three_layer_slots!=8 else 0)
