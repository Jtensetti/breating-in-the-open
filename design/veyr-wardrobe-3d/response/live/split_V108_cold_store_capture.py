"""Recover the 44 verified source section labels on V108's single surface."""
from pathlib import Path
import json,sys
import bpy
import numpy as np
studio,path=map(Path,sys.argv[sys.argv.index('--')+1:])
sys.path.insert(0,str(studio/'src'))
import lod_V108 as draft
d=json.loads(path.read_text());assert d['id']=='V108' and d['sha']==draft.EXPECTED and list(d['meshes'])==['V108_body']
source=d['meshes']['V108_body'];s,=source['surfaces'];x=np.asarray(s['vertices']).reshape(-1,3);tri=np.asarray(s['index'],dtype=int).reshape(-1,3)
draft.author();me=bpy.data.meshes.new('godot-corner-correspondence');me.from_pydata([(a,-c,b) for a,b,c in x],[],tri.tolist());me.update();me.calc_loop_triangles();obj=bpy.data.objects.new('capture-body',me)
labels=np.asarray(draft.check_source_geometry(obj));assert len(labels)==len(tri)==15411
result={}
for name,tag in draft.LABELS.items():
 ids,ix=np.unique(tri[labels==tag],return_inverse=True);assert len(ids)>0
 part={'index':ix.reshape(-1).tolist(),'material':s.get('material',{})}
 for key in ['vertices','weight','joint']:part[key]=np.asarray(s[key]).reshape(len(x),-1)[ids].reshape(-1).tolist()
 if len(s.get('colors',[]))==len(x)*4:part['colors']=np.asarray(s['colors']).reshape(len(x),4)[ids].reshape(-1).tolist()
 result[name]={**source,'surfaces':[part]}
d['parts']=['cape']+[p for p in draft.PARTS if p!='cape'];d['moving_count']=1;d['meshes']=result
path.write_text(json.dumps(d,separators=(',',':'))+'\n')
print('Split',len(result),'named sections; moving section cape')
