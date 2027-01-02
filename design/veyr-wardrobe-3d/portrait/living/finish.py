"""Paint the existing Veyr close meshes with directional marks in bind space.

Opaque dyes retain their authored pigments. Only a neutral lightness factor is
applied for local cavities and drybrush compensation. No baked key or rim light.
Never override authored maps, glass, membrane, morph or response-mask channels.
"""
from functools import lru_cache
from io import BytesIO
from pathlib import Path
import copy
import json
import math
import os
import random
import re
import zlib

import numpy as np
from PIL import Image, ImageDraw

from build import arr, acc, writer, extra_view
from groom import normalize, type_for

ROOT = Path(os.environ.get("VEYR_ROOT", Path(__file__).resolve().parents[2]))
# Physical tile widths in metres. Shared bytes embedded once per active tile per GLB.
RECIPES = {
    'fur_fox': ('guard',.112), 'fur_bear': ('guard',.091),
    'fur_trim': ('guard',.083), 'hair': ('guard',.148),
    'feather': ('vane',.112), 'scale': ('scale',.137),
    'canvas': ('fold',.41), 'linen': ('fold',.377), 'wool': ('fold',.349),
    'silk': ('fold',.48), 'embroidery': ('grain',.119),
    'metal': ('alloy',.101), 'hard_shell': ('grain',.19),
    'leather': ('grain',.172), 'wood': ('grain',.145), 'rubber': ('grain',.19),
    'cordage': ('grain',.082), 'foliage': ('vane',.09), 'skin': ('wash',.126)
}


@lru_cache(None)
def tables():
    records = {k:v for path in sorted((ROOT/'materials/bindings').glob('close-*.json'))
               for k,v in json.loads(path.read_text())['assets'].items()}
    assert len(records)==213
    return records, json.loads((ROOT/'materials/profiles.json').read_text())['profiles']


@lru_cache(None)
def tile(kind):
    """Draw a repeating, monochrome glTF pigment tile from analytic strokes."""
    rng = random.Random(1155 + zlib.crc32(kind.encode()))
    un = rng.uniform
    n = {'guard':288, 'fold':320, 'alloy':96, 'grain':160,
         'vane':192, 'scale':192, 'wash':96}[kind]
    img = Image.new("L",(n,n),232)
    pen = ImageDraw.Draw(img)

    def poly(pts,c):
        lo,hi = zip(*pts)
        for dx in ((0,n) if min(lo)<0 else (0,-n) if max(lo)>=n else (0,)):
            for dy in ((0,n) if min(hi)<0 else (0,-n) if max(hi)>=n else (0,)):
                pen.polygon([(round(x+dx),round(y+dy)) for x,y in pts],int(c))

    def stroke(x,y,dx,dy,w,c):
        l = math.hypot(dx,dy)
        a,b = -dy*w/l,dx*w/l
        poly([(x,y),(x+.34*dx+a,y+.34*dy+b),
              (x+.63*dx+.62*a,y+.63*dy+.62*b),(x+dx,y+dy),
              (x+.48*dx-.77*a,y+.48*dy-.77*b)],c)

    if kind=='guard':
        for count,length,width,v in [(795,78,6,56),(1460,52,2.1,69),(1940,31,.85,77)]:
            for i in range(count):
                x,y = un(0,n),un(0,n)
                dy = un(.33,1.21)*length
                dx = dy*(.26*math.sin(4*math.pi*x/n)+un(-.26,.26))
                tone = 255 if rng.random()<.30 else un(244-v,248)
                stroke(x,y,dx,dy,un(.28,1.05)*width,tone)
    elif kind=='fold':
        for count,length,width in [(390,59,12),(540,31,3),(230,12,1.1)]:
            for i in range(count):
                x,y = un(0,n),un(0,n)
                l = length*un(.27,1.19)
                a = rng.choice([.44,-.73,.14])+un(-.28,.28)
                stroke(x,y,l*math.cos(a),l*math.sin(a),width*un(.37,1),
                       rng.choice([211,219,234,240,246,255]))
        for i in range(19):
            x,y = un(0,n),un(0,n)
            l = un(23,83)
            a = rng.choice([.52,-.65])+un(-.34,.34)
            dx,dy = l*math.cos(a),l*math.sin(a)
            stroke(x,y,dx,dy,un(1.7,4.1),un(163,202))
            stroke(x+1,y+3,.83*dx,.83*dy,un(1.4,4.7),255)
    elif kind=='scale':
        for j in range(9):
            for i in range(9):
                x,y = i*24-(j%2)*12, j*24-8
                poly([(x-12,y),(x+12,y),(x+12,y+16),(x,y+27),(x-12,y+16)],190)
                poly([(x-12,y),(x+12,y),(x+10,y+14),(x,y+24),(x-11,y+15)],235)
                stroke(x-9,y+8,15,12,2.5,254)
                stroke(x+10,y+6,-3,11,2,208)
    elif kind=='vane':
        for j in range(n):
            for i in range(4):
                x,y = 24+i*48,j
                g = rng.choice([-1,1])
                stroke(x,y,g*un(12,24),un(-23,-10),un(.4,2),un(188,255))
        for x in range(24,n,48):pen.line((x,0,x,n),248,1)
    else:
        for i in range(int(n*n*.047)):
            x,y = un(0,n),un(0,n)
            length = un(3,24)
            a = .05 if kind=='alloy' else un(-1.3,1.3)
            stroke(x,y,length*math.cos(a),length*math.sin(a),
                   un(.41,2.4),un(208 if kind=='grain' else 217,255))
    raw = np.array(img).astype('f4')
    if kind=='wash':raw=239+(raw-232)*.37
    raw = np.uint8(np.clip(np.round(raw/4)*4,0,255))
    buffer = BytesIO()
    Image.fromarray(raw).save(buffer,format='PNG')
    gain = 1./np.mean(np.power((raw/255.+.055)/1.055,2.4))
    return buffer.getvalue(),float(gain)


