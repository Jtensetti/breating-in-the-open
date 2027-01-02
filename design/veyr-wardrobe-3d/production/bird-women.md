# Birdfolk women · Variations

[Patterns and anatomy](../src/bird_women.py) · [Neutral fit checks](../src/check_bird_women.py) · [Measurements](bird-women-checks.json)

I used the original four drawings for the colour blocks, bill and crest profiles, wing and tail lengths, foot spacing and garment cuts. Scale follows the head under the crest. Heights here include the headdress. Each neutral figure has a continuous chest and pair of wing roots, with extra rings around the folded elbows and wrists. The hips, joined inseam, knees and scaled lower legs share a second shell. The heel sits above the foot, which has three forward toes and one rear toe. No human hands were added. There are five flight-feather groups on each side and three overlapping tail groups.

| Plate and pattern | Overall height | Triangles | Neutral study |
| --- | ---: | ---: | --- |
| [V106 · The Thermal Camera](../src/v106.py) | 2.012 m | 15,846 | [Views](../renders/V106.png) · [GLB](../glb/V106.glb) |
| [V206 · The Standard Bearer](../src/v206.py) | 2.197 m | 15,742 | [Views](../renders/V206.png) · [GLB](../glb/V206.glb) |
| [V306 · Fanfare at the Gate](../src/v306.py) | 2.052 m | 17,384 | [Views](../renders/V306.png) · [GLB](../glb/V306.glb) |
| [V406 · First Voice of the Opera](../src/v406.py) | 2.001 m | 17,654 | [Views](../renders/V406.png) · [GLB](../glb/V406.glb) |

## Drawing decisions

- **[V106](../../veyr-wardrobe/plates/V106.md)**. The profiles mirror the lens. I chose the wearer's left eye, showing one camera from the front. I aligned the cylinder with the upper bill before the hook, kept the small and large brown cargo cases on the right, and integrated both thigh bands in the trousers after the first straps projected beyond the fabric.
- **[V206](../../veyr-wardrobe/plates/V206.md)**. I placed the crescent in the frontal plane above the sloping turquoise crown. A short post joins it to the upper tier. The narrow yellow signal panel is confined to the front. The raised shoulder caps sit above the wing roots. The blue jacket vents and two open riding panels expose the copper tail and brown breeches from behind.
- **[V306](../../veyr-wardrobe/plates/V306.md)**. I kept the radiating gold crest and a pair of red ribbons as in the rear view. I used the three-point embroidered apron from the front and alternated 16 red and green gores. The flower border follows the curved skirt. A high ankle and long scaled shaft leave the floor visible below the rim.
- **[V406](../../veyr-wardrobe/plates/V406.md)**. I placed the sunburst pin on her right shoulder as in the front and rear views. The silk passes in front of this wing so that the left wing can open. It falls short of the blue train. I kept the red stones at both ankles, matching drops below the white crest and a high opening over the talons.

The feathers, stitching, flowers and silk folds are simplified. Each static GLB uses two opaque materials with vertex colours. Metal equipment has a separate surface. The neutral files contain no rig or animation.

## Review

I inspected the early four-view renders against the drawings and added overlapping rear coverts to the wing roots. I moved the thermal camera away from the bill, seated the crown over the shoulders, lowered the bell skirt’s tail fan and drew the silk forward from the right wing. The rust silk is narrower than in the drawing. The long tail and flight feathers have a regular, stylised spacing.

I reviewed the four final views of every plate. V106 and V206 use eight denoised Cycles samples after the strap and crown changes. V306 and V406 use 28. I found no obvious anatomy faults at the review scale. The standard bearer's crescent reads as a single gold point when seen edge-on.

The checks open the saved Blender assets and test 183 named part pairs in the neutral pose. All returned zero triangle intersections, with 43 tests for V106, 49 for V206, 42 for V306 and 49 for V406. Each joined chest and each joined lower body was connected and manifold, with no overlapping nonadjacent triangles. I compared the exported triangle counts with the Blender assets and checked every primitive for vertex colours and UVs. No exported triangle had zero UV area. These results cover the named tests at rest. Feather layers, fastenings and clothing have deliberate overlaps.

```sh
for plate in V106 V206 V306 V406
do
    blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/build.py -- "$plate" final
done
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/check_bird_women.py -- V106 V206 V306 V406
```
