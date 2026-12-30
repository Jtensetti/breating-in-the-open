"""V115 brush. One opaque painted core and cut-out silhouette strokes in one atlas.
glTF material uses alphaMode MASK, alphaCutoff .45, doubleSided true.
"""
from io import BytesIO
from math import sin, cos, tau
from random import Random
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw

# V115 bind geometry, in the same design units as src/fox_men.brush.
# Height, half width, half depth, lateral offset, distance behind hips.
PROFILE = np.array([
    (118,1,1,-1,155),(141,16,14,-1,164),(179,34,33,-1,173),
    (222,47,45,-.9,180),(252,49,46,-.8,180),(277,51,48,-.7,179),
    (311,52,51,-.6,176),(338,50,50,-.4,171),(366,48,49,-.3,166),
    (390,44,43,-.2,154),(427,37,38,0,145),(456,31,32,0,127),
    (478,25,29,0,107),(491,21,24,0,90),(500,18,20,0,70),
    (508,13,16,0,48)],dtype=float)
PIN_HEIGHTS = [156,238,314,378,429,475,505]
SIZE, PERIOD = 1024, 736

def pigment(t, ivory, value):
    """Mix warm reflected light into the cream and ochre fur."""
    if ivory:
        c = (231,206,176)
        gain = (1,1.08,1.02)
    else:
        q = min(1,max(0,t*2.35-.08))
        c = (101+104*q,39+53*q,21+15*q)
        gain = (1,.83,.48)
    return tuple(int(np.clip(x+value*g,4,255)) for x,g in zip(c,gain))

def boundary(a):
    return .683+.017*sin(a*5+2)+.012*sin(a*9+1)+.009*cos(a*17)

def point_ink(draw, x, y, dx, dy, width, bend, color):
    # A loaded brush splits, sweeps to one side and finishes in a point.
    mx = x+dx*.44+bend
    poly = [(x-width*.27,y), (x+width*.29,y+dy*.06),
            (mx+width*.47,y+dy*.42),(x+dx,y+dy),
            (mx-width*.53,y+dy*.55)]
    draw.polygon(poly,fill=color)

