"""Original, view-independent drybrush map for Snowdrift. Units in mm.
No projected photograph, baked eyes, lighting pass or billboard in the asset."""
from PIL import Image, ImageDraw
import numpy as np
from math import hypot, sin, cos, pi
import io,random
W,H=1536,1024
def skin(s,y):return (768+s*3,2.1*(1806-y))
def ear(z,t):return (14+(z+1)*102,1007-206*t)
def atlas():
    r=random.Random(826);u=r.uniform; rng=np.random.default_rng(8156)
    y,x=np.mgrid[:H,:W].astype('f4')
    k=abs(x-768)/3; h=1806-y/2.1
    def clip(a):return np.clip(a,0,1)
    def soft(a):a=clip(a);return a*a*(3-2*a)
    def ramp(x,a,b):return soft((x-a)/(b-a))
    def spot(c,w,o,v,s=0):return np.exp(-((k-c)/w)**2-((h-o-s*(k-c))/v)**2)
    a=np.full((H,W,3),[165,65,26],dtype='f4')
    def glaze(amount,c):
        a[:]+=(np.asarray(c)-a)*clip(amount)[:,:,None]
    glaze(.9*spot(7,38,1665,93),[214,102,39])
    glaze(.58*spot(82,42,1678,30,.19),[233,119,42])
    glaze(spot(43,32,1693,26,.1),[104,39,23])
    glaze(.75*spot(40,38,1692,7,.21),[47,19,18])
    glaze(.9*spot(23,5,1684,21,-.68),[99,38,20])
    glaze(.8*spot(64,17,1684,5,.3),[147,45,17])
    glaze(.75*spot(38,23,1677,5,.19),[243,132,52])
    glaze(.83*spot(41,16,1704,6,.22),[237,121,43])
    glaze(.91*spot(26,6,1710,9,-.74),[255,203,139])
    glaze(.8*spot(73,51,1726,14,-.32),[62,23,18])
    glaze(.78*spot(182,46,1610,77,-.15),[89,37,23])
    glaze(.66*ramp(h,1660,1575),[88,38,23])
    # Broken cream edge. The orange bridge continues down the length of the nose.
    fringe=2.1*np.sin(k*.81)+2*np.sin(k*.31)+2*np.sin(k*.139)
    line=np.interp(k,[0,15,23,32,44,61,83,97,125,155],[1644,1645,1640,1661,1665,1660,1672,1665,1631,1550])
    cream=ramp(h-line-fringe,5,-3)*ramp(k,145,111)
    glaze(cream,[238,211,183])
    glaze(cream*spot(58,40,1654,18,.2),[255,244,218])
    glaze(cream*spot(14,22,1628,14),[255,238,218])
    glaze(cream*ramp(k,74,114)*.77,[137,77,49])
    glaze(cream*spot(32,14,1649,18),[194,146,101])
    glaze(cream*spot(60,55,1606,25,.45)*.88,[96,56,45])
    glaze(cream*spot(0,49,1591,14),[81,46,35])
    glaze(cream*spot(10,55,1537,37),[255,232,208])
    glaze(cream*spot(0,64,1611,5,.12),[111,68,46])
    glaze(cream*ramp(h,1545,1476)*.8,[83,50,40])
    a+=rng.normal(0,3.8,(H,W,1))
    pic=Image.fromarray(np.uint8(a.clip(0,255)));p=ImageDraw.Draw(pic,'RGBA')
    def brush(x,y,dx,dy,w,c,alpha):
        l=max(hypot(dx,dy),.001);m=-w*dy/l;n=w*dx/l
        p.polygon([(x,y),(x+.34*dx+m,y+.34*dy+n),(x+dx,y+dy),(x+.59*dx-.55*m,y+.59*dy-.55*n)],(*c,int(alpha)))
    # Short stippled bridge, level cheek sweep, hanging throat and bristled nape.
    for count,width,length,opacity in [(4400,6.6,41,57),(15000,2.4,28,64),(26200,.94,20,73)]:
        for i in range(count):
            s=u(-254,254);v=u(1444,1806);k=abs(s);sg=1 if s>0 else -1
            X,Y=skin(s,v)
            if v<1609:dx,dy=.1+.005*k,1
            elif k<25 and v>1642:dx,dy=.011*k,-1
            elif k<27:dx,dy=.55,.32
            elif k>144:dx,dy=(254-k)/120,.7
            elif v>1716:dx,dy=.67,-.72 if k<63 else .53
            elif v>1646:dx,dy=1,.11-.26*sin((k-30)/29)
            else:dx,dy=.91,.44
            f=length*u(.37,1.66)*(1 if k>30 else .54)
            c=(255,236,198) if r.random()<.47 else (56,19,11)
            brush(X,Y,sg*f*(dx+u(-.17,.17)),f*(dy+u(-.32,.32)),width*u(.38,1.4),c,u(8,opacity))
    for sg in (-1,1):
        for i in range(132):
            k=u(33,101);v=1663+sin(k*.1)*3+u(-8,1)
            X,Y=skin(sg*k,v);brush(X,Y,u(13,60)*sg,u(-28,9),u(1,6),(255,237,214),u(56,180))
        for i in range(18):
            X,Y=skin(sg*u(22,28),u(1703,1710));brush(X,Y,u(3,19)*sg,u(-23,-2),u(1,4),(255,225,172),u(90,198))
        for i in range(38):
            X,Y=skin(sg*u(42,56),u(1692,1697));brush(X,Y,u(20,88)*sg,u(-13,6),u(.9,5),(54,17,14),u(40,160))
        for i in range(32):
            X,Y=skin(sg*u(21,27),u(1683,1689));brush(X,Y,u(-5,17)*sg,u(9,53),u(.7,3.8),(71,19,10),u(40,138))
    # Concha, ear rim and feathered slivers.
    p.rectangle((0,786,1536,1023),(255,255,255))
    p.rectangle((0,786,235,1023),(49,28,23))
    for i in range(3900):
        s=u(-1,1);t=u(0,1);x,y=ear(s,t)
        c=(241,156,76) if abs(s)<.75 and t<.82 else (92,45,25)
        if abs(s+.18)<.53 and t<.72:c=(255,229,199)
        if i%4==0:c=(54,25,18)
        brush(x,y,u(-19,13)-s*32,u(-34,-7),u(.5,6),c,u(26,180))
    # Reusable tapered fur splinters, each band has three different brush clusters.
    for j,(root,mid,tip) in enumerate([('84331c','d96729','ff9c46'),('d8ac83','fff2db','ffebce'),('693725','b78462','ffe6c5'),('4b2018','9f401b','ee742e'),('211515','3d231e','a15028'),('5c2c1c','edb477','fff1df')]):
        x0=245+j*186
        colors=[tuple(bytes.fromhex(c)) for c in [root,mid,tip]]
        for k in range(231):
            t=(230-k)/230*2
            c=tuple(int(np.interp(t,[0,1,2],ch)) for ch in zip(*colors))
            p.line((x0,790+k,x0+182,790+k),fill=c)
        for i in range(850):
            x=u(8,175);y=u(887,1023);q=u(-8,6)
            brush(x0+x,y,q,-u(17,92),u(.6,5.5),r.choice([colors[2],colors[0],(63,23,15)]),u(20,111))
    # Three cutout shapes per pigment band. Half-opaque optical edge survives filtering.
    alpha=np.full((H,W),255,'u1')
    Y,X=np.mgrid[0:224,0:58]
    t=np.clip((1010-(Y+791))/201,0,1);a=(X-29)/25
    for j in range(6):
        for i in range(3):
            loop=2.7*np.sin(a*7+i*2+j)+1.2*np.sin(t*7+i)
            wing=.49+.43*np.sin(1.1*t*pi+.2)+.16*np.sin(12*a+loop)+.12*np.sin(28*a+.5*loop)+.09*np.sin(49*a+j)
            cut=np.clip((wing-abs(a))*10+.5,0,1)
            x0=245+j*186+i*58+3
            alpha[791:1015,x0:x0+58]=np.uint8(255*cut)
    raw=np.dstack((np.asarray(pic),alpha))
    out=io.BytesIO();Image.fromarray(raw).save(out,format='PNG');return out.getvalue()
