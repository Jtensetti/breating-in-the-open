extends SceneTree
## Paints the three shared textures behind Veyr's surfaces and sky.
##   godot --headless --path spel --script "$PWD/tools/paint/make_textures.gd"
## Everything is drawn from the seeds below. No outside image is involved.
##
## bilder/paint.png   R long brush strokes, G soft tileable cloud shade, B short cross strokes
## bilder/clouds.png  RG the direction each puff faces, B height above the cloud's base, A cover
##                    Upper half: heaped banks for the horizon. Lower half: small loose clouds.
## bilder/leaves.png  RG the way each leaf tilts, B its tone with a pale rib, A cover with gaps

const PAINT := 512
const CLOUD_W := 2048
const CLOUD_H := 1024
const TAPS := [Vector2.ZERO, Vector2(2, 0.6), Vector2(-0.6, 2), Vector2(-2, -0.6), Vector2(0.6, -2)]
var rng := RandomNumberGenerator.new()

func _initialize() -> void:
	rng.seed = 20261231
	_paint().save_png("res://bilder/paint.png")
	_clouds().save_png("res://bilder/clouds.png")
	_leaves().save_png("res://bilder/leaves.png")
	quit(0)

# ---- Brush strokes ----
func _strokes(count: int, length: Vector2, width: Vector2, spread: float) -> PackedFloat32Array:
	var out := PackedFloat32Array()
	out.resize(PAINT * PAINT)
	out.fill(0.5)
	for n in count:
		var c := Vector2(rng.randf(), rng.randf()) * PAINT
		var along := Vector2.from_angle(rng.randfn(0.0, spread))
		var across := along.orthogonal()
		var l := rng.randf_range(length.x, length.y) * 0.5
		var w := rng.randf_range(width.x, width.y) * 0.5
		var tone := rng.randf()
		# Every hair of the brush carries its own load of paint and lifts at its own moment.
		var hairs := PackedFloat32Array()
		var lift := PackedFloat32Array()
		for i in int(w) + 3:
			hairs.append(rng.randf_range(-0.16, 0.16))
			lift.append(rng.randf_range(0.55, 1.0))
		var reach := int(ceilf(l + w))
		for dy in range(-reach, reach + 1):
			for dx in range(-reach, reach + 1):
				var d := Vector2(dx, dy)
				var u := d.dot(along) / l
				var v := d.dot(across)
				if absf(u) >= 1.0 or absf(v) >= w: continue
				var h := (v + w) * 0.5
				var i := int(h)
				var hair := lerpf(hairs[i], hairs[i + 1], h - i)
				var end := lerpf(lift[i], lift[i + 1], h - i)
				var a := clampf((end - absf(u)) * 6.0, 0.0, 1.0) * clampf((w - absf(v)) * 0.8, 0.0, 1.0)
				if a <= 0.0: continue
				var k := posmod(int(c.y) + dy, PAINT) * PAINT + posmod(int(c.x) + dx, PAINT)
				out[k] = lerpf(out[k], tone + hair, a * 0.82)
	return out

func _lattice(cells: int) -> PackedFloat32Array:
	var g := PackedFloat32Array()
	for i in cells * cells: g.append(rng.randf())
	return g

func _tile_noise(g: PackedFloat32Array, cells: int, x: float, y: float) -> float:
	var i := int(x)
	var j := int(y)
	var a := x - i
	var b := y - j
	a = a * a * (3.0 - 2.0 * a)
	b = b * b * (3.0 - 2.0 * b)
	var i1 := (i + 1) % cells
	var j1 := (j + 1) % cells
	return lerpf(lerpf(g[j * cells + i], g[j * cells + i1], a), lerpf(g[j1 * cells + i], g[j1 * cells + i1], a), b)

func _level(a: PackedFloat32Array) -> void:
	# Centre on one half so that a surface keeps its own colour on average.
	var mean := 0.0
	for v in a: mean += v
	mean /= a.size()
	var dev := 0.0
	for v in a: dev += (v - mean) * (v - mean)
	dev = sqrt(dev / a.size())
	for i in a.size(): a[i] = clampf(0.5 + (a[i] - mean) / dev * 0.2, 0.0, 1.0)

