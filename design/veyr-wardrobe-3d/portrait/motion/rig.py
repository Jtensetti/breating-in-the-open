"""Small glTF reader for the already validated, single-skin Acting 02 cast."""
import json
import struct
import numpy as np
from scipy.spatial.transform import Rotation

TYPES = {5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1',5120:'i1',5122:'<i2'}
SIZES = dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)

class Rig:
    def __init__(self, raw):
        magic,version,size,n,tag=struct.unpack_from('<4sIII4s',raw)
        if magic!=b'glTF' or version!=2 or len(raw)!=size or tag!=b'JSON':
            raise ValueError('Not a glTF 2 binary')
        self.d=d=json.loads(raw[20:20+n])
        self.bin=memoryview(raw)[28+n:28+n+d['buffers'][0]['byteLength']]
        self.nodes=d['nodes']
        self.roles=d['asset']['extras']['veyr_acting']
        self.name=self.roles['id']
        sk=d['skins'][0]
        self.ids=ids={self.nodes[i]['name']:i for i in sk['joints']}
        self.joints=list(ids)
        self.names={i:k for k,i in ids.items()}
        parent={c:i for i in sk['joints'] for c in self.nodes[i].get('children',[])}
        self.parent={k:self.names.get(parent.get(i)) for k,i in ids.items()}
        self.order=[]
        while len(self.order)<len(ids):
            more=[k for k in ids if k not in self.order and (not self.parent[k] or self.parent[k] in self.order)]
            if not more:raise ValueError('Cyclic hierarchy')
            self.order.extend(more)
        self.ibm=self.get(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float)
        self.rest=dict(zip(ids,np.linalg.inv(self.ibm)))
        self.targets={}
        self.mesh_nodes={n['mesh']:i for i,n in enumerate(self.nodes) if 'mesh' in n}
        joints=np.array(list(ids))
        vs=[];bs=[];ws=[];js=[];mi=[];self.slices={}
        off=0
        for i,m in enumerate(d['meshes']):
            if 'targets'in m['primitives'][0]:
                self.targets[self.mesh_nodes[i]]=m['extras']['targetNames']
            for pi,p in enumerate(m['primitives']):
                a=p['attributes']
                v=self.get(a['POSITION']); j=self.get(a['JOINTS_0']);w=self.get(a['WEIGHTS_0'])
                vs.append(v);js.append(j);ws.append(w)
                bs.append(joints[j[np.arange(len(v)),w.argmax(1)]])
                mi.append(np.full(len(v),i))
                self.slices[i,pi]=slice(off,off+len(v));off+=len(v)
        self.vertices=np.concatenate(vs);self.primary=np.concatenate(bs);self.indices=np.concatenate(js)
        self.weights=np.concatenate(ws);self.mesh_ids=np.concatenate(mi)
        self.actions={a['name']:a for a in d['animations']}
        self.duration={k:max(float(self.get(s['input'])[-1,0]) for s in a['samplers']) for k,a in self.actions.items()}
        self._cache={}
    def get(self,i):
        a=self.d['accessors'][i];b=self.d['bufferViews'][a['bufferView']]
        n=SIZES[a['type']];typ=np.dtype(TYPES[a['componentType']])
        raw=np.ndarray((a['count'],n),dtype=typ,buffer=self.bin,offset=b.get('byteOffset',0)+a.get('byteOffset',0),
                       strides=(b.get('byteStride',typ.itemsize*n),typ.itemsize))
        if a.get('normalized'):return raw.astype(float)/np.iinfo(typ).max
        return raw
    def _values(self,clip,phase,facial):
        a=self.actions[clip];t=np.asarray(phase).reshape(-1)*self.duration[clip];lut={}
        for ch in a['channels']:
            i=ch['target']['node'];kind=ch['target']['path']
            if (kind=='weights')!=facial:continue
            s=a['samplers'][ch['sampler']]
            key=(s['input'],s.get('interpolation','LINEAR'))
            if key not in lut:
                times=self.get(s['input'])[:,0].astype(float)
                k=np.clip(np.searchsorted(times,t+1e-8,side='right')-1,0,len(times)-1)
                j=np.minimum(k+1,len(times)-1)
                f=np.zeros((len(t),1)) if key[1]=='STEP' else np.clip((t-times[k])/np.maximum(1e-12,times[j]-times[k]),0,1)[:,None]
                lut[key]=(k,j,f,len(times))
            k,j,f,n=lut[key]
            arr=self.get(s['output']).reshape(n,-1)
            lo=arr[k];hi=arr[j]
            if kind=='rotation':hi=np.where((lo*hi).sum(1,keepdims=True)<0,-hi,hi)
            yield i,kind,lo+f*(hi-lo)
    def face(self,clip,phase):
        return {i:v for i,_,v in self._values(clip,phase,True)}
    def local(self,clip,phase):
        v={(i,k):x for i,k,x in self._values(clip,phase,False)}
        out={}
        for key,i in self.ids.items():
            n=self.nodes[i]
            mat=np.broadcast_to(np.eye(4),(len(phase),4,4)).copy()
            mat[:,:3,3]=v.get((i,'translation'),n.get('translation',[0,0,0]))
            r=Rotation.from_quat(v.get((i,'rotation'),n.get('rotation',[0,0,0,1]))).as_matrix()
            mat[:,:3,:3]=r*np.array(v.get((i,'scale'),n.get('scale',[1,1,1])))[...,None,:]
            out[key]=mat
        return out
    def sample(self,clip,phase):
        m=self.local(clip,phase)
        for k in self.order:
            p=self.parent[k]
            if p:m[k]=m[p]@m[k]
        return m
