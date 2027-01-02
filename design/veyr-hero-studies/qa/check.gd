extends SceneTree
# Run with absolute paths. Only reports are written. No .import or editor project is needed.
# godot --headless --path "$QA" -s check.gd -- --out "$PWD/report.json" "$PWD/V417.glb" "$PWD/Orrek.glb"
const SAMPLES := 33
const PROFILES := {
    "orrek": {"sockets": ["GripL", "GripR", "LockL", "LockR"], "clips": ["Idle", "Draw", "Pour"]},
    "v417": {"sockets": ["GripL", "GripR", "Seat", "Sole.L", "Sole.R"], "clips": ["idle-loop", "walk-loop", "run-loop", "action_V417_breeze", "greeting", "turn", "source-idle", "source-run", "source-turn", "source-walk"]}
}

func _initialize() -> void:
    GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
    _run.call_deferred()

func _run() -> void:
    var args := Array(OS.get_cmdline_user_args())
    var out := ""
    if args.size() > 1 and args[0] == "--out":
        args.pop_front()
        out = args.pop_front()
    if args.is_empty() or args[0] == "--out":
        printerr("Expected [--out /path/report.json] /path/V417.glb /path/Orrek.glb")
        quit(2)
        return
    var report := {"godot": Engine.get_version_info().string, "samples_per_clip": SAMPLES, "assets": [], "ok": true}
    for path in args:
        var item := _inspect(str(path))
        item.ok = item.errors.is_empty()
        report.ok = report.ok and item.ok
        report.assets.append(item)
    if not out.is_empty():
        var file := FileAccess.open(out, FileAccess.WRITE)
        if file == null:
            printerr("Cannot write report: ", out, " ", error_string(FileAccess.get_open_error()))
            quit(2)
            return
        file.store_line(JSON.stringify(report, "  "))
        file.close()
        for item in report.assets:
            print(item.file, "  ", "PASS" if item.ok else "FAIL", "  ", item.get("bones", []).size(),
                " bones, ", item.get("clips", []).size(), " clips, ", item.errors.size(), " errors, ", item.warnings.size(), " warnings")
    else:
        print(JSON.stringify(report))
    quit(0 if report.ok else 1)

func _key(name: String) -> String:
    return name.to_lower().replace("_", "").replace(".", "").replace(" ", "").replace("-", "")

func _profile(name: String) -> Dictionary:
    for label in PROFILES:
        if name.to_lower().contains(label):
            return PROFILES[label]
    return {"clips": [], "sockets": []}

