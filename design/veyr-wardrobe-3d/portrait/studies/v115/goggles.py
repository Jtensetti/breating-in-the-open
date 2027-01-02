"""V115 | curved snow glass, bronze arris and double-stitched leather.
The mountains are original painted atlas marks, not a sampled environment.
Coordinates are in rig space, with the original head binding.
"""
import io
import numpy as np
from PIL import Image, ImageDraw

def atlas():
    w=1024
    rng=np.random.default_rng(115982)
    def hexrgb(s):return tuple(bytes.fromhex(s))
    pixels=np.empty((512,w,3),'u1')
    stops=[(0,'4177a1'),(20,'4b88b4'),(90,'73bbde'),(142,'addde3'),(195,'467293'),(226,'19324e'),(271,'101e32'),
           (272,'211b20'),(280,'56423b'),(287,'ad8260'),(292,'ffe8b1'),(295,'fff3d4'),(300,'a58057'),(304,'78523d'),(310,'e6c190'),(313,'fff6d8'),(316,'8d664e'),(319,'281b16'),(325,'4f3831'),(328,'a18769'),(330,'261f21'),(370,'261c1d'),(383,'60412f'),
           (384,'28191b'),(387,'71523e'),(391,'c09263'),(393,'392423'),(410,'5b4135'),(463,'422f2c'),(472,'24181a'),(476,'7d5842'),(481,'291923'),(489,'211518'),(490,'835b39'),(496,'fce7ac'),(501,'a57e54'),(504,'57392e'),(511,'463331')]
    ramps=np.stack([np.interp(np.arange(512),[k for k,_ in stops],[hexrgb(c)[i]for k,c in stops]) for i in range(3)],-1)
    pixels[:]=ramps[:,None,:]
    im=Image.fromarray(pixels)
    d=ImageDraw.Draw(im,'RGBA')
    def poly(pts,c,a=255):d.polygon(pts,fill=(*hexrgb(c),a))
    def stroke(pts,c,b=1,a=255):d.line(pts,fill=(*hexrgb(c),a),width=b)
    # Broken sky strokes, curving snow banks and long glints on the visor.
    for i in range(260):
        x=rng.uniform(-50,1024);y=rng.uniform(8,174);r=rng.uniform(8,160)
        dy=(x-512)*-.00023*r-1
        poly([(x,y),(x+r*.62,y+dy*.5-5),(x+r,y+dy),(x+r*.13,y+1.5)],('e0fff8','c6eeff','285986')[i%3],int(rng.integers(10,45)))
    for x,y in [(38,116),(94,77),(315,49),(535,94),(731,53),(835,105)]:
        poly([(x-40,y),(x+31,y-2),(x+50,y-10),(x+84,y-7),(x+122,y-5),(x+10,y+3)],'fff7eb',122)
    # Three rows of reflected mountains, with hand drawn snow faces and broken shadow planes.
    for x,y,r in [(36,96,185),(193,139,112),(341,102,120),(610,132,165),(758,117,166),(974,105,128)]:
        poly([(x-r,203),(x-r*.44,y+30),(x-r*.31,y+38),(x,y),(x+r*.21,y+30),(x+r*.45,y+45),(x+r,196)],'5189a8')
        poly([(x-r*.44,y+30),(x-r*.31,y+38),(x,y),(x+r*.21,y+30),(x+r*.13,y+24),(x+r*.08,y+30),(x-3,y+8),(x-r*.32,y+61)],'e6f4f3')
    ridge=[(0,188),(64,161),(94,174),(149,151),(171,161),(195,144),(224,157),(253,142),(302,103),(337,126),(359,124),(384,111),(425,116),(470,70),(491,84),(527,103),(562,124),(596,130),(626,150),(674,114),(700,99),(722,120),(763,134),(801,161),(838,142),(876,152),(898,141),(958,164),(1001,149),(1024,152)]
    poly(ridge+[(1024,261),(0,261)],'2a5075')
    for x,y,rx in [(149,151,35),(302,104,75),(470,71,112),(700,100,91),(839,142,38),(998,152,44)]:
        poly([(x,y),(x+rx*.46,y+35),(x+rx*.85,y+54),(x+rx*.55,y+36),(x+rx*.69,y+60),(x-rx*.2,y+47)],'497e9c')
        poly([(x,y),(x-rx*.82,y+63),(x-rx*.14,y+32),(x-rx*.48,y+67),(x+2,y+25),(x+rx*.30,y+39),(x+rx*.14,y+20),(x+rx*.74,y+49)],'eaf2ee')
        poly([(x,y+12),(x-rx*.75,y+86),(x-20,y+83),(x-8,y+50),(x,y+21)],'84becc')
        stroke([(x,y),(x-9,y+10),(x-19,y+13),(x-38,y+34)],'f8f6dd',3)
    for i in range(62):
        x=rng.uniform(0,1024);y=rng.uniform(155,215);dx=rng.uniform(-45,-8)
        stroke([(x,y),(x+dx,y+abs(dx)*.42)],'acdcf1',int(rng.integers(1,5)),int(rng.integers(24,92)))
    poly([(0,166),(157,196),(205,170),(240,191),(326,168),(345,187),(389,166),(483,197),(556,147),(610,169),(685,197),(738,165),(825,187),(876,168),(942,183),(1024,161),(1024,265),(0,267)],'142f4b')
    for i in range(130):
        x=rng.uniform(0,1024); y=rng.uniform(198,248); dx=rng.uniform(-34,1)
        stroke([(x,y),(x+dx,y+4)],'85c0d0',2,int(rng.integers(12,65)))
    for x,k in [(66,51),(119,12),(340,34),(818,54),(880,8)]:
        poly([(x,4),(x+k,2),(x+k-45,135),(x+k-97,229),(x-73,235),(x-34,133)],'edffff',76 if k>16 else 119)
    for x,y in [(167,77),(493,45),(880,125),(744,160)]:
        poly([(x-23,y),(x-3,y-2),(x+1,y-11),(x+2,y-2),(x+23,y),(x+1,y+1),(x-1,y+8),(x-3,y+1)],'fff9d6')
    # The frames and folded leather have hand-placed colour breaks and abraded brass.
    for i in range(230):
        x=rng.uniform(-24,1024); y=rng.uniform(280,373); w=rng.uniform(3,14)
        stroke([(x,y),(x+w*2,y-.8)],'493124' if i%2 else 'fde7b3',int(rng.integers(1,5)),int(rng.integers(24,110)))
    for i in range(860):
        x=rng.uniform(0,1024); y=rng.uniform(397,468)
        stroke([(x,y),(x+rng.uniform(2,27),y+rng.uniform(-6,4))],('c6a37b','1f1316')[i%2],int(rng.integers(1,4)),int(rng.integers(14,56)))
    for j in (402,465):
        for i in range(2,1024,16):
            stroke([(i,j),(i+10,j-1)],'231918',5)
            stroke([(i,j-1),(i+9,j-2)],'dbb47b',2)
    for x in (93,124,156,862,894,926):
        d.ellipse((x-6,426,x+7,440),fill='#2d1f20',outline='#9b7961',width=2)
    arr=np.array(im,dtype='f4')
    arr+=rng.normal(0,4,(512,1024,1))
    out=io.BytesIO()
    Image.fromarray(arr.clip(0,255).astype('u1')).save(out,format='PNG')
    return out.getvalue()

