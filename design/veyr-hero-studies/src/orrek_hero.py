"""Orrek the Ever-Burning | the chained foundry portrait.

Run from the desired output directory: python orrek_hero.py /path/to/animated
Uses that directory's existing skin.py and the rig contract of orrek.py.
Requires numpy, scipy and Pillow. No external textures or network.
"""
import sys, os, io, json, struct
from pathlib import Path
from math import sin, cos, pi
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
from PIL import Image
sys.path.insert(0,str(Path(sys.argv[1]).resolve()))
import skin
from skin import Rig, Pose, linear
skin.HERE=Path.cwd()
rng=np.random.default_rng(49011)
TAU=2*pi
def unit(a):
    return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-10)
def sat(x):return np.clip(x,0.,1.)
def smooth(x):
    u=sat(x)
    return u*u*(3-2*u)

# A single continuous geological field. The different muscle masses and armour
# cuts all sample it in bind space. No swimming texture during deformation.
noise_table=rng.standard_normal((64,64,64)).astype('f4')
def noise(q):
    return map_coordinates(noise_table,q.T,order=1,mode='grid-wrap')
def fbm(q):
    return noise(q)+.55*noise(q*2.39+9.1)+.26*noise(q*4.92+15.2)
seed_grid=np.mgrid[-9:10,-4:15,-8:10].reshape(3,-1).T
cells=cKDTree(seed_grid+rng.uniform(-.45,.45,seed_grid.shape))
def rockfield(p,head=False):
    a=p.copy()
    if head:a=(a-[0,4.35,.85])*[2.15,2.24,2.0]
    else:a=a*[1.,.92,1.08]
    q=a+.034*np.stack((fbm(a*2.78),fbm(a*3.13+10),fbm(a*3.22-13)),axis=1)
    q[:,0]+=.15*q[:,1]
    q[:,1]+=.31*np.abs(q[:,0])+.22*q[:,2]
    d,idx=cells.query(q,k=3)
    v=d[:,1]-d[:,0]
    volcanic=.406+.53*noise(q*1.33-4.)+.27*noise(q*5.)
    volcanic+=.247*np.exp(-42*(d[:,2]-d[:,0])**2)
    if head:
        # Keep facial planes readable. Leave the hot temple and crown exposed.
        volcanic*=smooth((np.abs(p[:,0])-.307)*7)+.42*smooth((p[:,1]-5.763)*4.)
    width=.023*np.clip(volcanic,0,1.31)
    fire=sat(1-v/(.008+width))*smooth(volcanic*3.1)
    halo=np.exp(-v*15)*sat(volcanic)
    # Secondary mineral facets and short fractures.
    r=q*3.1
    r[:,1]+=.97*r[:,2]-.43*np.abs(r[:,0])
    micro=fbm(r)
    chip=np.maximum(.0,1.0-np.abs(micro)*6)
    height=(.48-d[:,0])*.278+.055*micro+.027*fbm(3*r)
    height-=.12*np.exp(-v*17)-.026*np.exp(-((v-.12)*9)**2)
    return height,fire,halo,chip,d[:,0],micro
def pigment(p,head):
    h,f,halo,chip,depth,micro=rockfield(p,head)
    b=p*(2.15 if head else 1.)
    brush=b*31
    brush[:,0]-=.76*brush[:,1]
    brush[:,1]+=.67*brush[:,2]
    grit=fbm(brush)
    dust=noise(b*72)
    fine=noise(b*149)
    ash=grit*.08+dust*.038+fine*.022
    texture=.493+ash+.136*micro-.119*chip-.334*(depth-.51)
    texture+=.042*(grit>.43)+.067*(dust>1.)-.18*(dust<-1.12)
    stone=texture[:,None]*[131,133,148]+np.maximum(0,grit[:,None])**2*[8,3,1]
    # Feather the hot contact edge into a dark, cooled outer rind.
    mineral=np.abs(noise(b*16)+.31*noise(b*44))
    stone+=np.exp(-mineral[:,None]*16)*[10,7,5]
    stone*=1-.54*halo[:,None]
    stone+=f[:,None]**.58*[97,14,2]
    burnt=halo*.085+f**.56
    heat=np.column_stack([burnt*248,(f**1.41*.69+halo*.012)*255,f*f*4])
    # Small-scale relief only. Large plates are modeled, not baked.
    bump=.042*micro+.0097*grit+.0031*dust+.0013*fine-.011*chip-.013*halo-.036*f
    return np.clip(stone,0,255).astype('u1'),np.clip(heat,0,255).astype('u1'),bump

r=Rig('Orrek')
r.material.update({'Kiln':(.8,.055),'Obsidian':(.66,.09),'Pitch':(.92,0),
                   'Cast':(.49,.69),'Edge':(.36,.79),'Ivory':(.53,.04),
                   'Fire':(.31,0.),'Furnace':(.43,.06)})
r.joint('Root',(0,0,0))
r.joint('Spine',(0,2.3,-.1),'Root')
r.joint('Sternum',(0,3.54,.02),'Spine')
r.joint('Neck',(0,4.75,.11),'Sternum')
r.joint('Mask',(0,5.427,.48),'Neck')
r.joint('Jaw',(0,5.401,.77),'Mask')
uvblocks=[]
def submit(k,p,tri,mat,color,uv=None,blend=None,facets=0):
    p=np.asarray(p,dtype=float)
    tri=np.asarray(tri,dtype='i4')
    a,b,c=p[tri].transpose(1,0,2)
    cross=np.cross(b-a,c-a)
    good=np.linalg.norm(cross,axis=1)>1.e-9
    tri=tri[good]
    cross=unit(cross[good])
    n=np.zeros_like(p)
    for i in range(3):np.add.at(n,tri[:,i],cross)
    n=unit(n)
    if uv:
        # Fracture normals follow broad planar mineral inclusions even at
        # grazing angles. Keep each vertex's normal in the visible hemisphere.
        hs=uv[-1]
        q=p*(6 if hs else 3.2)
        q[:,1]+=.52*np.abs(q[:,0])-.63*q[:,2]
        site=np.floor(q+np.stack([noise(q+j)*.11 for j in (2,18,42)],axis=1))
        broken=unit(np.stack([noise(site+j) for j in (1,9,47)],axis=1))
        planar=unit(np.round((n+.17*broken)*1.42))
        n=unit(n+(.86 if hs else 1.53)*planar+.11*broken)
    if uv:
        m,l,*_=uv
        tmp=n.reshape(m,l,3)
        tmp[:,0]=tmp[:,-1]=unit(tmp[:,0]+tmp[:,-1])
    invalid=np.linalg.norm(n,axis=1)<.999
    n[invalid]=[0,1,0]
    if callable(color):color=color(p,n)
    if blend:
        who,start,end=blend
        blend=(who,smooth((p[:,1]-start)/(end-start)))
    if uv:uvblocks.append((p,uv))
    r.add(k,p,n,color,tri,mat,blend)
def grid(m,n):
    i=np.arange(m*n).reshape(m,n)[:-1,:-1].ravel()
    return np.stack((i,i+1,i+n,i+n,i+1,i+n+1),axis=1).reshape(-1,3)
def spow(x,p):return np.sign(x)*np.abs(x)**p