func _paint() -> Image:
	var long := _strokes(1500, Vector2(60, 150), Vector2(9, 24), 0.24)
	var short := _strokes(3200, Vector2(22, 58), Vector2(6, 14), 0.9)
	var soft := PackedFloat32Array()
	soft.resize(PAINT * PAINT)
	var weight := 0.5
	for cells in [4, 8, 16, 32, 64]:
		var g := _lattice(cells)
		for y in PAINT:
			for x in PAINT:
				soft[y * PAINT + x] += weight * _tile_noise(g, cells, float(x) * cells / PAINT, float(y) * cells / PAINT)
		weight *= 0.52
	_level(long); _level(short); _level(soft)
	var image := Image.create_empty(PAINT, PAINT, false, Image.FORMAT_RGB8)
	for y in PAINT:
		for x in PAINT:
			var k := y * PAINT + x
			image.set_pixel(x, y, Color(long[k], soft[k], short[k]))
	return image

# ---- Clouds ----
var depth := PackedFloat32Array()
var facing := PackedVector2Array()
var rise := PackedFloat32Array()
var cover := PackedFloat32Array()

func _puff(c: Vector2, z: float, r: float, parent: Vector3, body: Vector4, top: int, bottom: int) -> void:
	for y in range(maxi(top, int(c.y - r)), mini(bottom, int(c.y + r) + 2)):
		for x in range(int(c.x - r), int(c.x + r) + 2):
			var d := Vector2(x, y) - c
			var q := d.length()
			if q > r: continue
			var k := y * CLOUD_W + posmod(x, CLOUD_W)
			cover[k] = maxf(cover[k], clampf((r - q) * 0.62, 0.0, 1.0))
			var h := z + sqrt(r * r - q * q)
			if h <= depth[k]: continue
			depth[k] = h
			# Large forms carry the light. Each small puff only bends it.
			var n := d / r * 0.46
			n += (Vector2(x, y) - Vector2(parent.x, parent.y)) / parent.z * 0.36
			n += Vector2((x - body.x) / body.z, (y - body.y) / body.w) * 0.38
			facing[k] = n.limit_length(1.0)
			rise[k] = clampf((body.y - y) / body.w, 0.0, 1.0)

func _grow(c: Vector2, z: float, r: float, parent: Vector3, body: Vector4, level: int, top: int, bottom: int) -> void:
	_puff(c, z, r, parent, body, top, bottom)
	if level == 0 or r < 4.0: return
	var n := rng.randi_range(5, 7)
	for i in n:
		var a := -PI * 0.5 + (float(i) / (n - 1) - 0.5) * PI * 1.35 + rng.randf_range(-0.16, 0.16)
		var s := r * rng.randf_range(0.34, 0.56)
		var at := c + Vector2.from_angle(a) * r * rng.randf_range(0.72, 0.92)
		_grow(at, z + rng.randf_range(-0.3, 0.42) * r, s, Vector3(c.x, c.y, r), body, level - 1, top, bottom)

func _cloud(x: float, base: float, width: float, height: float, top: int, bottom: int) -> void:
	var body := Vector4(x, base, width * 0.62, height)
	var lumps := maxi(3, int(width / height * 3.2))
	var crown := rng.randf_range(-0.42, 0.42)
	for i in lumps:
		var u := (float(i) + rng.randf_range(0.2, 0.8)) / lumps * 2.0 - 1.0
		# A heap with a wandering crown, never a symmetrical dome.
		var tall := (1.0 - pow(absf(u - crown * (1.0 - absf(u))), 1.7)) * rng.randf_range(0.7, 1.0)
		tall = maxf(tall, 0.16)
		var r := height * 0.36 * lerpf(0.5, 1.0, tall)
		var y := base - r * 0.55
		var end := base - height * tall + r
		var centre := Vector3(x, base - height * 0.4, height)
		while y > end:
			_grow(Vector2(x + u * width * 0.5 + rng.randf_range(-0.3, 0.3) * r, y), rng.randf_range(0.0, 0.7) * r, r, centre, body, 2, top, bottom)
			y -= r * 0.8
		_grow(Vector2(x + u * width * 0.5, minf(end, base - r * 0.5)), rng.randf_range(0.0, 0.6) * r, r * 0.9, centre, body, 2, top, bottom)

func _clouds() -> Image:
	var size := CLOUD_W * CLOUD_H
	for a in [depth, rise, cover]: a.resize(size)
	depth.fill(-1e9)
	facing.resize(size)
	var half := CLOUD_H / 2
	# Overlapping heaps along one level base, small in front of large.
	var x := 0.0
	while x < CLOUD_W - 60.0:
		var w := rng.randf_range(230.0, 520.0)
		_cloud(x + w * 0.5, 470.0, w, w * rng.randf_range(0.42, 0.66), 4, half - 4)
		x += w * rng.randf_range(0.62, 1.0)
	# Loose clouds with open sky between them.
	x = 40.0
	while x < CLOUD_W - 150.0:
		var w := rng.randf_range(110.0, 330.0)
		_cloud(x + w * 0.5, half + rng.randf_range(210.0, 450.0), w, w * rng.randf_range(0.3, 0.46), half + 6, CLOUD_H - 6)
		x += w * 0.6 + rng.randf_range(40.0, 170.0)
	return _finish()

