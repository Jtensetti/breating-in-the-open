# Elven women of Willowmere

[Construction](../src/elf_river.py) · [Rest fit](../src/check_elf_river.py) · [Checks](elf-river-checks.json)

| Plate | Base | Source | Views | Triangles |
| --- | --- | --- | --- | ---: |
| V118 | [GLB](../glb/V118.glb) · [Blend](../blend/V118.blend) | [Afterparty](../src/v118.py) | [Sheet](../renders/V118.png) | 15,564 |
| V218 | [GLB](../glb/V218.glb) · [Blend](../blend/V218.blend) | [Moonlight](../src/v218.py) | [Sheet](../renders/V218.png) | 16,878 |
| V318 | [GLB](../glb/V318.glb) · [Blend](../blend/V318.blend) | [Hot spring](../src/v318.py) | [Sheet](../renders/V318.png) | 17,332 |
| V418 | [GLB](../glb/V418.glb) · [Blend](../blend/V418.blend) | [Widow](../src/v418.py) | [Sheet](../renders/V418.png) | 17,348 |

## Drawing choices

**V118** uses the front view's mechanical left arm and right hip point. The red wrap has its own glossy finish. The chest insert is opaque. The main zip follows a curved route from the collar across the chest and down to the top of the overlap. Its 43 teeth are separate metal islands.

**V218** keeps the fan behind the ears. A single cape lies over the shoulders with two long curled panels underneath. The exposed cream returns and their blue leaves use the front view for colour placement. The plait follows the centre line.

**V318** follows the front drawing for the tie on the wearer's left hip. The spiral-cut rose wrap is one continuous sheet with an open side. The embroidered stems, cream border, waist folds and bow are applied over it. Olive swim shorts cover the hips under the wrap. Each sandal rests on two individual wooden blocks.

**V418** follows the front drawing's high front rim and the profile's downward slope behind. The braid clasp sits near the knees. Four small fastenings sit on the back of the waist sash, separate from the clasp. The layered overskirt is open at the back to show the gathered silk.

## Rest fit

The GLBs each have a hardware and a dyed material. V118 also has a patent vinyl material. UVs lie in the unit square. No triangle had zero area in UV or object space. I inspected the four views of each static figure. The listed 41 selected contact checks and eight principal shell checks per plate found no crossings. The shell checks exclude separate appliqués, shoe soles and hardware joined into other pieces.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/check_elf_river.py
```