def loft(k,rows,axis='y',power=.78,seg=22,rings=14,mat='Kiln',shade=1.,
         rough=.03,head=False,blend=None,twist=0,slant=0,alter=None,tex=1.,cap=True):
    # Sections are centre xyz, then two transverse radii. +Z faces the player.
    data=np.array(rows,float)
    if cap:
        scale=min(.003,.12*np.min(data[:,3:]))
        tip=data[[0,-1]].copy()
        tip[:,3:]=scale
        tip[:,dict(x=0,y=1,z=2)[axis]]+=np.array([-1,1])*scale
        data=np.vstack([tip[0],data,tip[1]])
    x=np.r_[0,np.cumsum(np.linalg.norm(np.diff(data,axis=0),axis=1))]
    a=PchipInterpolator(x,data,axis=0)(np.linspace(0,x[-1],rings))
    angles=(np.arange(seg+1)/seg*TAU)[None,:]+twist*np.linspace(-.5,.5,rings)[:,None]
    sn=spow(np.sin(angles),power)
    cs=spow(np.cos(angles),power)
    sn[:,-1]=sn[:,0]
    cs[:,-1]=cs[:,0]
    u=a[:,3:4]*sn
    v=a[:,4:5]*cs
    shift={'y':[u,slant*v,v],'x':[slant*v,-u,v],'z':[-u,v,slant*u]}[axis]
    pts=(a[:,None,:3]+np.stack(shift,axis=2))
    if alter:pts=alter(pts)
    p=pts.reshape(-1,3)
    if rough:
        radial=unit(p-np.repeat(a[:,:3],seg+1,axis=0))
        h=rockfield(p,head)[0] if mat=='Kiln' else .059*fbm(p*13)
        ext=np.minimum(a[:,3],a[:,4])
        weights=np.repeat(np.minimum(1,ext/(rough*3)),seg+1)
        # Preserve large cleaved planes, with different scales on the face.
        if mat=='Kiln':
            ix={'x':0,'y':1,'z':2}[axis]
            j=.37*radial[:,(ix+1)%3]+.28*radial[:,(ix+2)%3]
            ramp=smooth(np.repeat(np.sin(np.linspace(0,np.pi,rings)),seg+1))
            p[:,ix]+=ramp*rough*(j*1.58+noise(p*6)*.37)
        p=p+radial*(weights*rough*h*(8. if head else 10.1))[:,None]
    uv=None
    if isinstance(shade,(int,float)):
        col=np.full((len(p),3),shade)
        if mat=='Kiln':
            col*=np.clip(.89+.13*noise(p*10)+.15*noise(p*3),.6,1.08)[:,None]
    else:col=shade
    if k in ('Mask','Jaw'):
        p=(p-[0,6,.47])*[.829,.789,.854]+[0,6,.511]
    if k.startswith('Foot'):
        p[:,1]=np.maximum(.0,p[:,1]-.016)
    if mat=='Kiln':
        perimeter=np.max(np.sum(np.linalg.norm(np.diff(pts,axis=1),axis=2),axis=1))
        density=tex*(184 if head else 93)*float(os.getenv('TEX','.873'))
        uv=(rings,seg+1,max(18,round(perimeter*density)),max(18,round(x[-1]*density)),head)
    t=grid(rings,seg+1)
    if cap:
        end=(rings-1)*(seg+1)
        caps=[(0,j+1,j) for j in range(1,seg-1)]+[(end,end+j,end+j+1) for j in range(1,seg-1)]
        t=np.vstack([t,caps])
    submit(k,p,t,mat,col,uv=uv,blend=blend)

def bilateral(k,rows,**kw):
    for sign in (-1,1):
        a=np.array(rows)
        if sign<0:
            a[:,0]*=-1
            if kw.get('axis')=='x':a=a[::-1]
        loft(k,a,**kw)

def crossbar(k,rows,**kw):
    half=[(-x,y,z,rx,ry) for x,y,z,rx,ry in rows[1:]]
    loft(k,half[::-1]+rows,axis='x',**kw)

