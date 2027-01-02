"""Experimental, cutout winter coat for plate 711. No changes to the game rig.

Run with the portrait/hero folder on PYTHONPATH. Source is the checked 711 portrait,
not the 10 m game asset. This test preserves the weather adapter's two UV channels.
"""
from pathlib import Path
import numpy as np
from PIL import Image
import io, json, argparse
from build import arr,glb_read,pad,pack,writer,extra_view,curvature,normalize

SOURCE = "778a5ba7e6ff6912a7c925ba6e365efda6fe68e5b4bb26395d9125a4b566ba7f"
def smooth(x):
    y=np.clip(x,0.,1.)
    return y*y*(3-2*y)
def lerp(a,b,t):
    return np.array(a)+(np.array(b)-np.array(a))*t[:,None]
def atlas():
    # Procedural coverage and colour. Keep guard hairs independent toward their tips.
    w,h=128,256
    y,x=np.mgrid[0:h,0:w]; t=(y+.5)/h
    tiles=[]
    rng=np.random.default_rng(128739)
    for sector in range(8):
        a=np.zeros_like(t); shade=np.full_like(t,.92)
        for k in range(31):
            u=(k+.5+rng.uniform(-.42,.42))/31
            origin=.054+.892*u
            end=rng.uniform(.51,.928)
            if k%7==1:end=rng.uniform(.912,.993)
            end*=1-.087*abs(u-.5)
            arch=rng.uniform(-.035,.035)
            noise=rng.uniform(-.034,.034)
            wave=np.sin(t*5+sector)*.01*t
            centre=.5+(origin-.5)*(1-.088*t)+arch*4*t*(1-t)+noise*t+wave
            width=rng.uniform(.93,1.57)*(1-.40*t/end)*(1-smooth((t/end-.70)/.30))
            coverage=np.clip(width+.5-np.abs((x+.5)-w*centre),0,1)*smooth((end-t)*50)
            pigment=np.clip(rng.normal(.93,.057)+.07*t,.68,1.)
            shade=np.where(coverage>a,pigment,shade)
            a=np.maximum(a,coverage)
        pl=np.stack((shade,shade,shade,a),-1)
        tiles.append(pl)
    f=io.BytesIO()
    Image.fromarray(np.uint8(np.round(255*np.concatenate(tiles,axis=1)))).save(f,format='PNG')
    return f.getvalue()

def pigment(q,kind):
    x,y,z=q.T; ax=abs(x)
    if kind=='head':
        col=lerp([.292,.037,.009],[.594,.099,.021],smooth((z+.07)*7.))
        # Deeper red above the outer eye and pale crest behind the snout.
        hood=np.exp(-((y-1.64)/.034)**2-((ax-.046)/.031)**2)*smooth((z-.024)/.045)
        col=lerp(col,[.082,.009,.005],hood*.96)
        brow=np.exp(-((y-1.654)/.010)**2-((ax-.041)/.022)**2)*smooth((z-.054)/.04)
        col=lerp(col,[.60,.19,.04],brow*.63)
        tilt=1.59+.017*smooth((ax-.015)/.075)-.025*smooth((.012-z)/.08)
        return lerp(col,[.965,.808,.622],smooth((tilt-y+.009)/.016))
    if kind=='snout':
        ridge=1.594+(0.138-z)*.212+.003*smooth((ax-.013)/.03)
        return lerp([.957,.838,.677],[.533,.107,.019],smooth((y-ridge+.010)/.020))
    if kind=='ear':
        k=np.interp(y,[1.66,1.69,1.735,1.78,1.817],[.069,.070,.081,.096,.105])
        breadth=np.interp(y,[1.66,1.69,1.735,1.78,1.817],[.019,.034,.027,.014,.002])
        u=(ax-k)/breadth
        border=lerp([.241,.045,.018],[.027,.014,.021],smooth((y-1.692)/.083))
        warm=smooth((z+u*.009-.004)/.013)*smooth((.99-abs(u))/.43)*smooth((1.788-y)/.047)
        return lerp(border,[.89,.61,.41],warm)
    if kind=='neck':
        return lerp([.485,.213,.086],[.875,.662,.411],smooth((z+.035)/.08))
    # Light on the whisker pad flows into a cream flank. The root is warm
    # immediately beneath the russet eye stripe.
    return lerp([.944,.78,.586],[.748,.399,.18],smooth((y-1.583)/.027)*smooth((.134-z)/.053))

