"""Rebuild V417's close-range Cinderweald headdress and enamel set from Motion 03."""
from pathlib import Path
import hashlib
import io
import json
import struct
import sys
import numpy as np
from PIL import Image

SOURCE_SHA = '3b5a0b5504136745a66259d703f12844b9c7d00d7651682aa02015e316c26f66'
CROWN = (28, 30, 46, 48)
HEM = tuple(range(5,16))
# Row heights and half-widths in local blade space. The irregular rhythm belongs
# to the live leaves only. Each enamel cell is a smoothed goldsmith's casting.
LIVE = np.array([(0,0), (.09,.13), (.23,.66), (.34,.89), (.38,.82),
                 (.48,1), (.56,.90), (.61,.96), (.76,.61), (.79,.64), (.92,.19), (1,0)])
CAST = np.array([(0,0), (.15,.62), (.32,.94), (.46,1), (.63,.84), (.81,.44), (1,0)])

def unit(a):
    return a / np.linalg.norm(a,axis=-1,keepdims=True)

def atlas():
    """Two 128 x 256 blade fields. Map each ridge and rim to its actual UV contour."""
    y,x = np.mgrid[0:256,0:256] + .5
    metal = x>=128
    u = ((x%128)-64)/55
    t = (y-12)/232
    bound = np.where(metal, np.interp(t,*CAST.T), np.interp(t,*LIVE.T))
    rim = bound - abs(u)
    vein = np.exp(-(u/.036)**2)
    for i,base in enumerate((.13,.25,.38,.50,.61,.72)):
        axis = base + .19*abs(u) + .064*u**2 + np.where(u>0,.015,-.015)
        vein = np.maximum(vein,np.exp(-((t-axis)/(.006-.002*abs(u)))**2)*(1-.55*abs(u)))
    edge = np.clip((.062-rim)*24,0,1)
    gold = np.maximum(vein,edge)
    # A quiet wash on the blades and a darker pool next to the wire on the enamel.
    fleck = np.sin(77*(u+t))*np.cos(51*(t-.33*u))
    wash = (.57+.23*np.sin(7*t+2*u)+.14*np.cos(14*u-5*t)+.06*fleck)
    rgb = np.array([185,50,12]) + wash[...,None]*np.array([74,81,12])
    rgb = np.where(metal[...,None],rgb*[.95,.85,.85],rgb)
    wire = np.where(metal[...,None],[255,207,109],[255,183,59])
    rgb = rgb + (wire-rgb)*gold[...,None]
    roughness = np.where(metal, .19+.13*gold, .52+.08*wash)
    metallic = np.where(metal, .04+.89*gold, 0)
    # Reserve the upper gutter for the back, sides and mounting wires.
    rgb[:7] = [255,201,96]
    metallic[:7] = .92
    roughness[:7] = .33
    mr = np.stack((np.ones_like(t),roughness,metallic),-1)*255
    for arr in (rgb,mr):
        f=io.BytesIO()
        Image.fromarray(arr.clip(0,255).round().astype('u1')).save(f,format='PNG')
        yield f.getvalue()

def material(d,views):
    for name,png in zip(('Cinder colour','Cinder roughness and metal'),atlas()):
        d['bufferViews'].append(dict(buffer=0,byteLength=len(png)))
        views.append(png)
        d['images'].append(dict(name=name,mimeType='image/png',bufferView=len(views)-1))
        d['textures'].append(dict(source=len(d['images'])-1))
    d['materials'].append(dict(name='Cinder leaf and cloisonne',doubleSided=True,
        pbrMetallicRoughness=dict(baseColorTexture=dict(index=len(d['textures'])-2),
                                  metallicRoughnessTexture=dict(index=len(d['textures'])-1))))
    return len(d['materials'])-1

class Geometry:
    def __init__(self):
        self.pos=[]; self.uv=[]; self.shade=[]; self.joints=[]; self.faces=[]

    def point(self,p,j,uv=(.75,.012),rgb=(1,1,1)):
        self.pos.append(p)
        self.uv.append(uv)
        self.shade.append(rgb)
        self.joints.append((j,0,0,0))
        return len(self.pos)-1

    def blade(self,foot,tip,span,n,j,cast,phase):
        # The existing bone pivot, tip and casting eye constrain the entire loft.
        rows = CAST if cast else LIVE
        rgb = (1,.99,.96) if cast else (.98,.87+.13*np.cos(phase),.92)
        front=[]
        for t,width in rows:
            arc=np.sin(t*np.pi)
            mid=foot+(tip-foot)*t
            if not cast:
                mid=mid + span*(.095*np.sin(phase+t*5)*arc)
            row=[]
            for side in (-1,0,1):
                if not width and row:
                    row.append(row[0])
                    continue
                x=side*width
                fold=.0072 if cast else .0043
                p=mid + span*x + n*(fold*arc*(1-abs(side)))
                if not cast:
                    p=p + n*(.0011*x*np.sin(t*7+phase)*arc)
                uv=((192 if cast else 64)+55*x,12+232*t)
                row.append(self.point(p,j,np.array(uv)/256,rgb))
            front.append(row)
        for a,b in zip(front,front[1:]):
            for k in (0,1):
                if a[k]!=a[k+1]:
                    self.faces.append((a[k],a[k+1],b[k]))
                if b[k]!=b[k+1]:
                    self.faces.append((a[k+1],b[k+1],b[k]))
        if not cast:
            return
        # A closed back and a hard bevel catch grazing light on the metal copies.
        ring=[row[0] for row in front]+[row[2] for row in front[-2:0:-1]]
        origin=self.point((foot+tip)*.5-n*.004,j)
        lower=[self.point(self.pos[v]-n*.004,j) for v in ring]
        for k,b in enumerate(ring):
            a=ring[k-1]
            self.faces.append((origin,lower[k-1],lower[k]))
            i0,i1,i2,i3=[self.point(self.pos[v],j) for v in (a,b,lower[k],lower[k-1])]
            self.faces.extend(((i0,i1,i2),(i0,i2,i3)))

    def finish(self):
        v=np.asarray(self.pos)
        tri=np.asarray(self.faces)
        a,b,c=v[tri].transpose(1,0,2)
        normals=np.zeros_like(v)
        np.add.at(normals,tri,unit(np.cross(b-a,c-a))[:,None,:])
        return dict(POSITION=v,NORMAL=unit(normals),TEXCOORD_0=self.uv,COLOR_0=self.shade,
                    JOINTS_0=self.joints,WEIGHTS_0=np.tile([1,0,0,0],(len(v),1)),
                    indices=tri.reshape(-1,1))