func _inspect(path: String) -> Dictionary:
    var r := {"file": path.get_file(), "errors": [], "warnings": [], "bones": [], "clips": [], "sockets": {}, "vertices": 0, "triangles": 0, "surfaces": 0, "skinned_meshes": 0, "rigid_meshes": []}
    if not FileAccess.file_exists(path):
        r.errors.append("File not found")
        return r
    r.sha256 = FileAccess.get_sha256(path)
    var doc := GLTFDocument.new()
    var state := GLTFState.new()
    var status := doc.append_from_file(path, state)
    if status != OK:
        r.errors.append("GLB parse failed: " + error_string(status))
        return r
    var scene := doc.generate_scene(state)
    if not scene:
        r.errors.append("GLB scene creation failed")
        return r
    root.add_child(scene)
    var skeletons := scene.find_children("*", "Skeleton3D", true, false)
    var players := scene.find_children("*", "AnimationPlayer", true, false)
    var meshes := scene.find_children("*", "MeshInstance3D", true, false)
    var profile := _profile(r.file + " " + str(scene.name))
    for skin in state.json.get("skins", []):
        if not skin.has("inverseBindMatrices"):
            r.warnings.append("Source skin uses identity inverse bind matrices")
        elif int(state.json.accessors[int(skin.inverseBindMatrices)].count) != skin.joints.size():
            r.errors.append("Source skin joint/bind count mismatch")
    r.materials = state.json.get("materials", []).size()
    r.images = state.json.get("images", []).size()
    r.skeletons = skeletons.size()
    r.meshes = meshes.size()
    if skeletons.is_empty() or meshes.is_empty() or players.is_empty():
        r.errors.append("Expected at least one skeleton, mesh and AnimationPlayer")
    var points := {}
    for sk: Skeleton3D in skeletons:
        if sk.get_bone_count() < 3:
            r.errors.append("%s has fewer than three bones" % sk.name)
        for i in sk.get_bone_count():
            var name := str(sk.get_bone_name(i))
            r.bones.append(name)
            var rest := sk.get_bone_global_rest(i)
            if not rest.is_finite() or is_zero_approx(rest.basis.determinant()):
                r.errors.append("Invalid rest transform: " + name)
            points[_key(name)] = {"name": name, "sk": sk, "bone": i, "offset": Transform3D.IDENTITY}
    for n: Node3D in scene.find_children("*", "Node3D", true, false):
        if n is MeshInstance3D or n is BoneAttachment3D or points.has(_key(n.name)):
            continue
        var ancestor := n.get_parent()
        var offset := n.transform
        while ancestor is Node3D and not ancestor is BoneAttachment3D:
            offset = ancestor.transform * offset
            ancestor = ancestor.get_parent()
        if ancestor is BoneAttachment3D and ancestor.get_parent() is Skeleton3D and ancestor.get_bone_idx() >= 0:
            points[_key(n.name)] = {"name": str(n.name), "sk": ancestor.get_parent(), "bone": ancestor.get_bone_idx(), "offset": offset}
        else:
            points[_key(n.name)] = {"name": str(n.name), "node": n}
    var sockets := {}
    for requested in profile.sockets:
        var key := _key(requested)
        var match_key := key
        var side := key.right(1)
        var stem := key.left(-1)
        var direction := "left" if side == "l" else "right"
        var aliases := [key, "socket" + key, key + "socket"]
        if side in ["l", "r"]:
            aliases.append_array([side + stem, direction + stem, stem + direction])
        for alias in aliases:
            if points.has(alias):
                match_key = alias
                break
        if not points.has(match_key):
            r.warnings.append("No matching socket for " + requested)
            continue
        var point: Dictionary = points[match_key]
        sockets[requested] = point
        r.sockets[requested] = {"name": point.name, "follows": str(point.sk.get_bone_name(point.bone)) if point.has("sk") else "scene node"}
        if point.name != requested:
            r.warnings.append("Socket alias %s for %s" % [point.name, requested])
        if point.has("node"):
            r.warnings.append(requested + " has no bone parent")
    var driven := {}
    for mesh: MeshInstance3D in meshes:
        _skin(mesh, r, driven)
    if r.skinned_meshes == 0:
        r.errors.append("No bound mesh")
    if not r.rigid_meshes.is_empty():
        r.warnings.append("%d rigid meshes. Check attachment intent" % r.rigid_meshes.size())
    r.weighted_bones = driven.size()
    var seen := {}
    for player: AnimationPlayer in players:
        player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
        for clip in player.get_animation_list():
            if clip == "RESET":
                continue
            seen[_key(clip)] = clip
            _play(player, clip, skeletons, driven, sockets, r)
    if r.clips.is_empty():
        r.errors.append("No playable clips")
    for clip in profile.clips:
        if not seen.has(_key(clip)):
            r.warnings.append("Missing or renamed clip: " + clip)
        elif seen[_key(clip)] != clip:
            r.warnings.append("Clip alias %s for %s" % [seen[_key(clip)], clip])
    scene.free()
    return r

func _skin(m: MeshInstance3D, r: Dictionary, driven: Dictionary) -> void:
    if m.mesh == null or not m.mesh.get_surface_count():
        r.errors.append("Empty mesh: " + m.name)
        return
    var sk := m.get_node_or_null(m.skeleton) as Skeleton3D
    var binds: Array[int] = []
    if m.skin == null:
        r.rigid_meshes.append(str(m.name))
    elif sk == null or m.skin.get_bind_count() < 1:
        r.errors.append("Missing skeleton or binds: " + m.name)
    else:
        r.skinned_meshes += 1
        for b in m.skin.get_bind_count():
            var named := m.skin.get_bind_name(b)
            var bone := sk.find_bone(named) if not named.is_empty() else m.skin.get_bind_bone(b)
            var pose := m.skin.get_bind_pose(b)
            binds.append(bone)
            if bone < 0 or bone >= sk.get_bone_count() or not pose.is_finite() or is_zero_approx(pose.basis.determinant()):
                r.errors.append("%s invalid bind %d" % [m.name, b])
    for surface in m.mesh.get_surface_count():
        var a := m.mesh.surface_get_arrays(surface)
        var n: int = a[Mesh.ARRAY_VERTEX].size()
        var idx: int = a[Mesh.ARRAY_INDEX].size() if a[Mesh.ARRAY_INDEX] != null else n
        r.vertices += n
        r.surfaces += 1
        if m.mesh.surface_get_primitive_type(surface) == Mesh.PRIMITIVE_TRIANGLES:
            r.triangles += int(idx / 3.0)
        if binds.is_empty() and a[Mesh.ARRAY_BONES] == null and a[Mesh.ARRAY_WEIGHTS] == null:
            continue
        var label := "%s surface %d" % [m.name, surface]
        if binds.is_empty() or a[Mesh.ARRAY_BONES] == null or a[Mesh.ARRAY_WEIGHTS] == null or n == 0:
            r.errors.append(label + " missing binds, weights or indices")
            continue
        var ids: PackedInt32Array = a[Mesh.ARRAY_BONES]
        var weights: PackedFloat32Array = a[Mesh.ARRAY_WEIGHTS]
        if ids.size() != weights.size() or not (ids.size() in [n * 4, n * 8]):
            r.errors.append(label + " invalid influence count")
            continue
        var stride := int(ids.size() / float(n))
        var invalid := 0
        var used := {}
        for v in n:
            var total := 0.0
            var bad := false
            for j in range(v * stride, (v + 1) * stride):
                if not is_finite(weights[j]) or weights[j] < 0 or ids[j] < 0 or ids[j] >= binds.size():
                    bad = true
                elif weights[j] > 0.0:
                    total += weights[j]
                    used[binds[ids[j]]] = true
            if bad or absf(total - 1.0) > 0.002:
                invalid += 1
        for bone in used:
            driven[[sk.get_instance_id(), bone]] = true
        if invalid > 0:
            r.errors.append("%s has %d vertices with invalid influences" % [label, invalid])

