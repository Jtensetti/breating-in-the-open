# Image reconstruction and rig study

A temporary Runpod A100 80 GB ran both models. The studio renders in [the comparison](../proof/Stages.jpg) come from re-imported GLBs. Neither input image is a render of the result.

| Input | TRELLIS.2 raw triangles | After remeshing | UniRig joints | Clips from UniRig |
| --- | ---: | ---: | ---: | ---: |
| V417 | 4,504,574 | 96,114 | 28 | 0 |
| Orrek | 9,466,360 | 97,467 | 53 | 0 |

- **V417** used the first 439 pixels across the original 1,672 × 941 [sheet](../../veyr-wardrobe/images/merefolk/V417.png). OpenCV separated the figure from the paper for conditioning. The held-out back revealed the missing trunk and invented braid. [Profile measurements](trellis_sections.json) from 90,619 reconstructed vertices guided the recut over the right arm. The guide contains a 39 × 17 grid with nulls for missing samples.
- **Orrek** used [a synthetic isolated full-body interpretation](Orrek.webp) of L1–L4 to fill in the legs outside the paintings. The automatic mesh preserved the bulk, stance and twin bronze fittings. It lost most of the glowing fissures. The final model uses separately built stone, cast metal, moving chains and emissive maps. Compare the upper body to the original [L2 painting](../../../docs/plates/L2.webp).
- **Rig decision.** The generated skeletons and skin weights are preserved in the private review bundle. They lack the encounter hooks and action tracks of the authored versions. The game-facing assets keep the existing motion vocabulary. [Results and hashes](results.json) cover both TRELLIS exports and both UniRig merges.

## Run environment

The GPU experiment is optional. The two review models rebuild on CPU with the [local instructions](../README.md).

- [TRELLIS.2](https://github.com/microsoft/TRELLIS.2/tree/75fbf0183001ed9876c8dbb35de6b68552ee08bd) with submodules, PyTorch 2.8.0, CUDA 12.8, Python 3.12, Transformers 4.57.3, FlashAttention 2.8.3 and the CUDA extensions from setup.sh. The [four-billion-parameter model](https://huggingface.co/microsoft/TRELLIS.2-4B) used the 1024 cascade and 2048-pixel maps. Both images supplied alpha. [The encoder adapter](encoder.py) uses the [timm DINOv3 ViT-L/16 release](https://huggingface.co/timm/vit_large_patch16_dinov3.lvd1689m). This is a modified inference path.
- [UniRig](https://github.com/VAST-AI-Research/UniRig/tree/6793c6640ff01c8fb389f3993434124bb43d2933) in a separate Python 3.11 environment with PyTorch 2.8.0, CUDA 12.8, bpy 4.2, spconv-cu126, matching PyG wheels and EGL. Both checkpoints came from [VAST-AI/UniRig](https://huggingface.co/VAST-AI/UniRig). The skin checkpoint references the python-box Box class. The local adjustment allows this class for PyTorch weight loading. No model weights or credentials are bundled.
- [GarmentCode](https://github.com/maria-korosteleva/GarmentCode/tree/3b3c23cff7fb541238da3bfa3dbe8263ab8a97eb) ran in a separate Python 3.11 environment for flat panels. The measured waist and edge coordinates drive the draft.

## Repeat the experiments

Make a clean working directory. Copy this folder's scripts and Orrek.webp there, together with the original V417.png. Install the upstream projects as trellis and unirig in that directory. Use the Python 3.12 environment for study.py. Put the UniRig environment in u311. The class adjustment changes only the disposable UniRig working copy. Use the cited revisions. Numerical results can vary across hardware and dependency builds.

```sh
python encoder.py
python study.py V417 Orrek
sh allow_box.sh
bash rig.sh V417 Orrek
python trellis_sections.py V417-pbr.glb > sections.json
```

For the panel test, use the GarmentCode environment. From the review directory run the following with GARMENT set to its checkout.

```sh
python pattern/measure.py src/winter.py > cuts.json
PYTHONPATH="$GARMENT" python pattern/pattern.py cuts.json skirt.json
```
