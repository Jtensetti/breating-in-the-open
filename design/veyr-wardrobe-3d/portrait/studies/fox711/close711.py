"""Compose a 10 m 711 test from the approved rig and detailed winter coat prototype.

Use the 15,296-triangle rig for all clothing, equipment and animation. Select
parent triangles from the smoothed portrait and reserve cards for the silhouette.
"""
from pathlib import Path
import copy, argparse, json
import numpy as np
from build import arr,glb_read,pad,pack,writer,extra_view,normalize
BASE='b337105524e06192143c60c4890c47ffd39ba0469edb3d08e2a455c50c5cca98'
COAT='368550ff3578b7ae8c4b8aabfe8746e7f1fd7d966850b417a95500def1b80566'
def check(ok,label):
    if not ok: raise ValueError(label)
def extract(d,b,name):
    n=next(n for n in d['nodes'] if n['name']==name)
    pp=d['meshes'][n['mesh']]['primitives']
    check(len(pp)==1,'Unexpected slots '+name)
    p=pp[0]
    return p,{k:arr(d,b,v) for k,v in p['attributes'].items()},arr(d,b,p['indices']).reshape(-1,3)
def parent(indices):
    rows=indices.reshape(-1,4,3)
    check(np.array_equal(rows[:,3,:],rows[:,[0,1,2],[1,2,0]]),'Unrecognised subdivision')
    return rows[:,[0,1,2],[0,1,2]]
def compact(a,idx):
    un,m=np.unique(idx,return_inverse=True)
    return {k:v[un].copy() for k,v in a.items()},m.reshape(-1,3)
def face(a,idx):
    # The first four areas are one subdivision deep. Last parts are
    # mouth, whiskers, nose and nostrils. Drop sub-pixel whiskers only.
    regular=parent(idx[:9944])
    check(len(regular)==2486,'Unexpected shell')
    trim=idx[9944:]
    check(len(trim)==1408,'Unexpected face details')
    keep=np.concatenate([regular,trim[:178],trim[544:722],trim[1088:]])
    return compact(a,keep)
def ear(a,idx):
    ear=parent(idx[:5824])
    # The dark border is now baked into the ear dye. Remove its solid piping
    # and keep the original small second nostril, installed in this primitive.
    return compact(a,np.concatenate([ear[:372],ear[728:1100],idx[5824:]]))
def net(a,idx):
    return compact(a,parent(parent(idx)))
def thin(a,count,face_count=18443):
    rng=np.random.default_rng(744017)
    xyz=a['POSITION'].reshape(-1,6,3)
    q=xyz[:,:2].mean(1)
    n=a['NORMAL'].reshape(-1,6,3)[:,:2].mean(1)
    x,y,z=q.T
    # Spread cards over the crown, muzzle border, ear silhouette and cheeks.
    # An anisotropic farthest-point sequence avoids dense clusters and bald gaps.
    dist=np.ones(len(x))*999
    strength=.20+.8*np.exp(-((y-1.602)/.042)**2)*np.minimum(abs(x)/.10,1.)
    strength+=.46*np.exp(-((y-1.688)/.034)**2)
    strength+=.30*(y>1.701)
    strength*=.29+.71*np.clip((z+.068)/.087,0,1)
    strength*=.26+.74*np.clip((y-1.533)/.030,0,1)
    strength*=(z<.120)&(y>1.514)
    strength*=np.clip((1-n[:,2]*n[:,2])*.63+.52,0,1)
    # Fine surface detail in front of the camera comes from the shared normal
    # maps. Use actual low-LOD hair cuts only on the boundary of the character.
    ear_mask=np.arange(len(x))>=face_count
    sides=(abs(x)>.078)&(z<.070)
    rear=(z<-.020)&(y<1.713)
    strength*=ear_mask|sides|rear
    strength*=np.where(ear_mask,.73,1.)
    strength*=rng.uniform(.82,1.18,len(x))
    ids=[]
    for _ in range(count):
        j=np.argmax(dist*strength)
        ids.append(j)
        d=q-q[j]
        dist=np.minimum(dist,np.einsum('ij,ij->i',d,d))
    ids=np.array(ids)
    b={k:v.reshape(-1,6,v.shape[1])[ids].copy() for k,v in a.items()}
    xy=b['POSITION']
    scale=np.where((y[ids]>1.67),1.16,1.49)
    center=xy.reshape(-1,3,2,3).mean(2)
    xy[:]=np.repeat(center,2,axis=1)+(xy-np.repeat(center,2,axis=1))*scale[:,None,None]
    # Keep both ends of each root seated beneath the smooth low-poly surface.
    xy[:,:2]-=.00092*n[ids,None,:]
    # Shorten the expensive flyaway profile where the underlying character
    # occupies only a few tens of screen pixels.
    k=np.clip((np.abs(x[ids])-.080)/.03,0.,1.)
    length=.73+.18*k
    xy[:]=q[ids,None,:]+length[:,None,None]*(xy-q[ids,None,:])
    limit=np.linalg.norm(xy[:,2:]-xy[:,:-2],axis=2).min(1)
    b['TEXCOORD_1'][:,:,0]=np.minimum(1,limit/.01)[:,None]
    check(np.all(y[ids]>1.48),'Unexpected body cards')
    b={k:v.reshape(-1,v.shape[-1]) for k,v in b.items()}
    faces=np.array([[0,1,2],[2,1,3],[2,3,4],[4,3,5]])[None]+6*np.arange(count)[:,None,None]
    return b,faces.reshape(-1,3),int((ids>=face_count).sum())