def cavities(x,n,tris):
    """Estimate short-range contact with nearby cloth and fur, in bind pose.
    Splat four area samples per face into a grid. Probe beyond the local tangent.
    """
    step = np.ptp(x[:,1])/83.
    grid = (x-x.min(0))/step+8.
    size = tuple(np.ceil(grid.max(0)+10).astype(int))
    mass = np.zeros(size,'f4')
    xyz = grid[tris]
    a,b,c = xyz.transpose(1,0,2)
    wt = .125*np.linalg.norm(np.cross(b-a,c-a),axis=1)
    center = (a+b+c)/3
    for sample in [center,(a+center)*.5,(b+center)*.5,(c+center)*.5]:
        np.add.at(mass,tuple(np.rint(sample).astype(int).T),wt)
    for k in range(3):
        for axis in range(3):
            mass = mass*.5+.25*(np.roll(mass,1,axis)+np.roll(mass,-1,axis))
    q = grid+n*2.7
    i = np.floor(q).astype(int)
    r = q-i
    value = np.zeros(len(x),'f4')
    for corner in range(8):
        offset = np.array([corner&1,(corner>>1)&1,(corner>>2)&1])
        value += mass[tuple((i+offset).T)]*np.prod(np.where(offset,r,1-r),axis=1)
    return np.clip((value-.047)*1.79,0,1)


def charts(v,idx,name,kind,width):
    """Split only the chart seams. Bind-space brush marks follow animated skin."""
    p = v['POSITION']
    a,b,c = p[idx].transpose(1,0,2)
    major = np.abs(np.cross(b-a,c-a)).argmax(1)
    # Share a chart between neighbouring faces with similar normals.
    code = idx.ravel().astype('i4')*3+np.repeat(major,3)
    packed,rev = np.unique(code,return_inverse=True)
    split = packed//3
    axis = packed%3
    x,y,z = p[split].T
    u = np.where(axis==0,-z,x)
    w = np.where(axis==1,z,-y)
    if kind=='guard' and re.search(r'ruff|cheek|muzzle|jaw|guard hair',name,re.I):
        # Incline the growth away from the muzzle and into the ruff.
        radial = np.hypot(x,.011)
        f = np.clip((y-y.min())/max(.014,np.ptp(y)),0,1)
        w = w-.29*radial
        u = np.where(axis==0,u,u+np.tanh(x*33)*(.89*w-.89*w.mean())*(.55+f))
    elif kind=='vane':
        w = w-.25*np.abs(x)
    elif kind=='fold':
        w = w+.012*np.sin(21*u)+.007*np.cos(17*x+12*z)
    out = {k:value[split] for k,value in v.items()}
    uv = np.stack((u,w),1)/width
    out['TEXCOORD_0'] = (uv-np.floor(uv.mean(0))).astype('f4')
    return out,rev.reshape(idx.shape)


