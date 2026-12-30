"""V115 Snowdrift Driver cloth shader bake. Input is the original skinned GLB.

Three brush fields keep a consistent mark size over the puffer and equipment.
A fourth folded chart wraps the trouser chevrons. The UV seam splits duplicate
original vertices. The fitting pass anchors studs and the thigh pocket. The atlas is opaque sRGB, the garment
dyes are glTF linear vertex colour.
"""
import io
import math
import numpy as np
from PIL import Image, ImageDraw
from build import arr

_EXCLUDE = ('Guard hair and throat', 'White jaw and tapered muzzle','Ice goggles',
            'White tipped brush','Left amber gaze','Right amber gaze',
            'Left cupped ear','Right cupped ear')
_PUFFER = 'Shoulders and continuous sleeves'
_PANTS = 'Joined seat and folded trousers'
_DYES = {
    'cede17':'d4cc28', 'f4ee55':'f4ee66', '9d9721':'99801d',
    '30282a':'493b3d', '4d4041':'675451', 'ed315e':'f53c70',
    '251c1c':'382827', '462c23':'65402e', '886248':'a3795f',
    'e1c096':'ffe0b6', 'af8765':'c49470', 'cab38e':'eed4ad', '5b4b37':'675142',
}
_SIZE = 1024
def _linear(h):
    s=np.array(list(bytes.fromhex(h)))/255.
    return np.where(s<=.04045,s/12.92,((s+.055)/1.055)**2.4)

