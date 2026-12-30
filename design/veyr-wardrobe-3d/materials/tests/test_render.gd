extends SceneTree
## GPU/real renderer acceptance harness. Refuses the dummy backend.
## Usage: godot --script .../test_render.gd -- /path/to/wardrobe-3d /output/dir
const Library = preload("../library.gd")
var library := Library.new()
func _initialize():
	call_deferred("run")
func wait_draw() -> void:
	for i in 4:
		await process_frame
		await RenderingServer.frame_post_draw
func scene(path: String) -> Node3D:
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if doc.append_from_file(path,state) != OK: return null
	return doc.generate_scene(state) as Node3D
func diff(a: Image,b: Image,left: bool) -> float:
	var total := 0.0
	var count := 0
	var half := a.get_width()/2
	for x in range(0 if left else half, half if left else a.get_width(),2):
		for y in range(0,a.get_height(),2):
			var ca := a.get_pixel(x,y)
			var cb := b.get_pixel(x,y)
			total += absf(ca.r-cb.r)+absf(ca.g-cb.g)+absf(ca.b-cb.b)
			count += 3
	return total/maxi(count,1)
func run():
	var args := OS.get_cmdline_user_args()
	if args.size()!=2 or DisplayServer.get_name()=="headless":
		printerr("GPU test requires a real rendering display and output directory")
		quit(2); return
	root.size=Vector2i(1280,720)
	root.msaa_3d=Viewport.MSAA_2X
	root.world_3d=World3D.new()
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
	var stage := Node3D.new()
	root.add_child(stage)
	var env := WorldEnvironment.new()
	env.environment=Environment.new()
	env.environment.background_mode=Environment.BG_COLOR
	env.environment.background_color=Color("#354452")
	env.environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color=Color("#cad8ee")
	env.environment.ambient_light_energy=.7
	stage.add_child(env)
	var sunlight := DirectionalLight3D.new()
	sunlight.rotation_degrees=Vector3(-35,-28,0)
	sunlight.light_color=Color("#ffe6bb")
	sunlight.light_energy=1.5
	stage.add_child(sunlight)
	var file := args[0].path_join("rigged/711.glb")
	var a := scene(file)
	var b := scene(file)
	if a==null or b==null: quit(1);return
	stage.add_child(a);stage.add_child(b)
	a.position.x=-.8;b.position.x=.8
	var sha := FileAccess.get_sha256(file)
	var ra := library.bind(a,"711","close",sha)
	var rb := library.bind(b,"711","close",sha)
	if ra.is_empty() or rb.is_empty(): printerr(library.last_error);quit(1);return
	library.set_state(ra,Vector4.ZERO,Vector2.ZERO)
	library.set_state(rb,Vector4.ZERO,Vector2.ZERO)
	var camera:=Camera3D.new()
	stage.add_child(camera)
	camera.position=Vector3(0,1.1,4.0)
	camera.look_at(Vector3(0,1.0,0))
	camera.current=true
	await wait_draw()
	var dry := root.get_texture().get_image()
	if dry==null or dry.is_empty():quit(1);return
	var out:=args[1]
	DirAccess.make_dir_recursive_absolute(out)
	dry.save_png(out.path_join("dry-dry.png"))
	library.set_state(ra,Vector4(1,.8,.6,.0),Vector2(.6,0))
	await wait_draw()
	var wet:=root.get_texture().get_image()
	wet.save_png(out.path_join("wet-dry.png"))
	var dl:=diff(dry,wet,true);var dr:=diff(dry,wet,false)
	var ok:=dl>.001 and dr<maxf(.001,dl*.05)
	print("RENDER material isolation left=",dl," right=",dr," pass=",ok)
	quit(0 if ok else 1)
