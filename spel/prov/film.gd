extends Node
## Records what the player sees while any pilot plays. Add film=<folder> to the
## pilot. Each picture is named by its time in milliseconds, so tools/film.swift
## keeps the true pace. fps=<n> changes the default of 20.
var folder := ""
var gap := 50
var _next := 0
var _jobs: Array[int] = []

func _ready() -> void:
	process_priority = 1000   # after a pilot that has paused drawing
	DirAccess.make_dir_recursive_absolute(folder)
	RenderingServer.frame_post_draw.connect(_frame)

func _process(_dt: float) -> void:
	RenderingServer.render_loop_enabled = true

func _frame() -> void:
	var now := Time.get_ticks_msec()
	if now < _next: return
	_next = maxi(_next + gap, now)
	var picture := get_viewport().get_texture().get_image()
	if picture == null or picture.is_empty(): return
	var path := folder.path_join("%08d.jpg" % now)
	_jobs = _jobs.filter(func(j): return not WorkerThreadPool.is_task_completed(j) or WorkerThreadPool.wait_for_task_completion(j) != OK)
	_jobs.append(WorkerThreadPool.add_task(func():
		picture.resize(960, 540, Image.INTERPOLATE_BILINEAR)
		picture.save_jpg(path, 0.85)))

func _exit_tree() -> void:
	for j in _jobs: WorkerThreadPool.wait_for_task_completion(j)