def make(d,b):
    node=next(o for o in d['nodes'] if o['name']=='Ice goggles')
    joints=[d['nodes'][i]['name'] for i in d['skins'][node['skin']]['joints']]
    assert joints[18]=='head'
    xyz=[]; uv=[]; faces=[]
    def add(x,y,z,u,v):
        xyz.append((x,y,z));uv.append((u/1024,v/512))
        return len(xyz)-1
    def cell(a,b,c,d):
        faces.extend(((a,b,c),(a,c,d)))
    def zdepth(x,y):
        return 129.5-.0062*x*x+.105*(1755-y)
    # Glass is a continuous mildly convex field over the nose and brows.
    xgrid=[-84,-81,-76,-66,-55,-44,-32,-21,-13,-7,0,7,13,21,32,44,55,66,76,81,84]
    vis=[]
    for j in range(4):
        t=j/3
        row=[]
        for i,x in enumerate(xgrid):
            k=abs(x)/84
            lo=1726.5 + 18*np.exp(-(x/13)**2)+9*k**3+9*k**16
            hi=1797.5-15*k*k-13*k**10
            y=lo*(1-t)+hi*t
            z=zdepth(x,y)+7.5*(1-k*k)*t*(1-t)
            row.append(add(x,y,z,512+x*5.96,9+(1798-y)*3.42))
        vis.append(row)
    for lo,hi in zip(vis,vis[1:]):
        for a,b,c,d0 in zip(lo,lo[1:],hi[1:],hi):cell(a,b,c,d0)
    # Six nested bands from the black gasket through the outer brass lip to the rear foam.
    loop=vis[0]+[vis[1][-1],vis[2][-1]]+vis[3][::-1]+[vis[2][0],vis[1][0]]
    path=np.array([xyz[i][:2] for i in loop])
    delta=np.roll(path,-1,0)-np.roll(path,1,0)
    delta=delta/np.linalg.norm(delta,axis=1,keepdims=True)
    offsets=np.stack((delta[:,1],-delta[:,0]),1)
    previous=None
    for gap,dz,v in [(0,0,274),(1.6,1.8,284),(3.8,3.8,294),(6.1,2.1,306),(8.3,1,316),(10.2,-4.8,327),(9.1,-19.2,369)]:
        rim=[]
        for j,(x,y) in enumerate(path+offsets*gap):
            rim.append(add(x,y,zdepth(x,y)+dz,8+1008*j/len(path),v))
        if previous is not None:
            for j in range(len(path)):cell(previous[j-1],rim[j-1],rim[j],previous[j])
        previous=rim
    # Strap follows the temple and settles lower at the nape.
    def leather(a,t,r):
        return ((113+r)*np.sin(a),1727+29*np.cos(a)+t,(110+r)*np.cos(a))
    last=None
    angles=np.linspace(.735,2*np.pi-.735,23)
    for j,a in enumerate(angles):
        band=[]
        for t,r,v in [(-16,1.6,477),(16,1.6,387),(16,-4,359),(-16,-4,354),(-16,1.6,348)]:
            band.append(add(*leather(a,t,r),6+1012*j/22,v))
        if last is not None:
            for k in range(4):cell(last[k],band[k],band[k+1],last[k+1])
        last=band
    # Cast slide buckles with a yellow reflection along the top chamfer.
    for side in (-1,1):
        a0=side*1.23
        for gap,height in [(0,3.7),(1,6.6),(3.1,7.1),(4.5,2.3)]:
            base=len(xyz)
            for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]:
                add(*leather(a0+x*(13+gap)/115,y*(14.5+gap),height),540+x*287,[490,497,500,506][[0,1,3.1,4.5].index(gap)])
            if gap:
                for j in range(4):
                    i,k=base+j,base+(j+1)%4
                    cell(i-4,i,k,k-4)
        for delta in [0,-.284*side]:
            centre=add(*leather(a0+delta,0,6.3),400,496)
            base=len(xyz)
            for a in np.arange(8)*np.pi/4:
                add(*leather(a0+delta+np.cos(a)*.045,np.sin(a)*5,2.2),400+101*np.cos(a),502+np.sin(a)*3)
            for j in range(8):faces.append((centre,base+j,base+(j+1)%8))
    xyz=np.array(xyz,'f4')*.001
    tri=np.asarray(faces,'i4')
    norm=np.zeros_like(xyz)
    a,b0,c=xyz[tri.T];n=np.cross(b0-a,c-a)
    assert np.linalg.norm(n,axis=1).min()>1e-10
    for ix in tri.T:np.add.at(norm,ix,n/np.linalg.norm(n,axis=1,keepdims=True))
    norm/=np.linalg.norm(norm,axis=1,keepdims=True)
    assert np.isfinite(norm).all()
    attrs=dict(POSITION=xyz,NORMAL=norm,TEXCOORD_0=np.array(uv,'f4'),COLOR_0=np.ones_like(xyz),
        JOINTS_0=np.broadcast_to([18,0,0,0],(len(xyz),4)).astype('u1'),
        WEIGHTS_0=np.broadcast_to([1.,0.,0.,0.],(len(xyz),4)).astype('f4'))
    return attrs,tri,atlas()
