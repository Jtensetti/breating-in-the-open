extends SceneTree
## Verifies imported arrays, clip playback, reversible fallback and weather isolation.
const Library = preload("../library.gd")
const Batcher = preload("../skin_batch.gd")
var library := Library.new()
var batcher := Batcher.new()
var checks := 0
var failures := 0
var clips := 0
var positions := 0
var normals := 0.0
var tangents := 0.0
var deformation := 0.0
var merged_vertices := 0
var merged_indices := 0
var before := 0
var after := 0
var special := 0
var preserved := 0
var optimized := 0
var records: Dictionary = {}
var plate := ""
func check(ok: bool, label: String) -> bool:
	checks += 1
	if not ok:
		failures += 1
		printerr("FAIL ",plate," ",label)
	return ok

func _initialize():
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
	call_deferred("run")

func visible_inventory(actor: Node) -> Dictionary:
	var surfaces := 0
	var vertices := 0
	var indices := 0
	for mi in actor.find_children("*","MeshInstance3D",true,false):
		if not mi.visible:
			continue
		surfaces += mi.mesh.get_surface_count()
		for i in mi.mesh.get_surface_count():
			vertices += mi.mesh.surface_get_array_len(i)
			indices += mi.mesh.surface_get_array_index_len(i)
	return {"surfaces":surfaces,"vertices":vertices,"indices":indices}

func verify_ranges(batch: Dictionary) -> Array:
	var mapped := {}
	var sources := {}
	for mi: MeshInstance3D in batch.selected:
		check(not mi.visible and mi.skin==batch.mesh.skin and mi.get_parent()==batch.mesh.get_parent(), "original visibility/skin/rig")
		sources[mi.name] = mi
	var merged := []
	var cursors := []
	for i in batch.mesh.mesh.get_surface_count():
		merged.append(batch.mesh.mesh.surface_get_arrays(i))
		cursors.append(Vector2i.ZERO)
	var samples := []
	for row in batch.ranges:
		var src: MeshInstance3D = sources[row[0]]
		var slot: int = row[1]
		var dest: int = row[2]
		var start: int = row[3]
		var first: int = row[4]
		var orig := src.mesh.surface_get_arrays(slot)
		var packed: Array = merged[dest]
		var n: int = orig[Mesh.ARRAY_VERTEX].size()
		var count: int = orig[Mesh.ARRAY_INDEX].size()
		var key := [src.name, slot]
		check(not mapped.has(key), "source already visited")
		mapped[key] = true
		check(cursors[dest] == Vector2i(start,first),"surface range discontinuity")
		cursors[dest] += Vector2i(n,count)
		check(batch.mesh.get_active_material(dest)==src.get_active_material(slot),"material identity")
		for c in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_COLOR,Mesh.ARRAY_TEX_UV,Mesh.ARRAY_BONES,Mesh.ARRAY_WEIGHTS]:
			var width := 4 if c in [Mesh.ARRAY_BONES,Mesh.ARRAY_WEIGHTS] else 1
			check(orig[c]==packed[c].slice(start*width,(start+n)*width),"changed data channel %d" % c)
		var old_indices: PackedInt32Array = orig[Mesh.ARRAY_INDEX]
		var new_indices: PackedInt32Array = packed[Mesh.ARRAY_INDEX]
		var aligned := true
		for i in count:
			if new_indices[first+i] != old_indices[i]+start:
				aligned=false
				break
		check(aligned,"changed indices or triangle winding")
		var n0: PackedVector3Array = orig[Mesh.ARRAY_NORMAL]
		var n1: PackedVector3Array = packed[Mesh.ARRAY_NORMAL]
		var t0: PackedFloat32Array = orig[Mesh.ARRAY_TANGENT]
		var t1: PackedFloat32Array = packed[Mesh.ARRAY_TANGENT]
		for v in n:
			normals=maxf(normals,n0[v].distance_to(n1[start+v]))
		for v in n*4:
			tangents=maxf(tangents,absf(t0[v]-t1[start*4+v]))
		merged_vertices += n
		merged_indices += count
		# One point per slot, evaluated against the Skin under each of five clips.
		samples.append([orig,packed,n/2,start+n/2])
	check(mapped.size()==batch.before,"source coverage")
	for i in merged.size():
		check(cursors[i]==Vector2i(merged[i][Mesh.ARRAY_VERTEX].size(),merged[i][Mesh.ARRAY_INDEX].size()),"merged coverage")
	return samples

