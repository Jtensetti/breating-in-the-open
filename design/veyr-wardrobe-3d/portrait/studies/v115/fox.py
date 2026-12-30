"""Snowdrift Driver: cheek planes, swept pelage and expression in bind space."""
from math import *
import numpy as np
from random import Random
import paint

# Y, half-width, back, then front distances from nose to temple at relative widths X.
X=[0,10,19,26,32,40,49,60,74,87,96,100]
rows=np.array([
[1448,65,-61, 58,58,57,56,55,53,51,46, 37, 26, 13,0],
[1508,68,-65, 69,69,68,67,65,63,59,54, 46, 34, 20,0],
[1558,69,-71, 79,79,78,77,75,73,69,61, 50, 37, 21,0],
[1582,71,-77, 91,91,90,88,84,80,74,67, 55, 39, 23,0],
[1591,75,-82,111,111,108,102,97,90,83,74,60,43,24,0],
[1596,79,-87,160,159,144,122,107,99,89,80,64,46,25,0],
[1600,83,-91,185,183,175,149,123,107,96,84,68,49,27,0],
[1611,91,-96,197,196,190,166,136,113,99,89,73,54,30,0],
[1616,95,-98,199,198,193,177,142,117,102,91,75,55,30,0],
[1624,102,-101,207,206,200,183,155,123,106,94,77,56,31,0],
[1634,108,-104,211,208,198,180,150,122,106,95,78,57,32,0],
[1644,111,-105,199,196,184,157,135,118,104,94,79,58,33,0],
[1658,112,-106,167,163,149,133,122,110,101,93,78,56,30,0],
[1675,106,-108,135,132,125,117,109,102, 95,87,74,53,29,0],
[1684,102,-109,124,122,117,111,105, 99, 94,86,73,52,29,0],
[1693,100,-109,121,119,114,109,103, 99, 94,85,72,52,28,0],
[1703,100,-109,117,115,113,109,107,104, 99,89,73,52,28,0],
[1717,101,-108,114,113,111,109,106,102, 96,88,71,51,28,0],
[1739,101,-104,111,110,108,106,103,100, 94,85,69,49,27,0],
[1768,93,-91,101,100,98,96,94,90,85,76,62,43,24,0],
[1789,71,-66,73,72,71,70,69,67,63,57,47,33,18,0],
[1800,43,-40,42,42,41,40,39,37,35,31,25,18,10,0],
[1803,14,-14,14,14,13,13,12,12,11,10,8,6,3,0]
],float)
def row(y):
    i=max(0,min(len(rows)-2,np.searchsorted(rows[:,0],y)-1))
    return rows[i]+(rows[i+1]-rows[i])*np.clip((y-rows[i,0])/(rows[i+1,0]-rows[i,0]),0,1)
def surface(s,y):
    _,w,back,*front=row(y)
    if abs(s)<=100:return np.array([s*w*.01,y,np.interp(abs(s),X,front)])
    k=pi*(abs(s)-100)/155*.5
    return np.array([copysign(w*cos(k),s),y,back*sin(k)])
def front(x,y):return surface(x/row(y)[1]*100,y)[2]
def unit(a):return a/max(1e-10,np.linalg.norm(a))
def linear(c):return ((np.asarray(list(bytes.fromhex(c)))/255+.055)/1.055)**2.4
def skin(y):
    t=min(1.,max(0.,(y-1515)/85))
    return ((18,17,0,0),(t,1-t,0,0))
def earSkin(g,t):
    b=19 if g>0 else 21
    f=max(0,min(1,(t-.36)/.53));k=max(0,min(1,(.19-t)/.21))
    return ((18,b,b+1,0),(k,1-k-f,f,0))