def undercoat(a,ix,kind):
    refs,idx=np.unique(ix,return_inverse=True)
    b={k:v[refs].copy() for k,v in a.items()}
    idx=idx.reshape(-1,3)
    if kind=='bare':return b,idx
    if kind=='scarf':
        # The old wrapped cord bundle concealed this complete woven throat panel.
        # Shape broad shallow folds on the fabric itself and tint the valleys.
        for _ in range(2): b,idx,_=curvature(b,idx)
        x,y,z=b['POSITION'].T.copy()
        fade=smooth((z-.024)/.052)*smooth((y-1.339)/.038)*smooth((1.572-y)/.036)
        r=(y-1.405-.031*(x/.079)**2+.09*x)*134
        crease=.47*np.sin(r)+.19*np.sin(r*2+.7)+.21*np.cos(1.52*r+x*32)
        b['POSITION'][:,2]+=(.002+.008*crease)*fade
        b['COLOR_0']=np.array([.048,.022,.021])[None,:]*(1+.86*fade*crease)[:,None]
        # Reflect the displaced fabric in the normals. Preserve sufficient original
        # curvature to keep the back seam dark and robust under skinning.
        p=b['POSITION'][idx]
        face=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
        total=np.zeros_like(b['NORMAL'])
        for corner in range(3):np.add.at(total,idx[:,corner],face)
        new=normalize(total)
        t=(.56*fade*((new*b['NORMAL']).sum(1)>.46))[:,None]
        b['NORMAL']=normalize(t*new+(1-t)*b['NORMAL'])
        return b,idx
    if kind in ('head','snout','neck','ear','white'):
        b,idx,_=curvature(b,idx)
    xyz=b['POSITION']
    if kind=='head':
        x,y,z=xyz.T.copy()
        wide=np.exp(-((y-1.595)/.043)**2)
        xyz[:,0]*=1+.204*wide+.066*smooth((y-1.6)/.073)
        xyz[:,2]+=wide*.022*smooth((abs(x)-.038)/.037)*smooth((z+.018)/.082)
        xyz[:,2]-=.009*smooth((-.015-z)/.073)
        xyz[:,1]-=.007*smooth((1.58-y)/.031)
        # Recompute area-weighted normals across geometric seams.
        pts,link=np.unique(xyz.round(6),axis=0,return_inverse=True); link=link.ravel()
        p=xyz[idx]
        face=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
        total=np.zeros_like(pts)
        for corner in range(3): np.add.at(total,link[idx[:,corner]],face)
        normal=normalize(total)[link]
        good=(normal*b['NORMAL']).sum(1)>.55
        b['NORMAL'][good]=normal[good]
    b['COLOR_0']=pigment(xyz,kind)*(.82 if kind=='ear' else .91)
    return b,idx

