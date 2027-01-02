"""Generate Veyr's optional portrait GLBs. Original five-clip game rigs are immutable."""
from pathlib import Path
import math, json, struct, os, sys, re, ctypes, hashlib, io, copy, argparse
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import numpy as np
from PIL import Image
from patterns import PATTERNS
from restore import restore
from groom import groom, strand_atlas, normalize
HERE=Path(__file__).resolve().parent
def read(path):return json.loads(Path(path).read_text())
def glb_read(path):
    raw=Path(path).read_bytes(); n=struct.unpack_from('<I',raw,12)[0]
    assert raw[:4]==b'glTF' and struct.unpack_from('<I',raw,8)[0]==len(raw)
    return json.loads(raw[20:20+n]),raw[28+n:],hashlib.sha256(raw).hexdigest()
types={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}
def arr(d,b,i):
    a=d['accessors'][i];v=d['bufferViews'][a['bufferView']]
    k={'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1,'MAT4':16}[a['type']]
    dtype=np.dtype(types[a['componentType']])
    return np.ndarray((a['count'],k),dtype=dtype,buffer=b,offset=a.get('byteOffset',0)+v.get('byteOffset',0),strides=(v.get('byteStride',k*dtype.itemsize),dtype.itemsize))
def pad(x,c=b'\0'):return x+c*((-len(x))%4)
def pack(d,b,path):
    # Copy only reachable accessors and binary chunks; leave all animation and skin data intact.
    refs=[]
    for sk in d['skins']:refs.append((sk,'inverseBindMatrices'))
    for an in d['animations']:
        for s in an['samplers']:refs.extend([(s,'input'),(s,'output')])
    for m in d['meshes']:
        for p in m['primitives']:
            refs.append((p,'indices'));refs.extend((p['attributes'],k) for k in p['attributes'])
            for t in p.get('targets',[]):refs.extend((t,k) for k in t)
    IDs=sorted(set(x[k] for x,k in refs));remap=dict(zip(IDs,range(len(IDs))))
    for x,k in refs:x[k]=remap[x[k]]
    d['accessors']=[d['accessors'][i] for i in IDs]
    objs=d['accessors']+d.get('images',[]);needed=sorted(set(obj['bufferView'] for obj in objs))
    binary=bytearray();views=[]
    for i in needed:
        v=d['bufferViews'][i];start=v.get('byteOffset',0)
        views.append(dict(v,byteOffset=len(binary)))
        binary.extend(pad(b[start:start+v['byteLength']]))
    remap=dict(zip(needed,range(len(needed))))
    for ob in objs:ob['bufferView']=remap[ob['bufferView']]
    d['bufferViews']=views;d['buffers']=[{'byteLength':len(binary)}]
    js=pad(json.dumps(d,separators=(',',':'),allow_nan=False).encode(),b' ')
    out=struct.pack('<4sIIII',b'glTF',2,28+len(js)+len(binary),len(js),0x4e4f534a)+js+struct.pack('<I4s',len(binary),b'BIN\0')+binary
    path.write_bytes(out);return hashlib.sha256(out).hexdigest()

def extra_view(d,b,buf):
    i=len(d['bufferViews']);d['bufferViews'].append({'buffer':0,'byteOffset':len(b),'byteLength':len(buf)})
    b.extend(pad(buf));return i
def acc(d,b,data,k):
    if k=='indices': data=data.reshape(-1,1)
    typ=5121 if k=='JOINTS_0' else (5123 if data.max()<65535 else 5125) if k=='indices' else 5126
    data=np.asarray(data,dtype=types[typ],order='C')
    assert np.isfinite(data).all()
    v=extra_view(d,b,data.tobytes()); d['bufferViews'][v]['target']=34963 if k=='indices' else 34962
    a={'bufferView':v,'count':len(data),'type':['','SCALAR','VEC2','VEC3','VEC4'][data.shape[1]],'componentType':typ}
    if k=='POSITION':a.update(min=data.min(0).tolist(),max=data.max(0).tolist())
    d['accessors'].append(a);return len(d['accessors'])-1
def writer(d,b,p,attrs,idx):
    p['attributes']={k:acc(d,b,v,k) for k,v in attrs.items()}
    p['indices']=acc(d,b,idx,'indices')
def curvature(attrs,idx):
    # Curvature-aware shared midpoint refinement. UV seams stay split, sharp boundaries stay linear.
    pts=attrs['POSITION']; nor=attrs['NORMAL']; num=len(pts)
    edges=np.sort(idx[:,[[0,1],[1,2],[2,0]]].reshape(-1,2),1)
    edges,inv=np.unique(edges,axis=0,return_inverse=True)
    lo,hi=edges.T
    normal=normalize(nor[lo]+nor[hi]);seg=pts[hi]-pts[lo]
    d0=(nor[lo]*seg).sum(1);d1=(nor[hi]*seg).sum(1)
    offset=(nor[hi]*d1[:,None]-nor[lo]*d0[:,None])*.125
    length=np.linalg.norm(seg,axis=1)
    offset*=np.minimum(1,np.minimum(.0018,length*.065)/np.maximum(1e-10,np.linalg.norm(offset,axis=1)))[:,None]
    # The same geometric edge may be split by hard normals or multiple UV islands.
    _,geom=np.unique(pts,axis=0,return_inverse=True);geom=geom.reshape(-1)
    ge=np.sort(geom[edges],axis=1);_,link,counts=np.unique(ge,axis=0,return_inverse=True,return_counts=True)
    link=link.reshape(-1)
    sumoff=np.zeros((len(counts),3));np.add.at(sumoff,link,offset)
    offset=(sumoff[link]/counts[link,None]).astype('f4')
    offset[((nor[lo]*nor[hi]).sum(1)<.7)|(length<.001)] = 0
    # Block the entire geometric edge if any copy disagrees, is on a boundary, or has opposing face normals.
    blocked=np.zeros(len(counts),bool)
    np.logical_or.at(blocked,link,np.linalg.norm(offset,axis=1)<1e-9)
    occurrences=np.bincount(link[inv.reshape(-1)],minlength=len(counts));blocked |= occurrences!=2
    offset[blocked[link]]=0
    normlen=np.linalg.norm(normal,axis=1)
    normal[normlen<.5]=nor[lo[normlen<.5]]
    mid=(pts[lo]+pts[hi])*.5
    tri=idx.astype('i4'); aa,bb,cc=tri.T
    ef,fg,ge=inv.reshape(-1,3).T+num
    newidx=np.stack([np.stack(t,1) for t in [(aa,ef,ge),(ef,bb,fg),(ge,fg,cc),(ef,fg,ge)]],1).reshape(-1,3)
    ref=np.cross(pts[bb]-pts[aa],pts[cc]-pts[aa])
    for _ in range(4):
        q=np.concatenate([pts,mid+offset])[newidx]
        normalnew=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]).reshape(-1,4,3)
        bad=np.min((normalnew*ref[:,None]).sum(2),axis=1)<.07*(ref*ref).sum(1)
        if not bad.any():break
        blocked[link[inv.reshape(-1,3)[bad]]]=True;offset[blocked[link]]=0
    else:offset[:]=0
    m={'NORMAL':normal,'POSITION':mid+offset}
    weights=attrs['WEIGHTS_0'];js=attrs['JOINTS_0']
    # Preserve the four largest influences, including different joint orders across seams.
    top=int(js.max())+1
    mat=np.zeros((len(lo),max(4,top)),dtype='f4')
    for end in (lo,hi):np.add.at(mat,(np.arange(len(lo))[:,None],js[end]),.5*weights[end])
    ji=np.argsort(-mat,kind='stable',axis=1)[:,:4];we=np.take_along_axis(mat,ji,axis=1)
    ji[we<=1.e-8]=0;we/=np.maximum(1.e-12,we.sum(1,keepdims=True))
    m.update(JOINTS_0=ji.astype('u1'),WEIGHTS_0=we)
    for k,data in attrs.items():
        if k not in m:m[k]=(data[lo]+data[hi])*.5
    return {k:np.concatenate((data,m[k])) for k,data in attrs.items()},newidx,int((np.linalg.norm(offset,axis=1)>.00001).sum())
