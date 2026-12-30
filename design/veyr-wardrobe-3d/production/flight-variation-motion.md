# Three Wingfolk adult flight fittings

The finishing copy uses the existing atlas studies and keeps each high-detail Blend file, four-view plate and mesh source unchanged. The [finishing builder](../src/finish_flight_variations.py) makes a separate GLB. The root architecture retains a continuous torso/sleeve transition, bent-knee and ankle weights, four independent cambered membrane surfaces, and rigid islands for hardware. The original film surfaces are resampled to a 5 × 19 grid, with their vein pattern baked into a shared packed RGBA image. This replaces very fine copper rails with texture and allows smooth deformation without changing the membrane's principal silhouette. Hands and portrait topology are preserved; small braid, piping and embroidery details are reduced rather than removed. Colour and specular response are simplified compared with the painted atlas. The close model is within 18,000 triangles; separate 40 m and 120 m meshes remain outside this pass.

## Atlas-specific release notes

| Plate | Function and fit | Measured action |
| --- | --- | --- |
| [V103 · Crane Runway Inspector](../../veyr-wardrobe/plates/V103.md) | Three stepped collar edges, rope bun, dark work glasses, asymmetrical long coat/patch pocket and knee pads. Flared the storm collar slightly and increased coat-tail clearance over the working trousers while preserving its angular silhouette. | A 26.8° upward gaze with independently opening wing pairs. The coat is pulled outwards from the moving knees. |
| [V203 · Scout in Crosswind](../../veyr-wardrobe/plates/V203.md) | Saffron riding suit, dark fitted vest, diagonal green frog closures, teal floral boots, paired streamers above the long black plait. Retained the original asymmetric fastenings and rear cap projection. | Both wing pairs travel, while independent cap streamer and antenna joints respond. The streamer-to-hinge vertical gap remains positive throughout. |
| [V403 · Silk Weavers’ Best Customer](../../veyr-wardrobe/plates/V403.md) | Lilac coiffure, apricot silk cowl, large marine bows and four ivory cascades per side, violet hip wrap and bias train. The legs retain visible skin; permanently occluded upper seat faces are removed under the full-wrap and pleated layers. The bias train is flared and the left waterfall given slightly greater outboard ease. | An empty-handed pouring gesture with right hand supporting the other arm (minimum wrist-to-pouring-elbow distance 84.5 mm), independent wing hinges and downward-hanging lace (minimum tip drop 278.9 mm). An actual tea service is not included in the atlas study or export. |

See the [V103 export](../rigged/V103.glb), [pose sheet](poses/V103.png), [surface pairs](poses/V103.json), [action samples](poses/V103-action.json), [floor](poses/V103-floor.json), and [engine checks](poses/V103-engine.json); and the corresponding [V203 export](../rigged/V203.glb), [pose sheet](poses/V203.png), [surface pairs](poses/V203.json), [action samples](poses/V203-action.json), [floor](poses/V203-floor.json), and [engine checks](poses/V203-engine.json).


[V403 export](../rigged/V403.glb) · [pose sheet](poses/V403.png) · [surface pairs](poses/V403.json) · [action samples](poses/V403-action.json) · [floor](poses/V403-floor.json) · [engine checks](poses/V403-engine.json).

## Reproduction and scope

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_flight_variations.py -- V103 V203 V403
python3 src/finish_uv.py V103 V403
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/check_flight_variations.py -- V103 V203 --every-frame --fast
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/measure_flight_variations.py -- V103 V203 V403
python3 production/register_rig.py V103 V203 V403
godot --headless --script response/test_flight_variations.gd -- "$(pwd)/rigged" V103 V203 V403
godot --headless --script response/test_exports.gd -- "$(pwd)/rigged" V103 V203 V403
```

The named contact pairs are evaluated from the re-imported skinned mesh in Blender at every frame of every clip. The floor measurements include the entire exported mesh at every other frame plus both endpoints. These are geometry contact samples, not a proof of no contact between frames or between unlisted surfaces.

Accessory motion uses bounded angular springs driven by periodic excitation, with explicit damping integrated at 120 Hz and sampled at 30 Hz. GLB carries baked quaternion tracks. Godot 4.8 replays and independently checks the atlas action joint excursions and uses the project's response adapter to drive a free wing chain under dry/wet wind and freeze flags without overriding keyed tracks. This is intentionally a bounded skeletal approximation rather than a live collision-aware cloth simulation. No player scene, game client or reference file is changed.

The final pass insets only the inspector’s left lapel and the customer’s left lace panel. The amber vein maps stay unchanged. A uniform vertical correction at the pelvis lifts the inspector by 0.214 mm and the customer by 1.063 mm in all five clips, based on the lowest deformed shoe vertices. The measured floor minima now round to zero.