class Patch:
    def __init__(self):
        self.v=[];self.f=[];self.uv=[];self.colors=[];self.weights=[];self.bones=[];self.norm=[]
    def add(self,q,tex=(1470,920),c='ffffff',bone=None,n=None):
        self.v.append(q);self.uv.append(tex);self.colors.append(linear(c) if isinstance(c,str) else np.ones(3)*c)
        j,w=bone or skin(q[1]);self.bones.append(j);self.weights.append(w);self.norm.append(n)
        return len(self.v)-1
    def cell(self,a,b,c,d,flip=False):
        if flip:a,b,c,d=d,c,b,a
        self.f.extend([(a,b,c),(a,c,d)])
    def join(self,r,s,flip=False,cycle=False):
        for i in range(0 if cycle else 1,len(s)):self.cell(r[i-1],r[i],s[i],s[i-1],flip)
    def finish(self):
        v=np.asarray(self.v,'f4')*.001;t=np.asarray(self.f,'i4')
        a,b,c=v[t.T];fn=np.cross(b-a,c-a);length=np.linalg.norm(fn,axis=1,keepdims=True)
        assert length.min()>1e-12,(length.min(),t[length.argmin()])
        n=np.zeros_like(v)
        for i in t.T:np.add.at(n,i,fn/length)
        for i,norm in enumerate(self.norm):
            if norm is not None:n[i]=norm
        n/=np.linalg.norm(n,axis=1,keepdims=True)
        assert np.isfinite(n).all()
        return dict(POSITION=v,NORMAL=n,TEXCOORD_0=np.array(self.uv,'f4')/[paint.W,paint.H],
                    COLOR_0=np.asarray(self.colors,'f4'),JOINTS_0=np.array(self.bones,'u1'),WEIGHTS_0=np.array(self.weights,'f4')),t
def feather(p,a,b,width_axis,swatch,r,n,binding=None,scale=1):
    # A bent sheet tapers to a single tip. Carry the skin normal through the sheet.
    a,b,w=map(np.asarray,(a,b,width_axis))
    h=245+swatch*186+r.randrange(3)*58+32
    m=(a*.51+b*.49)+np.array(n)*r.uniform(.4,2.4)
    t=r.uniform(-.42,.42)
    def v(q,dx,dy,k):return p.add(q,(h+dx,dy),k*scale,binding or skin(q[1]),n)
    i=v(a-w,-25,1010,.76);j=v(a+w,25,1010,.85)
    l=v(m-w*(.62-t),-18,907,.81);k=v(m+w*(.62+t),18,907,1.)
    tip=v(b,5,809,.86)
    p.cell(i,j,k,l);p.f.append((l,k,tip))
