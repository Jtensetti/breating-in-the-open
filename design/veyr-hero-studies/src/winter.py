"""V417 Winter Guest. A full recut using only the Cinder skeleton and motion curves.
Coordinates are the local drafting grid of the illustrated wardrobe plate.
Positive X is her left, positive Y down, positive Z toward the viewer.
Run python winter.py <cinder/candidate/V417.glb> <output/V417.glb>.
"""
import io,sys,struct,json,hashlib
from pathlib import Path
from functools import lru_cache
import numpy as np
from numpy import sin,cos,pi,sqrt,exp,clip,stack
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.ndimage import gaussian_filter
from PIL import Image

source, dest = map(Path,sys.argv[1:3])
if hashlib.sha256(source.read_bytes()).hexdigest()!='2bdd061a788612a51cd948b42601469ab5c405eef83db0109fd6ec6a56cff1b7':
    raise ValueError('Expected the V417 Cinder candidate as motion source')
with source.open('rb') as f:
    f.seek(12)
    n=struct.unpack('<I',f.read(4))[0]
    f.seek(20)
    old=json.loads(f.read(n))
    f.read(8)
    origin=bytearray(f.read())
skin=old['skins'][0]
joints={old['nodes'][n]['name']:i for i,n in enumerate(skin['joints'])}
assert old['nodes'][123]['extras']['plate']=='V417' and len(joints)==66
SCALE=0.002
A=np.asarray
unit=lambda v: v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1.e-12)
def col(c):
    if type(c)!=str:return A(c)
    return (np.array(list(bytes.fromhex(c)))/255.)**2.2
def xyz(*arr):
    return stack(np.broadcast_arrays(*arr),-1)
def smooth(t):
    t=clip(t,0,1)
    return t*t*(3-2*t)
def gauss(x,y,cx,cy,dx,dy):
    return exp(-((x-cx)/dx)**2-((y-cy)/dy)**2)
def ramp(t,p):
    return np.interp(t,np.arange(len(p))/(len(p)-1),p)
def side(s):
    return '.L' if s>0 else '.R'
def curve(points,n):
    t=np.linspace(0,1,n)
    return CubicSpline(np.linspace(0,1,len(points)),points,bc_type='natural')(t)
rnd=np.random.default_rng(4117)
mat={}
def material(name,c,rough=.52,metal=0,tex=None):
    mat[name]=dict(name=name,doubleSided=True,pbrMetallicRoughness=dict(baseColorFactor=[*col(c),1.],roughnessFactor=rough,metallicFactor=metal))
    if tex is not None:mat[name]['pbrMetallicRoughness']['baseColorTexture']=dict(index=tex)
material('Glaze','ffffff',.48)
material('Silk','ffffff',.45,.08)
material('Sable','ffffff',.54)
material('Eye enamel','ffffff',.24)
material('Gilding','f3bf67',.39,.58)
material('Old gold','c08a42',.38,.55)
material('Fired leaf','efbda9',.33,.16)
material('Leaf','ffffff',.48)
material('Livery','ffffff',.66,.08,0)
material('Brocade','ffffff',.52,.23,1)
material('Hide','ffffff',.49,.18,2)

# A distinct material primitive in a single skin for each finish. Extra
# primitives hold the face and hand morphs with independent animation curves.
batches={}
active='Guest'
parse=lambda c: col(c) if isinstance(c,str) else np.asarray(c)
def grid(pos,finish,bone,tint='ffffff',rev=False,loop=False,uv=None,deform=None):
    pos=A(pos)
    m,n=pos.shape[:2]
    assert pos.shape==(m,n,3)
    J,W=bone(pos) if callable(bone) else ([joints[bone]],[1])
    ids=np.arange(m*n).reshape(m,n)
    nxt=np.roll(ids,-1,1)
    a=ids[:-1];b=nxt[:-1];c=nxt[1:];d=ids[1:]
    tri=stack([a,b,c,a,c,d],-1)
    if not loop:tri=tri[:,:-1]
    tri=tri.reshape(-1,3)
    tx=np.roll(pos,-1,axis=1)-np.roll(pos,1,axis=1) if loop else np.gradient(pos,axis=1)
    ty=np.gradient(pos,axis=0)
    normal=unit(np.cross(tx,ty))
    if rev:normal=-normal
    else:tri=tri[:,::-1]
    P=pos.reshape(-1,3)*[SCALE,-SCALE,SCALE]+[0,930*SCALE,0]
    N=normal.reshape(-1,3)*[1,-1,1]
    C=np.broadcast_to(parse(tint),pos.shape).reshape(-1,3)
    data={'POSITION':P,'NORMAL':N,'COLOR_0':C}
    if uv is not None:data.update(TEXCOORD_0=np.broadcast_to(uv,(m,n,2)).reshape(-1,2))
    if deform is not None:
        for i,de in enumerate(deform):
            data['m'+str(i)]=np.broadcast_to(de,pos.shape).reshape(-1,3)*[SCALE,-SCALE,SCALE]
    for k,j,dtype in [('JOINTS_0',J,np.uint8),('WEIGHTS_0',W,np.float32)]:
        ar=np.zeros((m,n,4),dtype)
        ar[:,:,:A(j).shape[-1]]=j
        if k=='WEIGHTS_0':ar/=ar.sum(-1,keepdims=True)
        data[k]=ar.reshape(-1,4)
    B=batches.setdefault((active,finish),[[],[],0])
    B[0].append(data)
    B[1].append(tri+B[2]);B[2]+=m*n
def tube(p,r,finish='Gilding',bone='head',tint='ffffff',n=6,draw=0,guide=(0,0,1),aspect=1.,stripe=None,deform=None):
    p=A(p)
    if draw:p=curve(p,draw)
    t=np.linspace(0,1,len(p))
    r=ramp(t,r) if np.ndim(r) else np.full_like(t,r)
    tangent=unit(np.gradient(p,axis=0))
    u=np.cross(tangent,guide)
    if np.min(np.linalg.norm(u,axis=1))<.045:u=np.cross(tangent,[.72,.31,-.7])
    u=unit(u)
    v=unit(np.cross(tangent,u))
    a=np.arange(n)*2*pi/n
    pos=p[:,None]+r[:,None,None]*(cos(a)[None,:,None]*u[:,None]+sin(a)[None,:,None]*v[:,None]*aspect)
    if stripe is not None:tint=parse(tint)*stripe(t[:,None],a[None,:])[...,None]
    if finish in ['Hide','Livery','Brocade']:uv=xyz(a[None,:]*.2,t[:,None])
    else:uv=None
    grid(pos,finish,bone,tint,loop=True,uv=uv,deform=deform(pos) if deform else None)
    return pos
def gem(p,r,finish='Gilding',bone='head',tint='ffffff',n=9,m=7):
    a=2*pi*np.arange(n)/n
    t=np.linspace(-pi/2+.006,pi/2-.006,m)[:,None]
    pos=xyz(cos(t)*sin(a),sin(t),cos(t)*cos(a))*r+p
    grid(pos,finish,bone,tint,loop=True)
