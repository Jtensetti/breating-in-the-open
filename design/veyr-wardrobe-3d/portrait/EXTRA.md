### Dense cub, bear and rider patterns

Use Blender 5.3.1 with the wardrobe directory as the working directory. Set `D` to a separate, writable scratch folder, such as `D=$(mktemp -d)`. Reuse that same folder for the four other tailored Foxfolk. The two commands containing `--control` or `/raw` are intentional. The former regenerates three ordinary rigs as a numerical control. The latter preserves their original pattern detail.

```sh
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 -P portrait/hero/tailor_extra.py -- "$PWD" "$D" 723 733 811 821 841 V207
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 -P portrait/hero/tailor_extra.py -- "$PWD" "$D/raw" 713 743 831
blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 -P portrait/hero/tailor_extra.py -- "$PWD" "$D/controls" --control 713 743 831
python3 portrait/hero/rebind_extra.py "$PWD/rigged" "$D"
```

Pass `--tailored "$D/rigged"` to the portrait builder and audit. Bind pose and animation data in the final portraits come from the accepted motion assets. The supplementary scripts retain the tailored turnup and daisy correction on 723, and use the original Dust Rider island fitting without its row reduction. The original 713 trousers and snow overalls have different hardware slots from their high-detail patterns and stay at the regular starting resolution.

In the 713, 743 and 831 inputs the accepted rig and new Blender export differ by more than 1e-6 in a few accessory bind matrices. The three unreduced exports first have to match the unmodified control bind matrices exactly. Rebinding the denser geometry to the accepted animation rig also requires the same topology of the skeleton, named nodes, ordered skin joints and material slots. The measured maximum change in local bone space was 0.000000849 m across all positively weighted vertices. The intermediate GLBs retain hashes of the accepted, dense and control files and their measured differences. The final rig validation tolerance is unchanged.