@lru_cache(None)
def baked_map(path):
    # Keep packed channels for Godot and supply a conventional OpenGL normal for offline viewers.
    a=np.asarray(Image.open(path).convert('RGBA').resize((128,128),Image.Resampling.LANCZOS)).astype('f4')/255
    z=np.sqrt(np.clip(1-((a[:,:,:2]*2-1)**2).sum(2),0,1))
    a[:,:,2]=.5+.5*z
    f=io.BytesIO();Image.fromarray(np.uint8(np.round(a[:,:,:3]*255))).save(f,format='PNG');return f.getvalue()
@lru_cache(None)
def atlas():return strand_atlas()
def add_texture(d,b,data,name):
    v=extra_view(d,b,data)
    im=d.setdefault('images',[]); t=d.setdefault('textures',[])
    im.append({'bufferView':v,'mimeType':'image/png','name':name});t.append({'source':len(im)-1})
    return len(t)-1
def bake(args):
    code,root,material_path,outpath,so,rays,masters,pattern=args
    file=root/'rigged'/(code+'.glb')
    d,buf,digest=glb_read(file)
    ent=read(material_path/'bindings'/('close-'+code[0]+'.json'))['assets'][code]
    assert ent['sha256']==digest,code
    profiles=read(material_path/'profiles.json')['profiles'];people=ent['people']
    rng=np.random.default_rng(int(digest[:16],16))
    master=glb_read(masters/(code+'.glb'))
    master_nodes={n['name']:n for n in master[0]['nodes'] if 'mesh'in n}
    restored=[];tailored=[];fits={}
    if code in PATTERNS:
        td,tb,th=glb_read(pattern/(code+'.glb'))
        assert [d['nodes'][i]['name'] for i in d['skins'][0]['joints']]==[td['nodes'][i]['name'] for i in td['skins'][0]['joints']]
        assert np.allclose(arr(d,buf,d['skins'][0]['inverseBindMatrices']),arr(td,tb,td['skins'][0]['inverseBindMatrices']),atol=.000001,rtol=0.)
        fits={n['name']:td['meshes'][n['mesh']]['primitives'] for n in td['nodes'] if 'mesh'in n}
        # Retain low-cost legs and seats. Prioritise the face and the actual stitched upper layers.
        for n in d['nodes']:
            if 'mesh' not in n or n['name'] not in fits:continue
            if re.search('boot|ankle|leg|gaiter|britches|trousers|breeches|seat|shoe|sock|sole|tail flap|stocking|brush|tail$',n['name'],re.I):continue
            pp=d['meshes'][n['mesh']]['primitives'];qq=fits[n['name']]
            if [d['materials'][p['material']]['name'] for p in pp]!=[td['materials'][p['material']]['name'] for p in qq]:continue
            if code=='713' and n['name']=='Snow overalls':continue
            # A matching label alone does not establish a fit. Some early patterns include
            # extra pieces now attached to separate nodes of the released rig.
            def limits(doc,parts):
                pts=[doc['accessors'][t['attributes']['POSITION']] for t in parts]
                return np.stack((np.min([q['min'] for q in pts],axis=0),np.max([q['max'] for q in pts],axis=0)))
            if np.max(abs(limits(d,pp)-limits(td,qq)))>.05:continue
            if sum(td['accessors'][q['indices']]['count'] for q in qq)>3*41000:continue
            if any(p.get('targets') for p in pp+qq):continue
            if code.startswith('1') and sum(d['accessors'][p['indices']]['count'] for p in pp)>=sum(td['accessors'][q['indices']]['count'] for q in qq):continue
            if any(set(p['attributes'])!=set(q['attributes']) for p,q in zip(pp,qq)):continue
            if any(td['accessors'][q['attributes']['COLOR_0']]['componentType']!=5126 for q in qq if 'COLOR_0' in q['attributes']):continue
            if any(t[3]=='preserve-authored' for t in ent['meshes'][n['name']]):continue
            tailored.append(n['name'])
    X=[];N=[];I=[];pieces=[];eyes=[];nv=0; base=0
    nodeids=[i for i,n in enumerate(d['nodes']) if 'mesh'in n];assert len(nodeids)==len(d['meshes'])
    for nodeid in nodeids:
        node=d['nodes'][nodeid]; name=node['name']
        for j,p in enumerate(d['meshes'][node['mesh']]['primitives']):
            slot=ent['meshes'][name][j]; at={k:arr(d,buf,v) for k,v in p['attributes'].items()}
            idx=arr(d,buf,p['indices']).astype('i4').reshape(-1,3);base+=len(idx)
            if d['materials'][p['material']].get('alphaMode','OPAQUE')!='OPAQUE':continue
            if name in tailored:
                tp=fits[name][j]
                at={k:arr(td,tb,v) for k,v in tp['attributes'].items()}
                idx=arr(td,tb,tp['indices']).astype('i4').reshape(-1,3)
            elif len(d['meshes'][node['mesh']]['primitives'])==1 and not p.get('targets') and slot[3]!='preserve-authored' and slot[1]!='metal':
                found=restore(node,at,idx,master,master_nodes,arr)
                if found is not None:
                    at,idx=found;restored.append(name)
            xyz=at['POSITION'];X.append(xyz);N.append(at['NORMAL']);I.append(idx+nv)
            if re.search(r'eye|gaze|iris|pupil|lens|visor',name,re.I):eyes.append((xyz.min(0),xyz.max(0)))
            pieces.append((nodeid,name,p,at,idx,slot,slice(nv,nv+len(xyz))));nv+=len(xyz)
    X=np.ascontiguousarray(np.concatenate(X),dtype='f4');N=np.ascontiguousarray(np.concatenate(N),dtype='f4')
    I=np.ascontiguousarray(np.concatenate(I),dtype='u4');height=float(np.ptp(X[:,1]))
    assert np.isfinite(X).all() and np.isfinite(N).all() and len(X)==len(N)
    vis=np.zeros(nv,dtype='f4');fn=ctypes.CDLL(str(so)).bake
    assert fn(nv,ctypes.c_void_p(X.ctypes.data),ctypes.c_void_p(N.ctypes.data),len(I),ctypes.c_void_p(I.ctypes.data),ctypes.c_void_p(vis.ctypes.data),rays,768,ctypes.c_float(.085*height))==0
    # Never bake directional lighting. Modulate ambient cavity tint before subdivision.
    b=bytearray(pad(buf));mats={};textures={};hair=[];added=len(I)-sum(len(arr(d,buf,p["indices"]))//3 for ni,n,p,a,i,s,span in pieces);curved=0;verts=0;grooms={};amended=0
    for nodeid,name,p,at,idx,slot,span in pieces:
        ao=vis[span];family=slot[1];pr=profiles[family];override=(slot[3]!='preserve-authored')
        if not override and code!='V108':continue
        if 'targets'in p or 'COLOR_1'in at:continue
        if code=='V108':
            # The single authored body atlas already includes normals and ORM data.
            # Let the original PBR textures show through a neutral vertex occlusion tint.
            at['COLOR_0']=np.ones_like(at['POSITION'])
        if at['COLOR_0'].dtype!='float32':continue
        c=at['COLOR_0'][:,:3]
        if code=='711':
            x,y,z=at['POSITION'].T
            if name=='Mask and ruff':
                # Auburn shadow running from the tear duct to each cheek. A paler bridge.
                shadow=np.exp(-((np.abs(x)-.042)/.032)**2-((y-1.635)/.029)**2)*np.clip((z-.045)*24,0,1)
                c=c*(1-.59*shadow[:,None])
                c=c*np.array([.88,.84,.83])
            elif name=='Tufted ears':
                c=c*(1-.73*np.clip((y-1.74)/.06,0,1)[:,None])
            elif 'channel quilt' in name or 'storm sleeve' in name:
                c=c*np.array([.81,.80,.81])
        weight=.20 if family in ('eye','glass') else (.36 if family=='skin' else .58)
        at['COLOR_0']=np.clip(c*(1-weight*ao[:,None]),0,1).astype('f4')
        if code=='V108':
            # Sample authentic atlas pigments only on authored WindFur UV2.y masks.
            mat=d['materials'][p['material']]['pbrMetallicRoughness']
            im=d['images'][d['textures'][mat['baseColorTexture']['index']]['source']]
            view=d['bufferViews'][im['bufferView']];o=view.get('byteOffset',0)
            pixels=np.asarray(Image.open(io.BytesIO(buf[o:o+view['byteLength']])).convert('RGB'))
            h,w=pixels.shape[:2];u,v=at['TEXCOORD_0'].T
            srgb=pixels[np.clip((v*h).astype(int),0,h-1),np.clip((u*w).astype(int),0,w-1)]/255.
            pigment=np.where(srgb<.04045,srgb/12.92,((srgb+.055)/1.055)**2.4)
            coated=dict(at,COLOR_0=np.asarray(pigment*(1-.5*ao[:,None]),'f4'))
            masked=idx[(at['TEXCOORD_1'][idx,1].min(1)>.35)&(at['POSITION'][idx,1].min(1)>1.70)]
            eye=[(np.array([-.110,1.96,.09]),np.array([.110,2.035,.195]))]
            fibre=groom(people,'Bear head and ruff','fur_bear',coated,masked,ao,rng,height,eye)
        else:
            fibre=groom(people,name,family,at,idx,ao,rng,height,eyes)
        if fibre is not None:
            geometry,fidx,kind=fibre
            hair.append((geometry,fidx));grooms[name]=grooms.get(name,0)+len(fidx)//4
        if name not in tailored and name not in restored and family in ('fur_bear','fur_fox','skin','feather','scale','hair','eye','linen','wool','silk','leather','canvas','composite') and len(idx)>12:
            at,idx,num=curvature(at,idx);curved+=num;added+=len(idx)*3//4
        writer(d,b,p,at,idx);amended+=1;verts+=len(at['POSITION'])
        if not override:continue
        key=(family,slot[2])
        if key not in mats:
            material=copy.deepcopy(d['materials'][p['material']]);material['name']=f'Portrait {family} {slot[2]}'
            material['pbrMetallicRoughness']={'metallicFactor':pr['metallic'],'roughnessFactor':pr['roughness']}
            if slot[2]>0 and pr['normal_strength']>0:
                t=pr['map']
                if t not in textures:textures[t]=add_texture(d,b,baked_map(material_path/'maps'/(t+'.png')),t)
                material['normalTexture']={'index':textures[t],'scale':pr['normal_strength'],'extensions':{'KHR_texture_transform':{'scale':[slot[2],slot[2]]}}}
                ex=d.setdefault('extensionsUsed',[])
                if 'KHR_texture_transform' not in ex:ex.append('KHR_texture_transform')
            mats[key]=len(d['materials']);d['materials'].append(material)
        p['material']=mats[key]
    cards=0
    if hair:
        src=d['nodes'][nodeids[0]]
        assert all(d['nodes'][i]['skin']==src['skin'] for i in nodeids)
        parent=next(n for n in d['nodes'] if nodeids[0] in n.get('children',[]))
        inds=[];num=0
        for attrs,idx in hair:inds.append(idx+num);num+=len(attrs['POSITION'])
        attrs={k:np.concatenate([t[0][k] for t in hair]) for k in hair[0][0]}
        idx=np.concatenate(inds);cards=len(idx)//4
        tex=add_texture(d,b,atlas(),'Veyr fibre tips')
        mat={'name':'Combed fibres','alphaMode':'MASK','alphaCutoff':.42,'doubleSided':True,
             'pbrMetallicRoughness':{'baseColorTexture':{'index':tex},'metallicFactor':0,'roughnessFactor':.76}}
        p={'material':len(d['materials'])};d['materials'].append(mat);writer(d,b,p,attrs,idx)
        parent['children'].append(len(d['nodes']))
        d['nodes'].append({'name':'Portrait fibres','skin':src['skin'],'mesh':len(d['meshes'])})
        d['meshes'].append({'name':'Portrait fibres','primitives':[p]})
    record={'code':code,'source_sha256':digest,'people':people,'base_triangles':base,'portrait_triangles':base+added+4*cards,
            'curved_midpoints':curved,'reworked_surfaces':amended,'cards':cards,'groom_sections':grooms,'mean_cavity':round(float(vis.mean()),5)}
    record['restored']=restored
    if tailored:record.update(tailored=tailored,tailored_sha256=th)
    if restored:record['master_sha256']=master[2]
    d['asset'].setdefault('extras',{})['veyrPortrait']=record
    path=outpath/(code+'.glb')
    record['sha256']=pack(d,b,path);record['bytes']=path.stat().st_size
    print(code,record['portrait_triangles'],curved,cards,flush=True)
    return record
def main():
    if not __debug__:raise RuntimeError('Assertions required for validated exports')
    parser=argparse.ArgumentParser()
    parser.add_argument('--masters',type=Path)
    parser.add_argument('--tailored',type=Path,required=True)
    parser.add_argument('--root',type=Path,required=True);parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--materials',type=Path,default=HERE.parent.parent/'materials');parser.add_argument('--lib',type=Path,required=True)
    parser.add_argument('--jobs',type=int,default=3);parser.add_argument('--rays',type=int,default=36)
    parser.add_argument('plate',nargs='*');a=parser.parse_args()
    if a.out.resolve() in {a.tailored.resolve(),(a.root/'rigged').resolve(),(a.masters or a.root/'glb').resolve()}:
        parser.error('Output must be separate from sources')
    a.out.mkdir(exist_ok=True,parents=True)
    ids=a.plate or sorted(p.stem for p in (a.root/'rigged').glob('*.glb'))
    with ProcessPoolExecutor(a.jobs) as pool:
        out=list(pool.map(bake,[(c,a.root,a.materials,a.out,a.lib.resolve(),a.rays,a.masters or a.root/'glb',a.tailored) for c in ids]))
    (a.out/'portrait.json').write_text(json.dumps({'schema':1,'rays':a.rays,'models':out},indent=1)+'\n')
if __name__=='__main__':main()
