"""Rebind selected original Foxfolk panels with the actual anatomical weights before reduction."""
import sys
from pathlib import Path
src,dst=sys.argv[sys.argv.index('--')+1:]
sys.path.insert(0,str(Path(src).resolve()/'src'))
import finish_vixens as v
import finish_fox
if Path(dst).resolve()==Path(src).resolve():
    raise ValueError('Never export to the source directory')
finish_fox.ROOT=Path(dst).resolve()
finish_fox.ROOT.mkdir(parents=True,exist_ok=True)
v.simplify=lambda code,parts:None
for code in ('711','721','731','741'):
    rig=v.Vixen(code)
    if code=='711':
        # Plate 711 has narrow eyes set deeper into the cheek and tapered brow tufts.
        # Fit each eye along its own oblique axis. Retain the highlight and lid assembly.
        for part in rig.parts:
            if part.name not in ('Gaze','Mask and ruff'):continue
            tr=part.matrix_world.copy()
            inv=tr.inverted()
            for vert in part.data.vertices:
                p=tr@vert.co/rig.unit
                s=1 if p.x>0 else -1
                if part.name=='Gaze':
                    x,y=abs(p.x)-19,p.y+45
                    u=.87*x+.49*y
                    depth=.87*y-.49*x
                    p.x=s*(19+.87*u*.82-.49*depth*.83)
                    p.y=-45+.49*u*.82+.87*depth*.83
                    p.z=822+.78*(p.z-822)
                elif p.z>835 and p.y<0:
                    t=min(1.,(p.z-835)/36)
                    p.y+=t*t*4
                    p.z-=t*3.0
                vert.co=inv@(p*rig.unit)
            part.data.update()
    rig.animate()
    rig.save()