@lru_cache(maxsize=1)
def atlas():
    rng = Random(902115)
    r = rng.uniform
    # Draw into a circular strip. OpenGL mipmaps can sample the wrapped gutters.
    wash = Image.new("RGB",(PERIOD,SIZE))
    draw = ImageDraw.Draw(wash)
    for y in range(SIZE):
        t = (y-12)/1000
        draw.line((0,y,PERIOD,y),pigment(t,t>.68,0))
    def stroke(x,y,dx,dy,w,b,c):
        point_ink(draw,x,y,dx,dy,w,b,c)
        if x<112 or x>PERIOD-112:
            point_ink(draw,x+PERIOD*(1 if x<112 else -1),y,dx,dy,w,b,c)

    # Paint the ivory first. The irregular copper strokes overlap the boundary.
    for ivory in (True,False):
        for count,length,width,contrast in [(610,176,35,27),(1710,117,15,34),
                                              (3650,86,6,40),(5910,55,2.1,43)]:
            # Small families of strokes share a flow field along the brush.
            for _ in range(round(count*(.42 if ivory else .75))):
                x = r(0,PERIOD)
                a = tau*x/PERIOD
                border = 12+boundary(a)*1000
                dy = length*r(.35,1.3)
                y = r(border-160,1040) if ivory else r(-180,border-.63*dy)
                if not ivory:
                    dy = min(dy,border-y+r(-14,28))
                t = (y+.42*dy-12)/1000
                lean = .16*sin(2*a+.37)+.15*sin(7*a-5*t)+.06*cos(19*a+6*t)
                dx = dy*(lean+r(-.15,.15))
                w = width*r(.48,1.54)
                shade = (r(-1,1)*contrast+6*sin(12*a+t*10)-5)
                bend = dy*r(-.075,.075)
                stroke(x,y,dx,dy,w,bend,pigment(t,ivory,shade*(.69 if ivory else 1)))
                if w>5:
                    stroke(x+w*.29,y+dy*.22,dx*.83-w*.18,dy*.83,w*.2,bend*.56,
                           pigment(t,ivory,shade*.6+18))
    tex = Image.new("RGBA",(SIZE,SIZE))
    tex.paste(wash,(16,0))
    tex.paste(wash.crop((PERIOD-16,0,PERIOD,SIZE)),(0,0))
    tex.paste(wash.crop((0,0,16,SIZE)),(PERIOD+16,0))

    # Each tile is a cluster of broken ink strokes, with pigment in transparent
    # texels too. This avoids black or white seams under bilinear filtering.
    for k in range(16):
        t = (.14,.33,.57,.84)[k//4]
        ivory = k>=12
        tile = Image.new("RGBA",(128,128),pigment(t,ivory,0)+(0,))
        da = ImageDraw.Draw(tile)
        for j in range(23):
            x = r(12,116)
            length = r(72,119)-abs(64-x)*r(.12,.79)
            width = r(7,18) if j<7 else r(1.7,6)
            if j in (5,13,22):
                x, length = r(36,87),r(115,124)
            shade = r(-29,28) if not ivory else r(-20,21)
            c = pigment(t,ivory,shade)
            point_ink(da,x,r(-1,15),(.25*(64-x)+r(-10,10)),min(109,length-11),width,r(-7,7),c+(255,))
        tex.paste(tile,(768+128*(k%2),128*(k//2)))
    out = BytesIO()
    tex.save(out,"PNG")
    return out.getvalue()

def surface(h,a):
    w,d,xc,z = [np.interp(h,PROFILE[:,0],p) for p in PROFILE.T[1:]]
    q = 1+min(1,(h-118)/45,(508-h)/80)*(.026*sin(7*a+.031*h)+.019*cos(5*a-.02*h))
    return np.array([xc+w*q*sin(a),h,-z+d*q*cos(a)])

def unit(v):
    return v/np.linalg.norm(v)

def normal(h,a):
    side = surface(h,a+.02)-surface(h,a-.02)
    up = surface(min(h+.5,508),a)-surface(max(118,h-.5),a)
    return unit(np.cross(side,up))

def make(d,b):
    from build import arr
    node = next(n for n in d['nodes'] if n['name']=='White tipped brush')
    p = d['meshes'][node['mesh']]['primitives'][0]
    scale = float(arr(d,b,p['attributes']['POSITION'])[:,1].max())/508
    names = [d['nodes'][j]['name'] for j in d['skins'][node['skin']]['joints']]
    chain = np.array([names.index('brush_%02d'%j) for j in range(7)])
    v,n,uv,tri = [],[],[],[]
    def vert(pos,nor,u,vv):
        v.append(pos); n.append(nor); uv.append((u/SIZE,vv/SIZE))

    # Continuous normals across the UV cut, which faces the legs.
    levels = sorted([*PROFILE[:,0],157,200,415])
    ns = 20
    for i,h in enumerate(levels):
        for j in range(ns+1):
            a = tau*(j%ns)/ns
            k = len(v)
            vert(surface(h,a),normal(h,a),16+PERIOD*j/ns,12+1000*(508-h)/390)
            if i and j:
                tri.extend([(k-ns-2,k-ns-1,k),(k-ns-2,k,k-1)])
    # The underside and root use small planar UV islands. This keeps the
    # closed end fans valid for tangent generation and texture baking.
    for h,sign,y in [(118,-1,997),(508,1,27)]:
        start = len(v)
        for j in range(ns):
            a = tau*j/ns
            vert(surface(h,a),(0,sign,0),380+20*sin(a),y+20*cos(a))
        for j in range(1,ns-1):
            tri.append((start,start+j,start+j+1) if sign>0 else
                       (start,start+j+1,start+j))

    # Only the outer catches of light have independent geometry. The two
    # segments curve with the underlying skin and inherit the same joint field.
    rng = Random(772115)
    r = rng.uniform
    for row,(base,count) in enumerate([(465,18),(435,21),(408,25),(382,27),
                                        (357,30),(331,31),(302,31),(278,31),
                                        (252,30),(227,27),(198,24),(169,19)]):
        for j in range(count):
            a = tau*((j+.42*row+r(-.32,.32))/count)
            h = base+r(-11,11)
            length = min(r(37,71),h-118)
            t = (508-h+length*.55)/390
            shade = 3 if t>boundary(a)+.045 else (0 if t<.24 else 1 if t<.45 else 2)
            tile = 4*shade+rng.randrange(4)
            x,y = 768+128*(tile%2),128*(tile//2)
            width = r(7,17)*min(1,(h-110)/85)
            lean = r(-.24,.24)+.26*sin(a*2)
            rise = r(3.2,9)*min(1,(485-h)/82,(h-98)/80)
            twist = r(-.88,.88)
            k = len(v)
            for s,lift,w in [(0,-3.3,.72),(.5,rise*.46,.92),(1,rise*1.25,.78)]:
                hh = h-s*length
                aa = a+lean*s
                nor = normal(hh,aa)
                radial = np.array([sin(aa),0,cos(aa)])
                tangent = np.array([cos(aa),0,-sin(aa)])
                center = surface(hh,aa)+radial*lift
                for side in (-1,1):
                    pos = center+(tangent*cos(twist)+radial*sin(twist))*side*width*w*.5
                    vert(pos,nor,x+64+side*60,y+4+s*120)
            tri.extend([(k,k+2,k+1),(k+1,k+2,k+3),(k+2,k+4,k+3),(k+3,k+4,k+5)])
    pos = np.asarray(v)
    u = np.interp(pos[:,1],PIN_HEIGHTS,[6,5,4,3,2,1,0])
    lo = np.minimum(u.astype(int),5)
    joints = np.zeros((len(v),4),'u1')
    weights = np.zeros((len(v),4),'f4')
    joints[:,0],joints[:,1] = chain[lo],chain[lo+1]
    weights[:,0],weights[:,1] = 1-(u-lo),u-lo
    joints[weights==0] = 0
    return dict(POSITION=(pos*scale).astype('f4'), NORMAL=np.asarray(n,'f4'),
                TEXCOORD_0=np.asarray(uv,'f4'), COLOR_0=np.ones((len(v),3),'f4'),
                JOINTS_0=joints, WEIGHTS_0=weights), np.asarray(tri,'i4'),atlas()
