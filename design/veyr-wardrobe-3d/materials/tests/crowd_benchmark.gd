extends SceneTree
## Matched cohort comparison. Headless results measure only the timed CPU region.
const Library = preload("../library.gd")
const Batcher = preload("../skin_batch.gd")
const SIZES := [30, 100, 213]
const WARMUP := 30
const SAMPLES := 90
const STEP := 1.0 / 60.0
const LOOPS := ["idle-loop", "walk-loop", "run-loop"]
const MAX_RSS_KIB := 2700000
var library := Library.new()
var batcher := Batcher.new()
var crowd: Array[Dictionary] = []
var stage: Node3D
var camera: Camera3D
var rendered := false
var results: Array = []
var source_path := ""
var problem := ""

func _initialize() -> void:
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
	call_deferred("_run")

func _fail(reason: String) -> void:
	printerr("CROWD_FAILURE ",reason)
	quit(1)

func _memory() -> Dictionary:
	var values := {}
	if OS.get_name()=="Linux":
		var file := FileAccess.open("/proc/self/status",FileAccess.READ)
		if file:
			for i in 48:
				var line:=file.get_line()
				if line.begins_with("VmRSS:") or line.begins_with("VmHWM:"):
					values["reported_vm_hwm_kib" if line.begins_with("VmHWM:") else "process_rss_kib"]=line.split(":",true,1)[1].strip_edges().to_int()
	if rendered:
		var counters:= {"render_video_bytes":Performance.RENDER_VIDEO_MEM_USED, "texture_bytes":Performance.RENDER_TEXTURE_MEM_USED, "buffer_bytes":Performance.RENDER_BUFFER_MEM_USED}
		for metric in counters:
			var value:=int(Performance.get_monitor(counters[metric]))
			if value>0:
				values[metric]=value
	return values

func _setup() -> void:
	stage=Node3D.new()
	root.add_child(stage)
	if not rendered:
		return
	root.size=Vector2i(1280,720)
	root.world_3d=World3D.new()
	camera=Camera3D.new()
	stage.add_child(camera)
	camera.current=true
	camera.projection=Camera3D.PROJECTION_ORTHOGONAL
	camera.keep_aspect=Camera3D.KEEP_HEIGHT
	var env:=WorldEnvironment.new()
	env.environment=Environment.new()
	env.environment.background_mode=Environment.BG_COLOR
	env.environment.background_color=Color("#354452")
	env.environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color=Color("#cad8ee")
	env.environment.ambient_light_energy=0.7
	stage.add_child(env)
	var light:=DirectionalLight3D.new()
	light.rotation_degrees=Vector3(-35,-28,0)
	light.light_energy=1.5
	light.shadow_enabled=true
	stage.add_child(light)

func _load_actor(file: String) -> bool:
	var path:=source_path.path_join(file)
	var doc:=GLTFDocument.new()
	var state:=GLTFState.new()
	if doc.append_from_file(path,state)!=OK:
		problem="Import " + file
		return false
	var actor:=doc.generate_scene(state) as Node3D
	if actor==null:
		problem="Scene " + file
		return false
	stage.add_child(actor)
	var plate:=file.get_basename()
	var binding:=library.bind(actor,plate,"close",FileAccess.get_sha256(path))
	if binding.is_empty():
		problem=plate+" "+library.last_error
		return false
	if not library.set_state(binding,Vector4(float(crowd.size()%2),0,0,0),Vector2.ZERO):
		problem="Weather " + file
		return false
	var players:=actor.find_children("*","AnimationPlayer",true,false)
	var rigs:=actor.find_children("*","Skeleton3D",true,false)
	if players.size()!=1 or rigs.size()!=1:
		problem="Unexpected actor graph "+file
		return false
	var player:=players[0] as AnimationPlayer
	var rig:=rigs[0] as Skeleton3D
	var clip:String=LOOPS[crowd.size()%LOOPS.size()]
	if not player.has_animation(clip):
		problem="Missing loop "+file
		return false
	player.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	player.get_animation(clip).loop_mode=Animation.LOOP_LINEAR
	player.play(clip)
	crowd.append({"plate":plate,"actor":actor,"binding":binding,"player":player,"rig":rig,
		"phase":fmod(float(crowd.size())*0.61803398875,1.0)*player.get_animation(clip).length})
	return true

func _arrange() -> void:
	var cols:=ceili(sqrt(float(crowd.size())*1.78))
	var rows:=ceili(float(crowd.size())/cols)
	for i in crowd.size():
		var actor:Node3D=crowd[i].actor
		actor.position=Vector3(((i%cols)-(cols-1)*0.5)*2.65,0,((i/cols)-(rows-1)*0.5)*3.65)
	if rendered:
		camera.position=Vector3(0,51,50)
		camera.look_at(Vector3(0,1,0))
		camera.size=maxf(rows*2.7+3.0,cols*2.65*9.0/16.0+2.0)

func _switch(merge: bool) -> int:
	var count:=0
	for entry in crowd:
		var binding:Dictionary=entry.binding
		if merge:
			if not binding.has("_veyr_batch"):
				var added:=batcher.attach(entry.actor,binding)
				if added.is_empty() and entry.plate!="V108":
					problem=entry.plate+" "+batcher.last_error
					return -1
			if binding.has("_veyr_batch"):
				count+=1
		elif binding.has("_veyr_batch") and not batcher.detach(binding):
			problem="Detach "+str(entry.plate)
			return -1
		var player:AnimationPlayer=entry.player
		player.seek(entry.phase,true)
	return count

