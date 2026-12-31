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
