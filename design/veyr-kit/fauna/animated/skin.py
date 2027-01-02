"""Small GLB skin/clip builder. World bind positions, local pose deltas, metres."""
import json
import struct
from collections import defaultdict
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation

HERE = Path(__file__).resolve().parent
DT = {5121:'u1', 5123:'<u2', 5125:'<u4', 5126:'<f4'}
DIM = {'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}

def unpack(path):
    b = path.read_bytes()
    magic, version, length, n, typ = struct.unpack_from('<4sIII4s', b)
    assert (magic, version, length, typ) == (b'glTF',2,len(b),b'JSON')
    d = json.loads(b[20:20+n])
    assert b[24+n:28+n] == b'BIN\0'
    def read(i):
        a = d['accessors'][i]
        v = d['bufferViews'][a['bufferView']]
        w = DIM[a['type']]
        t = np.dtype(DT[a['componentType']])
        offset = 28+n+v.get('byteOffset',0)+a.get('byteOffset',0)
        stride = v.get('byteStride',w*t.itemsize)
        assert not a.get('sparse') and not a.get('normalized')
        assert v['byteLength'] >= (a['count']-1)*stride+w*t.itemsize+a.get('byteOffset',0)
        return np.ndarray((a['count'],w),dtype=t,buffer=b,offset=offset,strides=(stride,t.itemsize))
    return d,read

def linear(h):
    x = np.array(list(bytes.fromhex(h)))/255
    return np.where(x < .04045, x/12.92, ((x+.055)/1.055)**2.4)

class Rig:
    def __init__(self,name):
        self.name = name
        self.bind, self.parent, self.sockets, self.anim = {}, {}, {}, {}
        self.parts = defaultdict(list)
        self.material = {'Pigment':(.82,0), 'Alloy':(.34,.72), 'Glass':(.21,.12)}
    def joint(self,name,at,parent=None):
        assert name not in self.bind and (not parent or parent in self.bind)
        self.bind[name] = np.asarray(at,dtype=float)
        self.parent[name] = parent
    def local(self,key):
        return self.bind[key] - self.bind.get(self.parent[key],0.)
    def add(self,key,points,normals,colors,indices,mat='Pigment',blend=None):
        p = np.asarray(points)
        c = linear(colors) if isinstance(colors,str) else np.asarray(colors)
        j = np.zeros((len(p),4),dtype='u2')
        w = np.zeros_like(j,dtype='f4')
        j[:,0] = list(self.bind).index(key)
        w[:,0] = 1
        if blend is not None:
            other, factor = blend
            j[:,1] = list(self.bind).index(other)
            w[:,1] = np.clip(factor,0,1)
            w[:,0] = 1-w[:,1]
        self.parts[mat].append((p,normals,np.broadcast_to(c,p.shape),j,w,np.asarray(indices).reshape(-1)))
    def clip(self,name,duration,pose,loop=True,rate=30,**notes):
        count = round(duration*rate)
        frames = [pose(i/count) for i in range(count+1)]
        if loop: frames[-1] = frames[0]
        self.anim[name] = (np.linspace(0,duration,count+1),frames,dict(loop=loop,**notes))
    def save(self):
        data = bytearray()
        d = dict(asset=dict(version='2.0',generator='Veyr / field studies'),scene=0,
                 scenes=[dict(nodes=[0,1])],accessors=[],bufferViews=[],animations=[],materials=[])
        def acc(arr,kind,t=5126,bounds=False):
            arr = np.ascontiguousarray(arr,dtype=DT[t]).reshape(-1,DIM[kind])
            assert np.isfinite(arr).all()
            data.extend(bytes(-len(data)%4))
            v = dict(buffer=0,byteOffset=len(data),byteLength=arr.nbytes)
            a = dict(bufferView=len(d['bufferViews']),componentType=t,type=kind,count=len(arr))
            if bounds:a.update(min=arr.min(axis=0).tolist(),max=arr.max(axis=0).tolist())
            d['accessors'].append(a)
            d['bufferViews'].append(v)
            data.extend(arr.tobytes())
            return len(d['accessors'])-1
        nodes = [dict(name=self.name),dict(mesh=0,skin=0,name=self.name+'Surface')]
        d['nodes']=nodes
        ids = {}
        matrices = []
        for key,at in self.bind.items():
            parent = self.parent[key]
            ids[key]=len(nodes)
            nodes[ids[parent] if parent else 0].setdefault('children',[]).append(len(nodes))
            nodes.append(dict(name=key,translation=self.local(key).tolist()))
            m = np.eye(4)
            m[3,:3] = -at
            matrices.append(m)
        for key,(parent,at) in self.sockets.items():
            nodes[ids[parent]].setdefault('children',[]).append(len(nodes))
            nodes.append(dict(name=key,translation=(at-self.bind[parent]).tolist()))
        assert len(nodes[0]['children'])==1
        d['skins']=[dict(name=self.name+'Rig',joints=list(ids.values()),skeleton=2,
                         inverseBindMatrices=acc(matrices,'MAT4'))]
        primitives=[]
        for mat,blocks in self.parts.items():
            p,n,c,j,w=[np.concatenate(group) for group in list(zip(*blocks))[:5]]
            offsets=np.cumsum([0]+[len(b[0]) for b in blocks])
            idx=np.concatenate([b[5].astype('i8')+off for b,off in zip(blocks,offsets)])
            assert idx.min()>=0 and idx.max()<len(p) and len(idx)%3==0
            attrs = dict(POSITION=acc(p,'VEC3',bounds=True),NORMAL=acc(n,'VEC3'),
                         COLOR_0=acc(np.clip(c,0,1),'VEC3'),JOINTS_0=acc(j,'VEC4',5123),WEIGHTS_0=acc(w,'VEC4'))
            rough, metal = self.material.get(mat,(.42,.14))
            material = dict(name=mat,pbrMetallicRoughness=dict(roughnessFactor=rough,metallicFactor=metal))
            if mat=='Coal':material['emissiveFactor']=[.95,.19,.014]
            primitives.append(dict(attributes=attrs,indices=acc(idx,'SCALAR',5123 if len(p)<65535 else 5125),
                                   material=len(d['materials'])))
            d['materials'].append(material)
        d['meshes']=[dict(name=self.name,primitives=primitives)]
        for label,(times,frames,meta) in self.anim.items():
            time_id=acc(times,'SCALAR',bounds=True)
            a=dict(name=label,channels=[],samplers=[],extras=meta)
            for key,kind in sorted(set().union(*(f.keys() for f in frames))):
                default = [1]*3 if kind=='scale' else [0]*3
                arr = np.array([f.get((key,kind),default) for f in frames],dtype=float)
                if kind=='rotation':
                    arr = Rotation.from_euler('xyz',arr).as_quat()
                    for i in range(1,len(arr)):
                        if arr[i]@arr[i-1]<0:arr[i]*=-1
                elif kind=='translation':
                    arr += self.local(key)
                path = dict(node=ids[key],path=kind)
                a['channels'].append(dict(sampler=len(a['samplers']),target=path))
                a['samplers'].append(dict(input=time_id,output=acc(arr,'VEC4' if kind=='rotation' else 'VEC3')))
            d['animations'].append(a)
        data.extend(bytes(-len(data)%4))
        d['buffers']=[dict(byteLength=len(data))]
        js=json.dumps(d,separators=(',',':'),allow_nan=False).encode()
        js+=b' '*(-len(js)%4)
        head=struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(data),len(js),b'JSON')
        (HERE/(self.name+'.glb')).write_bytes(head+js+struct.pack('<I4s',len(data),b'BIN\0')+data)

class Pose(dict):
    def turn(self,k,x=0,y=0,z=0): self[k,'rotation']=(x,y,z)
    def shift(self,k,x=0,y=0,z=0): self[k,'translation']=(x,y,z)
    def scale(self,k,x=1,y=1,z=1): self[k,'scale']=(x,y,z)
