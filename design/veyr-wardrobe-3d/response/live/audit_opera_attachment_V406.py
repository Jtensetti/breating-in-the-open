"""Measure pin anchors, rigid fringe shape and sampled silk/tail clearance
from actual Godot final-note skin matrices. Run inside Blender."""
from pathlib import Path
import json,sys
import numpy as np
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin,tree

def audit(src):
    d=json.loads(src.read_text()); n=len(d['samples']);ids={b['index']:i for i,b in enumerate(d['bones'])}
    names={b['name']:b['index'] for b in d['bones']}
    tf=np.fromfile(src.with_suffix('.f32'),dtype='<f4').reshape(n*2,len(ids),3,4)
    action=np.array([i for i,r in enumerate(d['samples']) if r[0]=='action_V406_final_note'])
    assert len(action)==129
    indices=np.ravel(np.column_stack([2*action,2*action+1])); tf=tf[indices]
    m=d['meshes']['Right copper silk']; verts,faces=worldskin(m,ids,tf)
    pin,fringe=names['pin'],names['fringe']; s=m['surfaces'][0]
    vcount=len(s['vertices'])//3; w=np.array(s['weight']).reshape(vcount,-1); j=np.array(m['bones'])[np.array(s['joint']).reshape(w.shape)]
    anchor=np.flatnonzero(np.sum(w*(j==pin),axis=1)>.999999); assert len(anchor)>0
    metal=m['surfaces'][1]; mc=len(metal['vertices'])//3
    mw=np.array(metal['weight']).reshape(mc,-1); mj=np.array(m['bones'])[np.array(metal['joint']).reshape(mw.shape)]
    assert np.all(np.sum(mw*(mj==fringe),axis=1)>.999999)
    pinmesh,_=worldskin(d['meshes']['Right sunburst pin'],ids,tf)
    shape=verts[:,vcount:]; centered=shape-shape[:,:1]
    distances=np.linalg.norm(centered,axis=2)
    result={'scenario':d['scenario'],'sha256':d['sha'],'samples':len(action),'anchor_vertex_count':len(anchor),'hardware_vertex_count':mc,
       'anchor_pair_max_delta_mm':float(np.linalg.norm(verts[::2,anchor]-verts[1::2,anchor],axis=2).max()*1000),
       'pin_mesh_pair_max_delta_mm':float(np.linalg.norm(pinmesh[::2]-pinmesh[1::2],axis=2).max()*1000),
       'fringe_pair_max_delta_mm':float(np.linalg.norm(shape[::2]-shape[1::2],axis=2).max()*1000),
       'fringe_rigidity_max_radial_difference_mm':float(np.abs(distances-distances[:1]).max()*1000),
       'silk_tail_vertex_surface_clearance_mm':{}}
    for name in ['Tail fan 0','Tail fan 1','Tail fan -1']:
        other,of=worldskin(d['meshes'][name],ids,tf); gaps=[]
        for i in range(len(tf)):
            bv=tree(other[i],of)
            gaps.append(min(bv.find_nearest(Vector(v))[3] for v in verts[i])*1000)
        result['silk_tail_vertex_surface_clearance_mm'][name]={'authored_min':min(gaps[::2]),'candidate_min':min(gaps[1::2]),'minimum_paired_gap_change':float(np.min(np.array(gaps[1::2])-gaps[::2]))}
    assert result['anchor_pair_max_delta_mm']<.01 and result['pin_mesh_pair_max_delta_mm']<.01 and result['fringe_rigidity_max_radial_difference_mm']<.01
    print(json.dumps(result),flush=True);return result
if __name__=='__main__':
    root,out=map(Path,sys.argv[sys.argv.index('--')+1:]); result=[audit(root/('linen-'+s)/'V406.json') for s in ('gust','reverse','still')]
    out.write_text(json.dumps(result,indent=2)+'\n')