def face():
    def head(rows,**kw):
        loft('Mask',rows,head=True,**kw)
    def pair(rows,**kw):
        bilateral('Mask',rows,head=True,**kw)
    # Cheekbone, temporal lines and prominent zygoma arc.
    head([(0,5.055,.565,.248,.278),(0,5.155,.57,.45,.436),
          (0,5.349,.59,.542,.489),(0,5.53,.511,.553,.534),
          (0,5.727,.45,.526,.537),(0,5.884,.396,.397,.418),
          (0,5.938,.355,.234,.223)],power=.84,seg=47,rings=29,rough=.016)
    pair([(.261,5.012,.753,.11,.14),(.402,5.177,.724,.139,.217),
          (.443,5.32,.803,.135,.184),(.391,5.434,.918,.145,.145),
          (.285,5.481,1.006,.116,.067)],seg=19,rings=16,power=.72,rough=.012)
    pair([(.354,5.277,.967,.07,.07),(.378,5.37,.975,.116,.127),
          (.402,5.43,.957,.102,.136),(.41,5.483,.965,.07,.084)],
          seg=16,rings=10,rough=.008,shade=1.14)
    # Pushed-back strata form the ridgeline over the brow.
    for j in range(3):
        q=j*.142
        z=.019*j*j
        pair([(.122+q,5.57,.733-z,.094,.215),(.138+q,5.711,.742-z,.156,.246),
              (.123+q,5.857-.02*j,.517-z,.153,.344),
              (.106+q,5.951-.056*j,.367-z*.51,.117,.216),
              (.119+q,5.996-.06*j,.315-z*.358,.054,.107)],power=.64,seg=17,rings=13,rough=.018)
    pair([(.049,5.758,1.007,.048,.077),(.073,5.706,1.023,.074,.084),
          (.153,5.762,1.001,.082,.078),(.285,5.818,.88,.084,.085),
          (.452,5.74,.698,.066,.094),(.422,5.685,.695,.082,.141),
          (.432,5.644,.559,.062,.133)],axis='x',power=.7,seg=13,rings=19,rough=.014)
    # Eye socket is intentionally cut into the silhouette below the brow.
    pair([(.046,5.48,1.073,.057,.044),(.139,5.496,1.071,.095,.102),
          (.262,5.536,1.042,.114,.11),(.34,5.573,1.009,.095,.09),
          (.446,5.616,.91,.062,.1)],axis='x',seg=15,rings=19,rough=.003,mat='Pitch',shade='191620')
    pair([(.103,5.499,1.176,.003,.004),(.124,5.509,1.181,.01,.012),
          (.181,5.525,1.179,.015,.02),(.241,5.536,1.158,.015,.021),
          (.276,5.548,1.15,.011,.012),(.287,5.56,1.131,.003,.006)],
          axis='x',power=.94,seg=10,rings=17,rough=0,mat='Furnace',shade='ff7c15')
    pair([(.171,5.513,1.198,.011,.009),(.193,5.52,1.198,.018,.008),
          (.196,5.539,1.192,.01,.006)],seg=10,rings=7,rough=0,mat='Fire',shade='ffe48a')
    pair([(.023,5.584,1.114,.073,.098),(.067,5.593,1.122,.087,.119),
          (.179,5.629,1.117,.094,.132),(.293,5.668,1.051,.105,.127),
          (.397,5.671,.988,.082,.125),(.505,5.652,.898,.048,.073),
          (.556,5.616,.803,.029,.054)],axis='x',power=.62,seg=19,rings=19,rough=.009,shade=1.19)
    pair([(.034,5.565,1.114,.034,.05),(.068,5.636,1.102,.067,.097),
          (.083,5.772,.986,.062,.077),(.133,5.866,.846,.039,.055)],rough=.009,seg=15,rings=14)
    pair([(.102,5.449,1.139,.017,.024),(.203,5.455,1.12,.021,.044),
          (.316,5.503,1.068,.022,.053),(.429,5.521,1.017,.015,.025)],axis='x',power=.65,rough=.006,seg=13,rings=14,shade=1.21)
    # Heavy nasal bridge with a broad flattened tip and flaring nostrils.
    head([(0,5.316,1.207,.065,.08),(0,5.35,1.211,.114,.12),
          (0,5.396,1.238,.131,.129),(0,5.457,1.195,.089,.129),
          (0,5.533,1.128,.065,.108),(0,5.638,1.047,.042,.063)],
          power=.73,rough=.005,seg=21,rings=15,shade=1.18)
    pair([(.116,5.315,1.202,.047,.067),(.135,5.335,1.215,.063,.107),
          (.141,5.373,1.226,.07,.099),(.127,5.406,1.194,.047,.074)],
          power=.85,rough=.003,seg=15,rings=10)
    pair([(.053,5.319,1.3,.01,.013),(.108,5.34,1.311,.029,.023),
          (.153,5.342,1.305,.025,.021),(.188,5.33,1.289,.007,.01)],
          axis='x',power=.92,rough=0,seg=14,rings=10,mat='Pitch',shade='17101b')
    # Snarl, nasolabial and masseter folds. Socketed teeth follow the arch.
    head([(0,5.209,1.065,.284,.141),(0,5.264,1.098,.298,.137),
          (0,5.316,1.112,.243,.139),(0,5.379,1.079,.145,.107)],
          power=.88,rough=.006,seg=23,rings=13)
    pair([(.297,5.068,.97,.072,.076),(.335,5.161,1.007,.09,.121),
          (.301,5.261,1.06,.078,.115),(.17,5.393,1.104,.038,.071),
          (.133,5.438,1.092,.029,.046)],power=.81,rough=.006,seg=16,rings=14,shade=.92)
    pair([(.317,5.082,1.034,.028,.054),(.326,5.142,1.083,.032,.047),
          (.286,5.244,1.153,.027,.039),(.184,5.349,1.2,.009,.021)],rough=.003,seg=14,rings=14,shade=1.05)
    # Recessed mouth extends into both jaws for the Draw action.
    arc=[(0,5.201,1.153,.081,.099),(.109,5.19,1.137,.082,.097),
         (.222,5.156,1.093,.079,.087),(.305,5.105,1.037,.053,.077),(.325,5.091,1.006,.027,.056)]
    crossbar('Mask',arc,power=.79,seg=15,rings=29,rough=0,mat='Pitch',shade='190f19')
    crossbar('Jaw',[(x,y-.024,z-.027,hy+.014,hz) for x,y,z,hy,hz in arc],
             seg=15,rings=25,rough=0,mat='Pitch',shade='20101a')
    for s in (-1,1):
        for i in range(5):
            for row in (0,1):
                x=(.0318+i*.062)*s*(1-row*.018)
                seam=5.204-1.03*x*x
                z=1.247-x*x*1.34-.019*row-.022*(i==4)
                height=.059-(x*x)*.101
                lo=seam if not row else seam-height
                rx=.035 if i<2 else .036
                a=[(x,lo,z,rx*.74,.02),(x,lo+.005,z,rx*.925,.025),
                   (x*1.008,lo+height-.006,z-.004,rx,.026),(x*1.01,lo+height,z-.01,rx*.88,.02)]
                if row:a=[(u,2*lo+height-v,w,rr,dd) for u,v,w,rr,dd in a[::-1]]
                def bite(patch):
                    radial=patch[:,:,0]**2-x*x
                    patch[:,:,1]-=1.03*radial
                    patch[:,:,2]-=1.31*radial
                    return patch
                loft('Jaw' if row else 'Mask',a,power=.43,seg=10,rings=8,mat='Ivory',alter=bite,
                     shade=['dec5a1','ead4b5','d6bd9a','c5ad8a','a68469'][i],rough=.0008)
    crossbar('Mask',[(0,5.285,1.216,.026,.057),(.09,5.279,1.201,.034,.06),
                     (.188,5.241,1.157,.034,.057),(.276,5.161,1.099,.028,.048),
                     (.326,5.09,1.032,.024,.028)],seg=16,rings=29,power=.87,rough=.003,head=True,shade=.88)
    crossbar('Jaw',[(0,5.127,1.211,.032,.069),(.151,5.108,1.19,.027,.061),
                    (.247,5.091,1.137,.034,.064),(.332,5.069,1.062,.019,.042)],
             power=.83,seg=15,rings=31,rough=.003,head=True,shade=.86)
    loft('Jaw',[(0,4.786,.867,.205,.207),(0,4.847,.872,.333,.326),
                (0,4.929,.864,.425,.394),(0,5.032,.83,.452,.4),
                (0,5.088,.821,.417,.352),(0,5.171,.693,.384,.287)],
                power=.72,seg=31,rings=17,rough=.01,head=True)
    bilateral('Jaw',[(.052,4.818,.997,.103,.119),(.122,4.875,1.101,.175,.174),
                      (.139,4.967,1.137,.181,.17),(.088,5.058,1.137,.148,.143),
                      (.093,5.079,1.145,.071,.092)],seg=19,rings=13,rough=.01,head=True,power=.73,shade=1.03)
    bilateral('Jaw',[(.245,4.882,.964,.122,.151),(.324,4.977,.947,.102,.164),
                      (.416,5.123,.776,.087,.201),(.445,5.267,.684,.079,.149)],power=.61,seg=16,rings=16,head=True,rough=.011)
    pair([(.473,5.281,.522,.054,.092),(.545,5.337,.507,.079,.136),
          (.578,5.467,.465,.081,.128),(.579,5.539,.458,.052,.09)],power=.83,seg=16,rings=12,rough=.007)
    pair([(.574,5.351,.536,.027,.042),(.621,5.425,.511,.029,.063),
          (.61,5.502,.493,.026,.04)],mat='Obsidian',shade='28202d',power=.92,rough=.002,seg=13,rings=11)

