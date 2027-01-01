"""Measure the 20 skirt gores in the GLB builder's original grid. Centimetres."""
import ast, json, sys
from pathlib import Path
import numpy as np
from numpy import pi,cos,sin,clip,exp,stack
source=ast.parse(Path(sys.argv[1]).read_text())
defs=[s for s in source.body if isinstance(s,ast.FunctionDef) and s.name in {'smooth','xyz','skirt'}]
assert len(defs)==3
exec(compile(ast.Module(body=defs,type_ignores=[]),'winter.py','exec'))
def dist(x): return float(np.linalg.norm(np.diff(x,axis=0),axis=-1).sum()*.2)
def side(a): return dist(skirt(a,np.linspace(0,1,48)))
# First panel centred on the front seam. Boundaries lie halfway between neighbouring pleat centres.
rows=[]
for i in range(20):
    a0=(i-.5)*pi/10
    a1=(i+.5)*pi/10
    a=np.linspace(a0,a1,140)
    p=skirt(a,np.linspace(0,1,48)[:,None])
    rows.append([round(n,5) for n in (side(a0),dist(p[0]),side(a1),dist(p[-1]))])
print(json.dumps(rows,indent=None))