def _make_atlas():
    # Pixel coordinates double as millimetres on the main fabric chart.
    rng=np.random.default_rng(413)
    grey=Image.new('L',(_SIZE,_SIZE),231)
    brush=ImageDraw.Draw(grey)
    def mark(x,y,w,h,ang,c,ink=False):
        a,b=math.cos(ang),math.sin(ang)
        def p(u,v):return (x+w*u*a-h*v*b,y+w*u*b+h*v*a)
        n=rng.uniform(-.26,.14)
        brush.polygon([p(-.6,.02),p(n,-.46),p(.38,-.36),p(.53,-.42),
                       p(.45,n),p(.27,.26),p(-.14,.42)],int(c))
        if ink:
            brush.polygon([p(-.49,.08),p(-.03,.31),p(.29,.25),p(-.09,.49)],int(c*.8))
            brush.line([p(-.23,-.33),p(.19,-.37)],min(255,int(c)+25))
    # Angular gouache marks interleaved with dry edges and finer bristle tracks.
    for count,lo,hi,low,high in [(850,44,114,208,255),(1900,18,57,202,255),(3500,7,30,212,255)]:
        for i in range(count):
            x,y=rng.uniform(0,_SIZE,2)
            w=rng.uniform(lo,hi);ang=rng.choice([-.56,.91,-.16])+rng.normal(0,.27)
            mark(x,y,w,w*rng.uniform(.19,.62),ang,rng.uniform(low,high),rng.random()<.1)
    for _ in range(600):
        x,y=rng.uniform(0,_SIZE,2)
        ang=rng.normal(-.57,.29) if rng.random()<.55 else rng.normal(1.09,.21)
        c=rng.choice([202,212,251,255])
        for j in range(rng.integers(1,5)):
            mark(x+rng.normal(0,2),y+rng.normal(0,2),rng.uniform(6,23),rng.uniform(1,2.1),ang,c)
    # Puffer darts are designed around the sleeve and waist, not repeated noise.
    def fold(x,y,w,ang,h):
        a,b=math.cos(ang),math.sin(ang)
        def p(u,v):return (x+u*w*a-v*h*b,y+u*w*b+v*h*a)
        brush.polygon([p(0,0),p(.48,-.41),p(.72,-.3),p(1,0),p(.58,-.16),p(.18,.22)],178)
        brush.polygon([p(.03,0),p(.4,.1),p(.66,0),p(.39,.41)],255)
        brush.polygon([p(.1,-.04),p(.38,-.26),p(.61,-.23),p(.24,-.09)],134)
    for s in (-1,1):
        for x,y,w,ang,h in [(95,180,69,.65,20),(151,257,65,-.48,22),(93,352,81,-.14,25),
            (164,386,76,-.28,24),(130,373,50,-.4,11),(202,157,53,.57,19),
            (247,200,75,.39,25),(335,279,80,-.39,29),(311,291,54,-.22,17),
            (225,368,86,.74,26),(233,394,59,.55,17),(359,406,83,-.28,27),
            (319,442,44,-.16,18),(277,470,40,.35,22)]:
            if s==-1: ang=math.pi-ang
            fold(410+s*x,y+rng.normal(0,5),w,ang,h)
    for y in (691,769,804,875,942):
        fold(194,y,104,math.pi+rng.normal(0,.3),22)
        fold(93,y+30,52,.46,18)
    # Front placket and double needle binding on the upper coat.
    for x,start,stop in [(403,254,459),(495,300,455),(325,300,455)]:
        taper=1 if x>400 else -1
        path=[(x,start),(x-3*taper,start+44),(x+3*taper,stop-41),(x,stop)]
        brush.line(path,150 if x==403 else 175,2)
        brush.line([(a+2,b) for a,b in path],254,1)
        for y in range(start+3,stop-5,10):
            delta=round(np.interp(y,[q[1] for q in path],[q[0] for q in path]))
            brush.line((delta+5,y,delta+5,y+5),170)
    # Piping, double-stitched hem, exposed teeth and rubbed leather panels.
    for y in (935,990,1006):
        brush.line((275,y,797,y),95,2)
        brush.line((275,y+2,797,y+2),255)
        for x in range(276,795,9):
            brush.line((x,y+5,x+4,y+5),169)
    for y in range(655,1010,7):
        brush.rectangle((255,y,273,y+2),91)
        brush.line((255,y+3,273,y+3),255,2)
    for x0,y0,x1,y1 in [(843,664,993,917),(837,946,999,996)]:
        brush.rounded_rectangle((x0,y0,x1,y1),radius=8,outline=99,width=3)
        brush.rounded_rectangle((x0+3,y0+3,x1-3,y1-3),radius=6,outline=252,width=2)
        for k in (x0+8,x1-9):
            for y in range(y0+8,y1-9,11):
                brush.line((k,y,k,y+5),106,3)
                brush.line((k+1,y,k+1,y+4),253,1)
        for k in (y0+8,y1-8):
            for x in range(x0+10,x1-11,11):
                brush.line((x,k,x+6,k),115,2)
        for x,y in ((x1-17,y1-16),(x0+18,y1-16)):
            brush.ellipse((x-5,y-5,x+5,y+5),101)
            brush.ellipse((x-4,y-4,x+2,y+2),245)
    brush.polygon([(852,705),(911,719),(988,719),(993,741),(919,733),(849,718)],139)
    brush.polygon([(900,742),(971,827),(967,839),(896,752)],156)
    brush.line((898,750,964,835),255,3)
    brush.polygon([(938,815),(975,833),(948,842),(934,831)],189)
    brush.polygon([(938,779),(974,817),(964,816)],255)
    fold(975,877,44,2.88,12)
    fold(872,870,54,.59,14)
    # Warm underpaint. Cool lemon highlights remain clear.
    value=np.asarray(grey).astype('f4')/255.
    rgb=np.clip(1.-(1.-value[:,:,None])*[.91,1.04,1.29],0,1)
    # Folded trouser chart. The stripe follows both hips all the way around.
    # A thin offset binding and broken stitch line keep the colour break sharp.
    x,y=np.meshgrid(np.arange(810,1024),np.arange(0,640))
    u=(x-820)/800
    v=1.126-y/800
    def profile(vals):
        return np.interp(v,[.4,.56,.63,.735,.825,.91,.98,1.055,1.13],vals)
    left=profile([.117,.12,.128,.121,.189,.128,.103,.08,.066])
    right=profile([.158,.156,.168,.182,.238,.198,.162,.148,.135])
    dist=np.minimum(u-left,right-u)
    dye=np.full((*x.shape,3),[72.,59.,60.])
    dye[dist>-.003]=[36,25,29]
    dye[dist>0]=[255,65,112]
    dye[(dist>.003)&(dist<.0048)]=[255,127,150]
    dye[(dist<-.005)&(dist>-.0065)&((y%9)<5)]=[156,125,105]
    dye[(dist<.019)&(dist>.006)&(v>.795)&(v<.87)]=[229,45,91]
    dye[v<.571]=[67,54,54]
    rgb[:640,810:]*=dye/255.
    out=io.BytesIO()
    Image.fromarray(np.rint(rgb*255).astype('u1')).save(out,'PNG')
    return out.getvalue()