def write():
    buf=bytearray()
    accessors=[]
    views=[]
    meshes=[];nodes=old['nodes'][:66]
    def view(b):
        views.append(dict(buffer=0,byteOffset=len(buf),byteLength=len(b)))
        buf.extend(b)
        while len(buf)%4:buf.append(0)
        return len(views)-1
    def acc(x,code=5126,bounds=False,normalized=False):
        x=np.ascontiguousarray(x,dtype={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[code])
        assert np.isfinite(x).all()
        a=dict(bufferView=view(x.tobytes()),componentType=code,count=len(x),type=('SCALAR' if x.ndim==1 else 'VEC'+str(x.shape[1])))
        if bounds:
            a.update(min=x.min(axis=0).tolist(),max=x.max(axis=0).tolist())
        if normalized:a.update(normalized=True)
        accessors.append(a)
        return len(accessors)-1
    @lru_cache(None)
    def copy_access(i):
        a=old['accessors'][i].copy()
        v=old['bufferViews'][a['bufferView']]
        j=v.get('byteOffset',0)
        a['bufferView']=view(origin[j:j+v['byteLength']])
        accessors.append(a)
        return len(accessors)-1
    mats=[]
    group={}
    count=0
    for (name,finish),(data,tri,n) in batches.items():
        P={}
        if mat[finish] not in mats:mats.append(mat[finish])
        G=group.setdefault(name,[])
        F=np.concatenate(tri).reshape(-1)
        prim=dict(attributes=P,indices=acc(F,5123 if n<=65535 else 5125),material=mats.index(mat[finish]))
        count+=len(F)//3
        G.append(prim)
        assert all(set(j)==set(data[0]) for j in data), (name,finish)
        for k in data[0]:
            x=np.concatenate([d[k] for d in data])
            if k=='COLOR_0':P[k]=acc(np.round(clip(x,0,1)*255),5121,normalized=True)
            elif k=='WEIGHTS_0':
                w=np.rint(x*65535).astype(int)
                w[np.arange(len(w)),np.argmax(w,1)]+=65535-w.sum(1)
                P[k]=acc(w,5123,normalized=True)
            elif k=='JOINTS_0':P[k]=acc(x,5121)
            elif k.startswith('m'):
                prim.setdefault('targets',[]).append(dict(POSITION=acc(x,bounds=True)))
            else:P[k]=acc(x,bounds=(k=='POSITION'))
    bindings={'Expression':(67,['Blink','LookLeft','LookRight']), 'Hand.L':(93,['Palm.L','Open.L']),'Hand.R':(111,['Palm.R','Open.R'])}
    remap={}
    for name,G in group.items():
        m=dict(name=name,primitives=G)
        if name in bindings:
            node,target=bindings[name]
            m.update(extras=dict(targetNames=target),weights=[0.]*len(target))
            remap[node]=len(nodes)
        nodes.append(dict(name=name,mesh=len(meshes),skin=0))
        meshes.append(m)
    joint=old['nodes'][122]
    joint['children']=list(range(66,len(nodes)))+[65]
    nodes+= [joint,dict(old['nodes'][123],children=[len(nodes)])]
    skin['inverseBindMatrices']=copy_access(skin['inverseBindMatrices'])
    for a in old['animations']:
        ch=[];sam=[]
        for c in a['channels']:
            target=c['target']
            if target['path']=='weights':
                if target['node'] not in remap:continue
                target['node']=remap[target['node']]
            s=a['samplers'][c['sampler']]
            sam.append(dict(s,input=copy_access(s['input']),output=copy_access(s['output'])))
            ch.append(dict(c,sampler=len(sam)-1))
        a.update(channels=ch,samplers=sam)
    images=[]
    for i,img in enumerate(textiles()):
        mem=io.BytesIO()
        Image.fromarray(img).save(mem,'PNG')
        images.append(dict(bufferView=view(mem.getvalue()),mimeType='image/png',name=['Moss velvet','Damask','Fawn boot'][i]))
    d=dict(asset=dict(version='2.0',generator='Veyr | Winter Guest recut'),scene=0,scenes=[dict(nodes=[len(nodes)-1])],nodes=nodes,meshes=meshes,skins=[skin],animations=old['animations'],materials=mats,accessors=accessors,bufferViews=views,buffers=[dict(byteLength=len(buf))],images=images,textures=[dict(source=i) for i in range(len(images))])
    js=json.dumps(d,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    dest.parent.mkdir(exist_ok=True,parents=True)
    dest.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(buf),len(js),b'JSON')+js+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
    print(f'{count} triangles, {len(mats)} finishes, {len(nodes)} nodes, {len(buf)} bytes')

def textiles():
    # Tileable six-scale pile and woven, staggered palmettes. UVs follow
    # drafting seams along the cloth, so the detail turns with the folds.
    for i,s in enumerate([512,512,256]):
        x,y=np.meshgrid(np.arange(s)/s,np.arange(s)/s)
        rng=np.random.default_rng(172+i)
        g=rng.normal(size=x.shape)
        def noise(r,k=1):
            n=gaussian_filter(g,(r*k,r),mode='wrap')
            return n/n.std()
        pile=.065*noise(12)+.07*noise(2.4,1.8)+.09*noise(.57,2)+.04*g
        weave=.037*np.cos(2*pi*(x*110+y*180))+.038*np.cos(2*pi*(x*68-y*193))
        if i==2:
            yield np.uint8(clip((.94+pile*.45+weave*.4)[...,None]*[148,88,49],0,255));continue
        px=np.abs((x*2+np.floor(y*2)*.5)%1-.5)
        py=(y*2)%1
        stem=np.exp(-(px/.012)**2)*smooth((.88-py)*20)*smooth((py-.1)*20)
        for yy,size in [(.09,.28),(.27,.34),(.45,.31),(.63,.24)]:
            v=(py-yy)/.24
            line=(.12*v+.14*v**2)*size/.28
            stem+=np.exp(-((px-line)/(.009+.045*clip(sin(v*pi),0,1)**2))**2)*smooth((1-v)*10)*smooth(v*10)
        rim=exp(-((px-.42*sin(pi*py))/.014)**2)
        ink=clip(stem+.5*rim,0,1)
        rgb=(1+pile+weave)[...,None]*([83,80,40] if i==0 else [109,89,44])+ink[...,None]*([11,9,4] if i==0 else [88,74,40])
        yield np.uint8(clip(rgb,0,255))

# Forehead, orbit, nose bridge, temples, cheeks and lips share one surface.
profile=PchipInterpolator([36,39,45,51,59,68,74,81,89,95,101,109,115,119,122,125,127,129],
 [[.5,-4,1],[15,1,16],[22,3,22],[26,5,26],[28.8,6,30],[29.8,6,34],[30.4,6,32.5],[30.9,6.8,32.7],[31.8,8,35],[31.2,9,36.1],[30.7,11,36.9],[29,14,34.9],[27.5,17,34.7],[25.5,20,34.4],[22.5,24,32],[17,30,26],[10,37,17],[.4,45,2]])
def sculpt(x,y):
    # Axes of the cheekbones sweep forward and up into the temples.
    u=abs(x)
    brow=gauss(u,y,15,68-1.6*sin((u-5)/18*pi),13,4.2)
    socket=gauss(u,y,14,78,10.6,6.1)
    cheek=gauss(u,y,22,89-.19*(u-20),9.2,7.7)
    under=gauss(u,y,14,83-.13*(u-14),8,2.1)
    cheekhollow=gauss(u,y,23,102,6,9)
    bridge=gauss(u,y,0,81,4.3,12.3)
    nose=gauss(u,y,0,88.8,5.9,5.3)
    ala=gauss(u,y,6,90,3.4,3.2)
    nostril=gauss(u,y,4.7,91.4-.17*(u-4.7),2.0,1.3)
    tip=gauss(u,y,0,90,2.,4.)
    philtrum=gauss(u,y,1.9,95,1.7,3)
    lipline=101.5+.019*u*u+.48*np.cos(u*.75)*np.exp(-(u/5)**2)
    fall=smooth((15.4-u)/6)
    upper=gauss(u,y,4,lipline-1.75,9.5,2.5)*fall
    lower=gauss(u,y,0,lipline+2.35,9.7,2.33)*fall
    lipcorner=gauss(u,y,12,103,2.4,2.2)
    seam=gauss(u,y,0,lipline,12,.54)*fall
    liphollow=gauss(u,y,0,107.8,8.5,1.95)
    jaw=gauss(u,y,21,116,8,6)
    chin=gauss(u,y,0,116.7,12.3,6.2)
    furrow=gauss(u,y,8.3+.64*(y-91)-.018*(y-92)**2,97,1.35,7)
    frown=gauss(u,y,4.4+.12*(66-y),67,1.,4.7)
    zz=3.0*brow-3.7*socket+5.64*cheek+1.15*under-2.3*cheekhollow+7.0*bridge+6.9*nose+5.0*ala-2.7*nostril+2.*tip+.71*philtrum+4.55*upper+4.4*lower-.7*seam-.8*lipcorner-.7*liphollow+1.9*jaw+5.25*chin-1.11*furrow-.73*frown
    vb=1.+.07*brow-.36*socket+.12*cheek-.1*cheekhollow-.35*furrow-.08*frown-.83*nostril+.09*nose-.22*liphollow+.08*chin-.42*lipcorner
    rgb=vb[...,None]*col('a96847')
    def glaze(c,t):
        nonlocal rgb
        rgb=rgb+(col(c)-rgb)*clip(t,0,1)[...,None]
    glaze('7e3a34',.3*gauss(u,y,23,93,9,5)+.28*ala)
    glaze('593021',.54*socket)
    glaze('331612',.68*nostril)
    glaze('692d28',1.68*upper)
    glaze('a55345',1.44*lower)
    glaze('3a1614',1.21*seam)
    # Brow furrows and age folds. Keep them narrow with a soft illuminated
    # edge, particularly at the inner eye and along the nasolabial fold.
    fold=gauss(u,y,8.48+.92*(y-91)-.026*(y-91)**2,101,1.08,8.4)
    bag=gauss(u,y,15,85.5-.20*(u-15)-.018*(u-15)**2,8,.7)
    browline=gauss(u,y,9,62.2-.17*u+.023*(u-8)**2,10,.63)
    shadow=gauss(u,y,18,102,4.,9.)
    zz+=-.72*fold-.49*bag-.27*browline-1.11*shadow
    rgb*=clip(1-.27*fold-.31*bag-.19*browline-.16*shadow,.18,1.)[...,None]
    return zz,rgb*.56
def skinz(x,y):
    w,c,d=np.moveaxis(profile(y),-1,0)
    return c+d*clip(1-(x/w)**2,0,1)**.453+sculpt(x,y)[0]
def face():
    global active
    a=np.r_[np.linspace(-pi/2,pi/2,116,endpoint=False),np.linspace(pi/2,1.5*pi,32,endpoint=False)]
    y=np.r_[np.linspace(36,61,14,endpoint=False),np.linspace(61,74,18,endpoint=False),np.linspace(74,108,76,endpoint=False),np.linspace(108,129,20)][:,None]
    w,c,d=np.moveaxis(profile(y),-1,0)
    x=w*sin(a)
    dz,rgb=sculpt(x,y)
    on=smooth(cos(a)*4)
    z=c+d*np.sign(cos(a))*abs(cos(a))**.906+on*dz
    rgb=col('814830')+(rgb-col('814830'))*on[...,None]
    grid(xyz(x,y,z),'Glaze','head',rgb,loop=True)
    for s in (1,-1):
        def draw(path,r,color='ffe5c0',on=.14,finish='Glaze',n=5):
            x,y=curve(path,max(8,3*len(path))).T
            tube(xyz(x*s,y,skinz(x,y)+on),r,finish,'head',color,n=n,aspect=.6)
        draw([(4,70),(8,67.1),(14,65.6),(19,65.4),(23,67.1),(26,70.6)],[.25,1.66,1.46,1.1,.7,.08],'3b2018',.5,n=8)
        draw([(6,68.6),(11,65.4),(17,64.7),(21,65.8),(24,68)],[.06,.25,.14,.025],'74422b',1.3)
        for t in range(7):
            x=5+t*.86
            draw([(x,69-(x-5)*.49),(x+.76,66.1-(x-6)*.4),(x+1.32,65.9-(x-6)*.4)],[.13,.14,.04],'4f2c20',1.)
        draw([(5,91.9),(5.5,91.4),(6.6,91.4),(7.7,92.4)],[.13,.48,.32,.025],'3b1611',.08)
        draw([(1,101.5),(4,101),(7,101.9),(10.4,102.7),(13,103.9)],[.22,.28,.22,.11,.015],'341916',.18)
        # Small drawn creases break the symmetry of the painted planes.
        for path,r in [
          ([(8.4,92.4),(10.7,95.3),(14.6,100.3),(16,105.6),(15,110.5)],[.024,.23,.26,.18,.03]),
          ([(22,78),(25,78),(28,77.1)],[.02,.16,.03]),
          ([(21,80),(24,80.8),(28,80.5)],[.028,.19,.02]),
          ([(8,83),(12,84.8),(17,84.4),(22,82.5)],[.021,.17,.12,.02]),
          ([(3,67.1),(4.1,65.3),(4.2,62.8)],[.03,.22,.02]),
          ([(3,61.8),(8,60),(11,59.7),(14,59.8)],[.02,.13,.1,.02]),
          ([(1,58.8),(5,57.8),(12,56.9)],[.01,.14,.01]),
          ([(6,106.7),(10,106.1),(14,107.1)],[.01,.16,.02])]:
            draw(path,r,'6c3526',.087)
        # Pale branching fungal stitches fork around the eye, tapering into the hairline.
        for path,r in [
          ([(13,89),(16,87.6),(21,87.9),(24,86.6),(28,85.3),(30,82)],[.04,.38,.54,.42,.26,.04]),
          ([(18,87.6),(22,90.4),(23.4,94.2),(24,99),(23.2,103.5),(24,109),(23.5,113)],[.38,.54,.39,.45,.34,.29,.035]),
          ([(22,90),(24.6,89.9),(26.2,91.5),(28.9,94.5),(30.4,94.7)],[.39,.42,.25,.055]),
          ([(26,91.5),(27.1,93.9),(27,96.7),(28,98)],[.29,.21,.03]),
          ([(24,99),(25.7,100.3),(26.9,103.6),(28.2,104)],[.35,.24,.05]),
          ([(23.6,106),(21.2,108),(20.8,111)],[.34,.16,.03]),
          ([(23,87.2),(25.7,83.5),(26.5,79.8)],[.28,.2,.04]),
          ([(3,67.8),(6,64.1),(10,61.1),(12.6,57.4),(15,54.7)],[.035,.38,.44,.28,.04]),
          ([(9,62),(13,61.6),(16.7,62.1),(19.3,59.6),(20,57)],[.3,.24,.29,.05]),
          ([(6.4,63.9),(6.8,61.4),(5.4,59.1)],[.26,.17,.025])]:
            draw(path,r)
        for x,y in [(9,58),(14,63),(20,85.8),(21.4,93.5),(25.6,106),(28.4,89.4),(22.5,111)]:
            gem([s*x,y,skinz(x,y)+.13],[.28,.49,.23],'Glaze','head','ffe4c1',6,5)
        # Curved almond eye. Blend shape channels follow the Motion 03 blink and gaze.
        active='Expression'
        def eye(t):
            x=6+17*t
            corner=80.3-2.9*t
            top=corner-2.45*sin(pi*t)**.86
            bottom=corner+1.58*sin(pi*t)
            return x,top,bottom
        def blink(P):
            x,y,z=np.moveaxis(P,-1,0)
            t=clip((abs(x)-6)/17,.002,.998)
            mid=eye(t)[2]-.51*sin(pi*t)
            d=xyz(x*0,mid-y,skinz(abs(x),mid)+.48-z)
            return [d,(0,0,0),(0,0,0)]
        a=np.linspace(.001,.999,34)
        x,top,bottom=eye(a)
        v=np.linspace(0,1,12)[:,None]
        yp=top+(bottom-top)*v
        zp=skinz(x,yp)+.28+sin(a*pi)*(.45+.54*sin(v*pi))
        c=col('d6ab85')*(.50+.41*v)[...,None]
        pp=xyz(x*s,yp,zp)
        grid(pp,'Eye enamel','head',c,rev=(s<0),deform=blink(pp))
        # Iris is clipped by upper and lower lid boundaries even fully open.
        u=np.linspace(-.999,.999,18)
        xx=13.95+u*3.13
        a1=(xx-6)/17
        r=3.14*sqrt(1-u**2)
        y0=77.88
        yl=np.maximum(y0-r,eye(a1)[1])
        yh=np.minimum(y0+r,eye(a1)[2])
        yy=yl+(yh-yl)*v
        rr=np.hypot((yy-y0),xx-13.95)
        zz=skinz(xx,yy)+.52+sin(a1*pi)*(.56+.54*sin(pi*clip((yy-eye(a1)[1])/(eye(a1)[2]-eye(a1)[1]),0,1)))
        C=col('25140d')+(col('9c5019')-col('25140d'))*(exp(-((rr-2.4)/.52)**2)*(.16+.85*v))[...,None]
        C+=col('fff4cc')*exp(-((xx-12.8*s+13.95*(s-1))/.4)**2-((yy-77.7)/.35)**2)[...,None]
        pp=xyz(xx*s,yy,zz)
        grid(pp,'Eye enamel','head',C,rev=(s<0),deform=[blink(pp)[0],(.71,0,0),(-.71,0,0)])
        for k,r,color in [(0,[.22,.62,.68,.85,.67,.06],'221411'),(1,[.19,.28,.36,.48,.12],'633825')]:
            t=np.linspace(.0005,.999,20)
            x,top,bottom=eye(t)
            y=top if k==0 else bottom
            path=xyz(x*s,y,skinz(x,y)+.58+sin(pi*t)*.83)
            tube(path,r,'Glaze','head',color,n=7,deform=blink)
        active='Guest'
        draw([(6,77.9),(10,74.9),(16,73.4),(21,74.5),(24,77)],[.04,.38,.28,.04],'673829',.28)
        draw([(10,75.2),(15,74.2),(20,75.1)],[.04,.38,.09],'c4905a',.21)
        draw([(22,77.6),(24,77),(26,75.8)],[.56,.36,.025],'21110f',.68)
        draw([(10,82.1),(15,82.5),(21,81),(24,79.8)],[.05,.23,.21,.02],'6e3924',.16)
        # Stretched ear helix and suspended gold drops.
        b='ear'+side(s)
        a=np.arange(22)*2*pi/22
        t=np.linspace(.02,1,13)[:,None]
        ear=xyz(s*(32+9.4*cos(a)*t-3.1*sin(a)*t),99+11.8*sin(a)*t-4.8*cos(a)*t,8+t*(-5*cos(a)+1.4*sin(a))+4.5*exp(-((t-.8)/.21)**2))
        grid(ear,'Glaze',b,col('985433')*(.36+.65*t)[...,None],rev=(s<0),loop=True)
        tube(ear[-3,[*range(22),0]],[1.3,1.8,1.4,1.7,1.3],'Glaze',b,'8b4d34',n=8)
        tube([(s*32,106,12),(s*32,100,13),(s*35,96,12),(s*37,93,10)],[.45,1.64,1.09,.24],'Glaze',b,'965432',n=7,draw=12)
        gem([s*32,109,15],2,'Gilding',b)
        tube([(s*32,109,15),(s*33,117,15),(s*33,122,15)],.54,'Gilding',b)
        gem([s*33,121,15],[2.5,5.6,2.3],'Gilding',b)
        gem([s*33,121,17],[1.32,2.82,1.09],'Fired leaf',b,'d9610b')
        tube([(s*33,126,15),(s*33.6,131,15),(s*33,138,15)],[1.6,1.1,.01],'Gilding',b,n=7,draw=7)
    # Long neck and the twin cords of the sternocleidomastoids.
    def throat(P):
        w=smooth((P[...,1]-120)/32)
        h=smooth((P[...,1]-162)/36)
        return [joints[k] for k in ['head','neck','chest']],xyz(1-w,w-h,h)
    a=np.arange(48)*pi/24
    y=np.linspace(100,204,36)[:,None]
    r=PchipInterpolator([100,111,127,143,161,182,204],[19,24.7,23.5,22,23,31,46])(y)
    x=sin(a)*r
    iz=cos(a)*r*1.13+5+5*exp(-((y-124)/9)**2)+8.7*exp(-((y-123)/7)**2)*smooth(cos(a))
    iz+=2.6*exp(-((abs(x)-20+.27*(y-116))/3.1)**2)*smooth(cos(a))
    grid(xyz(x,y,iz),'Glaze',throat,'834b31',loop=True)
face()

pivots={}
def bind_leaves():
    # Keep local rotations and durations, but rotate each live blade around
    # its new stalk. Retarget all translation tracks, including shared keys.
    def array(i,n):
        a=old['accessors'][i]
        v=old['bufferViews'][a['bufferView']]
        assert 'byteStride' not in v and a['componentType']==5126
        return np.frombuffer(origin,'<f4',count=a['count']*n,
                    offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n)
    inverse=array(skin['inverseBindMatrices'],16).reshape(-1,4,4).transpose(0,2,1)
    head=inverse[joints['head']]
    assert len(pivots)==14
    changed={}
    for name,p in pivots.items():
        joint=joints[name]
        node=skin['joints'][joint]
        assert node in old['nodes'][skin['joints'][joints['head']]]['children']
        local=(head@np.r_[p,1.])[:3]
        delta=local-old['nodes'][node]['translation']
        old['nodes'][node]['translation']=local.tolist()
        inv=inverse[joint]
        inv[:3,3]=-inv[:3,:3]@p
        assert np.linalg.norm((inv@np.r_[p,1.])[:3])<1e-6
        for a in old['animations']:
            c=next(c for c in a['channels'] if c['target']==dict(node=node,path='translation'))
            s=a['samplers'][c['sampler']]
            key=s['output']
            assert s['interpolation'] in ('LINEAR','STEP')
            if key in changed:
                assert changed[key]==joint
                continue
            changed[key]=joint
            v=array(key,3)
            v+=delta
            assert np.max(abs(v-local))<1e-5

def leaf(start,end,span,bone,enamel=False,ratio=.279):
    d=A(end)-A(start)
    length=np.linalg.norm(d)
    s=unit(np.cross(d,span))
    lateral=unit(np.cross(s,d))
    n=unit(np.cross(lateral,d))
    t=np.linspace(0,1,9 if enamel else 11)
    u=np.linspace(-1,1,5 if enamel else 7)
    def blade(t,u):
        arch=sin(pi*t)
        w=(arch+.004)**.67*(1.15-.38*t)
        if not enamel:w*=1+.105*cos(t*10*pi)
        offset=.038*arch*sin(6*t) if not enamel else 0
        return start+length*(d/length*t[...,None]+(ratio*w*u+offset)[...,None]*lateral+(.065*arch*(1-abs(u))-.027*t*t+.06*t*arch)[...,None]*n)
    P=blade(t[:,None],u)
    c=col('d93d08')*np.ones(P.shape)
    c+=(col('ffac26')-col('d93d08'))*clip(.26-.22*u+.3*t[:,None]**3+.09*cos(t[:,None]*15+u),0,1)[...,None]
    c*=1-.34*abs(u)[None,:,None]
    if enamel:c[:,[0,-1]]=col('efad44')
    grid(P,'Fired leaf' if enamel else 'Leaf',bone,c,rev=False)
    tube(P[:,len(u)//2]+.09*n,[.41,.22,.11],'Gilding' if enamel else 'Leaf',bone,'ffda85' if not enamel else 'ffffff',n=4)
    for k in (-1,1):
        for j in (.21,.45):
            f=np.linspace(0,.82,4)
            path=blade(j+.30*f,f*k)
            tube(path+.1*n,[.25,.04],'Gilding' if enamel else 'Leaf',bone,'ffdc8a' if not enamel else 'ffffff',n=4)
        if enamel:tube(P[:,0 if k==-1 else -1],.43,'Gilding',bone,n=4)
def headdress():
    # Ivory bun assembled from over- and under-passing plaits.
    gem((0,51,2),(23,16.9,24),'Silk','head','796d58',30,14)
    gem((0,51,18),(17,10,11),'Silk','head','8d7864',24,12)
    gem((0,84,-30),(43,46,36),'Silk','head','977e5f',34,22)
    gem((0,89,-53),(44,46,38),'Silk','head','938064',26,18)
    def tress(points,r,n=19,hue='d9c9ad',b='head',k=3):
        phase=rnd.uniform(-1,1)
        def shade(t,a):
            return (.51+.217*cos(a*6+t*3.1+phase)+.155*sin(a*3+phase)+.045*cos(t*15))* (.42+.58*sin(t*pi)**.7)
        strip=tube(points,r,'Silk',b,hue,n=n,draw=len(points)*4,stripe=shade)
        for i in range(k):
            j0=rnd.integers(0,n)
            t=np.linspace(0,1,len(strip))
            a=j0+2.85*sin(t*pi*1.1+phase)+.96*t
            ai=np.floor(a).astype(int);h=(a-ai)[:,None]
            path=(strip[np.arange(len(t)),ai%n]*(1-h)+strip[np.arange(len(t)),(ai+1)%n]*h)
            tube(path,[.02,.37,.45,.32,.01],'Silk',b,['e9dab9','5f4c38','eadcc5'][i%3],n=4)
    for s in (-1,1):
        def lock(points,r,k=3,h='d9c8ac'):
            tress(np.array(points)*[s,1,1],r,hue=col(h)*[.83,.87,.94],k=k+2)
        lock([(1,51,30),(10,48,26),(22,49,10),(32,64,-5),(43,78,-19),(44,80,-44),(30,70,-57)],[1,7,10,9,10,9,2])
        lock([(20,55,22),(27,62,20),(35,73,10),(46,78,-12),(42,71,-34),(33,56,-48)],[1,7,8,7.5,8,1],4,'e2d4b8')
        lock([(22,62,24),(29,70,19),(38,80,10),(47,85,-12),(45,81,-34),(25,66,-61)],[.4,4.6,6.8,7,7,1])
        lock([(26,70,20),(30,79,16),(40,88,8),(47,90,-17),(38,99,-40),(22,87,-66)],[.5,4,5.4,7,8,.6],2,'cbb896')
        lock([(35,89,6),(44,95,0),(44,101,-17),(38,105,-39),(30,94,-63),(8,73,-80)],[1,4,6,9,10,.5])
        lock([(25,111,5),(36,111,-8),(42,108,-27),(32,99,-52),(12,91,-78)],[.5,7,6,10,2],3,'bda883')
        lock([(21,107,0),(23,123,-23),(30,124,-43),(36,115,-67),(19,93,-85),(1,85,-78)],[1,8,10,10,9,1],3,'c4b494')
        lock([(1,48,26),(6,44,12),(15,47,-9),(33,48,-27),(37,60,-45),(12,73,-81)],[1.5,9,11,10,11,1],4)
        lock([(1,53,28),(17,49,22),(24,57,15),(35,63,0),(37,67,-18)],[.3,3,5,4,.4],3,'fff0d6')
        lock([(0,38,-24),(23,43,-35),(33,53,-59),(26,60,-80),(7,70,-93)],[1,9.5,13,12,1])
        lock([(-8,67,-74),(-4,49,-73),(7,43,-65),(21,50,-60),(32,72,-55),(42,89,-38)],[1,7,10,13,10,1])
        lock([(-12,60,-79),(1,48,-77),(18,50,-76),(32,67,-68),(41,80,-55),(41,90,-39)],[3,9,11,12,9,1],2)
        lock([(-4,114,-69),(3,122,-80),(19,111,-84),(28,93,-83),(35,80,-70),(39,81,-59)],[1,10,12,12,11,1])
        lock([(0,114,-47),(10,128,-57),(25,125,-65),(41,107,-54),(39,87,-52)],[2,11,10,8,1])
        lock([(-16,113,-79),(-3,127,-68),(12,130,-57),(25,122,-50),(34,117,-34)],[1.5,9,11,9,1],2)
        lock([(0,51,30),(3,45,22),(10,45,4),(24,49,-13),(32,64,-39)],[.8,5,8,7.5,1],2)
        lock([(0,52,30),(2,46,16),(2,43,-9),(17,39,-24),(30,49,-45)],[1,6,7,9,1],2)
        # Loose three-strand coils over each shoulder.
        for j in range(3):
            t=np.linspace(0,1,49)
            a=t*pi*8+j*2*pi/3
            k=1 if s==1 else .84
            p=xyz((34+14*t+4*sin(7*t)+2.8*cos(a))*s,102+t*128*k+1.6*sin(a*2),-4+77*t**1.34+2.7*sin(a))
            tube(p,[1.45,3.8,3.55,3.05,2.52,1.3,.12],'Silk','tress'+side(s),['ad987d','e2d3bb','76604b'][j],n=9,stripe=lambda t,a:.64+.28*cos(a*3+t*18))
        # Wooden branches weaved through the bun.
        def horn(points,r,highlight=True):
            p=np.array(points)*[s,1,1]
            strip=tube(p,r,'Sable','head','805131',n=16,draw=len(p)*4,stripe=lambda t,a:.7+.29*sin(a*4+t*4)+.14*sin(17*t+a))
            if highlight:
                for j in [2,6]:
                    tube(strip[:,j],[.03,.56,.45,.26,.02],'Sable','head','b68551',n=4)
        horn([(20,65,21),(31,50,24),(43,39,23),(44,26,17),(39,17,12),(34,11,10)],[5.8,5.2,4.4,3.9,2.4,.15])
        horn([(34,46,23),(48,42,27),(57,41,23),(68,36,19),(77,39,16)],[4.3,3.4,2.8,1.4,.2])
        horn([(41,35,23),(35,27,19),(34,21,17)],[2.5,1.8,.14])
        horn([(42,34,21),(48,27,19),(51,19,17)],[2.1,1.41,.13])
        horn([(58,40,23),(60,31,20),(57,25,17)],[1.9,1.1,.08])
        horn([(53,41,23),(64,44,24),(70,49,25)],[1.6,1.13,.14])
        horn([(24,56,22),(34,55,4),(40,59,-20),(45,71,-47),(41,91,-66),(22,107,-84),(12,126,-77)],[3.6,4.6,4,5,4,3.1,.15])
        horn([(39,65,-32),(41,54,-47),(33,47,-58)],[3.7,2.2,.15])
        horn([(42,75,-58),(34,75,-75),(20,81,-88),(7,91,-92),(-9,92,-94),(-18,87,-89),(-22,80,-87)],[3.5,3.6,4.2,3.4,2.5,1.8,.2])
        horn([(44,74,-54),(37,80,-80),(19,89,-99),(5,94,-102),(-4,101,-102),(-10,110,-98),(-20,122,-86)],[3.1,4,4.2,3.6,2.4,1.6,.15])
        horn([(20,88,-97),(26,99,-98),(23,108,-95),(29,115,-90)],[3.2,2.5,1.8,.14])
        horn([(6,94,-101),(4,84,-99),(12,70,-97),(13,60,-91),(8,54,-87)],[3.3,2.3,1.84,.77,.1])
        horn([(4,92,-92),(9,81,-92),(13,74,-90),(12,65,-86)],[3.2,2.4,1.65,.21])
        horn([(17,84,-89),(27,93,-90),(26,105,-86),(18,116,-85)],[3.2,2.6,1.6,.2])
        horn([(31,59,12),(43,57,9),(54,62,5),(61,69,2)],[1.8,1.6,.9,.13])
        # Each of seven leaves follows its own previous breeze channel.
        for j,(p,q) in enumerate([((35,27,19),(20,20,19)),((58,28,18),(57,13,13)),((59,32,20),(70,21,14)),((67,36,19),(81,31,12)),((69,38,19),(87,51,24)),((64,45,24),(61,60,29)),((54,63,5),(66,81,3))]):
            name='leaf_'+('inner'+str(j) if j<3 else 'outer'+str(j-3))+side(s)
            start=A(p)*[s,1,1];end=A(q)*[s,1,1]
            end[1]+=int(rnd.uniform(-3,3))
            pivots[name]=start*[SCALE,-SCALE,SCALE]+[0,930*SCALE,0]
            leaf(start,end,np.cross(end-start,[s*.22,-.1,1]),name,False,.227)
headdress()
bind_leaves()

# Skin weights use the original bind transforms. Body seams share weight
# functions with the base layers. No baked vertex cache drives the skirts.
def torso(P):
    x,y,z=np.moveaxis(P,-1,0)
    w=smooth((y-251)/116)
    k=smooth((y-356)/83)
    return [joints[k] for k in ['chest','spine','hips']], xyz(1-w,w*(1-k),k*w)
def cloth(P):
    x,y,z=np.moveaxis(P,-1,0)
    a=np.arctan2(x,z)
    q=((a/pi*5.5)%11)
    idx=q.astype(int)
    w=smooth(q-idx)
    l=smooth((y-346)/278)
    j,s=torso(P)
    # Upper darts follow the spine. Below the hip, paired radial skirt
    # joints progressively take the sweep on the lower panel.
    return xyz(np.where(y<369,j[0],j[2]),j[1],idx+3,(idx+1)%11+3),xyz((1-s[...,1])*(1-l),s[...,1]*(1-l),(1-w)*l,w*l)
def arm(s):
    def compute(P):
        x,y,z=np.moveaxis(P,-1,0)
        a=smooth((np.abs(x)-43)/48)
        b=smooth((y-282)/70)*smooth((np.abs(x)-68)/37)
        c=smooth((y-411)/44)
        return [joints['chest']]+[joints[k+side(s)] for k in ['upper_arm','forearm','hand']], xyz((1-a)*(1-b),a*(1-b),b*(1-c),b*c)
    return compute
bod=PchipInterpolator([145,155,167,174,184,199,217,232,245,261,274,292,309,324,339],
 [[32,32,1],[32,33,1],[35,36,1],[41,42,1],[58,49,0],[75,55,1],[76,60,2],[71,66,8],[66,67,11],[61,60,9],[56,53,7],[51,48,5],[49,47,4],[54,51,3],[59,56,1]])
def coat(a,t):
    y=t+53*exp(-((a+.005)/.269)**2)*smooth((212-t)/67)**1.37
    y+=(-13*smooth(abs(sin(a))*2.4)+3*cos(8*a))*smooth((t-302)/37)
    rx,rz,dz=np.moveaxis(bod(t),-1,0)
    lobe=exp(-((t-235)/30)**2)
    surf=smooth(cos(a))
    wrinkle=(.8*cos(9*a+.15*t)+1.2*sin(12*a-.2*t))*exp(-((t-297)/24)**2)
    r=1+.1*smooth((t-292)/46)+wrinkle*.014
    return xyz(rx*sin(a)*r,y,dz+rz*cos(a)*r+(5.9*exp(-((abs(a)-.43)/.34)**2)-3.4*exp(-(a/.18)**2))*lobe*surf)
def trim(P,w,finish='Gilding',b=torso,n=6):
    tube(P,w,finish,b,n=n)
def top():
    a=np.linspace(-pi,pi,130);t=np.linspace(145,339,52)[:,None]
    p=coat(a,t)
    c=1-.31*exp(-((t-304)/15)**2)*cos(8*a)**2
    grid(p,'Livery',torso,c[...,None]*col('dddea8'),uv=xyz(a*.54,t/132))
    trim(p[0],1.22)
    trim(p[-1],1.46)
    trim(coat(a,151),.62,'Old gold')
    trim(coat(a,335),.64,'Old gold')
    y=np.linspace(145,338,62)
    for s in (-1,1):
        for off in (0,.047):
            a=s*(off+.034+.6*exp(-((y-186)/59)**2)+.32*smooth((208-y)/55))
            p=coat(a,y)
            p[:,2]+=.64
            trim(p,1.52 if off==0 else .7,'Old gold' if off==0 else 'Gilding')
        # Wide silk darts flank the back tree, hand-laid fine gold cord.
        a=s*(pi-ramp((y-145)/193,[.83,.96,1.1,1.0,.76,.61,.59,.56]))
        u=np.linspace(-1,1,7)
        P=coat(a[:,None]+.085*u,y[:,None])
        P[...,2]-=1.1+.95*cos(u*pi/2)
        grid(P,'Brocade',torso,'ffefc0',uv=xyz(u*.27,y[:,None]/84))
        for j in (0,1,5,6):trim(P[:,j],.93 if j in (0,6) else .44)
    for y in (274,300,325):
        p=coat(0,y)
        as_z=p[2]+2.4
        for s in (-1,1):
            gem([s*8.6,y,as_z],[5.3,5.6,2.4],'Old gold',torso)
            ring=np.linspace(0,2*pi,16)
            trim(xyz(s*8.6+3.9*sin(ring),y+4.4*cos(ring),as_z+1.93),.96)
            gem([s*8.6,y,as_z+1.8],1.6,'Gilding',torso)
        trim([(-9,y,as_z+3.3),(9,y,as_z+3.3)],1.74)
        trim([(-8,y-.6,as_z+4.65),(8,y-.6,as_z+4.65)],.51)
top()

def skirt(a,t):
    # Offset gather frequencies break regular spacing. Vertical lift on the
    # front gives a sightline to the feet and the worked upper of each boot.
    phase=a*20+.62*sin(a*7)+.33*sin(a*11+3*t)+.18*sin(a*4-7*t)
    f=cos(phase)+.27*sin(2*phase-.6)+.25*sin(8*a+2.6*t)+.11*sin(37*a+1.4*t)
    r=42+144*t+9*smooth(t/.22)*(1-t)+6*sin(3*t)+13*sin(5.5*t)*exp(-((t-.18)/.21)**2)+(2.6+10.2*t+3.1*smooth(t/.23))*f
    h=842-10*cos(a)-12*cos(3*a)-7.2*cos(5*a+1)+7.0*sin(phase+.6)
    y=319+(h-319)*t
    return xyz(sin(a)*r,y,cos(a)*r*(.94+.08*t)-12*t)
def skirts():
    n=320;a=np.linspace(-pi,pi,n)
    t=np.linspace(0,1,48)[:,None]
    p=skirt(a,t)
    shade=(.82+.13*smooth((t-.14)/.73)+.08*cos(20*a+.51*sin(a*7)))
    grid(p,'Livery',cloth,col('fff5c3')*shade[...,None],uv=xyz(a*1.25,t*3.1))
    trim(p[-1],1.39,'Old gold',cloth)
    t=np.linspace(.975,1,5)[:,None]
    q=skirt(a,t)
    q+=xyz(.78*sin(a),0,.78*cos(a))
    grid(q,'Brocade',cloth,'ecd7a8',uv=xyz(a*1.6,t*3.95))
    trim(q[0],.84,'Old gold',cloth)
    # Hanging copies have gold wires and front-and-back enamel.
    line=skirt(a,.879)+xyz(1.33*sin(a),2.3*sin(54*a),1.33*cos(a))
    trim(line,.78,'Gilding',cloth,n=4)
    for a in np.arange(48)*pi/24:
        start=skirt(a,.887)+xyz(4.5*sin(a),2.3*sin(54*a),4.5*cos(a))
        drop=31+4*sin(11*a)
        out=xyz(sin(a),0,cos(a))
        tangent=xyz(cos(a),0,-sin(a))
        tip=start+out*10.6+drop*xyz(0,1,0)+tangent*2.35*cos(a*13)
        # A rigid enamel drop inherits exactly the interpolated weights
        # of its attachment. This prevents sliding between skirt sectors.
        at_mount=cloth(start)
        joint=lambda P:at_mount
        trim([skirt(a,.879)+xyz(1.3*sin(a),2.3*sin(54*a),1.3*cos(a)),start],.88,'Gilding',cloth,n=5)
        gem(start,1.19,'Gilding',cloth,n=6,m=4)
        leaf(start,tip,tangent,joint,True,.253)
    # Back panel is smooth on the center line for embroidered roots and
    # flares into ripples below. Its edge carries two cords of drawn gold.
    def train(t,u):
        y=301+410*t+(u*.5+.5)*38*(t**2)+11*sin(u*pi*1.2)*t**3
        w=ramp(t,[28,40,55,56,44,37,42,47,56,66])
        x=w*u
        d=PchipInterpolator([301,315,329,353,406,470,535,600,680,736,776],[45,47,52,79,103,114,124,145,171,184,186])(y)
        z=-d+6.6*u*u+12*sin(6.7*u+.85)*smooth((t-.3)/.7)
        return xyz(x,y,z)
    t=np.linspace(0,1,58)[:,None];u=np.linspace(-1,1,46)
    p=train(t,u)
    grid(p,'Livery',cloth,'ddd69f',rev=True,uv=xyz(u*.41,t*2.7))
    trim(p[-1],1.48,'Old gold',cloth)
    for s in (-1,1):
        for f,r in [(1,1.14),(.95,1.65),(.88,.77)]:
            v=train(t[:,0],s*f)
            v[:,2]-=1.1
            trim(v,r,'Gilding' if f==1 or f==.88 else 'Old gold',cloth)
    return train
train=skirts()

def embroider(path,r,front=False,s=1,adorn=False):
    x,y=curve([(s*x,y) for x,y in path],max(7,3*len(path))).T
    t=y.copy()
    for _ in range(5):
        a=np.arcsin(clip(x/(bod(t)[:,0]*(1+.1*smooth((t-292)/46))),-.985,.985))
        if not front:a=pi-a
        p=coat(a,t)
        t=clip(t+y-p[:,1],145,337)
    if not front:
        t=clip((y-301)/410,0,1)
        u=x/ramp(t,[28,40,55,56,44,37,42,47,56,66])
        z=np.minimum(train(t,u)[:,2],p[:,2]-(y>331)*0.)
        z=np.where(y<303,p[:,2],z)
        p=xyz(x,y,z-.86)
    else:p[:,2]+=.7
    trim(p,r,'Gilding',torso if front else cloth,n=6)
    if adorn:
        gem(p[-1],1.22 if not front else 1.08,'Gilding',torso if front else cloth,n=6,m=4)
def stitch():
    embroider([(0,166),(0,195),(1,235),(0,276),(-.8,311),(1,345),(0,395),(0,434)],[.39,1.58,2.4,4.6,4.8,2.9,1.39,.18])
    embroider([(0,200),(0,222),(.4,246),(0,260)],[1.3,1.16,.83,.09],True)
    for s in (-1,1):
        for path,r,ad in [
            ([(0,185),(4,181),(9,178),(12,171)],[1.2,.95,.82,.39],True),
            ([(9,178),(15,178),(20,174)],[.96,.79,.37],True),
            ([(0,203),(4,197),(16,192),(24,185),(27,179)],[1.31,1.2,1.14,.91,.36],True),
            ([(15,193),(15,188),(13,184)],[1.1,.81,.21],True),
            ([(24,185),(30,186),(33,182)],[1.09,.92,.16],True),
            ([(0,229),(7,216),(15,210),(24,208),(34,204),(40,197)],[2.5,2.24,1.77,1.25,1.11,.34],True),
            ([(10,213),(10,205),(8,200)],[1.36,.98,.17],True),
            ([(10,207),(15,203),(15,200)],[1.12,.54,.24],True),
            ([(18,209),(23,200),(22,195)],[1.42,.98,.32],True),
            ([(23,200),(29,193),(32,190)],[1.12,.71,.24],True),
            ([(29,193),(34,195),(39,191)],[.94,.72,.24],True),
            ([(33,205),(31,201),(31,198)],[.83,.47,.21],True),
            ([(32,205),(40,207),(44,203)],[.91,.73,.19],True),
            ([(30,206),(35,213),(42,214)],[1.13,.77,.24],True),
            ([(0,265),(4,250),(11,245),(18,241),(27,237),(35,231),(42,228)],[3.3,2.2,1.83,1.47,1.14,.83,.17],True),
            ([(4,251),(7,241),(7,234),(12,228),(18,225)],[1.63,1.41,.94,.79,.22],False),
            ([(12,228),(11,222),(8,221)],[.83,.57,.17],True),
            ([(7,234),(5,229),(6,225)],[.91,.73,.23],True),
            ([(16,242),(21,237),(24,230),(24,222),(21,217)],[1.46,1.23,.9,.74,.28],True),
            ([(23,230),(18,227),(17,222)],[.86,.75,.22],True),
            ([(24,223),(29,220),(31,217)],[.84,.69,.19],True),
            ([(26,237),(30,237),(34,242)],[.83,.53,.18],False),
            ([(34,232),(34,225),(37,221)],[1,.68,.26],True),
            ([(37,231),(41,235),(44,235)],[1,.61,.18],True),
            ([(0,278),(2.6,303),(7,317),(12,328),(22,335),(27,345),(34,350)],[2.56,2,1.6,1.39,.94,.82,.14],False),
            ([(16,332),(20,342),(22,352),(28,361),(32,370)],[1.23,.91,.83,.81,.11],False),
            ([(24,356),(32,358),(36,362)],[.84,.52,.11],False),
            ([(2,312),(5,334),(8,342),(9,354),(15,363),(17,376),(21,389),(22,397)],[2,1.62,1.39,1.32,1.1,.85,.77,.13],False),
            ([(14,363),(11,374),(10,381)],[1,.74,.14],False),
            ([(16,374),(22,380),(27,386)],[.9,.61,.12],False),
            ([(0,337),(2,367),(8,381),(9,392),(14,402),(15,412)],[1.76,1.32,1.12,.81,.68,.11],False),
            ([(1,385),(4,397),(4,414),(7,424)],[.98,.8,.58,.11],False),
            ([(1,239),(3,254),(2,270),(4.5,290),(3,313),(6,328)],[1.2,1.66,1.64,1.22,.84,.13],False)]:
            embroider(path,r,False,s,ad)
        for path in [[(0,211),(6,202),(11,191),(19,184),(23,176)],[(12,190),(20,190),(24,186)],[(19,184),(17,180),(17,174)],[(0,227),(8,219),(16,215),(24,214),(29,211)],[(9,219),(11,213),(11,206)],[(16,215),(21,210),(22,205)],[(21,214),(24,218),(28,218)],[(0,236),(6,229),(10,226),(16,225)],[(4,232),(7,237),(8,242)],[(1,229),(3,242),(6,251)]]:
            embroider(path,[1.15,.85,.46,.17],True,s,True)
stitch()

def sleeve(s):
    def surface(a,t):
        x,z,r=np.moveaxis(PchipInterpolator([188,202,223,248,283,310,322,340,355,395,428,450],[[63,0,9],[72,-2,23],[77,-4,25],[85,-6,22],[93,-9,21],[100,-11,19],[103,-9,18],[108,-5,21],[112,0,21],[127,10,17],[136,19,14.4],[138,25,17]])(t),-1,0)
        # Compressed elbow folds descend from the outside seam.
        d=(1.68*sin(.40*t+3.1*sin(a))+1.64*sin(.28*t-2.7*sin(a)+1.2*sin(3*a)))*exp(-((t-313)/34)**2)
        d+=.83*sin(.106*t+4*a+.74*sin(a*3+t*.19))
        r=r+d*.67
        y=t-17*smooth((t-388)/62)*(.5+.5*cos(a+.6))**1.7
        return xyz((x+r*sin(a))*s,y,z+r*1.14*cos(a))
    a=np.linspace(-pi,pi,48);y=np.linspace(188,450,67)[:,None]
    p=surface(a,y)
    grid(p,'Livery',arm(s),'dbceab',rev=(s<0),uv=xyz(a*.22,y/147))
    for f in (450,444):trim(surface(a,f),1.2 if f==450 else .73,'Gilding',arm(s))
    # Gold-veined bracers on top of the crushed linen sleeve.
    v=np.linspace(-.9,1,25)
    t=np.linspace(0,1,28)[:,None]
    y=340+110*t+31*(v-.25)**2*(1-t)
    c=surface(v,y)+xyz(1.46*s*sin(v),0,1.52*cos(v))
    grid(c,'Brocade',arm(s),'bfaf7f',rev=(s<0),uv=xyz(v*.3,t*.84))
    for path in (c[0],c[-1],c[:,0],c[:,-1]):trim(path,.83,'Gilding',arm(s))
    for j in range(7):
        a,b=(j%2)*2-1,356+j*9
        t=np.linspace(0,1,8)
        ang=.06+a*(.57*t+.04*sin(pi*t*2))
        u=surface(ang,b-10*t)+xyz(2.17*s*sin(ang),0,2.38*cos(ang))
        trim(u,[.97,.77,.53,.13],'Gilding',arm(s),n=5)
        gem(u[-1],.79,'Gilding',arm(s),n=5,m=4)
    t=np.linspace(341,445,29)
    trim(surface(.066,t)+[0,0,2.29],[.3,.77,1.04,1.36],'Gilding',arm(s))
def hand(s):
    global active
    active='Hand'+side(s)
    b='hand'+side(s)
    def shapes(P):
        x,y,z=np.moveaxis(P,-1,0)
        m=smooth((y-463)/51)
        return [xyz(-s*10*m,-14*m,-21*m),xyz(s*13*m,-.78*m,14*m)]
    a=np.arange(20)*pi/10
    x,y,z,w,d=curve([[135,424,17,10,11],[136,436,22,10,11],[138,447,24,10.2,12.4],[140,460,24,11.1,15],[141,474,23,9.3,16],[141,480,22,8.3,14],[141,485,22,2,6]],23).T
    P=xyz((x[:,None]+w[:,None]*sin(a)+.21*cos(a)*d[:,None])*s,y[:,None],z[:,None]+d[:,None]*cos(a)+.63*cos(4*a))
    grid(P,'Glaze',b,'925135',rev=(s<0),loop=True,deform=shapes(P))
    for i,(dx,dz,dy,bend) in enumerate([(-1.3,13,35,10),(4.4,4.2,43,14),(7.7,-3.6,40,13),(9.1,-11,33,12)]):
        p=xyz(A([138,139,140.5,140.2,137,134-bend*.51,134-bend*.68])+dx,A([465,475,480,480+dy*.43,480+dy*.69,480+dy*.94,480+dy]),A([23,23,23,23.5,23,22,21])+dz)*[s,1,1]
        r=1 if i<3 else .86
        spread=tube(p,A([3.7,4.1,4.12,3.65,3.87,3.17,3.09,2.92,2.04,.17])*r,'Glaze',b,'99563a',n=9,draw=20,deform=shapes)
        nail=spread[-6:-1,:3].copy()
        nail[...,0]+=.16*s
        grid(nail,'Glaze',b,'bf8057',deform=shapes(nail))
        path=xyz([131+dx,135+dx,137+dx,141+dx],[446,457,469,475],[25+dz*.54,25+dz*.85,25+dz,24+dz])*[s,1,1]
        tube(path,[.07,.7,.62,.05],'Glaze',b,'a35d42',n=5,draw=10,deform=shapes)
    tube(A([(139,445,27),(133,459,35),(128,467,39),(127,479,41),(128,490,40),(129,495,39),(130,496,38)])*[s,1,1],[4,6.35,5.34,4.57,3.85,3.31,.38],'Glaze',b,'925336',n=9,draw=21,deform=shapes)
    active='Guest'
def boot(s):
    b='foot'+side(s)
    def skin_leg(P):
        x,y,z=np.moveaxis(P,-1,0)
        w=smooth((y-623)/72)
        f=smooth((y-839)/54)
        return [joints[k+side(s)] for k in ('thigh','shin','foot')],xyz(1-w,w-f,f)
    a=np.linspace(-pi,pi,37)
    y=np.linspace(433,906,38)[:,None]
    t=(y-433)/473
    r=ramp(t,[33,38,38,34,30,27,34,32,24,20,20,20])
    p=xyz(s*(39+8*t+r*sin(a)),y,r*cos(a)+6*sin(t*pi))
    grid(p,'Hide',skin_leg,'8d6b4d',rev=(s<0),uv=xyz(a*.25,t*2))
    y=np.linspace(794,921,42)[:,None]
    t=(y-794)/127
    def leather(a,t):
        r=ramp(t,[25,24,22,21,19,18.3,18.4,19.5,21.38,23.6,24])
        f=PchipInterpolator([0,.31,.52,.62,.68,.72,.76,.8,.83,.88,.92,.97,1],[29,27,25,29,38,44,55,70,79,86,89,89,88])(t)
        h=sin(52*t+2*sin(a))*.96*exp(-((t-.53)/.22)**2)
        arch=exp(-((cos(a)-.11)/.34)**2)
        px=sin(a)*r*(1-.12*arch+.091*cos(a))+.14*cos(a)*f
        z=(26+h)*cos(a)+smooth(cos(a))*(f-26)
        y=794+t*127-(10.4*arch+6.1*smooth(-cos(a)))*smooth((t-.68)/.32)
        return xyz(s*(45+px+h*sin(a)),y,z)
    p=leather(a,t)
    grid(p,'Hide',skin_leg,'f7e5cd',rev=(s<0),uv=xyz(a*.29,t*.81))
    for delta,r,colr in [(0,1.025,'804c2d'),(3,1.07,'402515'),(6,1.07,'4c2b1d')]:
        v=np.linspace(0,1,4)[:,None]
        P=leather(a,1)+(leather(a,1)-[s*45,921,0])*(r-1)+xyz(.12*sin(a),delta+v*3.0,.1*cos(a))
        grid(P,'Glaze',b,colr,rev=(s<0))
        if delta in (0,6):trim(P[0],.86,'Old gold',b)
    q=leather(a,1)
    sole=q+xyz(0,9.,0)
    center=xyz(45*s,922,31)
    solegrid=center+(sole-center)*np.linspace(.003,1.01,5)[:,None,None]
    grid(solegrid,'Glaze',b,'4c2b1d',rev=(s>0))
    y=np.linspace(908,929.9,4)[:,None]
    h=xyz(s*(45+18.9*sin(a)),y,20*cos(a)-6.3)
    grid(h,'Glaze',b,'6e4827',rev=(s<0))
    trim(h[1],1.2,'Old gold',b)
    heel=(h[-1]-[s*45,929.9,-6.3])*np.linspace(.004,1,4)[:,None,None]+[s*45,929.9,-6.3]
    grid(heel,'Glaze',b,'493226',rev=(s>0))
    for f in (-1,1):
        t=np.linspace(.21,.89,18)
        ang=f*(.49+.27*sin(t*5))
        u=leather(ang,t)+xyz(1.54*s*sin(ang),0,1.28*cos(ang))
        trim(u,1.06,'Old gold',skin_leg)
        for j in range(6):
            v=np.linspace(0,1,10)
            ang=f*(.43+.06*sin(j))*(v-.48)*2
            q=leather(ang,.39+.048*(f+j*1.3)+.062*v)+xyz(1.55*s*sin(ang),0,1.88*cos(ang))
            trim(q,.92,'Gilding',skin_leg,n=5)
    trim(leather(a,.819),.98,'Old gold',b)
    a=np.linspace(-1.04,1.04,28)
    t=np.linspace(.821,1,12)[:,None]
    toe=leather(a,t)+xyz(.8*s*sin(a),-1.1*(1-t),1.2*cos(a))
    grid(toe,'Sable',b,'a97040',rev=(s<0))
    trim(toe[0],.83,'Gilding',b)
for s in (-1,1):sleeve(s);hand(s);boot(s)

# Pressed waves form one continuous surface from the back dart over the
# collarbone. Each control row runs across the width of the rolled cloth.
def shawl(shape,s,b,cloth_name='Livery',color='efe4c0',edge=1.27,rev=False,wave=.86,inner=True,count=32):
    data=A(shape)*[s,1,1]
    across=len(data[0]); n=len(data)
    cu=CubicSpline(np.linspace(0,1,across),data,axis=1,bc_type='natural')
    u=np.linspace(0,1,count)
    v=np.linspace(0,1,n*5)
    p=CubicSpline(np.linspace(0,1,n),cu(u),axis=0,bc_type='natural')(v)
    du=unit(np.gradient(p,axis=1));dv=unit(np.gradient(p,axis=0))
    N=unit(np.cross(du,dv))
    scalar=(.74*sin(u*17+1.93*cos(v[:,None]*8))+.37*sin(u*27+v[:,None]*7))*(.21+.79*sin(pi*u))
    p+=N*scalar[...,None]*wave
    if b is cloth and cloth_name=='Livery' and p[0,0,2]>0:
        p[...,2]+=((4.+6.*v[:,None])*cos(u*5*pi+.78*sin(v[:,None]*4))+3.7*sin(u*9*pi+v[:,None]*2.1))*sin(pi*u)
    band=1-.21*cos(2*pi*u+.53)*(.5+.5*sin(v[:,None]*5*pi))
    grid(p,cloth_name,b,col(color)*band[...,None],rev=(s<0)^rev,uv=xyz(.68*u,1.08*v[:,None]))
    for j in ([0,-1] if inner else [-1]):
        trim(p[:,j],edge,'Gilding',b)
        q=p[:,1:5] if j==0 else p[:,-5:-1]
        q+=N[:,1:5]*.36 if j==0 else N[:,-5:-1]*.36
        grid(q,'Brocade',b,'f4dda9',rev=(s<0)^rev,uv=xyz(np.linspace(0,.15,4),2.7*v[:,None]))
        trim(q[:,0 if j==-1 else -1],edge*.56,'Old gold',b,n=5)
    trim(p[-1],edge*.72,'Gilding',b)
    return p
# Drafted from the original plate and the observed outer envelope of the
# TRELLIS study, in the same 2 mm grid. Only the garment surface changes.
def scallop(rows,b,tint='ead8a8',edge=1.1,decor=False):
    # Rows sweep from the attachment line into the crest. The final rows
    # roll under the free rim so its dark underside reads in quarter views.
    raw=A(rows)*[-1,1,1]
    u=np.linspace(0,1,47)
    t=np.linspace(0,1,(len(rows)-1)*6+1)
    Q=CubicSpline(np.linspace(0,1,len(raw[0])),raw,axis=1,bc_type='natural')(u)
    p=CubicSpline(np.linspace(0,1,len(raw)),Q,axis=0,bc_type='natural')(t)
    F=t[:,None]
    p[...,2]+=1.7*sin(u*8+F*4)*sin(pi*F)*sin(pi*u)
    r=1-.57*smooth((F-.77)/.2)-.18*cos(u*6+F*3)**2
    r+=.18*exp(-((F-.81)/.052)**2)
    grid(p,'Brocade' if decor else 'Livery',b,col(tint)*r[...,None],rev=True,uv=xyz(.72*u,.64*F))
    idx=-7
    trim(p[idx],edge,'Gilding',b,n=6)
    trim(p[idx-3],.67,'Old gold',b,n=4)
    if decor:
        trim(p[:,0],.85,'Old gold',b)
        # Sparse gilt sprays are positioned in the actual curved fabric.
        def stroke(h,f,r):
            u0=clip(h*(len(u)-1),0,len(u)-1.0001)
            v0=clip(f*(len(t)-1),0,len(t)-1.0001)
            i=u0.astype(int);j=v0.astype(int)
            a=(u0-i)[:,None];q0=(v0-j)[:,None]
            q=(p[j,i]*(1-a)+p[j,i+1]*a)*(1-q0)+(p[j+1,i]*(1-a)+p[j+1,i+1]*a)*q0
            trim(q+[0,0,.62],r,'Gilding',b,n=5)
        for right in [.35,.82]:
            h=np.linspace(0,1,18)
            stroke(right-.28*h,.69-.174*h-.013*sin(2*pi*h),[.97,.65,.25])
            for i in range(5):
                s=1 if i%2==0 else -1
                u0=.16+i*.143
                f0=.69-.174*u0-.013*sin(2*pi*u0)
                h=np.linspace(0,1,7)
                stroke(right-.28*u0-h*(.06+.024*s),f0+s*.05*sin(h*1.63)-.043*h,[.34,.83,.62,.06])
    q=p[idx-4:idx+1].copy()
    q[...,2]+=.47
    grid(q,'Brocade',b,'e5cca0',rev=True,uv=xyz(.85*u,np.linspace(0,.1,5)[:,None]))
    return p

def mantle():
    for s in (-1,1):
        extra=(s<0)
        # Under-fold shelters the join of the shoulder and sleeve.
        S=arm(s)
        if extra:
            # The forearm passes behind the suspended end of the fan.
            scallop([
              [(11,252,76),(42,220,70),(76,209,46),(93,210,29),(105,219,8),(100,220,-28)],
              [(13,256,80),(41,227,75),(71,219,56),(95,225,38),(112,233,6),(108,241,-30)],
              [(15,261,84),(40,231,81),(73,234,64),(99,242,42),(115,254,15),(111,264,-24)],
              [(14,268,88),(40,241,91),(73,248,77),(104,266,47),(120,287,14),(113,302,-19)],
              [(14,275,90),(37,243,99),(72,258,84),(104,283,50),(125,310,25),(122,329,-13)],
              [(16,280,89),(38,249,105),(73,266,82),(108,301,52),(133,332,27),(130,349,-8)],
              [(19,280,80),(38,251,93),(72,265,70),(106,298,45),(129,330,21),(129,347,-13)]],S,'f0d9a8',1.31)
            scallop([
              [(14,268,80),(37,238,84),(71,249,72),(105,273,38),(119,301,17)],
              [(18,278,86),(46,254,91),(78,273,71),(111,302,40),(130,324,20)],
              [(17,286,91),(47,268,90),(82,288,73),(115,315,41),(133,341,19)],
              [(16,304,87),(48,281,96),(83,301,78),(119,330,42),(137,353,17)],
              [(16,319,87),(45,305,100),(84,298,87),(116,330,47),(142,369,17)],
              [(23,323,85),(44,309,99),(79,310,88),(115,342,59),(147,385,26)],
              [(20,318,76),(45,305,91),(79,309,78),(113,334,46),(140,377,19)]],S,'cdb278',1.17,True)
            shawl([
              [(32,181,-45),(48,189,-47),(79,203,-40),(106,222,-22)],
              [(36,177,-30),(68,189,-40),(96,202,-35),(116,235,-16)],
              [(40,173,-11),(72,177,-23),(106,207,-17),(127,240,-6)],
              [(46,177,1),(82,183,0),(110,204,8),(128,232,11)],
              [(48,193,35),(86,188,28),(104,215,24),(126,231,25)],
              [(40,207,55),(77,201,44),(96,214,44),(120,226,51)],
              [(37,224,69),(65,219,57),(83,214,52),(93,220,67)],
              [(21,248,77),(40,238,77),(60,227,71),(72,227,76)],
              [(15,261,72),(20,258,74),(32,245,73),(44,238,91)]],s,S,'Livery','e9dbad',1.17,rev=True,wave=2.2)
        else:
            shawl([
              [(33,185,-44),(56,195,-48),(79,211,-42),(103,233,-38)],
              [(48,182,-11),(75,187,-25),(101,199,-27),(113,246,-23)],
              [(47,184,9),(80,187,1),(102,204,-6),(117,256,-4)],
              [(49,193,34),(74,190,22),(99,202,18),(115,269,14)],
              [(43,215,64),(64,206,48),(86,216,39),(111,275,26)],
              [(39,232,73),(61,225,61),(77,233,40),(106,273,31)],
              [(26,247,78),(49,245,68),(75,249,33),(106,286,31)]],s,S,'Livery','dacda7',1.25,rev=True)
        outer=106 if extra else 102
        drop=-8 if extra else 3
        shawl([
            [(30,186,-49),(43,188,-52),(61,194,-43),(89,210,-28)],
            [(30,176,-40),(60,178,-46),(81,190,-43),(outer-6,205,-33)],
            [(31,175,-29),(64,174,-29),(87,184,-32),(outer,199+drop,-24)],
            [(33,174,-7),(64,173,-4),(85,181+drop*.5,-4),(outer+2,197+drop,1)],
            [(34,179,14),(63,178,15),(83,182+drop*.5,19),(outer,199+drop,26)],
            [(34,186,35),(59,185,34),(78,185+drop*.5,36),(96,202+drop,34)],
            [(34,197,54),(53,192,49),(67,196+drop*.3,50),(76,205+drop,61)],
            [(33,217,68),(46,209,64),(55,211,61),(59,215+drop,68)],
            [(24,240,80),(32,234,79),(41,227,75),(47,225,80)],
            [(16,262,72),(20,258,76),(24,254,77),(27,252,88)]],s,S,'Brocade','ddcaa7' if extra else 'c3b698',1.36,rev=True,wave=1.7)
        if extra:
            shawl([
              [(33,177,-40),(51,170,-36),(67,168,-29)],
              [(34,174,-24),(56,166,-14),(76,165,-5)],
              [(37,178,12),(57,171,10),(81,174,16)],
              [(36,187,39),(54,183,31),(73,176,35)],
              [(36,199,56),(52,199,49),(67,191,51)],
              [(33,223,72),(45,214,67),(56,206,65)],
              [(24,246,79),(33,240,77),(43,229,76)],
              [(14,263,75),(19,260,75),(26,254,77)]],s,S,'Livery','e6d0a6',1.61,rev=True,wave=.8)
        # Broad fall along the flank, carried from hip by the outer darts.
        shawl([
            [(30,312,-38),(53,327,-24),(57,331,1),(48,320,31)],
            [(41,334,-59),(63,346,-37),(76,363,6),(62,357,44)],
            [(54,365,-78),(81,383,-33),(91,399,4),(77,406,67)],
            [(59,407,-90),(85,428,-51),(105,420,-20),(100,429,44)],
            [(58,444,-100),(102,448,-66),(118,449,-15),(114,452,42)],
            [(48,478,-109),(92,480,-81),(110,487,-42),(116,487,17)],
            [(39,516,-118),(67,513,-114),(116,535,-61),(126,558,27)],
            [(42,555,-130),(87,580,-119),(140,601,-58),(154,627,21)],
            [(53,596,-139),(110,601,-105),(159,633,-49),(164,649,11)],
            [(61,612,-153),(120,618,-118),(159,659,-39),(157,675,23)]],s,cloth,'Livery','f2e7c2',1.46,wave=3.9)
    # A recessed, rolled facing closes the center of the drape.
    shawl([
        [(-20,329,56),(-6,330,61),(7,329,58),(14,330,53)],
        [(-27,385,94),(-8,388,102),(3,388,108),(20,387,90)],
        [(-38,442,119),(-14,441,122),(0,438,121),(28,441,109)],
        [(-43,489,124),(-25,501,146),(-5,495,133),(13,487,120)],
        [(-52,545,134),(-29,537,143),(-14,538,138),(21,543,124)],
        [(-61,608,152),(-45,603,148),(-29,600,143),(15,606,139)],
        [(-47,668,157),(-22,661,146),(-2,649,145),(32,658,140)]],1,cloth,'Livery','ece1af',.9,wave=3.0,inner=False)
    # Knife pleats at front fan out over the fluted under-skirt.
    shawl([
        [(2,330,60),(15,329,59),(26,324,52),(34,319,45),(44,320,37)],
        [(-4,361,84),(19,363,88),(32,364,78),(46,366,74),(67,359,51)],
        [(-7,408,111),(21,415,107),(39,420,104),(69,423,91),(85,416,71)],
        [(-13,476,130),(27,479,123),(58,480,118),(87,492,110),(103,488,83)],
        [(-19,530,147),(30,530,139),(66,539,126),(83,546,119),(104,542,89)],
        [(-27,580,167),(20,600,158),(60,603,138),(98,601,122),(123,601,88)],
        [(-47,634,173),(-12,642,177),(46,636,158),(99,638,124),(125,626,103)],
        [(-64,704,195),(-20,690,192),(33,668,179),(68,652,167),(95,668,137)]],1,cloth,'Livery','e5d6a5',1.33,wave=6.9)
    shawl([
        [(12,330,61),(28,328,52),(44,325,42),(51,323,25)],
        [(7,374,93),(29,372,89),(56,370,76),(72,367,50)],
        [(6,415,117),(42,430,119),(69,419,103),(88,425,66)],
        [(20,467,135),(47,473,133),(73,488,118),(100,490,80)],
        [(30,504,150),(64,501,138),(85,516,119),(107,513,81)],
        [(22,528,154),(68,555,154),(100,580,115),(122,578,83)],
        [(14,572,172),(53,608,175),(108,646,130),(143,649,74)],
        [(23,612,181),(72,648,175),(131,675,114),(156,684,65)],
        [(37,654,194),(84,708,180),(116,735,148),(139,721,117)],
        [(64,724,206),(92,750,186),(99,759,178),(108,757,173)]],-1,cloth,'Livery','e0cea0',1.44,wave=6)
    # Upper and lower cascades share a small covered attachment. The
    # section controls below follow projected TRELLIS crest measurements.
    scallop([
        [(15,276,83),(28,260,86),(44,253,81),(60,252,70)],
        [(15,297,82),(29,289,91),(41,278,85),(52,270,80)],
        [(20,319,85),(33,319,94),(40,304,95),(53,293,76)],
        [(21,326,82),(42,330,93),(54,342,82),(66,341,64)],
        [(21,341,94),(43,362,105),(66,378,89),(82,385,68)],
        [(18,364,118),(48,383,115),(77,411,100),(102,448,67)],
        [(21,357,97),(46,379,98),(72,407,84),(101,441,54)]],cloth,'f1cb94',1.16,True)
    scallop([
        [(19,344,85),(43,344,85),(63,366,74),(80,398,70)],
        [(24,371,109),(48,381,95),(75,405,85),(94,425,66)],
        [(22,402,123),(47,407,112),(74,425,106),(95,456,83)],
        [(22,425,135),(47,431,134),(73,448,118),(93,473,91)],
        [(19,439,155),(45,453,148),(70,474,128),(89,500,108)],
        [(21,469,165),(54,486,161),(82,509,144),(98,534,104)],
        [(23,463,143),(51,482,139),(81,504,120),(96,525,90)]],cloth,'d8b27f',1.27,True)
    scallop([
        [(25,431,116),(55,450,132),(85,479,115),(94,491,96)],
        [(26,466,134),(54,481,143),(83,507,119),(99,523,106)],
        [(34,501,153),(58,519,147),(85,537,136),(107,562,104)],
        [(31,536,179),(64,555,167),(100,566,142),(125,577,110)],
        [(32,566,194),(67,583,193),(111,595,150),(130,608,115)],
        [(32,575,212),(74,610,204),(116,633,161),(145,640,122)],
        [(36,569,185),(73,601,181),(116,626,151),(141,636,99)]],cloth,'e2c197',1.26,True)

mantle()
write()