def coat(p):
    r=Random(115);u=r.uniform
    ss=X+[111,123,136,150,165,180,195,210,225,240,255]
    levels=[]
    for y in rows[:,0]:
        level=[p.add(surface(s,y),paint.skin(s,y)) for s in [-q for q in ss[:0:-1]]+ss]
        if levels:p.join(levels[-1],level)
        levels.append(level)
    for ids,y,sign in [(levels[-1],1804,1),(levels[0],1446,-1)]:
        c=p.add((0,y,0),paint.skin(0,y),bone=skin(y))
        for a,b in zip(ids,ids[1:]):p.f.append((b,a,c) if sign<0 else (a,b,c))
    for g in [-1,1]:
        for y0,s0,n0,sz,drop in [(1697,77,10,19,1),(1682,71,14,28,1),(1666,64,18,34,-1),(1653,73,16,30,-5),(1641,64,18,35,-9),(1631,62,15,32,-14),(1619,56,13,23,-19),(1607,51,8,24,-22)]:
            for j in range(n0):
                s=u(s0,142);y=y0+u(-7,7);a=surface(s*g,y)
                ang=(s-52)/110*pi*.73
                n=unit(np.array([g*sin(ang),.06,cos(ang)]))
                a-=n*u(5.2,9.3)
                k=u(.64,1.11)
                b=a+np.array([g*sz*k*(1-.002*(s-78)),drop*k+u(-8,8),-sz*k*(.19+.011*(s-s0))])
                sw=(0 if y>1664 else (1 if y>1620 else 2)) if s<112 else (3 if y>1632 else 2)
                if 1643<y<1670 and s<98:sw=1
                if 1639<y<1672 and s<82:a-=n*3;b-=n*3
                feather(p,a,b,[0,u(1.3,5.6),u(-3.2,3.2)],sw,r,n,scale=u(.75,1.))
        for j in range(74):
            s=u(7,93);y=u(1550,1588)+max(0,s-55)*.76
            n=unit(np.array([g*s*.01,.03,1-s*.007]))
            a=surface(s*g,y)-n*u(4,9)
            b=a+[g*u(2,13),-u(20,54),u(9,24)]
            feather(p,a,b,[g*u(1.7,8),1,-u(0,4)],1 if s<68 else 2,r,n,scale=u(.71,.95))
        # Fur spill over the top of the zipper, receding towards the shoulders.
        for j in range(40):
            s=u(1,64); y=u(1541,1565)
            n=unit(np.array([g*s*.008,.1,1]))
            a=surface(s*g,y)-n*u(3,8)
            b=np.array([a[0]*.89+g*u(-5,5),u(1487,1516)+s*.49,123-.39*s+u(-8,9)])
            feather(p,a,b,[g*u(4,10),u(-2,3),0],1 if s<41 else 2,r,n,scale=u(.52,.88))
        for j in range(57):
            s=u(80,255);y=u(1710,1793)
            if 1719-43*(s-100)/155 < y < 1750-32*(s-100)/155:continue
            n=unit(np.array([g*cos((s-100)*.01),(y-1725)/62,-sin((s-100)*.01)]))
            a=surface(g*s,y)-n*6.7
            b=a+n*u(5,16)+[g*u(1,7),u(-16,4),-u(5,15)]
            feather(p,a,b,[u(1,7),u(-5,7),u(-6,7)],r.choice([0,3]),r,n,scale=u(.76,.97))
        for j in range(17):
            s=u(9,115);y=u(1788,1801)
            n=unit(np.array([g*.25,1,.25]))
            a=surface(g*s,y)-n*3
            feather(p,a,a+[g*u(-8,14),u(6,12),-u(6,13)],[u(1,5),0,1.5],3,r,n)
def ears(p,g):
    r=Random(241+g);u=r.uniform
    def point(t,q,back=False):
        x=np.interp(t,[0,.25,.68,.94,1],[59,70,87,98,101])
        w=np.interp(t,[0,.18,.43,.84,1],[46,46,37,14,.62])
        z=9-42*t-17*q*(1-t)-9*abs(q)*t*(1-t**6)
        z+=(-24+15*abs(q)**2 if back else 8+14*abs(q)**2)*(1-.977*t)
        return np.array([g*(x+w*q),1731+147*t+q*(1-t)*7,z])
    us=[-1,-.87,-.7,-.43,0,.42,.71,.88,1]
    layers=[]
    for side in [0,1]:
        ids=[]
        for t in (0,.16,.34,.52,.71,.85,.96,1):
            ring=[]
            for q in us:
                col=paint.ear(q,t) if not side else paint.skin(g*(174+q*30),1762-40*t)
                ring.append(p.add(point(t,q,side),col,.63 if side else 1,earSkin(g,t)))
            if ids:p.join(ids[-1],ring,(g<0)!=bool(side))
            ids.append(ring)
        layers.append(ids)
    f,b=layers
    def rim(rows,rev):
        result=[]
        for i,ids in enumerate(rows):
            ring=[]
            for j,ind in enumerate(ids):
                if i in (0,len(rows)-1) or j in (0,len(ids)-1):
                    q=p.v[ind]
                    uv=paint.ear((-.71 if rev else -.98) if j==0 else (.73 if rev else .98),.06+.88*i/(len(rows)-1))
                    ind=p.add(q,uv,'734332' if rev else 'cb865a',(p.bones[ind],p.weights[ind]))
                ring.append(ind)
            result.append(ring)
        return result
    f,b=rim(f,False),rim(b,True)
    for end in [0,-1]:
        p.join([a[end] for a in f],[a[end] for a in b],(g>0)!=(end==0))
        p.join(f[end],b[end],(g<0)!=(end==0))
    for j in range(29):
        t=u(.09,.86);q=r.choice([-1,1])*u(.39,.84)
        a=point(t,q);a[2]-=3.0
        b=point(min(.97,t+u(.05,.2)),q*u(-.28,.6));b[2]+=u(7,13)
        feather(p,a,b,[g*u(.6,3.6),u(-2,3),0],5 if t<.69 else 4,r,[g*.3,0,1],earSkin(g,t),u(.69,1))
    for j in range(29):
        t=u(.14,.76);a=.56*point(t,.93)+.44*point(t,.93,True)
        b=a+[g*u(6,23)*(1-t),u(2,15),-u(1,7)]
        feather(p,a,b,[0,3,1],3 if t<.39 else 4,r,[g*.82,0,.5],earSkin(g,t))
    for j in range(21):
        t=u(.08,.27);q=u(.36,.97)
        a=.71*point(t,q)+.29*point(t,q,True)
        b=a+[g*u(7,24),u(6,28),u(-12,14)]
        feather(p,a,b,[0,4,0],3 if t>.2 else 0,r,[g*.5,0,.87],earSkin(g,t))
