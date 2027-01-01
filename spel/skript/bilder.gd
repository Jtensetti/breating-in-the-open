extends RefCounted
## The picture sheet follows the order in karna/src/data.rs. Share one texture among all rows.
const VAROR := preload("res://bilder/varor.webp")
const UTRUSTNING := preload("res://bilder/utrustning.webp")
const FOLK := preload("res://bilder/folk.webp")

static func ruta(ark: Texture2D, antal: int, index: int, kant := 0.0) -> AtlasTexture:
	var sida := ark.get_size() / antal
	var cell := AtlasTexture.new()
	cell.atlas = ark
	cell.region = Rect2(Vector2(index % antal, floori(float(index) / antal)) * sida, sida).grow(-kant)
	cell.filter_clip = true
	return cell

static func bild(tex: Texture2D, storlek: int) -> TextureRect:
	var yta := TextureRect.new()
	yta.texture = tex
	yta.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	yta.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	yta.custom_minimum_size = Vector2.ONE * storlek
	yta.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return yta

static func sak(id: int) -> Control:
	if id >= 0 and id < 13:
		return bild(ruta(VAROR, 4, id), 34)
	if id < 100 or id >= 124:
		return Control.new()
	var nummer := id - 100
	var ikon := bild(ruta(UTRUSTNING, 3, floori(nummer / 3.0)), 34)
	var grad := nummer % 3
	# The number of lines and the colour of the metal show the tier on small screens too.
	for i in range(grad + 1):
		var streck := ColorRect.new()
		streck.color = [Color("c68e65"), Color("c8d0de"), Color("ffe08a")][grad]
		streck.mouse_filter = Control.MOUSE_FILTER_IGNORE
		ikon.add_child(streck)
		streck.set_anchors_preset(Control.PRESET_CENTER)
		streck.position += Vector2((i - grad * 0.5) * 9 - 3.5, 15)
		streck.size = Vector2(7, 2)
	return ikon

static func portratt(i: int) -> TextureRect:
	return bild(ruta(FOLK, 2, i, 5), roundi(128 / maxf(1, Val.v.textstorlek)))

static func blad(sida: int) -> Texture2D:
	return load("res://bilder/bok%d.webp" % sida)

static func illustration(ark: Texture2D, i: int) -> TextureRect:
	return bild(ruta(ark, 3, i, 8), 128)
