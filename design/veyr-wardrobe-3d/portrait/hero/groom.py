"""Generate skinned, combed fibre ribbons from approved sections in bind space."""
import numpy as np
from PIL import Image
import re, io

def normalize(x):
    return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1.e-10)

def strand_atlas():
    # 4 trims across. Densest at the roots; guard hairs grow beyond the undercoat.
    w,h=128,256
    img=np.full((h,4*w,4),255,dtype=np.uint8)
    rng=np.random.default_rng(12817)
    y,x=np.mgrid[0:h,0:w]; t=y/(h-1.)
    for j in range(4):
        opacity=np.zeros_like(t); light=np.zeros_like(t)
        for k in range(26):
            root=rng.uniform(-.48,.48)
            height=rng.uniform(.36,1.)*(1-.35*abs(root))
            if k%11==0:height=.99
            curl=rng.uniform(-.08,.08)
            centre=.5+root*(.92-.32*t)+curl*t+np.sin(4*t+j)*.04*t
            width=rng.uniform(.008,.015)*(1-t/height)
            strand=np.clip((width-np.abs(x/w-centre))*w*1.6+.5,0,1)*(t<height)
            light=np.where(strand>opacity,rng.uniform(.78,1),light)
            opacity=np.maximum(opacity,strand)
        shade=np.where(opacity>0,light,.92) * (.91+.09*t)
        img[:,j*w:(j+1)*w,:3]=np.round(shade[...,None]*255).astype('u1')
        img[:,j*w:(j+1)*w,3]=np.round(opacity*255).astype('u1')
    f=io.BytesIO();Image.fromarray(img).save(f,format='PNG');return f.getvalue()

def type_for(people,name,family):
    n=name.lower()
    if family not in ('fur_bear','fur_fox','hair','feather'):return None
    if re.search('receiver|hoops|coat tail|wreath|jacket braid|mantle braid|hair ties|hood braid',n):return None
    if re.search(r'clasp|brooch|fasten|ornament|buckle|ankle|hip|sandals?|rope|brim|ribbon|pins|cushion|scalp fleck|helmet|heel|armour|socket|plate|sleeve|strap|collar|trouser|gathered legs|mask seat|piping|cloak|belt',n):return None
    if people in ('Foxfolk','Bearfolk') and re.search(r'\b(ruff|muzzle|cheeks?|brush|ears?|jaw|head|tail|guard hair)\b',n) and not re.search('flap|wrap|vent|buckle|opening|cuff|cap|tassel|braid|binding',n):
        return ('fox' if people=='Foxfolk' else 'bear')
    if people=='Birdfolk' and re.search(r'feathers|crest|coverts|crown|downy|cheeks|spotted throat|\b(fan|flight) -?[0-9]',n):
        return 'vane'
    if people in ('Elves','Hornfolk','Wingfolk') and re.search(r'\b(hair|locks?|plaits?|curls?|beard|temple waves?|moustache|braids?|topknot|chin tuft)\b',n) and not re.search('fringed|band|anklet|chest hair|embroid|wrist|braided brim|tendril',n):return 'hair'
    return None