def _uv(name,p,major,dye):
    x,y,z=p.T
    if name==_PANTS:
        u=abs(x)*.81+(.16-abs(z))*.28
        return np.stack([820+u*800,(1.126-y)*800],1)
    if name in ('Padded hood','Open storm collar','Bias storm flap'):
        u=np.where(major==0,z,x)
        v=np.where(major==1,z,-y)
        return np.stack([np.clip(410+u*1370,3,804),np.clip(276+np.where(major==1,z+.056,1.49-y)*985,5,583)],1)
    if name==_PUFFER:
        # Side chart for the outward arm, front and rear share the same darts.
        u=np.where(major==0,135+z*675,410+x*1000)
        v=np.where(major==0,640+(1.56-y)*580,(1.56-y)*1000)
        return np.stack([u,v],1)
    if name.endswith(' pocket'):
        # Recover each bevelled leather panel's flat design in its local frame.
        chest=name.startswith('Left')
        across=np.array([.881576,-.17903,-.436776] if chest else [.923962,-.198669,.32684])
        up=np.array([.178045,.983057,-.043584] if chest else [.187296,.980067,.066254])
        uv=np.full((len(x),2),[277.,721.])
        for h,cy in [('af8765',790),('e1c096',971)]:
            region=np.linalg.norm(dye-_linear(h),axis=1)<.001
            if region.any():
                local=p[region]@np.stack([across,-up],1)
                offset=.5*(local.max(0)+local.min(0))
                uv[region]=(local-offset)*1910+[918,cy]
        return uv
    if (np.linalg.norm(dye-_linear('cab38e'),axis=1)<.001).all():
        if name=='Open storm collar' or name.endswith((' cuff zip',' boot trim')):
            t=(y-y.min())/max(.001,np.ptp(y))
            return np.stack([np.full(len(x),264.),663+t*min(338,np.ptp(y)*1160)],1)
        # Exposed rivets have a small, clean swatch clear of the seam lines.
        return np.stack([612+(x-x.mean())*85,703+(y-y.mean())*85],1)
    if name=='Cropped split jacket':
        return np.stack([536+x*1340,930+(1.172-y)*1040],1)
    # Equipment chart. Rotate upward faces to avoid smearing across the soles.
    u=np.where(major==0,z,x);v=np.where(major==1,z,-y)
    scale=min(1440,502/max(.001,np.ptp(u)),255/max(.001,np.ptp(v)))
    return np.stack([542+(u-(u.min()+u.max())*.5)*scale,
                     785+(v-(v.min()+v.max())*.5)*scale],1)