def make_mesh(r,i):
    g=Geometry()
    p=r.d['meshes'][i]['primitives'][0]
    s=r.slices[i,0]
    v=r.vertices[s].astype(float)
    names=r.primary[s]
    if i in CROWN:
        for name in sorted(set(names)):
            joint=r.joints.index(name)
            points=v[names==name]
            blades=points[np.sort(np.unique(points,axis=0,return_index=True)[1])]
            root,_,a,tip,b,_,rib=blades
            assert np.linalg.norm(root-r.rest[name][:3,3])<1e-6
            axis=unit(tip-root)
            span=(a-b)*.5
            span-=axis*np.dot(span,axis)
            normal=unit(np.cross(span,axis))
            if np.dot(normal,rib-root)<0:
                normal=-normal
                span=-span
            g.blade(root,tip,span*.63,normal,joint,False,1.67*joint)
    else:
        joint=r.joints.index(names[0])
        assert len(set(names))==1
        for tri in r.get(p['indices']).reshape(3,26,3):
            # In v417.py each plate is four faces, eight sides and a two-face back.
            # Read its triangles instead of assuming exporter vertex duplication.
            base,_,right=v[tri[0]]
            tip=v[tri[1,2]]
            left=v[tri[2,2]]
            span=(right-left)*.5
            axis=unit(tip-base)
            span-=axis*np.dot(span,axis)
            normal=unit(np.cross(span,axis))
            if np.dot(normal,base*[1,0,1])<0:
                normal=-normal
                span=-span
            g.blade(base,tip,span*.9,normal,joint,True,0)
            # Retain the mounting wire geometry and its hard edges.
            remap={k:g.point(v[k],joint) for k in np.unique(tri[14:])}
            g.faces.extend(tuple(remap[k] for k in xyz) for xyz in tri[14:])
    return g.finish()

def build(r):
    d=r.d
    views=[bytes(r.bin[b.get('byteOffset',0):b.get('byteOffset',0)+b['byteLength']])
           for b in d['bufferViews']]
    mat=material(d,views)
    for i in CROWN+HEM:
        p=d['meshes'][i]['primitives'][0]
        p['material']=mat
        for key,data in make_mesh(r,i).items():
            idx=p['indices'] if key=='indices' else p['attributes'][key]
            a=d['accessors'][idx]
            v=np.asarray(data,dtype=r.get(idx).dtype)
            view=a['bufferView']
            assert not a.get('byteOffset') and 'byteStride' not in d['bufferViews'][view]
            assert sum(x['bufferView']==view for x in d['accessors'])==1
            assert np.isfinite(v).all()
            a['count']=len(v)
            if 'min' in a:
                a.update(min=v.min(0).tolist(),max=v.max(0).tolist())
            views[view]=v.tobytes()
    binary=bytearray()
    for b,data in zip(d['bufferViews'],views,strict=True):
        b.update(byteOffset=len(binary),byteLength=len(data))
        binary.extend(data)
        binary.extend(bytes(-len(data)%4))
    d['buffers'][0]['byteLength']=len(binary)
    doc=json.dumps(d,separators=(',',':'),allow_nan=False).encode()
    doc+=b' '*(-len(doc)%4)
    return (struct.pack('<4sIII4s',b'glTF',2,28+len(doc)+len(binary),len(doc),b'JSON')
            +doc+struct.pack('<I4s',len(binary),b'BIN\0')+binary)

def load(wardrobe):
    sys.path.insert(0,str(wardrobe/'portrait/motion'))
    from rig import Rig
    raw=(wardrobe/'portrait/motion/rigged/V417.glb').read_bytes()
    if hashlib.sha256(raw).hexdigest()!=SOURCE_SHA:
        raise ValueError('Expected the V417 Motion 03 mesh. Check source topology before rebasing.')
    return Rig(raw)

if __name__=='__main__':
    root,out=map(Path,sys.argv[1:])
    rig=load(root)
    target=out/'V417.glb'
    if target.resolve().is_relative_to((root/'portrait/motion/rigged').resolve()):
        raise ValueError('Use a separate output directory')
    out.mkdir(parents=True,exist_ok=True)
    target.write_bytes(build(rig))
    print(hashlib.sha256(target.read_bytes()).hexdigest(),target)
