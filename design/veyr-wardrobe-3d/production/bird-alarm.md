# S106 · The Alarm over Haldren

[Drawing](../../veyr-wardrobe/plates/S106.md) · [Study](../src/s106.py) · [Adult body](../src/bird_first.py) · [Views](../renders/S106.png) · [Neutral GLB](../glb/S106.glb)

I used the rear drawing for the Y-shaped light and chose a pair of cyan shoulder strips visible from either side. A red crown leads into white feathers with dark tips above the curved bill. The vest closes beneath the harness. The collar and shoulder guards have blocks of pale gold, lilac and blue to suggest the changing reflections in the drawing. The rounded red cases sit at equal heights on the hips. I kept the broad white tail and dark tips from the back view, with a covered root below the webbing.

The wings replace the arms. The chest and pair of wing roots form one joined shell, with support rings at the elbows and wrists. The second shell joins the fitted trousers at the inseam and continues through the knees, high ankles and barred tarsi. Each foot has three front toes and a rear talon. Five vane groups per wing and three across the tail allow the flight feathers to spread.

I moved the flight feathers clear of the cases after the first fit check, then extended the central crest and tail socket after inspecting the profiles. The final neutral figure measures 2.036 m including its crest and has 16,044 triangles. Each exported surface has vertex colours and UVs. There are three opaque materials to separate the metal and the emissive strips from the dyed surfaces. The cyan material exports an emissive factor of approximately (0.025, 0.85, 1). The broad dark vest, feather spacing and painted metal reflections simplify the illustration.

[Neutral fit checks](../src/check_bird_alarm.py) · [Results](bird-alarm-checks.json)

The checks reopened the saved Blender figure and compared triangle counts against the exported GLB. The two main shells were connected and manifold, with no overlapping nonadjacent triangles. None of the 50 named pairs crossed. The UVs were in range and no triangle had zero UV area. I inspected the final front, profiles and back at 2120 × 840. The final sheet uses eight denoised samples to remove visible grain from the four-sample proof. These checks cover named pairs in the static pose. The neutral files have no animation.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/build.py -- S106 final
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/check_bird_alarm.py -- S106
```
