# Veyr asset tools

## Working checks

Use the [Godot viewer](fauna/animated/README.md#play-the-clips) to inspect a GLB at normal speed and quarter speed. For a character, start with the corresponding [wardrobe plate](../veyr-wardrobe/catalog.json) and its motion check. For a creature, start with the [bestiary](../../docs/BESTIARY.md) and [mount contacts](../../docs/MOUNTS.md).

- **Geometry and motion.** Blender 4.3.2 renders the exported geometry. The [skin audit](fauna/animated/audit.py) samples the actual GLB animation channels. Godot 4.8 replays them independently. A generated skeleton still needs clips and named contact points.
- **Visual review.** [OpenCV](https://github.com/opencv/opencv) is required for the field-study mask checks. Match pose and lens before comparing silhouettes. The [V417 study](../veyr-wardrobe-3d/portrait/cinder/README.md) uses projected leaf contours from the plate. The [reduced model](../veyr-wardrobe-3d/portrait/cinder/lean/README.md) tests occlusion from multiple directions. Neither test establishes that a whole character looks right in gameplay.
- **Residents.** Reuse the [material and phase library](../veyr-wardrobe-3d/crowd/README.md) on eligible close models. Compare nearby actors with the same base model in the same light. Evaluate distant silhouettes separately. Preserve permanent identities across reloads and keep world travel independent of the animation phase.

## Proposed comparisons

These tools were reviewed and remain outside the build. Keep each experiment in a separate candidate directory so its input, result and baseline stay comparable.

| Tool | First useful comparison | Evidence to keep |
| --- | --- | --- |
| [TRELLIS.2](https://github.com/microsoft/TRELLIS.2) | On a compatible Linux NVIDIA host with at least 24 GB VRAM, try one clean Pibble view. Reserve the side and back views for evaluation. | Match height and camera to [A-05](../../docs/ART_DIRECTION.md). Inspect the back of the coat, contact around the pebble and topology at the paws. |
| [UniRig](https://github.com/VAST-AI-Research/UniRig) | On a CUDA host, compare a generated skeleton and skin weights against Gallopenny. Retarget the same four-beat walk to isolate deformation from motion design. | Compare stance drift, seat motion, joint bends and mane attachment at the same stride. Keep the authored rig until the new one preserves those contacts. |
| [GarmentCode](https://github.com/maria-korosteleva/GarmentCode) | Fit a parametric panel set to the measurements of one adult outfit. Transfer seam IDs and fixed edges. | Check clearance in the plate action and under reversed wind. Map panels to [material responses](../veyr-wardrobe-3d/MECHANICS.md). Gameplay chemistry remains with the simulation. |
| [TexTools](https://github.com/franMarz/TexTools-Blender) | Inspect the live leaves and enamel atlas on V417. | Check island padding and texel density, then render the same angles at smaller mip levels. |
| [BlenderProc](https://github.com/DLR-RM/BlenderProc) | Add depth, normal and part-ID passes to the existing Blender camera poses. | Have OpenCV distinguish a hand obscured by the stone from a hand penetrating it. Confirm suspected intersections with deformed triangles. |

## Optional editor aids

The current builders run in background Blender or Python. [NodeToPython](https://github.com/BrendanParmer/NodeToPython) can capture a reusable artist-authored node group. [Geometry Script](https://github.com/carson-katri/geometry-script) currently targets Blender 5.2 or newer. Test it separately from the 4.3.2 baseline. [fake-bpy-module](https://github.com/nutti/fake-bpy-module) supplies editor type hints and [Blender Development](https://github.com/JacquesLucke/blender_vscode) supports interactive add-on debugging. The [Blender MCP bridge](https://github.com/ahujasid/mcp-for-blender) is useful for interactive control of an open Blender session. The batch tools here require no running bridge.