def atlas():
    # Shelf pack whole contiguous islands with three replicated border texels.
    W=2048
    ordered=sorted(enumerate(uvblocks),key=lambda x:-x[1][1][3])
    pos={}
    x=y=h=0
    for i,(_,(_,_,w,l,_)) in ordered:
        if w+6>W: raise ValueError(w)
        if x+w+6>W:
            y+=h; h=x=0
        pos[i]=(x+3,y+3)
        x+=w+6; h=max(h,l+6)
    H=128*((y+h+127)//128)
    print('Texture size',W,H,flush=True)
    colors=np.zeros((H,W,3),dtype='u1')
    glow=np.zeros_like(colors)
    normal=np.zeros_like(colors)
    normal[:]=[127,127,255]
    coords=[]
    for i,(p,(m,n,w,l,head)) in enumerate(uvblocks):
        x,y=pos[i]
        uv=np.meshgrid(np.linspace((x+.5)/W,(x+w-.5)/W,n),
                       np.linspace((y+.5)/H,(y+l-.5)/H,m))
        coords.append(np.stack(uv,axis=2).reshape(-1,2))
        a=np.meshgrid(np.linspace(0,m-1,l),np.linspace(0,n-1,w),indexing='ij')
        q=np.stack([map_coordinates(c.reshape(m,n),a,order=1,mode='nearest') for c in p.T],axis=2)
        b=np.empty((l,w,3),dtype='u1')
        e=np.empty_like(b)
        g=np.empty((l,w))
        rows=max(2,45000//w)
        for t in range(0,l,rows):
            d=q[t:t+rows]
            base,heat,bump=pigment(d.reshape(-1,3),head)
            b[t:t+rows]=base.reshape(d.shape)
            e[t:t+rows]=heat.reshape(d.shape)
            g[t:t+rows]=bump.reshape(d.shape[:2])
        dy,dx=np.gradient(g)
        scale=53.0
        v=unit(np.stack([-dx*scale,-dy*scale,np.ones_like(dy)],axis=2))
        nm=np.clip((v+1)*127.5,0,255).astype('u1')
        for page,tile in [(colors,b),(glow,e),(normal,nm)]:
            page[y-3:y+l+3,x-3:x+w+3]=np.pad(tile,((3,3),(3,3),(0,0)),mode='edge')
    raw=[]
    for img,isjpg in [(colors,True),(glow,False),(normal,True)]:
        buffer=io.BytesIO()
        pic=Image.fromarray(img)
        if isjpg:pic.save(buffer,format='JPEG',quality=90,subsampling=0)
        else:pic.save(buffer,format='PNG')
        raw.append((buffer.getvalue(),'image/jpeg' if isjpg else 'image/png'))
    return np.concatenate(coords).astype('<f4'),raw

def bronze_tiles():
    # The castings need a second UV scale. Use a seam-free periodic tile
    # for hammer marks, old oxide and fine broaching scratches.
    n=448
    a,b=np.meshgrid(np.arange(n)*TAU/n,np.arange(n)*TAU/n)
    a=a.ravel()
    b=b.ravel()
    def torus(freq,ratio=1.):
        return noise(np.stack([np.sin(a)*freq,np.sin(b)*freq*ratio,
                               (np.cos(a)+np.cos(b))*freq],axis=1))
    low=torus(4.1)
    mid=torus(14.7)
    high=torus(54.)
    scratches=torus(4.2,24.)
    tarnish=smooth((.53*low+.48*mid+.32*high-.34)*2.1)
    raised=sat(-.59*mid-1.1*high)*.15
    value=np.clip(.96+.047*low+.047*mid+.076*high+.036*scratches+raised,.47,1.)
    paint=value[:,None]*([1.,.992,.988]-tarnish[:,None]*[.368,.198,.104])
    metal=np.column_stack([np.ones_like(a),sat(.452+.097*mid+.06*high+.14*tarnish),
                           sat(.701-.192*tarnish+.071*scratches)])
    raw=[]
    for tile in (paint,metal):
        buf=io.BytesIO()
        pic=Image.fromarray(np.clip(tile.reshape(n,n,3)*255,0,255).astype('u1'))
        pic.save(buf,format='JPEG',quality=92,subsampling=0)
        raw.append(buf.getvalue())
    return raw

def finish():
    r.save()
    path=Path('Orrek.glb')
    raw=path.read_bytes()
    size=struct.unpack_from('<I',raw,12)[0]
    doc=json.loads(raw[20:20+size])
    binary=bytearray(raw[28+size:])
    def append(block):
        binary.extend(bytes(-len(binary)%4))
        doc['bufferViews'].append(dict(buffer=0,byteOffset=len(binary),byteLength=len(block)))
        binary.extend(block)
        return len(doc['bufferViews'])-1
    doc['asset']['generator']='Veyr / Orrek / chained portrait'
    doc['extensionsUsed']=['KHR_materials_emissive_strength']
    for i,mat in enumerate(doc['materials']):
        label=mat['name']
        if label=='Kiln':
            uv,images=atlas()
            primitive=doc['meshes'][0]['primitives'][i]
            assert len(uv)==doc['accessors'][primitive['attributes']['POSITION']]['count']
            primitive['attributes']['TEXCOORD_0']=len(doc['accessors'])
            doc['accessors'].append(dict(bufferView=append(uv.tobytes()),type='VEC2',componentType=5126,count=len(uv)))
            doc['images']=[dict(bufferView=append(raw),mimeType=mime,name=name)
                           for (raw,mime),name in zip(images,['Basalt','Lava','Fracture relief'])]
            doc['textures']=[dict(source=j) for j in range(3)]
            mat['pbrMetallicRoughness']['baseColorTexture']=dict(index=0)
            mat['emissiveTexture']=dict(index=1)
            mat['normalTexture']=dict(index=2,scale=.81)
            mat['emissiveFactor']=[1,1,1]
            mat['extensions']={'KHR_materials_emissive_strength':{'emissiveStrength':3.61}}
        if label=='Cast':
            primitive=doc['meshes'][0]['primitives'][i]
            p=np.concatenate([b[0] for b in r.parts['Cast']])
            uv=(p@np.array([[.871,-.091],[.072,.882],[.351,-.678]])).astype('<f4')
            primitive['attributes']['TEXCOORD_0']=len(doc['accessors'])
            doc['accessors'].append(dict(bufferView=append(uv.tobytes()),type='VEC2',componentType=5126,count=len(uv)))
            first=len(doc['images'])
            for j,(raw,name) in enumerate(zip(bronze_tiles(),['Bronze wear','Cast response'])):
                doc['images'].append(dict(bufferView=append(raw),mimeType='image/jpeg',name=name))
                doc['textures'].append(dict(source=first+j))
            mat['pbrMetallicRoughness'].update(baseColorTexture=dict(index=first),
                     metallicRoughnessTexture=dict(index=first+1),metallicFactor=1.,roughnessFactor=1.)
        if label in ('Furnace','Fire'):
            mat['emissiveFactor']=[1,.162,.003] if label=='Furnace' else [1,.62,.09]
            mat['extensions']={'KHR_materials_emissive_strength':{'emissiveStrength':4.7 if label=='Furnace' else 6.9}}
    binary.extend(bytes(-len(binary)%4))
    doc['buffers'][0]['byteLength']=len(binary)
    js=json.dumps(doc,separators=(',',':'),allow_nan=False).encode()
    js+=b' '*(-len(js)%4)
    head=struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(binary),len(js),b'JSON')
    path.write_bytes(head+js+struct.pack('<I4s',len(binary),b'BIN\0')+binary)
    print(path, path.stat().st_size,flush=True)

def body():
    # The upper counterweight is three spans across. Tuck the elbows back
    # to clear the travelling shackles when the arms come up.
    loft('Spine',[(0,2.29,-.12,.34,.3),(0,2.54,-.14,.811,.624),
                  (0,2.92,-.183,.86,.625),(0,3.349,-.125,.885,.641),
                  (0,3.62,-.13,1.136,.703),(0,3.911,-.11,1.222,.77)],
         seg=32,rings=21,power=.72,rough=.052,blend=('Sternum',3.08,3.84),shade=.76,tex=.7)
    loft('Sternum',[(0,3.132,-.111,.737,.541),(0,3.462,-.127,1.047,.725),
                    (0,3.85,-.121,1.39,.815),(0,4.378,-.1,1.666,.878),
                    (0,4.731,-.14,1.562,.899),(0,5.057,-.185,1.05,.663),
                    (0,5.289,-.151,.554,.508)],
         seg=43,rings=26,power=.72,rough=.057,blend=('Spine',3.94,3.03),shade=.87,tex=.82)
    loft('Neck',[(0,4.579,.042,.705,.629),(0,4.849,.148,.664,.61),
                 (0,5.087,.234,.593,.552),(0,5.342,.381,.531,.512),
                 (0,5.64,.362,.431,.466)],
         seg=29,rings=19,power=.71,rough=.034,blend=('Sternum',5.303,4.599),shade=.91,tex=1.21)
    # Pectoral planes and sternocleidomastoids. Split along the load path.
    bilateral('Sternum',[(.396,3.652,.523,.332,.193),(.639,3.813,.506,.604,.337),
            (.697,4.083,.523,.679,.397),(.653,4.488,.447,.658,.417),
            (.746,4.756,.333,.454,.354),(.999,4.916,.194,.284,.319)],
            seg=28,rings=21,power=.62,rough=.054,shade=1.03,tex=1.3,slant=.19)
    bilateral('Sternum',[(.09,4.284,.62,.045,.112),(.237,4.514,.708,.231,.193),
             (.492,4.719,.611,.357,.199),(.831,4.922,.41,.329,.179),
             (1.219,5.044,.18,.176,.141),(1.428,5.071,.078,.073,.102)],
             seg=20,rings=17,power=.57,rough=.048,shade=1.03,tex=1.16)
    bilateral('Sternum',[(.239,4.734,-.329,.332,.555),(.292,5.128,-.149,.421,.497),
             (.376,5.435,-.01,.422,.421),(.447,5.621,.09,.171,.302),
             (.36,5.75,.261,.071,.156)],power=.68,seg=22,rings=16,rough=.042,blend=('Neck',4.70,5.62))
    bilateral('Sternum',[(.14,5.204,-.241,.295,.46),(.523,5.15,-.217,.343,.561),
             (.862,5.023,-.159,.374,.601),(1.153,4.982,-.123,.351,.583),
             (1.482,4.828,-.101,.145,.403)],axis='x',power=.72,seg=20,rings=18,rough=.043)
    bilateral('Neck',[(.109,4.746,.567,.082,.105),(.319,4.918,.507,.178,.182),
             (.5,5.188,.38,.174,.214),(.547,5.367,.502,.087,.193),
             (.443,5.568,.536,.052,.095)],seg=15,rings=15,power=.66,rough=.03,
             blend=('Sternum',5.311,4.727),tex=1.18)
    bilateral('Sternum',[(.607,3.153,-.373,.149,.158),(.818,3.573,-.419,.305,.373),
             (1.01,4.031,-.534,.422,.363),(1.213,4.518,-.533,.36,.372),
             (1.284,4.788,-.495,.216,.283)],seg=20,rings=15,power=.74,rough=.051)
    bilateral('Sternum',[(.241,3.731,-.644,.163,.185),(.425,4.149,-.69,.359,.331),
             (.644,4.539,-.661,.501,.34),(.759,4.944,-.585,.402,.259),
             (.332,5.293,-.426,.179,.241)],seg=20,rings=15,power=.74,rough=.05)
    # Scuted lower core, covered even from below.
    loft('Spine',[(0,2.216,.201,.147,.165),(0,2.566,.282,.312,.299),
                  (0,2.923,.365,.494,.322),(0,3.168,.433,.367,.284),
                  (0,3.285,.451,.202,.192)],seg=23,rings=15,power=.59,rough=.052,shade=.95)
    loft('Spine',[(0,3.065,.391,.29,.198),(0,3.311,.502,.547,.284),
                  (0,3.498,.435,.571,.328),(0,3.649,.486,.417,.27),
                  (0,3.814,.455,.289,.227)],seg=25,rings=16,power=.67,rough=.054,
                  blend=('Sternum',3.046,3.909))
    bilateral('Spine',[(.341,2.418,.321,.087,.11),(.537,2.744,.326,.263,.224),
              (.783,3.109,.319,.192,.213),(.71,3.315,.266,.155,.187),
              (.581,3.376,.267,.081,.133)],seg=18,rings=14,power=.63,rough=.049)
    bilateral('Spine',[(.427,2.877,.436,.132,.124),(.655,3.32,.37,.229,.295),
              (.881,3.588,.355,.223,.201),(.979,3.83,.409,.126,.112)],
              seg=18,rings=14,power=.63,rough=.044,blend=('Sternum',3.145,3.872))
    bilateral('Spine',[(.42,2.184,-.319,.193,.165),(.556,2.42,-.351,.377,.411),
              (.557,2.627,-.355,.347,.393),(.347,2.907,-.341,.251,.277)],
              seg=20,rings=14,power=.73,rough=.043)
    for s,k in [(1,'L'),(-1,'R')]:
        shoulder='Shoulder'+k
        arm='Arm'+k
        fist='Fist'+k
        thigh='Thigh'+k
        shin='Shin'+k
        foot='Foot'+k
        def at(x,y,z):return (s*x,y,z)
        r.joint(shoulder,at(1.37,4.537,-.102),'Sternum')
        r.joint(arm,at(2.072,3.452,-.097),shoulder)
        r.joint(fist,at(2.122,2.767,.471),arm)
        r.joint(thigh,at(.59,2.469,-.11),'Root')
        r.joint(shin,at(1.06,1.387,.19),thigh)
        r.joint(foot,at(1.31,.37,-.102),shin)
        def rock(key,pts,**kw):
            loft(key,[(x*s,y,z,a,b) for x,y,z,a,b in pts],**kw)
        rock(shoulder,[(1.917,4.193,.165,.242,.117),(2.106,4.378,.249,.282,.312),
                       (2.027,4.615,.196,.249,.302),(1.788,4.859,.115,.114,.171)],
             seg=14,rings=12,power=.46,rough=.052,shade=.87,tex=1.27)
        rock(shoulder,[(1.464,4.517,.161,.228,.319),(1.436,4.742,.272,.229,.327),
                       (1.666,4.891,.132,.179,.313),(1.733,4.978,.014,.078,.145)],
             seg=16,rings=14,power=.49,rough=.051,shade=.94,tex=1.18)
        rock(shoulder,[(2.036,3.192,-.111,.241,.267),(1.967,3.54,-.123,.421,.431),
                       (1.852,3.903,-.116,.545,.56),(1.715,4.361,-.122,.646,.688),
                       (1.552,4.708,-.125,.686,.705),(1.432,4.996,-.201,.423,.498),
                       (1.389,5.056,-.199,.186,.244)],
             seg=29,rings=23,power=.69,rough=.056,blend=('Sternum',4.439,5.321))
        rock(shoulder,[(1.558,4.077,.244,.14,.164),(1.638,4.487,.268,.369,.436),
                       (1.537,4.819,.188,.37,.417),(1.53,5.039,.039,.223,.246),
                       (1.584,5.105,-.099,.089,.147)],seg=22,rings=17,power=.56,rough=.05,tex=1.22)
        rock(shoulder,[(1.909,3.89,.034,.192,.343),(1.983,4.265,.102,.393,.477),
                       (1.919,4.519,.094,.436,.492),(1.864,4.824,.036,.305,.387),
                       (1.591,5.027,-.13,.132,.205)],seg=24,rings=19,power=.59,rough=.062,tex=1.3)
        rock(shoulder,[(1.805,4.11,-.387,.281,.221),(1.868,4.523,-.42,.461,.383),
                       (1.739,4.927,-.4,.273,.312),(1.516,5.012,-.303,.143,.229)],
                       seg=18,rings=15,power=.64,rough=.056)
        rock(shoulder,[(2.049,3.288,.097,.126,.18),(1.873,3.493,.19,.305,.308),
                       (1.785,3.832,.22,.41,.368),(1.736,4.122,.157,.317,.32),
                       (1.7,4.338,.12,.17,.19)],seg=21,rings=15,power=.7,rough=.048)
        rock(shoulder,[(2.047,3.287,-.326,.203,.224),(1.887,3.69,-.349,.439,.413),
                       (1.794,4.002,-.383,.39,.353),(1.898,4.309,-.398,.268,.237)],
                        seg=18,rings=15,power=.63,rough=.045)
        rock(arm,[(2.117,2.447,.633,.261,.242),(2.136,2.737,.472,.355,.33),
                  (2.125,3.056,.174,.491,.431),(2.102,3.339,.005,.483,.485),
                  (2.077,3.534,-.097,.41,.412),(2.034,3.663,-.135,.24,.221)],
             seg=22,rings=18,power=.61,rough=.045,blend=(shoulder,3.189,3.713))
        rock(arm,[(2.122,2.64,.656,.137,.172),(2.047,2.843,.546,.239,.233),
                  (1.953,3.139,.356,.365,.307),(1.982,3.424,.212,.243,.212),
                  (2.054,3.546,.123,.14,.108)],seg=20,rings=17,power=.53,rough=.046)
        rock(arm,[(2.198,2.618,.389,.132,.169),(2.329,2.933,.203,.253,.401),
                  (2.386,3.319,-.019,.203,.399),(2.314,3.458,-.079,.163,.288),
                  (2.176,3.618,-.16,.112,.127)],seg=20,rings=16,power=.56,rough=.052)
        rock(arm,[(2.183,2.936,-.219,.19,.177),(2.163,3.241,-.321,.349,.32),
                  (2.078,3.458,-.338,.308,.342),(2.058,3.606,-.29,.156,.223)],
                  seg=18,rings=14,power=.67,rough=.042)
        rock(fist,[(2.151,1.976,.731,.213,.253),(2.141,2.183,.752,.381,.352),
                   (2.131,2.426,.721,.405,.37),(2.171,2.636,.581,.388,.312),
                   (2.161,2.816,.456,.251,.22)],
             seg=22,rings=16,power=.63,rough=.033,blend=(arm,2.585,2.898))
        # Four independently bent fingers, paired thumb, and dorsal ridges.
        for j in range(4):
            t=j-.93
            x=1.846+j*.191
            z=1.032-.043*t*t
            y=.047*t
            rock(fist,[(x-.029,1.856+y,z-.203,.076,.073),
                       (x-.012,1.923+y,z-.046,.11,.162),
                       (x,2.019+y,z+.026,.117,.164),
                       (x+.013,2.138+y,z+.063,.111,.135),
                       (x+.021,2.259+y,z,.103,.119),
                       (x+.036,2.307+y,z-.093,.088,.093)],
                       seg=13,rings=14,power=.55,rough=.016)
            rock(fist,[(x-.012,1.82+y,z-.341,.058,.081),
                       (x,1.894+y,z-.219,.109,.147),
                       (x,2.031+y,z-.17,.104,.116),
                       (x,2.158+y,z-.243,.083,.086)],
                       seg=12,rings=10,power=.58,rough=.013)
            rock(fist,[(x+.031,2.264+y,z-.058,.063,.071),
                       (x+.028,2.409+y,z-.069,.117,.113),
                       (x+(2.153-x)*.43,2.604+y,z-.21,.083,.086),
                       (x+(2.153-x)*.66,2.734+y,z-.34,.053,.064)],
                       seg=12,rings=10,power=.54,rough=.016)
        rock(fist,[(1.669,2.054,1.039,.071,.083),(1.716,2.158,1.074,.12,.142),
             (1.828,2.314,1.072,.161,.146),(2.021,2.404,1.03,.169,.149),
             (2.124,2.501,.909,.126,.133)],seg=17,rings=14,power=.64,rough=.019)
        rock(fist,[(1.668,2.027,.968,.062,.07),(1.706,2.128,.956,.118,.145),
             (1.768,2.268,1.062,.129,.117),(1.824,2.304,1.082,.071,.089)],
             seg=13,rings=11,power=.56,rough=.014)
        rock(thigh,[(1.068,1.223,.169,.248,.273),(1.03,1.348,.128,.362,.418),
                    (.918,1.713,.093,.534,.517),(.77,2.163,-.071,.583,.618),
                    (.579,2.499,-.122,.465,.511),(.532,2.643,-.133,.347,.397)],
             seg=24,rings=19,power=.72,rough=.055,blend=('Spine',2.08,2.818))
        rock(thigh,[(1.056,1.455,.327,.166,.185),(1.031,1.722,.361,.333,.337),
                    (.911,2.054,.256,.341,.367),(.729,2.298,.156,.257,.337),
                    (.592,2.483,.131,.166,.217)],seg=21,rings=18,power=.58,rough=.051)
        rock(thigh,[(.879,1.474,.237,.151,.208),(.74,1.849,.268,.262,.275),
                    (.61,2.077,.216,.27,.249),(.509,2.239,.146,.119,.201)],
                    seg=18,rings=14,power=.62,rough=.048)
        rock(thigh,[(1.16,1.541,.012,.124,.301),(1.128,1.878,-.027,.337,.495),
                    (.952,2.218,-.122,.347,.477),(.913,2.418,-.086,.164,.325)],
                    seg=17,rings=15,power=.62,rough=.05)
        rock(shin,[(1.338,.197,-.072,.33,.365),(1.334,.435,-.104,.391,.405),
                   (1.24,.879,-.095,.424,.508),(1.184,1.131,.01,.46,.447),
                   (1.06,1.334,.177,.408,.448),(1.025,1.577,.194,.252,.324)],
                   seg=23,rings=19,power=.65,rough=.047,blend=(thigh,1.14,1.872))
        rock(shin,[(1.26,.399,.156,.139,.166),(1.256,.748,.209,.248,.22),
                   (1.173,1.063,.279,.27,.225),(1.088,1.342,.349,.186,.183)],
                   seg=18,rings=15,power=.55,rough=.048)
        rock(shin,[(1.009,1.018,.262,.127,.148),(1.101,1.233,.424,.298,.279),
                   (1.065,1.439,.462,.268,.231),(1.098,1.588,.38,.159,.186)],
                   seg=18,rings=14,power=.52,rough=.044)
        rock(shin,[(1.334,.498,-.297,.213,.199),(1.324,.868,-.298,.368,.343),
                   (1.229,1.102,-.201,.369,.426),(1.126,1.293,-.181,.226,.237)],
                   seg=17,rings=14,power=.65,rough=.049)
        rock(foot,[(1.363,.045,.128,.525,.649),(1.367,.127,.173,.539,.682),
                   (1.338,.268,.086,.467,.626),(1.328,.394,-.031,.422,.447),
                   (1.304,.553,-.093,.326,.316)],seg=25,rings=16,power=.56,rough=.034,shade=.92)
        rock(foot,[(1.367,.14,.459,.37,.249),(1.36,.259,.371,.431,.365),
                   (1.338,.429,.169,.341,.317),(1.339,.544,.041,.203,.221)],
                   seg=20,rings=14,power=.58,rough=.042)
        for j in range(5):
            x=.912+.241*j
            z=.876-.031*j**1.51
            h=.281-.024*j
            rad=.15-j*.011
            rock(foot,[(x,.015,z,rad*.86,.209),(x,.055,z+.007,rad,.23),
                       (x,h*.649,z,rad,.224),(x+.017,h*.843,z-.063,rad*.91,.218),
                       (x+.072,h,z-.214,rad*.719,.136)],
                       seg=14,rings=11,power=.51,rough=.014,shade=.91)

def cleave(k,center,extent,yaw=0,roll=0,pitch=0,face=False,light=1.,blend=None):
    """Eight irregular flaked planes, shaded with the same bind-space field."""
    a,b,c=np.radians([yaw,roll,pitch])
    normal=np.array([sin(a)*cos(c),sin(c),cos(a)*cos(c)])
    right=np.array([cos(a),0,-sin(a)])
    up=np.cross(normal,right)
    u=right*cos(b)+up*sin(b)
    v=up*cos(b)-right*sin(b)
    # Keep one broad edge, offset the short edges into the host volume.
    xy=np.array([[.99,.16],[.73,.79],[.13,1.],[-.61,.91],[-.99,.181],
                 [-.803,-.54],[-.227,-1.],[.593,-.82]])
    xy+=rng.uniform(-.135,.135,xy.shape)
    loops=np.array([[.01,-1.],[.68,-.893],[.982,-.304],[1.,.04],
                    [.884,.606],[.811,.801],[.746,.889],[.442,.974],
                    [.193,.989],[.004,1.]])
    m=len(loops); n=25
    d=np.zeros((m,n,3))
    sel=np.arange(n)//3
    frac=(np.arange(n)%3)/3
    rim=rng.uniform(-.255,.188,(len(xy),3))
    for j,(scale,z) in enumerate(loops):
        edge=np.column_stack([xy*scale,np.repeat(z,len(xy))])+rim*scale
        blend1=edge[sel%len(xy)]*(1-frac[:,None])+edge[(sel+1)%len(xy)]*frac[:,None]
        d[j]=blend1
    d[:,:,0]+=.09*d[:,:,2]
    d[:,:,1]-=.147*d[:,:,2]
    p=(d.reshape(-1,3)*extent)@np.stack([u,v,normal])+center
    h=rockfield(p,face)[0]
    p+=normal[None,:]*(extent[2]*h*.78)[:,None]
    p+=normal[None,:]*(extent[2]*noise(p*44)*.057)[:,None]
    p[:,1]=np.maximum(p[:,1],.001)
    tex=142. if face else 71.
    tex*=float(os.getenv('TEX','.873'))
    uv=(m,n,max(26,round(tex*np.pi*(extent[0]+extent[1]))),max(20,round(tex*(extent[0]+extent[1]+extent[2]))),face)
    col=np.repeat([.39,.49,.59,.78,.85,1.,1.02,.92,.89,.87],n)*light
    col=np.repeat(col[:,None],3,axis=1)
    col*=np.clip(.931+.12*noise(p*14),.7,1.1)[:,None]
    t=grid(m,n)
    end=(m-1)*n
    t=np.vstack([t,[(0,j+1,j) for j in range(1,n-2)],[(end,end+j,end+j+1) for j in range(1,n-2)]])
    submit(k,p,t,'Kiln',col,uv=uv,blend=blend)

def facets():
    for s,k in [(1,'L'),(-1,'R')]:
        def flake(key,x,y,z,w,h,d,yaw=0,roll=0,pitch=0,**kw):
            cleave(key,(x*s,y,z),(w,h,d),yaw*s,roll*s,pitch,**kw)
        flake('Shoulder'+k,1.588,4.771,.48,.221,.319,.189,7,-24,25,light=1.09)
        flake('Shoulder'+k,1.97,4.447,.462,.346,.421,.261,17,26,12,light=.981)
        flake('Shoulder'+k,2.218,4.36,.129,.345,.48,.25,65,21,6,light=1.15)
        flake('Shoulder'+k,1.966,4.713,-.037,.29,.34,.199,49,22,44)
        flake('Shoulder'+k,1.672,4.897,-.081,.19,.348,.175,19,21,73,light=.987)
        flake('Shoulder'+k,1.686,3.825,.467,.217,.289,.173,-16,13,4)
        flake('Shoulder'+k,1.947,3.793,.389,.244,.348,.184,27,17,2,light=.89)
        flake('Shoulder'+k,2.024,4.413,-.585,.343,.412,.245,149,-11,16)
        flake('Shoulder'+k,1.772,4.527,-.704,.321,.445,.151,169,9,13)
        flake('Shoulder'+k,1.83,3.834,-.572,.242,.356,.226,184,19,-4)
        flake('Sternum',.413,4.555,.754,.273,.402,.198,-4,-41,16,light=1.04)
        flake('Sternum',.364,4.011,.777,.287,.413,.18,-11,-52,-12,light=1.045)
        flake('Sternum',.85,3.941,.74,.348,.373,.196,12,-31,-7)
        flake('Sternum',.687,4.529,-.902,.351,.507,.178,165,-28,3)
        flake('Spine',.64,2.867,.457,.172,.31,.123,7,-29,-3)
        flake('Arm'+k,1.962,3.191,.517,.273,.362,.182,-9,16,23)
        flake('Arm'+k,2.284,3.106,.387,.199,.373,.18,43,11,29)
        flake('Arm'+k,2.455,3.127,.059,.247,.349,.184,81,-21,23,light=.982)
        flake('Fist'+k,2.332,2.424,.879,.171,.221,.108,34,-8,18)
        flake('Thigh'+k,1.016,1.975,.452,.309,.434,.236,11,26,14)
        flake('Thigh'+k,1.143,1.898,.218,.204,.374,.219,66,2,13)
        flake('Shin'+k,1.101,1.329,.539,.283,.245,.186,6,27,9,light=1.072)
        flake('Shin'+k,1.253,.911,.304,.197,.297,.169,12,11,5)
        flake('Shin'+k,1.439,.96,.095,.284,.353,.229,53,-21,8)
        flake('Foot'+k,1.367,.317,.563,.314,.231,.148,7,9,28)
        flake('Mask',.343,5.535,.964,.098,.117,.086,31,-12,22,face=True)
        flake('Mask',.272,5.71,1.019,.133,.079,.077,12,17,19,face=True)
        flake('Mask',.211,5.811,.857,.137,.111,.081,19,17,39,face=True)
        flake('Jaw',.154,5.196,1.112,.144,.076,.057,14,-5,2,face=True)
        flake('Jaw',.268,5.218,1.034,.092,.116,.067,43,11,4,face=True)
    cleave('Spine',(.06,3.351,.64),(.398,.237,.191),3,9,2,blend=('Sternum',3.04,3.907))
    cleave('Spine',(-.032,2.893,.579),(.302,.393,.197),-11,6,9)


def patina(p,base):
    cast=linear(base) if isinstance(base,str) else np.asarray(base)
    exposure=fbm(p*13)
    verdigris=smooth((noise(p*6.41)+.37*noise(p*32.)-.32)*1.3)*.65
    aged=cast*np.clip(.922+exposure*.34,.394,1.3)[:,None]
    return np.clip(aged*(1-verdigris[:,None])+linear("567268")*verdigris[:,None],0,1)

def loopgrid(a,b):
    # Consecutive wrap in each direction leaves solid, closed castings.
    t=np.arange(a*b).reshape(a,b)
    right=np.roll(t,-1,axis=1)
    up=np.roll(t,-1,axis=0)
    return np.stack((t,right,up,up,right,np.roll(up,-1,axis=1)),axis=2).reshape(-1,3)
def lathe(key,ctr,profile,steps=44,mat='Cast',arc=None):
    if arc:
        start,end=arc
        ang=np.linspace(start,end,steps)
    else:ang=np.arange(steps)*TAU/steps
    rr,zz=np.array([p[:2] for p in profile]).T
    pos=np.stack([rr[:,None]*np.cos(ang),rr[:,None]*np.sin(ang),
                  np.broadcast_to(zz[:,None],(len(profile),steps))],axis=2)
    p=pos.reshape(-1,3)+ctr
    clr=np.repeat([linear(c[2]) for c in profile],steps,axis=0)
    t=loopgrid(len(profile),steps)
    if arc:
        t=t.reshape(-1,steps,2,3)[:,:-1].reshape(-1,3)
        ends=[]
        for i in range(1,len(profile)-1):
            ends.extend([[0,(i+1)*steps,i*steps],[steps-1,(i+1)*steps-1,(i+2)*steps-1]])
        t=np.vstack([t,ends])
    submit(key,p,t,mat,patina(p,clr))
def strake(key,row,wide,narrow,steps=29):
    # Raised edges, worn gold bands framing a dark cast central channel.
    center=np.array(row)
    u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(center,axis=0),axis=1))]
    line=PchipInterpolator(u,center,axis=0)(np.linspace(0,u[-1],steps))
    tangent=unit(np.gradient(line,axis=0))
    if abs(tangent[0,0])>.72:
        U=unit(np.cross(np.tile([.0,.0,1.],(steps,1)),tangent))
    else:U=np.tile([1.,0.,0.],(steps,1))
    U=unit(U-tangent*np.sum(U*tangent,axis=1)[:,None])
    V=unit(np.cross(tangent,U))
    if V[0,2]<0:U,V=-U,-V
    profile=[
        (0.,.59,'9c673d'),(.55,.59,'aa7748'),(.595,.62,'5f3d2c'),(.625,.85,'d69959'),
        (.672,.92,'f7c277'),(.916,.93,'c5874a'),(.971,.872,'f9c573'),(1.,.699,'97623c'),
        (1.,-.51,'65412d'),(.955,-.716,'cea16a'),(.734,-.72,'af7644'),
        (.666,-.642,'805336'),(.636,-.488,'765136'),(.57,-.44,'935934'),(0.,-.44,'835237')]
    profile+= [(-x,y,col) for x,y,col in profile[1:-1][::-1]]
    shape=np.array([[x*wide,y*narrow] for x,y,c in profile])
    q=line[:,None,:]+U[:,None,:]*shape[None,:,0:1]+V[:,None,:]*shape[None,:,1:2]
    p=q.reshape(-1,3)
    colour=np.tile([linear(c[2]) for c in profile],(steps,1))
    t=loopgrid(steps,len(profile)).reshape(steps,-1,3)[:-1].reshape(-1,3)
    submit(key,p,t[:,::-1],'Cast',patina(p,colour))