def line(p,points,widths,c,g=1,zaxis=False):
    old=None
    for q,w in zip(points,widths):
        v=np.array([w,0,0]) if zaxis else np.array([0,w,0])
        ids=[p.add(q+v*t,c=c,n=[0,0,1]) for t in [-.5,.5]]
        if old:p.join(old,ids,g>0)
        old=ids
def eye(p,g):
    # The upper lid cuts across the iris; the outer canthus is above the inner one.
    def lens(x,y,dz=0):
        z=front(x,y)+1.2+4.5*max(0.,1-((x-40)/17)**2-((y-1690)/11)**2)+dz
        return np.array([x*g,y,z])
    def span(k):
        x=40+14.7*k
        top=1690+4.2*k+6.85*(1-abs(k)**2.1)**.79
        low=1690+4.2*k-6.92*(1-abs(k)**1.85)**.85
        return x,low,top
    old=None
    for k in [-.999,-.9,-.75,-.56,-.39,-.25,0,.25,.44,.62,.75,.9,.999]:
        x,lo,hi=span(k)
        ids=[]
        for y,c,z in [(lo-2.2,'74361e',-.6),(lo-1.6,'291717',.3),(lo,'211418',1),(lo+.05,'e4d6bb',1),(lo*.55+hi*.45,'f9e6d3',1),(hi-.05,'a99785',1),(hi,'170f13',1.25),(hi+2.6,'2b1415',1),(hi+3.8,'78331b',-.36)]:
            ids.append(p.add(lens(x,y,z),c=c,n=[g*.5,0,.87]))
        if old:p.join(old,ids,g>0)
        old=ids
    def iris(x,y,rx,ry,col,d):
        center=p.add(lens(x,y,d),c=col,n=[.3*g,.2,1])
        ring=[]
        for phi in np.arange(20)*pi/10:
            xx=x+rx*cos(phi);yy=y+ry*sin(phi)
            _,lo,hi=span(max(-1,min(1,(xx-40)/14.7)))
            yy=min(hi+.2,max(lo-.1,yy))
            ring.append(p.add(lens(xx,yy,d),c=col,n=[.3*g,.2,1]))
        for i in range(len(ring)):p.f.append((center,ring[i-1],ring[i]) if g==1 else (center,ring[i],ring[i-1]))
    iris(39,1691,8.9,8.7,'18181f',2.45)
    iris(39,1691,7.35,7.65,'5f94a4',2.86)
    iris(39,1690,6.1,6.25,'a6d9db',3.3)
    iris(39,1692,5.25,5.8,'152232',3.75)
    iris(39,1692,3.8,5.2,'0d0e16',4.15)
    iris(39-2.7*g,1694,2.1,2.05,'fffcee',4.85)
    iris(39+3.2*g,1688.6,.89,.86,'ffe9cd',5)
    line(p,[lens(x,y,.5) for x,y in [(51,1695),(55,1696),(60,1695),(70,1696)]],[2.5,2.1,1.3,.15],'271418',g)
    line(p,[lens(x,y,.35) for x,y in [(28,1690),(25,1686),(22,1683),(20,1677)]],[3,3,2,.2],'421d17',-g)
    line(p,[lens(x,y,0) for x,y in [(24,1696),(33,1702),(40,1705),(48,1707),(59,1707)]],[.25,1.5,1.8,1.2,.1],'883618',g)