def tris(d):
    return sum(d['accessors'][p['indices']]['count']//3 for x in d['meshes'] for p in x['primitives'])
def main(source,coat,out):
    d,b,sha=glb_read(source)
    e,c,key=glb_read(coat)
    check(sha==BASE and key==COAT,'Unsupported source pair')
    check(d['skins'][0]['joints']==e['skins'][0]['joints'],'Joint order')
    check(np.array_equal(arr(d,b,d['skins'][0]['inverseBindMatrices']),arr(e,c,e['skins'][0]['inverseBindMatrices'])),'Bind transforms')
    buf=bytearray(pad(b))
    d['textures']=copy.deepcopy(e['textures'])
    d['images']=copy.deepcopy(e['images'])
    for img in d['images']:
        v=e['bufferViews'][img['bufferView']]
        k=v.get('byteOffset',0)
        img['bufferView']=extra_view(d,buf,c[k:k+v['byteLength']])
    d['materials']=copy.deepcopy(e['materials'])
    d['extensionsUsed']=e.get('extensionsUsed',[])
    # Avoid extreme tangent magnification on inherited, discontinuous UVs in
    # the self-contained preview. The Godot adapter supplies its own shading.
    for mat in d['materials']:
        if mat['name'].startswith('Portrait fur_fox'):
            mat.pop('normalTexture',None)
    for nd in d['nodes']:
        if 'mesh' not in nd:continue
        model=next(m for m in e['nodes'] if m['name']==nd['name'])
        pp=d['meshes'][nd['mesh']]['primitives']; qq=e['meshes'][model['mesh']]['primitives']
        check(len(pp)==len(qq),'Unexpected material slot count')
        for p,q in zip(pp,qq):p['material']=q['material']
    for name,reduce in [('Mask and ruff',face),('Tufted ears',ear),('Throat wrap',net)]:
        src,a,i=extract(e,c,name)
        p,_,_=extract(d,b,name)
        writer(d,buf,p,*reduce(a,i))
    # Fit the low-resolution eye assembly with the same local transform as the
    # portrait tailoring pass, leaving the actor's rig and action unchanged.
    p,a,idx=extract(d,b,'Gaze')
    eye=a['POSITION'].copy()
    unit=1.81/910
    side=np.sign(eye[:,0])
    x=abs(eye[:,0])/unit-19
    y=-eye[:,2]/unit+45
    u=.87*x+.49*y
    depth=.87*y-.49*x
    eye[:,0]=side*unit*(19+.87*u*.82-.49*depth*.83)
    eye[:,2]=unit*(45-.49*u*.82-.87*depth*.83)
    eye[:,1]=unit*822+.78*(eye[:,1]-822*unit)
    a['POSITION']=eye
    # Inverse-transpose of the per-eye linear transform.
    axes=np.zeros((len(eye),3,3))
    axes[:,0,0]=.87*.87*.82+.49*.49*.83
    axes[:,0,2]=axes[:,2,0]=side*.87*.49*(.83-.82)
    axes[:,1,1]=.78
    axes[:,2,2]=.49*.49*.82+.87*.87*.83
    a['NORMAL']=normalize(np.einsum('ijk,ik->ij',np.linalg.inv(axes),a['NORMAL']))
    writer(d,buf,p,a,idx)
    budget=18000
    count=(budget-tris(d))//4
    check(count>0,'Shell exceeds budget')
    skin=next(nd['skin'] for nd in d['nodes'] if 'mesh' in nd)
    parent_node=next(nd for nd in d['nodes'] if any('mesh' in d['nodes'][k] for k in nd.get('children',[])))
    old,atlas,_=extract(e,c,'Portrait fibres')
    cards,indices,ears=thin(atlas,count)
    p={'material':old['material']}
    writer(d,buf,p,cards,indices)
    parent_node['children'].append(len(d['nodes']))
    d['nodes'].append({'name':'Portrait fibres','skin':skin,'mesh':len(d['meshes'])})
    d['meshes'].append({'name':'Portrait fibres','primitives':[p]})
    check(tris(d)<=budget,'Triangle cap')
    rec=dict(code='711',source_sha256=sha,coat_parent_sha256=key,people='Foxfolk',base_triangles=15296,
             portrait_triangles=tris(d),cards=count,groom_sections={'Mask and ruff':count-ears,'Tufted ears':ears},coat='winter-711-close-experimental')
    d['asset'].setdefault('extras',{})['veyrPortrait']=rec
    out.mkdir(parents=True,exist_ok=True)
    path=out/'711.glb'
    record=rec.copy()
    record['sha256']=pack(d,buf,path)
    record['bytes']=path.stat().st_size
    (out/'portrait.json').write_text(json.dumps({'schema':1,'models':[record]},indent=2)+'\n')
    print(record)
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ['source','coat','out']:parser.add_argument(name,type=Path)
    main(**vars(parser.parse_args()))