def tufts(v,idx,name,kind,budget,height,rng,eyes):
    """Anchor a thin taper in the underlying face and interpolate its influences."""
    p = v['POSITION']
    a,b,c = p[idx].transpose(1,0,2)
    area = np.linalg.norm(np.cross(b-a,c-a),axis=1)
    n = normalize(v['NORMAL'][idx].sum(1))
    pos = (a+b+c)/3
    tail = bool(re.search('tail|brush',name,re.I))
    ear = bool(re.search(r'\bears?\b',name,re.I))
    ok = (area>1e-6)&(v['COLOR_0'][idx,:3].max((1,2))>.035)
    if not tail:
        ok &= (pos[:,1]>height*.45)
        for low,high in eyes:
            ok &= ~(((pos>=low-[.012,.013,.012])&(pos<=high+[.012,.012,.07])).all(1))
        if not ear and kind in ('fox','bear'):
            ok &= (np.abs(pos[:,0])>.035*height)|(pos[:,2]<.007*height)
    density = np.where(ok,area*(.22+.78*np.abs(n[:,0])),0)
    if not density.any() or not budget:return v,idx,0
    chosen = rng.choice(len(idx),size=budget,p=density/density.sum())
    src = idx[chosen]
    bary = rng.dirichlet([1.3,1.3,1.3],budget)
    def sample(k):return (v[k][src]*bary[:,:,None]).sum(1)
    roots = sample('POSITION')
    normal = normalize(sample('NORMAL'))
    direction = np.tile([0.,-1.,-.51],(budget,1))
    if kind in ('bear','fox') and not tail:
        direction[:,0] = np.tanh(33*roots[:,0])*(1.47 if kind=='fox' else .74)
        direction[:,1] = 1.2 if ear else (-.26 if kind=='fox' else -.83)
        direction[:,2] = -.77 if kind=='fox' else -.48
    direction += rng.normal(0,.15,direction.shape)
    cross = normalize(np.cross(direction,normal))
    flow = normalize(np.cross(normal,cross))
    length = rng.uniform(.72,1.32,(budget,1))*height*(.020 if tail else .006 if ear else .0123)
    width = rng.uniform(.096,.23,(budget,1))*cross*length
    root = roots-.085*length*normal
    tip = roots+length*(flow+.35*normal)
    pts = np.stack((root-width,root+width,tip),axis=1)
    # A single taper follows the same root even during fast articulated turns.
    joints = v['JOINTS_0'][src].reshape(budget,-1)
    weights = (v['WEIGHTS_0'][src]*bary[:,:,None]).reshape(budget,-1)
    table = np.zeros((budget,max(4,int(joints.max())+1)))
    np.add.at(table,(np.arange(budget)[:,None],joints),weights)
    ji = np.argsort(-table,axis=1,kind='stable')[:,:4]
    we = np.take_along_axis(table,ji,axis=1)
    we /= we.sum(1,keepdims=True)
    ji[we==0]=0
    extra = {'POSITION':pts.reshape(-1,3),'NORMAL':np.repeat(normal,3,axis=0),
             'JOINTS_0':np.repeat(ji,3,axis=0),'WEIGHTS_0':np.repeat(we,3,axis=0)}
    tint = np.repeat(sample('COLOR_0'),3,axis=0)
    tint[:,:3]*=np.tile(np.array([[.80],[.95],[1.16]]),(budget,1))
    extra['COLOR_0'] = np.clip(tint,0,1)
    uv = sample('TEXCOORD_0')
    extra['TEXCOORD_0'] = (uv[:,None,:]+np.array([[-.028,0],[.028,0],[0,.18]])).reshape(-1,2)
    emitted = len(p)+np.arange(3*budget).reshape(-1,3)
    return ({k:np.concatenate((a,extra[k].astype(a.dtype))) for k,a in v.items()},
            np.vstack((idx,emitted)),budget)


def components(data,idx):
    # Welding is used only for grouping. All original seams survive filtering.
    _,back=np.unique(np.round(data['POSITION'],6),axis=0,return_inverse=True)
    links=back.reshape(-1)[idx]
    key=np.arange(back.max()+1)
    for _ in range(32):
        old=key.copy()
        np.minimum.at(key,links,key[links].min(1)[:,None])
        key=key[key]
        if np.array_equal(old,key):break
    return key[links[:,0]]


