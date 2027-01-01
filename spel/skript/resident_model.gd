class_name ResidentModel
extends Resource
## One dressed character of the wardrobe, made by tools/residents/bake.gd.
## The bone matrices of eight clips lie as rows in `bones`. The mesh keeps
## its joints and weights in CUSTOM0 and CUSTOM1 for skuggor/resident.gdshader.

@export var id := ""
@export var title := ""
@export var people := ""
## 0 Kharoven, 1 Merrowen, 2 Skeld, 3 Tavara, in the order of the home regions.
@export var region := 0
## 0 woman, 1 man, 2 child.
@export var body := 0
@export var height := 1.7
## Metres per second at which the feet of the walk stay put.
@export var pace := 1.2
@export var near: ArrayMesh
@export var far: ArrayMesh
## Rows of RGBA half floats. Three texels hold one joint.
@export var bones: Image
## First row, row count and seconds of idle, walk, the figure's own craft, sitting, a turn on the spot, talk, a meal and a walk with both arms full.
@export var idle := Vector3.ZERO
@export var walk := Vector3.ZERO
@export var craft := Vector3.ZERO
@export var sit := Vector3.ZERO
@export var turn := Vector3.ZERO
@export var talk := Vector3.ZERO
@export var eat := Vector3.ZERO
@export var carry := Vector3.ZERO
## Between the hands of somebody carrying, and the left hand of somebody eating.
@export var hold := Vector3.ZERO
@export var bowl := Vector3.ZERO
## Joints of thigh, shin and foot on the left and right, then neck and head.
@export var joints := PackedInt32Array()
## Nose height and reach from the skull, skin, and hair or nothing. Then for each
## arm its joints, shoulder first, and how far it can sink. From index.json.
var face := [0.05, 0.12, "000000", "", []]

## The bone rows for the shader. The third texel of the last row says how far
## each joint follows a bent back: the legs stay, the arms and head go along.
func texture() -> ImageTexture:
	_relax()
	var row := bones.get_height() - 1
	var hip := bones.get_pixel(joints[0] * 3 + 1, row).g
	var neck := bones.get_pixel(joints[6] * 3 + 1, row).g
	for j in bones.get_width() / 3:
		var part := roundi(bones.get_pixel(j * 3, row).r)
		var rest := bones.get_pixel(j * 3 + 1, row)
		var up := 1.0 if part > 6 or absf(rest.r) > 0.13 and rest.g > hip - 0.02 else smoothstep(0.1, 0.8, (rest.g - hip) / (neck - hip))
		bones.set_pixel(j * 3 + 2, row, Color(0.0 if part in range(1, 7) else up, 0.0, 0.0, 0.0))
	return ImageTexture.create_from_image(bones)

## Where a joint is in one row of the clips.
func posed(j: int, row: int) -> Vector3:
	var rest := bones.get_pixel(j * 3 + 1, bones.get_height() - 1)
	var at := Vector3.ZERO
	for k in 3:
		var c := bones.get_pixel(j * 3 + k, row)
		at[k] = c.r * rest.r + c.g * rest.g + c.b * rest.b + c.a
	return at

## The clips hold both arms well out from the body. Let them hang while somebody
## stands, turns, walks or talks. Full hands and a trade keep their own reach.
func _relax() -> void:
	for arm: Array in face[4]:
		for clip: Vector3 in [idle, turn, walk, talk]:
			for row in range(int(clip.x), int(clip.x + clip.y)):
				var s := posed(int(arm[0][0]), row)
				var a := -signf(s.x) * float(arm[1])
				var co := cos(a)
				var si := sin(a)
				for j: int in arm[0]:
					var x := bones.get_pixel(j * 3, row)
					var y := bones.get_pixel(j * 3 + 1, row)
					x.a -= s.x
					y.a -= s.y
					var turned := x * co - y * si
					var risen := x * si + y * co
					turned.a += s.x
					risen.a += s.y
					bones.set_pixel(j * 3, row, turned)
					bones.set_pixel(j * 3 + 1, row, risen)
