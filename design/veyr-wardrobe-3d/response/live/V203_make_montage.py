"""Create a compact exact-CPU-skinned authored/live inspection montage."""
from pathlib import Path
import json,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin

src,out=map(Path,sys.argv[sys.argv.index("--")+1:])
d=json.loads(src.read_text()); ids={b["index"]:i for i,b in enumerate(d["bones"])}
tf=np.fromfile(src.with_suffix(".f32"),dtype="<f4").reshape(len(d["samples"])*2,len(ids),3,4)
action=[i for i,r in enumerate(d["samples"]) if r[0]=="action_V203_crosswind"]
geo={n:worldskin(m,ids,tf) for n,m in d["meshes"].items()}
peak=[]
for i in action:
    peak.append(max(float(np.linalg.norm(geo[n][0][2*i]-geo[n][0][2*i+1],axis=1).max()) for n in d["parts"][:2]))
sample=action[int(np.argmax(peak))]
allp=np.concatenate([v[0][2*sample:2*sample+2].reshape(-1,3) for v in geo.values()])
lo=allp[:,:2].min(0); hi=allp[:,:2].max(0); scale=min(470/(hi[0]-lo[0]),650/(hi[1]-lo[1]))
im=Image.new("RGB",(1040,760),(28,31,37)); draw=ImageDraw.Draw(im)
palette={"Left cap streamer":(220,58,50),"Right cap streamer":(246,139,41),"Left feelers":(255,215,90),"Right feelers":(255,215,90),"Left fore wing":(92,184,205),"Right fore wing":(92,184,205),"Left hind wing":(73,145,180),"Right hind wing":(73,145,180),"Wind cap":(142,39,45),"Black plait":(25,23,26)}
for take,label in enumerate(("AUTHORED","LIVE 8 DEGREE CROSSWIND")):
    xoff=20+take*510
    tris=[]
    for name,(xyz,faces) in geo.items():
        pts=xyz[2*sample+take]
        color=palette.get(name,(161,143,108))
        for f in faces:tris.append((float(pts[f,2].mean()),pts[f],color))
    for _,p,c in sorted(tris,key=lambda x:x[0],reverse=True):
        q=[(xoff+255+(v[0]-(lo[0]+hi[0])/2)*scale,710-(v[1]-lo[1])*scale) for v in p]
        draw.polygon(q,fill=c)
    draw.text((xoff+16,16),label,fill=(245,245,245))
draw.text((24,734),f"V203 action frame {d['samples'][sample][1]} / 128 | exact paired CPU skin | peak {max(peak)*1000:.3f} mm",fill=(220,220,220))
im.save(out,optimize=True)
print(json.dumps({"sample":d["samples"][sample],"peak_mm":max(peak)*1000,"output":str(out)}))