def make(d,b):
    mapping={}
    for n in d['nodes']:
        name=n.get('name','')
        if 'mesh' not in n or name in _EXCLUDE:continue
        for pi,prim in enumerate(d['meshes'][n['mesh']]['primitives']):
            data={k:arr(d,b,v) for k,v in prim['attributes'].items()}
            idx=arr(d,b,prim['indices']).reshape(-1,3)
            normals=data['NORMAL']
            major=abs(normals[idx].mean(1)).argmax(1)
            if name==_PANTS or name=='Cropped split jacket' or name.endswith(' pocket'):
                major[:]=2
            if name==_PUFFER:major[major==1]=2
            chart,tri=np.unique(np.stack([idx.ravel(),np.repeat(major,3)],1),
                                axis=0,return_inverse=True)
            vid,axis=chart.T
            a={k:v[vid].copy() for k,v in data.items()}
            a['TEXCOORD_0']=(_uv(name,a['POSITION'],axis,a['COLOR_0'][:,:3])/_SIZE).astype('f4')
            assert np.all((a['TEXCOORD_0']>=0)&(a['TEXCOORD_0']<=1)),name
            c=a['COLOR_0'][:,:3]
            orig=c.copy()
            for src,dst in _DYES.items():
                c[np.linalg.norm(orig-_linear(src),axis=1)<.001]=_linear(dst)
            if name==_PANTS:c[:]=1.
            # Graduated warm bounce in downward-facing folds, with a lightly
            # painted upper edge. Keep dynamic lighting for the main shading.
            ny=a['NORMAL'][:,1:2]
            c*=1+np.minimum(ny,0)*[.22,.30,.34]+np.maximum(ny,0)*[.12,.12,.17]
            a['COLOR_0'][:,:3]=np.clip(c,0,1)
            mapping[(name,pi)]=(a,tri.reshape(idx.shape))
    # Two right-hand jacket studs were grouped with the cuff zip in the source.
    # Their opposite partners follow the waistband. Give both pairs that binding.
    studs=mapping[('Right cuff zip',0)][0]
    sel=studs['POSITION'][:,0]>0
    assert sel.sum()==116 and (studs['JOINTS_0'][sel,0]==30).all()
    studs['JOINTS_0'][sel]=[1,0,0,0]
    for v in [studs,mapping[('Cropped split jacket',1)][0]]:
        v['POSITION'][abs(v['POSITION'][:,0])<.11,2]-=.005
    # The paired front rivets sit at the knee centre. Match the panel blend
    # here, keeping side buckles on their original rigid straps.
    for name,bone in [('Right',38),('Left',33)]:
        rivets=mapping[(name+' knee shield',1)][0]
        front=rivets['POSITION'][:,2]>.115
        assert front.sum()==114
        rivets['JOINTS_0'][front]=[bone,bone+1,0,0]
        rivets['WEIGHTS_0'][front]=[.49,.51,0,0]
        rivets['POSITION'][front,0]-=.004*np.sign(rivets['POSITION'][front,0]-(.123 if bone==33 else -.123))
        rivets['POSITION'][front,2]-=.003
    # Seat the pouch on its thigh. The recessed leather backing bridges to the
    # cloth when the hip flexes, using the same rigid femur binding as the pouch.
    for i in [0,1]:
        mapping[('Right thigh pocket',i)][0]['POSITION'][:]+=[.014,-.006,-.022]
    key=('Right thigh pocket',0)
    v,tris=mapping[key]
    c=np.array([-.16,.802,.109])
    ex=np.array([.923962,-.198669,.32684])
    ey=np.array([.187296,.980067,.066254])
    norm=np.cross(ex,ey)
    points=[]
    for z in [-.058,-.014]:
        for s,t in ((-1,-1),(1,-1),(1,1),(-1,1)):
            points.append(c+ex*s*.036+ey*t*.061+norm*z)
    faces=[]
    for i in range(4):
        k=(i+1)%4
        faces.extend([(i,k,k+4),(i,k+4,i+4)])
    faces.extend([(0,2,1),(0,3,2),(4,5,6),(4,6,7)])
    f=np.array(faces);pts=np.array(points)[f]
    normals=np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0])
    normals/=np.linalg.norm(normals,axis=1,keepdims=True)
    count=len(v['POSITION'])
    for name,data in v.items():
        extra=np.repeat(data[:1],36,axis=0)
        if name=='POSITION':extra=pts.reshape(-1,3)
        if name=='NORMAL':extra=np.repeat(normals,3,axis=0)
        if name=='COLOR_0':extra[:,:3]=_linear('523320')
        if name=='TEXCOORD_0':extra[:]=[.59,.77]
        v[name]=np.concatenate([data,extra.astype(data.dtype)])
    mapping[key]=(v,np.vstack([tris,count+np.arange(36).reshape(-1,3)]))
    return mapping,_make_atlas()