func skin_point(data: Array, v: int, palette: Array[Transform3D]) -> Vector3:
	var p: Vector3 = data[Mesh.ARRAY_VERTEX][v]
	var out := Vector3.ZERO
	for j in 4:
		var i:=v*4+j
		var w: float=data[Mesh.ARRAY_WEIGHTS][i]
		if w>0.0:
			out += (palette[data[Mesh.ARRAY_BONES][i]]*p)*w
	return out

func clips_test(actor: Node, receiver: MeshInstance3D, samples: Array) -> void:
	var player := actor.find_children("*","AnimationPlayer",true,false)[0] as AnimationPlayer
	var rig := receiver.get_parent() as Skeleton3D
	var skin: Skin = receiver.skin
	check(player.get_animation_list().size()==5, "clip roster")
	for anim in player.get_animation_list():
		player.play(anim)
		player.advance(player.get_animation(anim).length*0.41)
		check(player.current_animation==anim and player.current_animation_position>0.0,"clip did not advance")
		clips += 1
		var palette: Array[Transform3D] = []
		for i in skin.get_bind_count():
			var bone := rig.find_bone(skin.get_bind_name(i)) if not skin.get_bind_name(i).is_empty() else skin.get_bind_bone(i)
			if not check(bone>=0 and bone<rig.get_bone_count(),"invalid skin bone"):
				return
			palette.append(rig.get_bone_global_pose(bone)*skin.get_bind_pose(i))
		for p in samples:
			var a := skin_point(p[0],p[2],palette)
			var b := skin_point(p[1],p[3],palette)
			deformation=maxf(deformation,a.distance_to(b))
			positions+=1

func exercise(actor: Node, sha: String) -> void:
	var binding := library.bind(actor,plate,"close",sha)
	if not check(not binding.is_empty(),library.last_error):
		return
	var initial := visible_inventory(actor)
	before+=initial.surfaces
	special+=binding.preserved
	var untouched: Array = []
	for mi in actor.find_children("*","MeshInstance3D",true,false):
		for slot in mi.mesh.get_surface_count():
			if mi.get_surface_override_material(slot)==null or mi.mesh.get_blend_shape_count()>0:
				untouched.append([mi,slot,mi.get_active_material(slot)])
	library.set_state(binding,Vector4(1,0,1,0),Vector2.ONE)
	var batch := batcher.attach(actor,binding)
	var final := visible_inventory(actor)
	after+=final.surfaces
	check(final.vertices==initial.vertices and final.indices==initial.indices,"vertex/index count drift")
	records[plate]=[initial.surfaces,final.surfaces]
	for item in untouched:
		check(item[0].visible and item[0].get_active_material(item[1])==item[2],"special surface changed")
		preserved+=1
	if batch.is_empty():
		check(plate=="V108" and initial.surfaces==1 and final==initial, "unexpected fallback "+batcher.last_error)
		var original := actor.find_children("*","MeshInstance3D",true,false)[0] as MeshInstance3D
		clips_test(actor, original, [])
		return
	optimized+=1
	check(final.surfaces<initial.surfaces and initial.surfaces-final.surfaces==batch.before-batch.after,"invalid reduction")
	check(batch.mesh.get_instance_shader_parameter("veyr_weather")==binding.weather,"weather lost")
	check(batcher.attach(actor,binding).is_empty(),"double attachment")
	var samples := verify_ranges(batch)
	clips_test(actor,batch.mesh,samples)
	check(library.set_kemi_flags(binding,4,0,0,0,0),"weather write")
	check(batch.mesh.get_instance_shader_parameter("veyr_weather")==Vector4(0,1,0,0),"weather update")
	var hold: ArrayMesh = batch.mesh.mesh
	check(batcher.detach(binding),"detach")
	check(visible_inventory(actor)==initial,"restore inventory")
	for mi in binding.meshes:
		check(mi.get_instance_shader_parameter("veyr_weather")==Vector4(0,1,0,0),"weather restore")
	if plate=="111":
		var second:=batcher.attach(actor,binding)
		check(second.cache_hit and hold==second.mesh.mesh,"cache reuse")
		check(batcher.detach(binding),"detach cached batch")
		var excluded: MeshInstance3D=binding.meshes[0]
		excluded.position.x=0.1
		var third:=batcher.attach(actor,binding)
		check(not third.is_empty() and not excluded in third.selected and excluded.visible,"moved mesh fallback")
		check(batcher.detach(binding),"detach partial")
		var clip:=actor.find_children("*","AnimationPlayer",true,false)[0] as AnimationPlayer
		var values:=clip.get_animation(clip.get_animation_list()[0])
		var track:=values.add_track(Animation.TYPE_VALUE)
		values.track_set_path(track,NodePath("UnsafeMesh:visible"))
		check(batcher.attach(actor,binding).is_empty() and visible_inventory(actor)==initial,"mesh animation rejection")
		values.remove_track(track)