def retain(data,idx,mask):
    ids,inv=np.unique(idx[mask],return_inverse=True)
    return {k:x[ids] for k,x in data.items()},inv.reshape(-1,3)


def soften_ruff(jobs,rng):
    # The five radial tubes on either side of the snout and seven chin tubes
    # are an older sculpting convention shared only by this adult topology.
    # Recover the actual skull radius and rig scale rather than stamping the
    # driver's face on a character with different proportions.
    names={q[5]:i for i,q in enumerate(jobs)}
    if 'Guard hair and throat' not in names or 'White jaw and tapered muzzle' not in names:return 0
    ia=names['Guard hair and throat']; ib=names['White jaw and tapered muzzle']
    av,af=jobs[ia][1:3];bv,bf=jobs[ib][1:3]
    a=components(av,af);b=components(bv,bf)
    tags,counts=np.unique(a,return_counts=True)
    tags2,counts2=np.unique(b,return_counts=True)
    if np.sum(counts==476)!=1 or np.sum(counts2==32)!=10:return 0
    skull=av['POSITION'][af[a==tags[counts==476][0]]]
    m=skull[:,:,1].max()/868.
    rx=np.abs(skull[:,:,0]).max()/m
    throat=[tag for tag in tags[counts==26] if av['POSITION'][af[a==tag],1].mean()/m<800]
    if len(throat)!=7 or not 37<rx<62:return 0
    mask_a=~np.isin(a,throat)
    mask_b=~np.isin(b,tags2[counts2==32])
    va,fa=retain(av,af,mask_a)
    vb,fb=retain(bv,bf,mask_b)
    joint=int(bv['JOINTS_0'][bv['WEIGHTS_0']>0][0])
    # Draw a broad, connected wash over the lower skull before adding cut edges.
    pos=va['POSITION']/m
    x,y,z=pos.T
    growth=np.clip((809-y+.15*np.abs(x))/15,0,1)*np.clip((z-2)/23,0,1)
    cream=np.array([.985,.812,.596])
    va['COLOR_0'][:,:3]+=growth[:,None]*(cream-va['COLOR_0'][:,:3])*.83
    # Draw a dark crease up to the eye rather than extending feathers across it.
    temple=np.exp(-((np.abs(x)-20)/18)**2-((y-819)/15)**2)*np.clip((z-15)/27,0,1)
    underside=np.exp(-((y-777)/14)**2)*np.clip((z-7)/22,0,1)
    va['COLOR_0'][:,:3]*=1-.56*temple[:,None]-.43*underside[:,None]
    x,y,z=(vb['POSITION']/m).T
    # Carry the warm, shaded eye line across the outer edge of the bridge.
    bridge=np.clip((825-y)/20.,0,1)*np.clip((y-795)/8.,0,1)*np.clip((np.abs(x)-4)/16,0,1)
    vb['COLOR_0'][:,:3]*=1-bridge[:,None]*np.array([.28,.44,.49])
    # Follow the cheek normal and fan out, with shorter hairs near the eyes.
    # Each tapered sliver starts under the skin and inherits its root normal.
    count=404
    side=np.where(np.arange(count)%2,1,-1)
    angle=rng.uniform(.39,1.66,count)
    y=rng.uniform(782,814,count)
    steps=[776,788,800,811,822]
    sx=np.interp(y,steps,[31,42,rx,rx,46])
    sz=np.interp(y,steps,[34,45,50,51,49])
    dz=np.interp(y,steps,[15,8,5,4,5])
    n=np.stack((side*np.sin(angle),np.zeros(count),np.cos(angle)),1)
    outward=np.stack((side*np.cos(angle),np.zeros(count),-np.sin(angle)),1)
    roots=n*np.stack((sx-2,y*0,sz-2),1)+np.stack((y*0,y,dz),1)
    length=rng.uniform(10,21,(count,1))
    fall=np.interp(y,[782,792,803,814],[-.92,-.59,-.34,-.03])
    down=np.array([[0,1,0]])
    flow=normalize(outward*.85+down*(fall+rng.uniform(-.24,.24,count))[:,None]+.64*n)
    tips=roots+length*flow
    w=normalize(np.cross(flow,n))*rng.uniform(1.3,4.2,(count,1))
    point=np.stack((roots-w,roots+w,tips),1).reshape(-1,3)*m
    mix=np.clip((y-802+rng.uniform(-5,5,count))/8,0,1)
    coat=cream+(np.array([.63,.133,.026])-cream)*mix[:,None]
    coat*=rng.uniform(.81,1.11,(count,1))
    coat*=np.interp(y,[782,790,798,812],[.5,.75,1.,.8])[:,None]
    rgb=np.clip((coat[:,None,:]*np.array([.7,.87,1.16])[None,:,None]).reshape(-1,3),0,1)
    extra={'POSITION':point,'NORMAL':np.repeat(n,3,axis=0),'COLOR_0':rgb,
           'JOINTS_0':np.tile([joint,0,0,0],(3*count,1)),
           'WEIGHTS_0':np.tile([1.,0.,0.,0.],(3*count,1)),
           'TEXCOORD_0':np.zeros((3*count,2))}
    ff=np.arange(count*3).reshape(-1,3)+len(vb['POSITION'])
    vb={k:np.concatenate((v,extra[k].astype(v.dtype))) for k,v in vb.items()}
    # Break the straight neckline with tips. Anchor to the neck weights,
    # including the chest blend below the tilt pivot.
    nlocks=90
    theta=rng.uniform(-.72,.72,nlocks)
    y=rng.uniform(762,781,nlocks)
    arc=np.stack((np.sin(theta),np.zeros(nlocks),np.cos(theta)),1)
    right=np.stack((np.cos(theta),np.zeros(nlocks),-np.sin(theta)),1)
    h=np.interp(y,[743,763,784],[35,36,39])
    z=np.interp(y,[743,763,784],[36,37,42])
    center=np.interp(y,[743,763,784],[1,5,7])
    roots=arc*np.stack((h-2,y*0,z-2),1)+np.stack((y*0,y,center),1)
    edges=right*rng.uniform(1.7,4.7,(nlocks,1))
    fall=rng.uniform(12,21,(nlocks,1))*(1-.38*np.abs(theta[:,None]))
    tips=roots+arc*rng.uniform(4.5,8,(nlocks,1))+np.array([[0,-1.,0]])*fall
    tips+=right*rng.uniform(-5,5,(nlocks,1))
    fringe=np.stack((roots-edges,roots+edges,tips),1).reshape(-1,3)*m
    idx=np.argmin(((va['POSITION'][None,:,:]-fringe[:,None,:])**2).sum(2),axis=1)
    c=np.array([.78,.574,.407])*rng.uniform(.8,1.15,(nlocks,1))
    c=np.clip((c[:,None,:]*np.array([.57,.79,1.21])[None,:,None]).reshape(-1,3),0,1)
    extra={'POSITION':fringe,'NORMAL':np.repeat(arc,3,axis=0),'COLOR_0':c,
           'JOINTS_0':va['JOINTS_0'][idx],'WEIGHTS_0':va['WEIGHTS_0'][idx],
           'TEXCOORD_0':np.zeros((3*nlocks,2))}
    fa=np.vstack((fa,np.arange(nlocks*3).reshape(-1,3)+len(va['POSITION'])))
    va={k:np.concatenate((v,extra[k].astype(v.dtype))) for k,v in va.items()}
    count+=nlocks
    for j,v,f in [(ia,va,fa),(ib,vb,np.vstack((fb,ff)))]:
        old=jobs[j]
        jobs[j]=(old[0],v,f,None,*old[4:])
    return count


