"""Rebind dense Foxfolk cubs, Bearfolk and Dust Rider originals for close portraits.

Run in a fresh Blender process. Output is always separate from the wardrobe.
The original riggers supply the skin, UVs, hard fittings and anatomical corrections.
"""
import sys
from pathlib import Path
import bpy

source, output, *plates = sys.argv[sys.argv.index('--') + 1:]
control = '--control' in plates
if control:
    plates.remove('--control')
source = Path(source).resolve()
output = Path(output).resolve()
if output == source or output / 'rigged' == source / 'rigged':
    raise ValueError('Provide a separate output directory')
output.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(source / 'src'))
import finish_fox
import finish_cubs as cubs
import finish_bear_women as bear
import finish_v207 as rider

# All three riggers call the same Fox.save. Their own source paths stay intact.
finish_fox.ROOT = output

def cub_sections(code):
    bpy.ops.wm.open_mainfile(filepath=str(source / 'blend' / (code+'.blend')),
                            load_ui=False, use_scripts=False)
    root = bpy.data.objects[code]
    if code == '723':
        # Keep the sewn turnups, daisy reassignment and divided trouser panels.
        cubs.cuff_mesh(root, cubs.FIT[code][0])
    return root, list(root.children)

def dense_island(name, group, quality):
    # Keep every island. Use the existing rider.fit function during reconstruction.
    return (list(group.p), [face[0] for face in group.polys],
            [face[1] for face in group.polys], [len(face[0]) < 5 for face in group.polys])

if not control:
    cubs.simplify = cub_sections
    bear.reduce = lambda parts, unit: None
    rider.sew = dense_island
    rider.BUDGET = 100000

for code in plates or [*cubs.FIT, *bear.CUT, 'V207']:
    if code in cubs.FIT:
        model = cubs.Cub(code)
    elif code in bear.CUT:
        model = bear.Matron(code)
    elif code == 'V207':
        model = rider.Rider()
    else:
        raise ValueError('Unsupported pattern ' + code)
    model.animate()
    model.save()
    print('EXPORTED', code, flush=True)