func _play(p: AnimationPlayer, clip: String, skeletons: Array, driven: Dictionary, sockets: Dictionary, r: Dictionary) -> void:
    var anim := p.get_animation(clip)
    if anim == null or anim.length <= 0 or not is_finite(anim.length) or anim.get_track_count() == 0:
        r.errors.append(clip + " has no playable duration or tracks")
        return
    var initial := {}
    var start := {}
    var travel := {}
    var moving := {}
    var local_start := {}
    var local_turns := {}
    var weighted_groups := {}
    var weighted := {}
    var invalid := {}
    var checks := 0
    var loop_delta := 0
    for sk: Skeleton3D in skeletons:
        sk.reset_bone_poses()
    var prev_loop := anim.loop_mode
    anim.loop_mode = Animation.LOOP_NONE
    p.play(clip)
    for k in SAMPLES:
        p.seek(anim.length * k / float(SAMPLES - 1), true)
        p.advance(0)
        for sk: Skeleton3D in skeletons:
            for i in sk.get_bone_count():
                var t := sk.global_transform * sk.get_bone_global_pose(i)
                var local := sk.get_bone_pose_rotation(i)
                var key := [sk.get_instance_id(), i]
                checks += 1
                if not t.is_finite() or not local.is_finite() or is_zero_approx(t.basis.determinant()):
                    invalid[sk.get_bone_name(i)] = true
                if k == 0:
                    initial[key] = t
                    local_start[key] = local
                elif not t.is_equal_approx(initial[key]):
                    moving[key] = true
                    if driven.has(key):
                        weighted[key] = true
                    if k == SAMPLES - 1:
                        loop_delta += 1
                if k > 0 and clip == "action_V417_breeze" and local.is_finite() and local_start[key].is_finite():
                    var name := str(sk.get_bone_name(i))
                    for group in ["leaf_", "hem", "spine"]:
                        if not name.begins_with(group):
                            continue
                        var angle := rad_to_deg(local.angle_to(local_start[key]))
                        local_turns[group] = maxf(local_turns.get(group, 0.0), angle)
                        if driven.has(key) and angle > 0.1:
                            if not weighted_groups.has(group):
                                weighted_groups[group] = {}
                            weighted_groups[group][name] = true
        for slot in sockets:
            var q: Dictionary = sockets[slot]
            var tr: Transform3D
            if q.has("node"):
                tr = q.node.global_transform
            else:
                tr = q.sk.global_transform * q.sk.get_bone_global_pose(q.bone) * q.offset
            if not tr.is_finite():
                invalid[slot] = true
            if k == 0:
                start[slot] = tr.origin
                travel[slot] = 0.0
            elif tr.is_finite():
                travel[slot] = maxf(travel[slot], tr.origin.distance_to(start[slot]))
    p.stop()
    anim.loop_mode = prev_loop
    if not invalid.is_empty():
        r.errors.append("%s nonfinite or singular poses: %s" % [clip, str(invalid.keys())])
    if weighted.is_empty():
        r.errors.append(clip + " did not move any weighted bone")
    if loop_delta and clip.ends_with("-loop"):
        r.warnings.append("%s has different first and final poses on %d bones" % [clip, loop_delta])
    var record := {"name": clip, "seconds": anim.length, "tracks": anim.get_track_count(), "poses_checked": checks,
        "moving_bones": moving.size(), "moving_weighted_bones": weighted.size(), "socket_max_displacement_m": travel,
        "end_pose_different_bones": loop_delta, "imported_loop_enabled": prev_loop != Animation.LOOP_NONE}
    if not local_turns.is_empty():
        record.maximum_local_rotation_deg = local_turns
        record.turning_weighted_bones = {}
        for group in weighted_groups:
            record.turning_weighted_bones[group] = weighted_groups[group].size()
        for group in ["leaf_", "hem"]:
            if not weighted_groups.has(group):
                r.warnings.append(clip + " has no directly weighted local rotation above 0.1 degrees for " + group)
    r.clips.append(record)