def apply(d,b,code):
    if code=='V115':return {'painted':0,'tufts':0,'tiles':0}
    records,profiles = tables()
    item = records[code]
    # The source may have other variants such as animated eye masks appended.
    # Only touch the original named slots. Never loosen a source binding on mismatch.
    source = bytes(b)
    jobs=[];eyes=[];xyz=[];normals=[];tri=[];nv=0
    for node in d['nodes']:
        if 'mesh' not in node:continue
        name=node['name']
        slots=item['meshes'].get(name,[])
        for j,prim in enumerate(d['meshes'][node['mesh']]['primitives']):
            data={k:arr(d,source,u) for k,u in prim['attributes'].items()}
            face=arr(d,source,prim['indices']).reshape(-1,3).astype('i4')
            x=data['POSITION'];xyz.append(x);normals.append(data['NORMAL']);tri.append(face+nv)
            span=slice(nv,nv+len(x));nv+=len(x)
            if j>=len(slots):continue
            label,key,repeat,policy=slots[j]
            mat=d['materials'][prim['material']]
            if key=='eye' or re.search('gaze|socket|iris|visor|lens',name,re.I):
                eyes.append((x.min(0),x.max(0)))
                continue
            if label!=mat['name']:raise ValueError((code,name,j,mat['name'],label))
            if code=='V108':
                # Single authored normal + colour + metallic atlas. Only add
                # a neutral cavity multiplier, leaving both UV sets unchanged.
                jobs.append((prim,data,face,span,'atlas',name,None))
                continue
            if (policy=='preserve-authored' or key not in RECIPES or prim.get('targets')
                or 'COLOR_1' in data or 'COLOR_0' not in data or data['COLOR_0'].dtype!='float32'
                or 'baseColorTexture' in mat.get('pbrMetallicRoughness',{})):
                continue
            kind=type_for(item['people'],name,key)
            jobs.append((prim,data,face,span,key,name,kind))
    if not jobs:raise ValueError('No paintable surfaces in '+code)
    positions=np.concatenate(xyz)
    height=float(np.ptp(positions[:,1]))
    faces=np.concatenate(tri)
    ao=cavities(positions,np.concatenate(normals),faces)
    # Reserve the strongest silhouette change for fur. Plumes and curls
    # already have modelled blades, so they receive fewer supplemental tips.
    score=np.array([(0 if not kind else
                    2.8 if re.search('ruff|cheek|guard hair',name,re.I) else
                    2.1 if re.search('tail|brush',name,re.I) else
                    .6 if re.search('muzzle|jaw',name,re.I) else 1.0)*len(face)**.4
                    for _,_,face,_,_,name,kind in jobs])
    max_tips={'Bearfolk':570,'Foxfolk':610,'Birdfolk':193}.get(item['people'],128)
    available=max(0,min(max_tips,18000-len(faces)))
    allocation=np.floor(score*available/max(1.,score.sum())).astype(int)
    rng=np.random.default_rng(zlib.crc32(code.encode()))
    swept=soften_ruff(jobs,rng) if item['people']=='Foxfolk' else 0
    memo={};mats={};tips=swept;map_bytes=0
    for (prim,data,face,span,key,name,kind),count in zip(jobs,allocation):
        if key=='atlas':
            tone=np.repeat((1-.49*ao[span])[:,None],3,1)
            prim['attributes']['COLOR_0']=acc(d,b,tone,'COLOR_0')
            continue
        pattern,scale=RECIPES[key]
        payload,gain=tile(pattern)
        if pattern not in memo:
            images=d.setdefault('images',[]);textures=d.setdefault('textures',[])
            images.append(dict(name='Veyr '+pattern,mimeType='image/png',bufferView=extra_view(d,b,payload)))
            textures.append(dict(source=len(images)-1));memo[pattern]=len(textures)-1
            map_bytes+=len(payload)
        mat_key=(prim['material'],key)
        if mat_key not in mats:
            m=copy.deepcopy(d['materials'][prim['material']])
            m['name']='Veyr painted '+key
            pbr=m.setdefault('pbrMetallicRoughness',{})
            pbr.update(baseColorTexture={'index':memo[pattern]},metallicFactor=profiles[key]['metallic'],
                       roughnessFactor=profiles[key]['roughness'])
            d['materials'].append(m)
            mats[mat_key]=len(d['materials'])-1
        prim['material']=mats[mat_key]
        factor=.32 if key=='skin' else .59 if key=='metal' else .53
        tone=(1-factor*ao[span])*gain if span is not None else np.full(len(data['POSITION']),gain*.9)
        c=data['COLOR_0'].copy()
        # Respect the hue of saturated dyes instead of clipping the brightest channel.
        c[:,:3]*=np.minimum(tone,1./np.maximum(c[:,:3].max(1),1e-5))[:,None]
        data['COLOR_0']=np.clip(c,0,1)
        v,idx=charts(data,face,name,pattern,scale)
        if kind and count>0 and set(v)=={'POSITION','NORMAL','TEXCOORD_0','COLOR_0','JOINTS_0','WEIGHTS_0'}:
            v,idx,nt=tufts(v,idx,name,kind,int(count),height,rng,eyes)
            tips+=nt
        writer(d,b,prim,v,idx)
    return dict(painted=len(jobs),tufts=tips,tiles=len(memo),paint_bytes=map_bytes,swept=swept)
