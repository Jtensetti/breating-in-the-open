"""Rebuild Guardian 941's intersecting optical layers into one fitted surface.
Exact material-partition trial input. All other primitives, skin and clips preserved.
Coordinates are glTF metres, +Z anterior, +Y up.
"""
from pathlib import Path
import copy,sys,struct,json
import numpy as np
from refine_nape_342 import decode,digest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'materials'))
from build_library import accessor
EXPECTED='9415c2b242a56c61362925847e0520b6d653035d44933c1113e64a79d1abe170'
def linear(s):
    v=np.array([int(s[i:i+2],16)/255 for i in (0,2,4)])
    return np.where(v<.04045,v/12.92,((v+.055)/1.055)**2.4)
def build(source,out,report):
    raw=source.read_bytes();assert digest(raw)==EXPECTED and source.resolve()!=out.resolve()
    d,b=decode(raw);old=copy.deepcopy(d);oldbin=bytes(b)
    mi=next(n['mesh'] for n in d['nodes'] if n['name']=='Portrait')
    ps=d['meshes'][mi]['primitives'];assert len(ps)==4
    eye=ps[3];a=eye['attributes'];arrays={k:accessor(d,b,i).copy() for k,i in a.items()}
    J,W=arrays['JOINTS_0'],arrays['WEIGHTS_0'];assert len(np.unique(J,axis=0))==len(np.unique(W,axis=0))==1 and W[0,0]==1
    skin=ps[0];P=accessor(d,b,skin['attributes']['POSITION']);C=accessor(d,b,skin['attributes']['COLOR_0'])
    tri=accessor(d,b,skin['indices']).reshape(-1,3)
    face=tri[np.all(np.linalg.norm(C[tri,:3]-linear('8f4931'),axis=2)<.0002,axis=1)]
    f=P[face];f=f[(f[:,:,1].max(1)>1.70)&(f[:,:,1].min(1)<1.746)&(f[:,:,2].max(1)>.067)]
    # Only the main skin profile contributes to fitting; the eyelid and brow
    # tubes stay independent and are not moved to hide contact.
    def face_depth(x,y):
        A=f[:,0,:2];U=f[:,1,:2]-A;V=f[:,2,:2]-A;Q=np.array([x,y])-A
        det=U[:,0]*V[:,1]-U[:,1]*V[:,0];mask=np.abs(det)>1e-10
        a=np.divide(Q[:,0]*V[:,1]-Q[:,1]*V[:,0],det,out=np.zeros_like(det),where=mask)
        c=np.divide(U[:,0]*Q[:,1]-U[:,1]*Q[:,0],det,out=np.zeros_like(det),where=mask)
        mask &= (a>=-1e-6)&(c>=-1e-6)&(a+c<=1+1e-6)
        dep=f[:,0,2]+a*(f[:,1,2]-f[:,0,2])+c*(f[:,2,2]-f[:,0,2])
        return float(dep[mask].max()) if mask.any() else .075
    n=24;vertices=[];colors=[];uv=[];indices=[];records=[]
    for side in (-1,1):
        cx=.0385;cy=1.7244
        def inside(x,y):
            u=(x-.014)/.052
            if not 0<u<1:return False
            return abs(y-(1.722+.004*u)) <= .0108*np.sin(np.pi*u)**.80
        def point(r,t):
            x=cx+r*np.cos(t);y=cy+r*np.sin(t)
            assert inside(x,y) or r>=.008
            u=np.clip((x-.014)/.052,0,1)
            amp=.0108*np.sin(np.pi*u)**.80
            v=np.clip(.5+(y-(1.722+.004*u))/(2*max(amp,1e-6)),0,1)
            analytic=.099-.018*u+.0075*np.sin(np.pi*u)*np.sin(np.pi*v)
            depth=face_depth(side*x,y)
            z=max(analytic,depth+.00065)+.0018*max(0,1-(r/.013)**2)
            return [side*x,y,z]
        start=len(vertices);vertices.append(point(0,0));colors.append(linear('211914'));uv.append([.5,.5])
        for r,base in [(0.0032,'211914'),(.0044,'2d2119'),(.0048,'79532e'),(.0068,'a27742'),(.0084,'66472d'),(.0091,'30251f'),(.00955,'cfb7a3'),(None,'cbb4a4')]:
            for j in range(n):
                t=2*np.pi*j/n
                lo,hi=0.,.04
                for _ in range(24):
                    m=(lo+hi)/2
                    if inside(cx+m*np.cos(t),cy+m*np.sin(t)):lo=m
                    else:hi=m
                rr=lo*.975 if r is None else min(r,lo*.97)
                v=point(rr,t);vertices.append(v);uv.append([.5+side*rr*np.cos(t)/.055,.5+rr*np.sin(t)/.025])
                color=linear(base)
                if base=='a27742':color=color*(.84+.16*np.cos(t*7))
                # One restrained painted catchlight, not a second intersecting sphere.
                if r==.0032 and j in ((9,10) if side==1 else (2,3)):color=linear('d8c6a9')
                colors.append(color)
        for j in range(n):indices.append([start,start+1+j,start+1+(j+1)%n])
        for k in range(7):
            s=start+1+k*n;e=s+n
            for j in range(n):
                h=(j+1)%n;indices.extend([[s+j,e+j,e+h],[s+j,e+h,s+h]])
        if side==-1:
            for a0 in indices[-(n+7*2*n):]:a0[1],a0[2]=a0[2],a0[1]
        q=np.array(vertices[start:]);records.append({'side':side,'span_mm':(np.ptp(q,axis=0)*1000).tolist(),'min_skin_surface_clearance_mm':min((p[2]-face_depth(p[0],p[1]))*1000 for p in q)})
    V=np.array(vertices,dtype=np.float32);T=np.array(indices,dtype=np.int64)
    cross=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]])
    # Clamping multiple color rings can make coincident contour points: omit
    # degeneracies, keep the same continuous outer aperture.
    valid=np.linalg.norm(cross,axis=1)>1e-10;T=T[valid];cross=cross[valid]
    assert (cross[:,2]>0).all()
    N=np.zeros_like(V);np.add.at(N,T[:,0],cross);np.add.at(N,T[:,1],cross);np.add.at(N,T[:,2],cross)
    used,inv=np.unique(T,return_inverse=True);T=inv.reshape(-1,3);V=V[used];N=N[used];N/=np.linalg.norm(N,axis=1)[:,None]
    col=np.array(colors,dtype=np.float32)[used]
    if arrays['COLOR_0'].shape[1]==4:col=np.column_stack([col,np.ones(len(col),np.float32)])
    vals={'POSITION':V,'NORMAL':N,'COLOR_0':col,'TEXCOORD_0':np.array(uv,dtype=np.float32)[used],'JOINTS_0':np.tile(J[0],(len(V),1)),'WEIGHTS_0':np.tile(W[0],(len(V),1))}
    def append(accid,data,target):
        ar=np.ascontiguousarray(data);b.extend(b'\0'*((-len(b))%4));vi=len(d['bufferViews']);d['bufferViews'].append({'buffer':0,'byteOffset':len(b),'byteLength':ar.nbytes,'target':target});b.extend(ar.tobytes())
        ac=copy.deepcopy(old['accessors'][accid]);ac.update(bufferView=vi,byteOffset=0,count=len(ar))
        if 'min'in ac:ac['min']=ar.reshape(len(ar),-1).min(0).tolist()
        if 'max'in ac:ac['max']=ar.reshape(len(ar),-1).max(0).tolist()
        idx=len(d['accessors']);d['accessors'].append(ac);assert np.array_equal(accessor(d,b,idx).reshape(ar.shape),ar)
        return idx
    eye['attributes']={k:append(a[k],np.asarray(v,dtype=arrays[k].dtype),34962) for k,v in vals.items()}
    eye['indices']=append(eye['indices'],T.reshape(-1,1).astype(accessor(old,oldbin,old['meshes'][mi]['primitives'][3]['indices']).dtype),34963)
    b.extend(b'\0'*((-len(b))%4));d['buffers'][0]['byteLength']=len(b)
    c=copy.deepcopy(d);c['meshes'][mi]=old['meshes'][mi];c['buffers']=old['buffers']
    for k in ('bufferViews','accessors'):c[k]=c[k][:len(old[k])]
    assert c==old and b[:len(oldbin)]==oldbin
    j=json.dumps(d,separators=(',',':'),ensure_ascii=False).encode();j+=b' '*((-len(j))%4)
    output=struct.pack('<4sII',b'glTF',2,28+len(j)+len(b))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(b),b'BIN\0')+b
    out.write_bytes(output);result={'source_sha256':EXPECTED,'candidate_sha256':digest(output),'scope':'Portrait eye primitive only; one continuous optical surface per eye, rigid head bind and all other original data unchanged','vertices':len(V),'triangles':len(T),'removed_old_optical_triangles':69,'apertures':records,'preserved_original_binary':len(oldbin),'all_other_scene_data_unchanged':True}
    report.write_text(json.dumps(result,indent=2)+'\n');print(result)
if __name__=='__main__':build(*map(Path,sys.argv[1:]))
