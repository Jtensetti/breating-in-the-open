# V108 · The Cold Store by the Harbour

[Drawing](../../veyr-wardrobe/plates/V108.md) · [Claude assignment](V108-handoff.md) · [Editable rig](../rigged/V108.blend) · [GLB](../rigged/V108.glb) · [Pose sheet](../rigged/evidence/V108/V108-poses.png) · [Measurements](../rigged/evidence/V108/contacts.json) · [Engine check](rigs/V108.json)

Claude returned the Blender construction script from the assignment. I integrated it, rebuilt the rig and checked the exported mesh. The static study is unchanged. The five cases follow the front and back drawings. The dial follows the right profile. The button line descends from the left collar. The storm flap is on the back only.

After the first review I added straps to support the knee plates, changed the gaiter weights at the boot shafts, raised the belt cases, shortened the shoulder pads, adjusted the collar and back flap and gave the knees more lateral clearance. The pelvis rises just enough to keep the boot lugs from entering the ground. The [sidecar](../rigged/V108.rig.json) records the attachment points and secondary controls.

The close model has 15,411 triangles, 48 joints and one material. The exported idle, walk, run, 90° turn and reach passed the Python validator and Godot 4.8 headless smoke check. I reviewed four views of eight imported poses including the full 100° elbow fold and the worst measured contact. The upper sleeve retains 92.91% of its relaxed volume in the folded pose.

The collision estimate compares selected pairs every second frame against the original overlaps in the rebuilt rest pose. The largest increase was 4.6 mm at frame 48 of the reach, between the upper right sleeve and torso. No sampled pair exceeded the 5 mm adult limit. The estimate can miss edge crossings and includes intentionally nested seams in the rest measurements. The visual review covers the rendered poses. In-game wind, prop collisions, audio and distance reductions remain untested.

## Atlas correction

The original atlas collapsed 991 triangles. Of these, 624 were on the turned edges of raised panels and 256 closed the collar and straps. These edges now use part of the existing swatch margin. The eye caps and sides accounted for 72 triangles. I used a shallow perspective there while retaining the front iris coordinates. Another 39 came from angled case lids and fittings viewed edge-on by the projection. Those caps now face the projection plane. The builder checks the primary UV area on each triangulated face.

I compared the old and new exports. Only the primary UV buffer changed, with 615 of 13,237 vertices moving inside their assigned swatches. Every triangle has nonzero UV area. The minimum is 6.43 × 10⁻⁷ in the unit square. The mesh indices, positions, normals, embedded texture images, secondary wind and fur mask, skin and animation are byte-identical. The atlas deliberately reuses swatches across parts. It is unsuitable for a unique lightmap.

I checked the corrected export again with the Python validator and Godot headless playback and inspected all 32 newly rendered views. The contact results and imported pose bounds match the original measurements. In the walk and run, the thigh pocket borders and knee straps stayed aligned. During the reach I saw no obvious breaks at the collar or sleeve, or stray colours on the orange case lids. At this scale the sheet cannot resolve the finest details of the eyes.

Run from the wardrobe studio directory.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_v108.py
python3 production/register_rig.py V108
```