def groom(people,name,family,attr,idx,ao,rng,height,eye_boxes):
    kind=type_for(people,name,family)
    if kind is None:return
    pos=attr['POSITION']; normals=attr['NORMAL']; col=attr['COLOR_0'][:,:3]
    if col.dtype!='float32':return
    tri=pos[idx]; v=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]); area=np.linalg.norm(v,axis=1)*.5
    # Ignore tiny bevels; favour uncovered facets. Follow the actual normals.
    shade=ao[idx].mean(1); masses=np.where((area>5.e-7)&(shade<.42),area*(1-shade)**3,0)
    if masses.sum()<=1.e-6:return
    n=name.lower()
    tail=bool(re.search('tail|brush',n));ear='ear' in n and 'bear' not in n
    density={'fox':45700,'bear':42000,'vane':5200,'hair':17000}[kind]
    fine=people=='Foxfolk' and n=='mask and ruff'
    if fine:density*=5.6
    if tail:density*=.32
    cnt=int(np.clip(masses.sum()*density,5,13600 if fine else 3250 if kind in ('fox','bear') else 720))
    ids=idx[rng.choice(len(masses),cnt,p=masses/masses.sum())]
    bc=rng.dirichlet([1.2,1.2,1.2],cnt)
    def sample(data):return (data[ids]*bc[:,:,None]).sum(1)
    p=sample(pos);norm=normalize(sample(normals));base=sample(col)
    ok=(np.linalg.norm(norm,axis=1)>.98)&(base.max(1)>.012)
    if kind in ('fox','bear') and not tail:
        for lo,hi in eye_boxes:
            # Visor, line of sight, eyebrow and ocular areas stay exposed.
            if fine:
                ok &= ~((((np.abs(p[:,0])-.038)/.031)**2+((p[:,1]-1.636)/.025)**2<1.10)&(p[:,2]>.055))
                continue
            ok &= ~(((p>=lo-[.008,.009,.012])&(p<=hi+[.008,.009,.075])).all(1))
        ok &= base.max(1)>.052
    if not tail:ok &= p[:,1]>height*.42 if kind!='vane' else p[:,1]>height*.15
    if kind in ('fox','bear') and not tail:ok &= ~((p[:,2]>.083*height)&(np.abs(p[:,0])<.022*height))
    p,norm,base,ids,bc=(a[ok] for a in (p,norm,base,ids,bc)); cnt=len(p)
    if not cnt:return
    length={'fox':.016,'bear':.019,'hair':.022,'vane':.025}[kind]*np.clip(height/1.82,.64,1.25)
    if tail:length*=1.46
    if ear:length*=.48
    if 'muzzle' in n or 'nose' in n:length*=.48
    length=length*rng.uniform(.52,1.34,size=(cnt,1))
    if kind=='fox' and not tail:
        # Keep the nasal bridge clear, taper forehead roots towards the brows.
        length*=np.where((p[:,2]>.065)&(np.abs(p[:,0])<.055),.36,.98)[:,None]
    if fine:
        length*=np.where(p[:,1:2]>1.65,.96,.78)
        length*=np.where((p[:,2:3]>.095)&(np.abs(p[:,0:1])<.045),1.25,1)
    direction=np.zeros_like(p)
    if kind in ('fox','bear') and not tail:
        direction[:,0]=np.tanh(22*p[:,0])*.65
        direction[:,1]=(-.96 if not ear else .94)
        direction[:,2]=-.52
        if not ear and kind=='fox':
            direction[:,1]=np.where(p[:,1]>height*.907,.18,-.71)
            direction[:,0]*=1.48
            direction[:,2]=np.where(p[:,1]>height*.907,-1.34,-.67)
    else:
        direction[:,1]=-.96;direction[:,2]=-.48
        if 'crown' in n or 'crest' in n or 'combed' in n:direction[:,2]=-1.45
    if fine:
        y=p[:,1]; x=p[:,0]
        direction[:,0]=np.tanh(31*x)*np.interp(y,[1.49,1.56,1.602,1.641,1.712],[.29,.63,1.55,1.42,.84])
        direction[:,1]=np.interp(y,[1.48,1.566,1.607,1.641,1.711],[-1.28,-.85,-.22,.25,1.0])
        direction[:,2]=np.where(y>1.615,-.84,-.56)
    direction+=rng.normal(0,.135,direction.shape)
    cross=np.cross(direction,norm)
    width=normalize(cross)
    along=normalize(np.cross(norm,width))
    # Two strips per tuft with a curved profile, originating just under the surface.
    curl=rng.uniform(-.17,.17,(cnt,1))*width
    width*=length*rng.uniform(.105,.207,(cnt,1))
    p0=p-(.00025 if fine else .00055)*norm
    p1=p+length*(.45*along+.21*norm+.20*curl)
    p2=p+length*(.93*along+.26*norm+curl)
    xyz=np.stack((p0-width,p0+width,p1-width*.94,p1+width*.94,p2-width*.67,p2+width*.67),1)
    # Interpolate source joint weights at the actual root, limit to four influences.
    joints=attr['JOINTS_0'][ids].reshape(cnt,-1)
    weights=(attr['WEIGHTS_0'][ids]*bc[:,:,None]).reshape(cnt,-1)
    table=np.zeros((cnt,int(joints.max())+1))
    np.add.at(table,(np.arange(cnt)[:,None],joints),weights)
    ji=np.argsort(-table,axis=1,kind='stable')[:,:4]
    if ji.shape[1]<4:ji=np.pad(ji,((0,0),(0,4-ji.shape[1])))
    we=np.take_along_axis(table,ji,axis=1)
    for k in range(1,4):we[:,k]*=(ji[:,:k]!=ji[:,k:k+1]).all(1)
    we/=we.sum(1,keepdims=True)
    colors=np.clip(base*rng.uniform(.93,1.30,(cnt,1)),0,1)
    colors=colors[:,None,:]*np.array([.88,.88,1.03,1.03,1.12,1.12])[None,:,None]
    uv=np.tile([[.02,.002],[.98,.002],[.02,.5],[.98,.5],[.02,.998],[.98,.998]],(cnt,1,1))
    uv[:,:,0]=(uv[:,:,0]+rng.integers(0,4,(cnt,1)))/4
    # Per-tuft tip response is bounded by the shortest segment. UV2.y is reserved.
    limit=np.linalg.norm(xyz[:,2:]-xyz[:,:-2],axis=2).min(1)
    bound=np.stack((np.minimum(1,limit/.01),np.zeros(cnt)),1)
    attrs={'POSITION':xyz.reshape(-1,3),'NORMAL':np.repeat(norm,6,0),'TEXCOORD_0':uv.reshape(-1,2),'TEXCOORD_1':np.repeat(bound,6,0),
           'COLOR_0':np.clip(colors.reshape(-1,3),0,1),'JOINTS_0':np.repeat(ji,6,0),'WEIGHTS_0':np.repeat(we,6,0)}
    faces=np.array([[0,1,2],[2,1,3],[2,3,4],[4,3,5]])[None]+6*np.arange(cnt)[:,None,None]
    return attrs,faces.reshape(-1,3),kind
