"""GarmentCode base layer draft, centimetres. The outer cascades are separate."""
import json,sys,math
from pathlib import Path
from scipy.optimize import brentq
import pygarment as g

rows=json.loads(Path(sys.argv[1]).read_text())
assert len(rows)==20
gather=sum(r[1] for r in rows)/62.56
class Guest(g.Component):
    def __init__(self):
        super().__init__('Winter')
        for i,(l,t,r,b) in enumerate(rows):
            assert l==rows[i-1][2]
            left=lambda x: math.sqrt(l*l-x*x)
            right=lambda x: math.sqrt(r*r-x*x)
            k=brentq(lambda x:math.hypot(t+2*x,left(x)-right(x))-b,0,b*.5)
            p=g.Panel(f'gore_{i:02d}')
            p.edges=g.EdgeSeqFactory.from_verts([-k,-left(k)],[0,0],[t,0],[t+k,-right(k)])
            p.edges.close_loop()
            assert max(abs(p.edges[j].length()-length) for j,length in enumerate((l,t,r,b))) < .00001
            p.interfaces={'a':g.Interface(p,p.edges[0]),'b':g.Interface(p,p.edges[2]),
                          'top':g.Interface(p,p.edges[1],ruffle=gather)}
            p.translate_by([i*26,0,0])
            self.subs.append(p)
        for i,p in enumerate(self.subs):
            self.stitching_rules.append((self.subs[i-1].interfaces['b'],p.interfaces['a']))
out=Guest().assembly().pattern
assert len(out['panels'])==len(out['stitches'])==20
result=dict(description="V417 base skirt, flat pattern study. No seam allowances. Not a simulated garment.",
            unit="cm",pleats=20,front="gore_00",rear="gore_10",waist=62.56,gather_ratio=gather,
            hem=sum(x[3] for x in rows),pattern=out)
Path(sys.argv[2]).write_text(json.dumps(result,indent=2,default=lambda x:x.tolist())+'\n')
print(gather,result['hem'],len(out['stitches']))
