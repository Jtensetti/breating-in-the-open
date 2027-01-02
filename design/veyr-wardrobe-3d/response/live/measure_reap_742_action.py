"""Measure 742's deep reed-cutting action and the layered tail opening.

This uses actual Godot CPU-skinned vertices from the accepted gust trace.  It
does not invent a water plane or reed tool: neither exists in the GLB.
"""
from pathlib import Path
import json,sys,math
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin

def bone(data,name):
 return next(b['index'] for b in data['bones'] if b['name']==name)

def dominant(mesh,global_bones,threshold=.5):
 out=[]
 for s in mesh['surfaces']:
  w=np.asarray(s['weight']).reshape(-1,4);j=np.asarray(s['joint']).reshape(-1,4)
  gj=np.asarray(mesh['bones'])[j]
  out.extend(((w*np.isin(gj,list(global_bones))).sum(1)>threshold).tolist())
 return np.asarray(out,dtype=bool)

def main():
 src,dst=map(Path,sys.argv[sys.argv.index('--')+1:][:2]);d=json.loads(src.read_text())
 assert d['id']=='742' and d['sha']=='f5656cb0c5c6761512480d295970846313869748e66e5746319448947fad1c3c'
 ids={b['index']:i for i,b in enumerate(d['bones'])}
 tf=np.fromfile(src.with_suffix('.f32'),dtype='<f4').reshape(len(d['samples'])*2,len(ids),3,4)
 action=np.asarray([i for i,s in enumerate(d['samples']) if s[0]=='action_742_reap'])
 assert len(action)==129
 authored=action*2;live=authored+1
 hips=tf[authored,ids[bone(d,'hips')],:,3]
 head=tf[authored,ids[bone(d,'head')],:,3]
 axis=head-hips
 bend=np.degrees(np.arctan2(np.linalg.norm(axis[:,[0,2]],axis=1),np.maximum(axis[:,1],1e-8)))
 deepest=int(np.argmax(bend))
 meshes={n:worldskin(d['meshes'][n],ids,tf)[0] for n in (
  'Left rain shingle','Right rain shingle','Left lower tunic','Right lower tunic','White tipped brush')}
 layering={}
 for side in ('Left','Right'):
  upper=meshes[f'{side} rain shingle'][live]
  lower=meshes[f'{side} lower tunic'][live]
  center=hips[:,None,:]
  ur=np.linalg.norm((upper-center)[:,:,[0,2]],axis=2).mean(1)
  lr=np.linalg.norm((lower-center)[:,:,[0,2]],axis=2).mean(1)
  diff=(ur-lr)*1000
  nearest=np.asarray([cKDTree(b).query(a,k=1)[0].min()*1000 for a,b in zip(upper,lower)])
  layering[side.lower()]={'minimum_mean_radial_exterior_mm':float(diff.min()),'deepest_frame_mean_radial_exterior_mm':float(diff[deepest]),'minimum_vertex_clearance_mm':float(nearest.min())}
 brush=meshes['White tipped brush']
 distal=dominant(d['meshes']['White tipped brush'],{bone(d,f'brush_{i:02d}') for i in (4,5,6)},.5)
 assert distal.sum()>100
 tip=brush[live][:,distal]
 lift=(tip[:,:,1].mean(1)-tip[0,:,1].mean())*1000
 obstacle={}
 for name in ('Left rain shingle','Right rain shingle','Left lower tunic','Right lower tunic'):
  other=meshes[name][live]
  gap=np.asarray([cKDTree(b).query(a,k=1)[0].min()*1000 for a,b in zip(tip,other)])
  obstacle[name]={'minimum_mm':float(gap.min()),'deepest_frame_mm':float(gap[deepest])}
 result={'id':'742','source_sha256':d['sha'],'clip':'action_742_reap','frames':len(action),
  'deep_bend':{'deepest_frame':int(d['samples'][action[deepest]][1]),'maximum_head_to_hips_axis_tilt_deg':float(bend.max()),'start_deg':float(bend[0])},
  'upper_shingle_relative_to_lower_panel':layering,
  'live_distal_brush':{'vertices':int(distal.sum()),'peak_mean_vertical_lift_from_start_mm':float(lift.max()),'deepest_frame_lift_mm':float(lift[deepest]),'clearance':obstacle},
  'limits':['The GLB contains no water plane, reeds or cutting tool.','Mean radial ordering is a layer-order proxy, not signed surface penetration.','Clearance is discrete 60 Hz vertex sampling, not continuous collision.']}
 dst.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