# Round puffs look like soap. Pull every outline about with the same slow
# noise a loaded brush would leave, then soften the creases inside the form.
func _finish() -> Image:
	var g := _lattice(64)
	var fine := _lattice(256)
	var image := Image.create_empty(CLOUD_W, CLOUD_H, false, Image.FORMAT_RGBA8)
	var half := CLOUD_H / 2
	for y in CLOUD_H:
		var top := 0 if y < half else half
		for px in CLOUD_W:
			var u := px * 64.0 / CLOUD_W
			var v := fmod(y / 32.0, 64.0)
			var wx := (_tile_noise(g, 64, u, v) - 0.5) * 34.0 + (_tile_noise(fine, 256, px / 8.0, y / 8.0) - 0.5) * 13.0
			var wy := (_tile_noise(g, 64, fmod(u + 17.0, 64.0), v) - 0.5) * 26.0 + (_tile_noise(fine, 256, fmod(px / 8.0 + 91.0, 256.0), y / 8.0) - 0.5) * 11.0
			var n := Vector2.ZERO
			var high := 0.0
			var a := 0.0
			for t in TAPS:
				var sy := clampi(int(y + wy + t.y), top, top + half - 1)
				var k := sy * CLOUD_W + posmod(int(px + wx + t.x), CLOUD_W)
				n += facing[k] * cover[k]
				high += rise[k] * cover[k]
				a += cover[k]
			if a <= 0.0:
				image.set_pixel(px, y, Color(0.5, 0.5, 0.4, 0.0))
				continue
			n /= a
			high /= a
			# The flat base frays into thin wisps.
			var fray := _tile_noise(g, 64, u, fmod(y * 0.11, 64.0))
			a = a / TAPS.size() * smoothstep(0.0, 0.26, high + (fray - 0.6) * 0.16)
			image.set_pixel(px, y, Color(n.x * 0.5 + 0.5, -n.y * 0.5 + 0.5, high, a))
	return image

# ---- Leaves ----
# Short pointed leaves in hanging clusters, painted from the back of the crown
# to the front. The last ones carry the most light. Tiles on every side.
func _leaves() -> Image:
	rng.seed = 20270101
	var image := Image.create_empty(PAINT, PAINT, false, Image.FORMAT_RGBA8)
	image.fill(Color(0.5, 0.42, 0.18, 0.0))
	for layer in 3:
		for cluster in [70, 62, 48][layer]:
			var heart := Vector2(rng.randf(), rng.randf()) * PAINT
			var hang := rng.randf_range(0.0, TAU)
			var tone: float = [0.20, 0.46, 0.74][layer] + rng.randf_range(-0.10, 0.10)
			for i in rng.randi_range(7, 11):
				var way := Vector2.from_angle(hang + (i - 4.5) * 0.52 + rng.randf_range(-0.2, 0.2))
				_leaf(image, heart + way * rng.randf_range(5.0, 17.0), way, rng.randf_range(19.0, 31.0), rng.randf_range(6.5, 9.5), clampf(tone + rng.randf_range(-0.11, 0.11), 0.05, 0.97))
	return image

func _leaf(image: Image, foot: Vector2, way: Vector2, length: float, width: float, tone: float) -> void:
	var side := way.orthogonal()
	var lean := way * rng.randf_range(0.10, 0.34) + side * rng.randf_range(-0.2, 0.2)
	var reach := int(length + width)
	for y in range(-reach, reach + 1):
		for x in range(-reach, reach + 1):
			var d := Vector2(x, y)
			var u := d.dot(way) / length
			if u < 0.0 or u > 1.0: continue
			var half := width * sin(PI * pow(u, 0.72)) + 0.01
			var v := d.dot(side) / half
			if absf(v) > 1.0: continue
			var fold := lean + side * v * 0.24
			var shade := tone * (0.82 + 0.22 * u) + 0.10 * (1.0 - smoothstep(0.0, 0.16, absf(v))) + 0.06 * v
			image.set_pixel(posmod(int(foot.x) + x, PAINT), posmod(int(foot.y) + y, PAINT),
				Color(0.5 + fold.x * 0.9, 0.5 - fold.y * 0.9, clampf(shade, 0.0, 1.0), 1.0))