def muzzle(p):
    # Piecewise flattened triangular nose and glints on the upper edge.
    old=None
    for y,rx,rz,z,col in [(1624,3,2,210,'1f1416'),(1628,10,7,210,'211619'),(1636,16,10,210,'312126'),(1643,17.4,11,207,'252029'),(1648,14,10,204,'524146'),(1650,8,7,202,'897577'),(1651,2,3,201,'4c3a3f')]:
        ids=[p.add([rx*sin(a),y,z+rz*cos(a)],c=col) for a in np.arange(16)*pi/8]
        if old:p.join(old,ids,cycle=True)
        old=ids
    for g in [-1,1]:
        def mark(x,y,sx,sy,dz,col,func):
            ctr=p.add(func(x,y,dz),c=col,n=[.4*g,0,1]);ids=[]
            for a in np.arange(12)*pi/6:
                ids.append(p.add(func(x+sx*cos(a),y+sy*sin(a)+cos(a)*sx*.24,dz),c=col,n=[g*.4,0,1]))
            for i in range(len(ids)):p.f.append((ctr,ids[i-1],ids[i]) if g>0 else (ctr,ids[i],ids[i-1]))
        def npad(x,y,z):return [g*x,y,z+220.8-.023*x*x-.025*(y-1636)**2]
        mark(10.3,1637,4.75,3.2,0,'130e13',npad)
        def pad(x,y,z):return [g*x,y,z+front(x,y)]
        # Upper lip wraps around the muzzle instead of facing the camera.
        xs=[0,5,11,16,21,26,30,34,38,43,47,51]
        ys=[1618,1615.7,1614,1613,1613,1613.5,1614,1615,1617,1619,1621,1620]
        line(p,[pad(x,y,2.6) for x,y in zip(xs,ys)],[3,2.7,2.5,2.5,2,2,1.9,1.7,1.6,1.3,.8,.2],'361b1a',g)
        for x,y in [(16,1632),(20,1635),(23,1630),(24,1625),(18,1626),(28,1630),(27,1636)]:
            mark(x,y,1 if x<19 else .73,1.1,1.35,'764932',pad)
        for x,y,l,dy in [(23,1633,53,0),(26,1627,67,-14),(21,1626,53,-23),(26,1637,48,3)]:
            z=front(x,y)
            line(p,[[g*(x+l*t),y+dy*t+14*t*(1-t),z-14*t] for t in [0,.28,.59,.79,1]],[.97,.78,.62,.44,.08],'563326',g)
    line(p,[[0,1617,202],[0,1621,208],[0,1627,214]],[2.1,1.7,1.5],'2b1915',zaxis=True)
def make():
    parts={}
    p=Patch();coat(p);parts['Guard hair and throat']=p.finish()
    p=Patch();muzzle(p);parts['White jaw and tapered muzzle']=p.finish()
    for g,name in [(1,'Left'),(-1,'Right')]:
        p=Patch();ears(p,g);parts[name+' cupped ear']=p.finish()
        p=Patch();eye(p,g);parts[name+' amber gaze']=p.finish()
    return parts
