"""Structural and attachment checks for the Winter Guest recut."""
from pathlib import Path
import numpy as np
import struct,json,sys
source=Path(sys.argv[1])
with source.open('rb') as f:
    magic,version,size,n,typ=struct.unpack('<4sIII4s',f.read(20))
    assert magic==b'glTF' and version==2 and size==source.stat().st_size and typ==b'JSON'
    d=json.loads(f.read(n))
    sz,t=struct.unpack('<I4s',f.read(8))
    b=f.read()
    assert t==b'BIN\x00' and len(b)==sz

def read(i):
    a=d['accessors'][i];v=d['bufferViews'][a['bufferView']]
    dt={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
    x=np.frombuffer(b,dtype=dt,offset=v.get('byteOffset',0)+a.get('byteOffset',0),count=a['count']*{'MAT4':16,'VEC3':3,'VEC4':4,'VEC2':2,'SCALAR':1}[a['type']]).reshape(a['count'],-1)
    if a.get('normalized',False):x=x/np.iinfo(x.dtype).max
    assert np.all(np.isfinite(x))
    return x
for i in range(len(d['accessors'])):read(i)
T=V=0
for m in d['meshes']:
    for prim in m['primitives']:
        p={k:read(i) for k,i in prim['attributes'].items()}
        f=read(prim['indices']).reshape(-1,3)
        v=p['POSITION']
        n=p['NORMAL']
        T+=len(f);V+=len(v)
        assert np.min(f)>=0 and np.max(f)<len(v)
        assert np.isclose(p['WEIGHTS_0'].sum(-1),1).all()
        assert p['JOINTS_0'].max()<66
        a,b1,c=v[f].transpose(1,0,2)
        norm=np.linalg.norm(n,axis=1)
        area=np.linalg.norm(np.cross(b1-a,c-a),axis=1)*.5
        assert np.allclose(norm,1,atol=1.e-5) and np.min(area)>1.e-14
# The first row of each live blade is symmetric around its hinge.
# The seven columns and eleven rows are followed by its embossed veins.
from scipy.spatial.transform import Rotation
skin=d['skins'][0]
ids=skin['joints']
assert len(ids)==66
inv=read(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
names=[d['nodes'][i]['name'] for i in ids]
head=names.index('head')
blades={i for i,name in enumerate(names) if name.startswith('leaf_')}
hem={i for i,name in enumerate(names) if name.startswith('hem')}
assert len(blades)==14 and len(hem)==11
def arrays(finish):
    prim=next(p for p in d['meshes'][0]['primitives'] if d['materials'][p['material']]['name']==finish)
    return {k:read(i) for k,i in prim['attributes'].items()}
live=arrays('Leaf')
pivots={}
h_error=[]
for i in sorted(blades):
    sel=live['JOINTS_0'][:,0]==i
    assert np.sum(sel)==185
    p=live['POSITION'][sel][:7].mean(0)
    local=inv[i]@np.r_[p,1.]
    h_error.append(float(np.linalg.norm(local[:3])))
    assert h_error[-1]<1.e-6
    pivots[i]=(inv[head]@np.r_[p,1.])[:3]
# Two enamel earring insets precede forty-eight copies of 9 x 5 vertices.
# The wire runs from the skirt to each pendant. Gold and enamel share
# interpolated sector weights at this join. Every blade is rigid along its drop.
drop=arrays('Fired leaf')
gold=arrays('Gilding')
D=drop['POSITION'][126:].reshape(48,45,3)
g=gold['POSITION']
wire_errors=[]
for n,blade in enumerate(D):
    m=126+n*45
    start=blade[:5].mean(0)
    # The five vertices at the wire tip are centered on the foot of the leaf.
    # Compare sector weights averaged around the wire ring with its center.
    near=np.abs(np.linalg.norm(g-start,axis=1)-.00176)<.000002
    assert np.linalg.norm(g[near].mean(0)-start)<2.e-6
    assert np.count_nonzero(near)>=5
    for attr in ['JOINTS_0','WEIGHTS_0']:
        a=drop[attr][m]
        assert np.array_equal(drop[attr][m:m+45],np.tile(a,(45,1)))
    def weights(p,i):
        return np.bincount(p["JOINTS_0"][i].ravel(),weights=p["WEIGHTS_0"][i].ravel(),minlength=len(ids)).astype(float)
    a=weights(drop,m)
    q=weights(gold,near)/np.count_nonzero(near)
    wire_errors.append(float(abs(a-q).max()))
    assert wire_errors[-1]<.0002
    assert set(drop['JOINTS_0'][m][drop['WEIGHTS_0'][m]>0]).issubset(hem)
clips={}
assert len(d['animations'])==10
for a in d['animations']:
    angles={}
    seen=set()
    for c in a['channels']:
        if c['target']['node'] not in ids:continue
        joint=ids.index(c['target']['node'])
        if joint not in (blades|hem):continue
        typ=c['target']['path']
        sampler=a['samplers'][c['sampler']]
        y=read(sampler['output'])
        if joint in blades and typ=='translation':
            assert np.max(np.linalg.norm(y-pivots[joint],axis=1))<2.e-6
            seen.add(joint)
        if typ=='rotation':
            assert np.allclose(np.linalg.norm(y,axis=1),1.,atol=2.e-5)
            rot=Rotation.from_quat(y)
            angles[joint]=float(np.rad2deg((rot[0].inv()*rot).magnitude()).max())
    assert seen==blades
    def extent(items):
        values=[angles[k] for k in items]
        return [round(min(values),3),round(max(values),3)]
    clips[a['name']]=dict(live=extent(blades),hem=extent(hem))
breeze=clips['action_V417_breeze']
assert breeze['live'][0]>breeze['hem'][1]
print(json.dumps(dict(vertices=V,triangles=T,live_leaves=len(blades),cast_drops=len(D),
    max_rest_hinge_error_m=max(h_error),max_wire_mean_weight_delta=max(wire_errors),
    peak_local_rotation_deg_relative_to_first_key=clips),indent=2))