def chainlink(key,center,angle,scale=1.):
    # Swept rectangular iron links with inset planes, alternately crossed.
    U=np.array([cos(angle),0,sin(angle)])
    V=np.array([0.,1.,0])
    W=np.cross(U,V)
    l,m=24,10
    a=np.linspace(0,TAU,l,endpoint=False)
    b=np.linspace(0,-TAU,m,endpoint=False)
    path=.095*spow(np.cos(a),.85)[:,None]*U+.161*spow(np.sin(a),.85)[:,None]*V
    tangent=unit(np.roll(path,-1,axis=0)-np.roll(path,1,axis=0))
    normal=np.cross(tangent,W)
    q=path[:,None,:]+.039*spow(np.cos(b),.69)[None,:,None]*normal[:,None,:]+.041*spow(np.sin(b),.69)[None,:,None]*W
    p=scale*q.reshape(-1,3)+center
    colour=np.tile([linear("af7544" if i%5 in (1,4) else "70452d") for i in range(m)],(l,1))
    submit(key,p,loopgrid(l,m),'Cast',patina(p,colour))
def irons():
    for s,k in [(1,'L'),(-1,'R')]:
        yoke='Yoke'+k
        chain='Chain'+k
        shoulder='Shoulder'+k
        band='Stripe'+k
        ctr=np.array([s*1.086,4.339,.918])
        hook=ctr+[0,0,.343]
        r.joint(yoke,ctr,'Sternum')
        r.joint(chain,hook,yoke)
        r.joint(band,(s*1.411,4.864,.585),shoulder)
        r.sockets['Lock'+k]=(yoke,hook)
        r.sockets['Grip'+k]=(chain,hook+[0,-1.322,.124])
        # Each half has a separate transform for the two lock releases.
        strake(yoke,[(s*.001,4.435,1.008),(s*.36,4.427,1.001),
                     (s*.767,4.379,.975),(s*1.104,4.326,.899)],.161,.096,steps=20)
        strake(yoke,[(s*1.076,4.306,.877),(s*1.109,4.768,.753),
                     (s*1.116,4.993,.571),(s*1.108,5.199,.344),
                     (s*1.076,5.287,.014),(s*1.048,5.229,-.416),
                     (s*1.046,5.145,-.758),(s*1.011,4.781,-1.022),
                     (s*.935,4.382,-1.089),(s*.86,4.284,-1.085)],
                     .183,.091,steps=50)
        strake(yoke,[(s*.001,4.37,-1.119),(s*.242,4.36,-1.133),
                     (s*.65,4.314,-1.096),(s*1.008,4.307,-1.038)],
                     .128,.095,steps=17)
        # Recessed lock with three cast lips and a removable central shackle.
        lathe(yoke,ctr,[(.348,-.216,'48322b'),(.377,-.179,'77543a'),(.377,-.123,'9a6a43'),
                        (.351,-.089,'724632'),(.347,.082,'714932'),(.371,.096,'c7924c'),
                        (.381,.123,'956836'),(.38,.156,'be8546'),(.356,.177,'ffc875'),
                        (.318,.177,'d99b58'),(.291,.163,'be8846'),(.288,.14,'774329'),
                        (.271,.128,'b88049'),(.241,.128,'ae723c'),(.186,.13,'bd8a56'),
                        (.169,.16,'dab46f'),(.144,.163,'c18857'),(.127,.143,'735032'),
                        (.129,-.131,'241c1a'),(.184,-.185,'37261e')],steps=55)
        lathe(yoke,ctr,[(.162,.147,'5a402e'),(.17,.178,'68482e'),(.166,.205,'95623a'),
                        (.152,.213,'f9b568'),(.132,.213,'b47743'),(.122,.197,'a26c37'),
                        (.12,.136,'604534')],mat='Edge',steps=37)
        for j in range(4):
            angle=.07*s+j*pi/2
            lathe(yoke,ctr,[(.368,.05,'805134'),(.391,.071,'c28843'),(.397,.164,'955b34'),
                 (.379,.195,'f7bd66'),(.286,.202,'b07943'),(.268,.197,'efb865'),
                 (.254,.159,'6d472d'),(.28,.136,'836343')],steps=6,arc=(angle-.189,angle+.189))
        for j in range(16):
            if j%4==0:continue
            a=.07*s+j*pi/8.
            cx=ctr[0]+.33*cos(a)
            cy=ctr[1]+.33*sin(a)
            loft(yoke,[(cx,cy,1.088,.014,.014),(cx,cy,1.106,.013,.013),(cx,cy,1.114,.01,.01)],
                 axis='z',mat='Edge',shade='efb66d',rough=.0009,power=.91,rings=6,seg=7)
        # Pivot with two ears and a captured bronze pin.
        for h in (-1,1):
            x=ctr[0]+.063*h
            loft(yoke,[(x,ctr[1],1.002,.049,.078),(x,ctr[1],1.191,.046,.09),
                       (x,ctr[1],1.27,.043,.071),(x,ctr[1],1.304,.039,.037)],
                       axis='z',power=.57,seg=13,rings=10,mat='Cast',shade=lambda p,n:patina(p,"95653f"),rough=.001)
        lathe(yoke,ctr,[(.101,-.13,'23170f'),(.109,.192,'674028'),(.095,.239,'875230'),
                        (.001,.213,'664124'),(.001,-.125,'34251e')],steps=21)
        x,y,z=hook
        loft(yoke,[(x-.13,y,z,.035,.035),(x-.107,y,z,.048,.048),(x-.091,y,z,.037,.037),
                   (x+.091,y,z,.037,.037),(x+.107,y,z,.048,.048),(x+.13,y,z,.035,.035)],
             axis='x',power=.94,mat='Edge',shade=lambda p,n:patina(p,'ebac5c'),rough=.001,rings=14,seg=13)
        for n in range(6):
            chainlink(chain,(x,y-.095-n*.225,z+.055+.08*min(1,n)),pi*(.5 if n%2==0 else .03*s))
        # A local sliding emitter follows the shoulder during the Pour telegraph.
        loft(band,[(1.451*s,4.811,.633,.007,.006),(1.541*s,4.766,.65,.023,.021),
                   (1.619*s,4.758,.656,.015,.017),(1.702*s,4.731,.646,.004,.006)][::s],
                   axis='x',power=.72,seg=8,rings=13,mat='Furnace',shade='ff7c15',rough=.002)
    strake('Sternum',[(-.045,4.436,1.035),(.045,4.436,1.035)],.165,.098,steps=5)