## Run outside the timed interval. Catch paused players and empty motion tracks.
func _motion_check() -> bool:
	for entry in crowd:
		var player:AnimationPlayer=entry.player
		var rig:Skeleton3D=entry.rig
		var pose:Array[Transform3D]=[]
		for bone in rig.get_bone_count():
			pose.append(rig.get_bone_pose(bone))
		player.advance(11.0*STEP)
		rig.force_update_all_bone_transforms()
		var moved:=false
		for bone in rig.get_bone_count():
			if not rig.get_bone_pose(bone).is_equal_approx(pose[bone]):
				moved=true
				break
		if not moved:
			problem="No animated local pose change "+str(entry.plate)
			return false
		player.seek(entry.phase,true)
	return true

func _inventory() -> Dictionary:
	var surfaces:=0
	var meshes:=0
	var triangles:=0
	for mi in stage.find_children("*","MeshInstance3D",true,false):
		if not mi.visible:
			continue
		meshes+=1
		surfaces+=mi.mesh.get_surface_count()
		for i in mi.mesh.get_surface_count():
			triangles+=mi.mesh.surface_get_array_index_len(i)/3
	return {"visible_surfaces":surfaces,"visible_meshes":meshes,"triangles":triangles}

func _tick() -> void:
	for entry in crowd:
		var player:AnimationPlayer=entry.player
		var rig:Skeleton3D=entry.rig
		player.advance(STEP)
		rig.force_update_all_bone_transforms()

func _percentiles(values: Array) -> Dictionary:
	var ordered:=values.duplicate()
	ordered.sort()
	return {"samples":ordered.size(),"p50":ordered[ceili(ordered.size()*0.5)-1],"p95":ordered[ceili(ordered.size()*0.95)-1],"max":ordered[-1]}

func _benchmark(size: int) -> bool:
	_arrange()
	var data:={"original":{"cpu":[],"frames":[],"draws":[]},"merged":{"cpu":[],"frames":[],"draws":[]}}
	var order:=[false,true,true,false]
	var triangles:=-1
	for merge in order:
		var mode:="merged" if merge else "original"
		var summary:Dictionary=data[mode]
		var count:=_switch(merge)
		if count<0 or not _motion_check():
			return false
		summary["merged_actors"]=count
		summary["inventory"]=_inventory()
		if triangles<0:
			triangles=summary.inventory.triangles
		if summary.inventory.triangles!=triangles:
			problem="Triangle count changed"
			return false
		for i in WARMUP+SAMPLES:
			var start:=Time.get_ticks_usec()
			_tick()
			var elapsed:=Time.get_ticks_usec()-start
			if rendered:
				await RenderingServer.frame_post_draw
			await process_frame
			if i>=WARMUP:
				summary.cpu.append(elapsed/1000.0)
				if rendered:
					summary.frames.append((Time.get_ticks_usec()-start)/1000.0)
					summary.draws.append(int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)))
		summary["memory"]=_memory()
		if summary.memory.get("process_rss_kib",0)>MAX_RSS_KIB:
			problem="Host memory ceiling"
			return false
	for mode in ["original","merged"]:
		var summary:Dictionary=data[mode]
		var row:={"actors":size,"mode":mode,"manual_animation_cpu_wall_ms":_percentiles(summary.cpu),
			"inventory":summary.inventory,"merged_actors":summary.merged_actors,"motion_checked":size,"memory":summary.memory}
		if rendered:
			if summary.draws.max()<=0:
				problem="No renderer draw telemetry"
				return false
			row["frame_interval_ms"]=_percentiles(summary.frames)
			row["renderer_draw_calls"]=_percentiles(summary.draws)
		print("CROWD_CASE ", JSON.stringify(row))
		results.append(row)
	return true

func _run() -> void:
	var args:=OS.get_cmdline_user_args()
	if args.size()!=2 or args[1] not in ["--cpu","--render"]:
		_fail("Expected rigged directory and --cpu or --render")
		return
	source_path=args[0]
	rendered=args[1]=="--render"
	if rendered and (DisplayServer.get_name()=="headless" or RenderingServer.get_video_adapter_name().is_empty()):
		_fail("A live graphics display and adapter are required for --render")
		return
	if not rendered and DisplayServer.get_name()!="headless":
		_fail("Launch --cpu with godot --headless")
		return
	var files:=DirAccess.get_files_at(source_path)
	var roster:=PackedStringArray()
	for f in files:
		if f.ends_with(".glb"):
			roster.append(f)
	if roster.size()!=213:
		_fail("Expected 213 GLBs")
		return
	roster.sort()
	_setup()
	var order:=PackedStringArray()
	for size in SIZES:
		while crowd.size()<size:
			# 73 is coprime to 213. Deterministic coverage spanning the full catalog.
			var name:=roster[(crowd.size()*73)%roster.size()]
			if not _load_actor(name):
				_fail(problem)
				return
			order.append(name.get_basename())
			if crowd.size()%10==0 and _memory().get("process_rss_kib",0)>MAX_RSS_KIB:
				_fail("Host memory ceiling during import")
				return
		if not await _benchmark(size):
			_fail(problem)
			return
	var report:={"godot":Engine.get_version_info().string,"mode":args[1],"display":DisplayServer.get_name(),
		"step_s":STEP,"warmup_per_block":WARMUP,"samples_per_block":SAMPLES,"order":["original","merged","merged","original"],
		"clip_cycle":LOOPS,"cohort_order":order,"cases":results,"process_memory":_memory(),
		"cpu_scope":"Wall time of manual animation advance and forced skeleton pose evaluation. Import, rendering and batching excluded."}
	if rendered:
		report["renderer"]={"adapter":RenderingServer.get_video_adapter_name(),"method":RenderingServer.get_current_rendering_method(),
			"driver":RenderingServer.get_current_rendering_driver_name(),"viewport":str(root.size),"vsync":DisplayServer.window_get_vsync_mode()}
	print("CROWD_RESULT ",JSON.stringify(report))
	quit()
