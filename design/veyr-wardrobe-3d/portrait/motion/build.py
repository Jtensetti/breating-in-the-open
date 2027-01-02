"""Produce a separate cast from the immutable Acting 02 GLBs. No client changes."""
import argparse,copy,struct,json,os
from pathlib import Path
from hashlib import sha256
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.spatial.transform import Rotation
from rig import Rig,SIZES
from direction import direct
from gesture import greeting,idle
from travel import travel
import hands

class Writer:
    def __init__(self,r):
        self.r=r;self.d=copy.deepcopy(r.d)
        self.data=bytearray(r.bin)
        self.known={}
    def add(self,a,kind,limits=False,attr=False):
        a=np.ascontiguousarray(a,dtype='<f4').reshape(-1,SIZES[kind])
        if not np.isfinite(a).all():raise ValueError('Nonfinite output')
        b=a.tobytes()
        key=(kind,limits,attr,b)
        if key in self.known:return self.known[key]
        buf=self.data;buf+=bytes(-len(buf)%4)
        view={'buffer':0,'byteOffset':len(buf),'byteLength':len(b)}
        if attr:view['target']=34962
        acc={'bufferView':len(self.d['bufferViews']),'componentType':5126,'count':len(a),'type':kind}
        if limits:acc.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        buf.extend(b)
        self.d['bufferViews'].append(view)
        i=len(self.d['accessors']);self.d['accessors'].append(acc);self.known[key]=i
        return i
    def bake(self,world,face,kind,duration,phase):
        anim={'name':kind,'channels':[],'samplers':[]}
        time=self.add(phase*duration,'SCALAR',True)
        ends=self.add([0,duration],'SCALAR',True)
        def record(node,path,v,ty):
            ti=time
            if np.max(np.abs(v-v[:1]))<2e-7:
                ti=ends;v=v[[0,0]]
            anim['channels'].append({'sampler':len(anim['samplers']),'target':{'node':node,'path':path}})
            anim['samplers'].append({'input':ti,'output':self.add(v,ty),'interpolation':'LINEAR'})
        inv={k:np.linalg.inv(m) for k,m in world.items()}
        for k,i in self.r.ids.items():
            parent=self.r.parent[k]
            m=world[k] if not parent else inv[parent]@world[k]
            rot=m[:,:3,:3]
            scl=np.linalg.norm(rot,axis=1)
            q=Rotation.from_matrix(rot/scl[:,None,:]).as_quat()
            change=np.sum(q[1:]*q[:-1],axis=1)<0
            q[1:]*=np.cumprod(np.where(change,-1,1))[:,None]
            record(i,'translation',m[:,:3,3],'VEC3')
            record(i,'rotation',q,'VEC4')
            record(i,'scale',scl,'VEC3')
        for i,arr in face.items():record(i,'weights',arr,'SCALAR')
        return anim
    def encode(self):
        self.d['buffers'][0]['byteLength']=len(self.data)
        self.data+=bytes(-len(self.data)%4)
        s=json.dumps(self.d,separators=(',',':'),ensure_ascii=False).encode()
        s+=b' '*(-len(s)%4)
        return struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(self.data),len(s),b'JSON')+s+struct.pack('<I4s',len(self.data),b'BIN\0')+self.data