def plant(a,idx,kind,count,rng):
    points=a['POSITION']; normals=a['NORMAL']
    p=points[idx]
    m=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=-1)
    x,y,z=p.mean(1).T
    if kind=='head':m*=.42+.58*smooth((z+.06)/.093)
    if kind=='ear':m*=.18+.82*smooth((y-1.662)/.05)
    if kind=='neck':m*=smooth((y-1.518)/.046)*(.07+smooth((z-.02)/.05))
    if kind=='snout':m*=smooth((z-.067)/.038)
    if kind=='white':m*=smooth((z-.061)/.044)
    pick=idx[rng.choice(len(m),count,p=m/m.sum())]
    bc=rng.dirichlet([1.,1.,1.],count)
    def sample(data):return (data[pick]*bc[:,:,None]).sum(1)
    q=sample(points);n=normalize(sample(normals));base=pigment(q,kind)
    x,y,z=q.T;ax=abs(x)
    eye=np.sqrt(((ax-.038)/.026)**2+((y-1.635)/.019)**2)
    inner=(eye<1.10)&(z>.058)
    if kind=='snout':inner|=(z>.166)&(ax<.019)
    if kind=='neck':inner|=n[:,1]>.6
    ok=(~inner)&(np.linalg.norm(n,axis=1)>.93)
    q,n,base,pick,bc,eye=(d[ok] for d in (q,n,base,pick,bc,eye))
    x,y,z=q.T; ax=abs(x)
    size=len(x);direction=np.empty_like(q)
    if kind=='head':
        # Temple fur follows the eyebrow then opens into a longer, swept cheek.
        cheek=np.exp(-((y-1.589)/.042)**2)*smooth((ax-.023)/.060)
        back=smooth((.043-z)/.101)
        u=smooth((y-1.632)/.055)
        direction[:,0]=np.tanh(47*x)*(1.55-.86*back-.52*u)
        direction[:,1]=np.interp(y,[1.535,1.555,1.58,1.606,1.631,1.678,1.741],[-1.85,-1.62,-.69,-.19,.07,1.24,.77])-1.56*back
        direction[:,2]=-.52-.67*u-.45*cheek
        length=.009+.014*cheek+.006*back-.001*u
        length*=.25+.75*smooth((eye-1.03)/.74)
        lift=.26+.12*cheek+.07*back
    elif kind=='ear':
        direction[:,0]=np.tanh(70*x)*.28
        direction[:,1]=1.
        direction[:,2]=-.23
        length=.006+.010*smooth((z-.006)/.015)
        lift=np.full(size,.28)
    elif kind=='neck':
        direction[:,0]=np.tanh(40*x)*.55
        direction[:,1]=-1.
        direction[:,2]=.04
        length=np.full(size,.010)
        lift=np.full(size,.39)
    else:
        direction[:,0]=np.tanh(45*x)*.94
        direction[:,1]=np.where(y>1.591,.33,-.56)
        direction[:,2]=-1.03
        length=.0042+.006*smooth((.149-z)/.063)
        lift=np.full(size,.24)
    direction+=rng.normal(0,.067,direction.shape)
    along=normalize(direction-n*(direction*n).sum(1,keepdims=True))
    across=normalize(np.cross(along,n))
    lengths=length[:,None]*np.clip(rng.normal(1,.17,(size,1)),.53,1.54)
    height=lift[:,None]*np.clip(rng.normal(1,.21,(size,1)),.43,1.61)
    bend=across*rng.normal(0,.067,(size,1))
    v0=q-.00029*n
    v1=q+lengths*(.47*along+.66*height*n+.20*bend)
    v2=q+lengths*(.96*along+height*n+bend)
    halfwidth=np.clip(lengths*rng.uniform(.155,.265,(size,1)),.0013,.0036)
    tangent=normalize(across+n*rng.normal(0,.21,(size,1)))*halfwidth
    coords=np.stack((v0-tangent,v0+tangent,v1-tangent*.98,v1+tangent*.98,v2-tangent*.89,v2+tangent*.89),axis=1)
    norm=normalize(n[:,None,:]+np.array([-.10,.10,-.12,.12,-.13,.13])[None,:,None]*across[:,None,:])
    # Each tuft follows the barycentric blend from the three sampled vertices.
    j=a['JOINTS_0'][pick].reshape(size,-1)
    w=(a['WEIGHTS_0'][pick]*bc[:,:,None]).reshape(size,-1)
    weights=np.zeros((size,int(j.max())+1))
    np.add.at(weights,(np.arange(size)[:,None],j),w)
    ji=np.argsort(-weights,axis=1,kind='stable')[:,:4]
    we=np.take_along_axis(weights,ji,axis=1); we/=we.sum(1,keepdims=True)
    ji[we<1.e-10]=0
    colour=base[:,None,:]*np.clip(rng.normal(1.05,.081,(size,1,1)),.78,1.31)
    colour=colour*np.array([.88,.88,1.01,1.01,1.13,1.13])[None,:,None]
    uv=np.tile([[.01,.002],[.99,.002],[.01,.5],[.99,.5],[.01,.998],[.99,.998]],(size,1,1))
    uv[:,:,0]=(uv[:,:,0]+rng.integers(0,8,(size,1)))/8
    uv[:,:,0]=(uv[:,:,0]*2+1)/3
    limit=np.linalg.norm(coords[:,2:]-coords[:,:-2],axis=2).min(1)
    bound=np.stack((np.minimum(1,limit/.01),np.zeros(size)),1)
    attrs={'POSITION':coords.reshape(-1,3),'NORMAL':norm.reshape(-1,3),'TEXCOORD_0':uv.reshape(-1,2),'TEXCOORD_1':np.repeat(bound,6,0),
           'COLOR_0':np.clip(colour.reshape(-1,3),0,1),'JOINTS_0':np.repeat(ji,6,0),'WEIGHTS_0':np.repeat(we,6,0)}
    faces=np.array([[0,1,2],[2,1,3],[2,3,4],[4,3,5]])[None]+6*np.arange(size)[:,None,None]
    return attrs,faces.reshape(-1,3)