func shared_instances(actor: Node, sha: String) -> void:
	var a:=actor.duplicate()
	var b:=actor.duplicate()
	root.add_child(a)
	root.add_child(b)
	var one:=library.bind(a,"111","close",sha)
	var two:=library.bind(b,"111","close",sha)
	if not check(not one.is_empty() and not two.is_empty(),"duplicate actors bind"):
		a.free()
		b.free()
		return
	var ra:=batcher.attach(a,one)
	var rb:=batcher.attach(b,two)
	if not check(not ra.is_empty() and not rb.is_empty(),"duplicate actor batch"):
		a.free()
		b.free()
		return
	check(ra.mesh.mesh==rb.mesh.mesh and rb.cache_hit,"mesh geometry shared")
	check(ra.mesh.get_parent()!=rb.mesh.get_parent(),"skeleton state distinct")
	check(library.set_state(one,Vector4.ONE,Vector2.ONE) and library.set_state(two,Vector4.ZERO,Vector2.ZERO),"two-state write")
	check(ra.mesh.get_instance_shader_parameter("veyr_weather")==Vector4.ONE and rb.mesh.get_instance_shader_parameter("veyr_weather")==Vector4.ZERO,"independent actor weather")
	check(ra.mesh.get_instance_shader_parameter("veyr_wear")==Vector2.ONE and rb.mesh.get_instance_shader_parameter("veyr_wear")==Vector2.ZERO,"independent actor wear")
	check(batcher.detach(one) and rb.mesh.visible and rb.mesh.get_instance_shader_parameter("veyr_weather")==Vector4.ZERO,"detach isolation")
	a.free()
	b.free()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.is_empty():
		quit(2)
		return
	var directory:=args[0]
	for name in DirAccess.get_files_at(directory):
		if not name.ends_with(".glb"):
			continue
		plate=name.get_basename()
		if args.size()>1 and not plate in args.slice(1):
			continue
		var doc:=GLTFDocument.new()
		var state:=GLTFState.new()
		var file:=directory.path_join(name)
		if not check(doc.append_from_file(file,state)==OK,"import"):
			continue
		var actor:=doc.generate_scene(state)
		root.add_child(actor)
		var sha:=FileAccess.get_sha256(file)
		if plate=="111":
			shared_instances(actor,sha)
		exercise(actor,sha)
		actor.free()
	check(records.size()==(213 if args.size()==1 else args.size()-1), "model count")
	check(clips==records.size()*5 and (positions>0 or optimized==0) and deformation<0.000001, "deformation")
	check(normals<0.0002 and tangents<0.0002,"direction quantization")
	print("BATCH_AUDIT ",JSON.stringify({"headless":true,"godot":Engine.get_version_info().string,"models":records.size(),"optimized":optimized,"authored_special_surfaces":special,"protected_surfaces":preserved,"visible_surfaces_before":before,"visible_surfaces_after":after,"merged_vertices":merged_vertices,"merged_indices":merged_indices,"clips_sampled":clips,"sampled_skin_points":positions,"max_position_error_m":deformation,"max_normal_vector_error":normals,"max_tangent_component_error":tangents,"checks":checks,"failures":failures,"by_plate_before_after":records}))
	quit(1 if failures>0 else 0)
