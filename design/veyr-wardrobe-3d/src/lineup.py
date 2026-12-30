"""Preview one batch at a shared scale from any angle, in the order requested."""
from pathlib import Path
import math,sys
import bpy
from mathutils import Vector
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
from build import setup,render,DIR,WORK
args=sys.argv[sys.argv.index('--')+1:]
lowered='--hood-down' in args
if lowered:args.remove('--hood-down')
codes=args[1:]
if not (1<=len(codes)<=8):raise ValueError('Specify an angle followed by 1–8 IDs')
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
widths=[];figures=[];max_z=0.
for i,code in enumerate(codes):
    path=DIR/'blend'/(code+'.blend')
    with bpy.data.libraries.load(str(path), link=False) as (available,chosen):
        chosen.collections=[next(s for s in available.collections if s.startswith(code+' '))]
    group=chosen.collections[0]
    sc.collection.children.link(group)
    root=next(o for o in group.objects if o.type=='EMPTY')
    if lowered:
        hood=next(o for o in root.children if o.name.startswith('Folding hood'))
        hood.data.shape_keys.key_blocks['Lowered'].value=1.0
    root.rotation_euler.z=math.radians(float(args[0])+(-1)**i*12)
    bpy.context.view_layer.update()
    points=[o.matrix_world@v.co for o in root.children for v in o.data.vertices]
    bounds=min(p.x for p in points),max(p.x for p in points)
    widths.append(max(.54,bounds[1]-bounds[0])+.14)
    figures.append((root,sum(bounds)/2))
    max_z=max(max_z,max(p.z for p in points))
x=-sum(widths)*.5
for (root,cx),w in zip(figures,widths):
    root.location.x=x+w*.5-cx
    x+=w
w=x*2+.11
h=max_z*1.12
setup(round(1200*w/h),1200,max(w,h),max_z*.505,.05,30)
sc.render.image_settings.file_format='JPEG'
sc.render.image_settings.quality=95
WORK.mkdir(exist_ok=True)
render(WORK/(('Veyr-down-' if lowered else 'Veyr-')+'-'.join(args)+'.jpg'))