def combine(parts):
    a0=parts[0][0]; offset=0; ids=[]
    for a,i in parts:
        ids.append(i.astype('i4')+offset); offset+=len(a['POSITION'])
    return {k:np.concatenate([a[k] for a,i in parts]) for k in a0},np.concatenate(ids)

def main(path,out):
    d,b,sha=glb_read(path)
    if sha!=SOURCE:raise ValueError("This coat only fits the original 711 portrait")
    rec=d['asset']['extras']['veyrPortrait']
    blob=bytearray(pad(b))
    def mesh(name):
        nd=next(v for v in d['nodes'] if v['name']==name)
        p=d['meshes'][nd['mesh']]['primitives'][0]
        return p,{k:arr(d,b,v) for k,v in p['attributes'].items()},arr(d,b,p['indices']).reshape(-1,3)
    rng=np.random.default_rng(711007)
    layers=[];section={}
    parts={
        'Mask and ruff':[('neck',[(0,276)],1250),('head',[(276,992)],13200),('snout',[(12248,12628)],2400),('white',[(12628,13336),(13880,14300)],3100),('bare',[(13336,13880),(14300,15108)],0)],
        'Tufted ears':[('ear',[(0,728),(1184,1912)],2950),('bare',[(1120,1184)],0)]
    }
    for name,ranges in parts.items():
        p,a,idx=mesh(name)
        if name=='Tufted ears':
            # The two inner ear patches are separate surfaces wound into the ear.
            idx=idx.copy()
            a['NORMAL']=a['NORMAL'].copy()
            for l,r in [(276,372),(1460,1556)]:
                idx[l:r]=idx[l:r,::-1]
                a['NORMAL'][np.unique(idx[l:r])]*=-1
        section[name]=0; rows=[]
        for kind,slices,count in ranges:
            shell=undercoat(a,np.concatenate([idx[lo:hi] for lo,hi in slices]),kind)
            rows.append(shell)
            if count:
                card=plant(*shell,kind,count,rng)
                section[name]+=len(card[1])//4
                layers.append(card)
        writer(d,blob,p,*combine(rows))
    p,a,i=mesh('Throat wrap')
    writer(d,blob,p,*undercoat(a,i[:380],'scarf'))
    p,a,i=mesh('Portrait fibres')
    # Preserve the tail shapes, original atlas pattern and rotation chain.
    keep=rec['groom_sections']['Winter brush']
    tail={k:v[-keep*6:].copy() for k,v in a.items()}
    tail['TEXCOORD_0'][:,0]*=1./3.
    layers.append((tail,i[-4*keep:]-int(i[-4*keep:].min())))
    section['Winter brush']=keep
    writer(d,blob,p,*combine(layers))
    mat=d['materials'][p['material']]
    mat['alphaCutoff']=.42
    mat['pbrMetallicRoughness']['roughnessFactor']=.89
    image=d['images'][d['textures'][mat['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]
    old=d['bufferViews'][image['bufferView']]
    start=old.get('byteOffset',0)
    old_atlas=np.asarray(Image.open(io.BytesIO(b[start:start+old['byteLength']])))
    generated=np.asarray(Image.open(io.BytesIO(atlas())))
    if old_atlas.shape!=(256,512,4):raise ValueError("Original atlas changed")
    combined=io.BytesIO()
    Image.fromarray(np.concatenate([old_atlas,generated],axis=1)).save(combined,format='PNG')
    image['bufferView']=extra_view(d,blob,combined.getvalue())
    tris=sum(d['accessors'][p['indices']]['count']//3 for x in d['meshes'] for p in x['primitives'])
    for key in ('curved_midpoints','mean_cavity','tailored','tailored_sha256','reworked_surfaces','restored'):
        rec.pop(key,None)
    rec.update(portrait_triangles=tris,cards=sum(section.values()),groom_sections=section,coat='winter-711-experimental',coat_parent_sha256=sha)
    out.mkdir(parents=True,exist_ok=True)
    target=out/'711.glb'
    record=rec.copy()
    record['sha256']=pack(d,blob,target)
    record['bytes']=target.stat().st_size
    (out/'portrait.json').write_text(json.dumps({'schema':1,'models':[record]},indent=2)+'\n')
    print(tris,section,target)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path);parser.add_argument('out',type=Path)
    opt=parser.parse_args()
    main(opt.source,opt.out)