def cast_one(args):
    src,dest,plate,meta=args;code=plate['id']
    raw=(src/(code+'.glb')).read_bytes()
    if sha256(raw).hexdigest()!=meta['sha256']:raise ValueError('Source mismatch '+code)
    r=Rig(raw)
    assert r.name==code
    p=direct(plate,r.roles)
    for k in ('walk','run'):
        stride=p['stride']*r.rest['hips'][1,3]*(1.66 if k=='run' else 1.)
        p[k+'_m_s']=round(float(stride/p[k+'_s']),6)
    w=Writer(r)
    w.d['asset']['generator']='Veyr / Individual motion 03'
    w.d['asset']['extras']['veyr_acting']=p
    controls=hands.prepare(r,w)
    actions=[]
    for kind,clock,n in [('greeting','greeting',180),('idle-loop','idle',120),('walk-loop','walk',100),('run-loop','run',100),('turn','turn',72)]:
        phase=np.linspace(0,1,n+1)
        if kind=='greeting':world,face=greeting(r,p,phase)
        elif kind=='idle-loop':world,face=idle(r,p,phase)
        else:world,face=travel(r,p,phase,kind)
        face.update(hands.animate(controls,p,phase,kind))
        if kind.endswith('-loop'):
            for a in list(world.values())+list(face.values()):
                if np.max(abs(a[-1]-a[0]))>.0001:raise ValueError(f'{code} {kind} loop seam')
                a[-1]=a[0]
        actions.append(w.bake(world,face,kind,p[clock+'_s'],phase))
    for a in w.d['animations']:
        seconds=r.duration[a['name']]
        if not a['name'].startswith('action_'):
            a['name']='source-'+a['name'].replace('-loop','')
        # Clear all grip changes on entering an archived animation.
        for node,ctrl in controls.items():
            a['channels'].append({'sampler':len(a['samplers']),'target':{'node':node,'path':'weights'}})
            a['samplers'].append({'input':w.add([0,seconds],'SCALAR',True),'output':w.add(np.zeros((2,2*len(ctrl))),'SCALAR'),'interpolation':'LINEAR'})
        actions.append(a)
    # Four hoods are manually controlled in Acting 02. Key their authored
    # defaults explicitly so a previous user pose cannot leak into a take.
    for a in actions:
        used={c['target']['node'] for c in a['channels'] if c['target']['path']=='weights'}
        for i in sorted(set(r.targets)-used):
            node=r.nodes[i]
            if node['name']!='Folding hood':raise ValueError((code,i))
            base=node.get('weights',r.d['meshes'][node['mesh']]['weights'])
            seconds=max(w.d['accessors'][s['input']]['max'][0] for s in a['samplers'])
            a['channels'].append({'sampler':len(a['samplers']),'target':{'node':i,'path':'weights'}})
            a['samplers'].append({'input':w.add([0,seconds],'SCALAR',True),'output':w.add([base,base],'SCALAR'),'interpolation':'LINEAR'})
    w.d['animations']=actions
    out=w.encode();test=Rig(out)
    for label in test.actions:
        tracks=test.face(label,[0.0,1.0])
        for i,k in test.targets.items():
            track=tracks[i]
            if track.shape!=(2,len(k)):raise ValueError((code,label,i,track.shape,k))
    for old in r.actions:
        label=old if old.startswith('action_') else 'source-'+old.replace('-loop','')
        assert abs(test.duration[label]-r.duration[old])<1e-6
        assert test.actions[label]['channels'][:len(r.actions[old]['channels'])]==r.actions[old]['channels']
        assert test.actions[label]['samplers'][:len(r.actions[old]['samplers'])]==r.actions[old]['samplers']
    assert test.joints==r.joints and test.parent==r.parent and len(test.actions)==10
    assert np.array_equal(test.vertices,r.vertices) and np.array_equal(test.weights,r.weights)
    assert test.bin[:len(r.bin)]==r.bin
    path=dest/(code+'.glb');temp=path.with_suffix('.tmp')
    temp.write_bytes(out);temp.replace(path)
    return code,{'source':meta['sha256'],'sha256':sha256(out).hexdigest(),'bytes':len(out),'palm_tracks':len(controls),'direction':p}
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path,help='Acting 02 rigged folder')
    parser.add_argument('target',type=Path,help='Separate output directory')
    parser.add_argument('ids',nargs='*')
    parser.add_argument('--catalog',type=Path,default=Path(__file__).resolve().parents[3]/'veyr-wardrobe/catalog.json')
    parser.add_argument('--manifest',type=Path,default=Path(__file__).resolve().parents[1]/'acting/build.json')
    parser.add_argument('--jobs',type=int,default=4)
    a=parser.parse_args()
    src=a.source.resolve();dest=a.target.resolve()/'rigged'
    if src==dest:raise ValueError('Separate output required')
    dest.mkdir(parents=True,exist_ok=True)
    plates=json.loads(a.catalog.read_bytes())['plates']
    manifest=json.loads(a.manifest.read_bytes())['models']
    assert len(plates)==213 and {v['id'] for v in plates}==set(manifest)
    if a.ids and set(a.ids)-set(manifest):raise ValueError('Unknown IDs')
    work=[(src,dest,t,manifest[t['id']]) for t in plates if not a.ids or t['id'] in a.ids]
    result={}
    with ProcessPoolExecutor(max_workers=a.jobs) as pool:
        for i,(code,meta) in enumerate(pool.map(cast_one,work)):
            result[code]=meta
            if i%10==0:print(i+1,code,flush=True)
    (a.target/'build.json').write_text(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=1)+'\n')
    print('Built',len(result),'GLBs')
if __name__=='__main__':main()
