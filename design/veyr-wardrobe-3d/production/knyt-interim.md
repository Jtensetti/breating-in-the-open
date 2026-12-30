# Three Knytling fittings

[Shared cut](../src/knyt_interim.py) · [Fit checks](../src/check_knyt_interim.py) · [Measurements](knyt-interim-checks.json)

| Study | Pattern | Rest assets | Views | Triangles |
| --- | --- | --- | --- | ---: |
| S102 | [The Charge Master](../src/s102.py) | [Blend](../blend/S102.blend) · [GLB](../glb/S102.glb) | [Four angles](../renders/S102.png) | 14,296 |
| S202 | [The Saddler’s Seal](../src/s202.py) | [Blend](../blend/S202.blend) · [GLB](../glb/S202.glb) | [Four angles](../renders/S202.png) | 16,228 |
| S402 | [Chair of the Shipping Company](../src/s402.py) | [Blend](../blend/S402.blend) · [GLB](../glb/S402.glb) | [Four angles](../renders/S402.png) | 17,834 |

## Drawing decisions

S102 follows the high side view of the battery. The Y webbing comes down between the shoulder blades. A short casing and a raised buckle give the coiled tail space to roll below. The amber goggles use open rings so the eyes stay legible. The cyan strip has its own emissive material. The patches on the yellow sleeves use fixed pastel colours.

S202 uses one fan with alternating dark and ivory sectors and three blue drops per side. The two ribbons run down from the rear knot. I split the coat under the belt, centred the tail between the points and placed a matched pair of small gold horses on the front.

S402 carries the ruby pin on the wearer's left, with two strings of pearls on the crossing drape. I chose a high ship on the back and carried the return low enough to expose all three sails. Two omitted panels and a raised metal surround form the vent. The long plume curves over the dark pleats toward the wearer's left.

## Checks at rest

I inspected front, side, rear and opposite side renders for each model. The checked meshes have UVs within the unit square and no collapsed UV triangles. The selected 35 pairs and the nonadjacent faces of eight surfaces per model returned no crossings. This leaves intended contacts such as the pin, bezel and straps in place. The GLBs here show the standing fit. Each moving version lives separately in the rigged directory.