def performance(u,action):
    p=Pose()
    t=TAU*u
    v=sin(t)
    held=(1-cos(pi*min(1,u*4/3)))/2 if action=='Draw' else 0
    hot=sin(pi*u)**2 if action=='Pour' else 0
    if u>.75:held*=(1+cos(pi*(u-.75)*4))/2
    p.turn('Spine',-.056*held+.014*v,.115*hot)
    p.turn('Sternum',-.105*held+.014*v,.024*v,-.132*hot)
    p.turn('Neck',-.129*held+.031*sin(t+.4),.065*v)
    p.turn('Mask',-.151*held+.103*hot-.03,.204*hot+.063*sin(t-.76))
    p.turn('Jaw',.207*held+.098*hot+.011*(1+v))
    for k,s in [('L',1),('R',-1)]:
        side=hot if k=='L' else hot*.19
        p.turn('Shoulder'+k,-.19*held-.73*side,0,s*(.027+.024*v+.189*held+.33*side))
        p.turn('Arm'+k,-.38*held-.67*side-.053*sin(t+.46),s*.26*side)
        p.turn('Fist'+k,.185*side,s*.066*v)
        p.turn('Chain'+k,-.024+.069*sin(t-.35*s)-.189*held,s*.095*v,-s*(.53*held+.052*sin(t+.2*s))+.092*hot)
        p.shift('Stripe'+k,s*.187*side,-.043*side,-.108+.116*side)
        p.scale('Stripe'+k,1,.055+1.28*side,.064+.93*side)
    return p

if __name__=='__main__':
    face()
    body()
    facets()
    irons()
    r.clip('Idle',4.6,lambda u:performance(u,'Idle'))
    r.clip('Draw',4,lambda u:performance(u,'Draw'),gather_s=3)
    r.clip('Pour',2.6,lambda u:performance(u,'Pour'),tell_s=1.3)
    finish()
