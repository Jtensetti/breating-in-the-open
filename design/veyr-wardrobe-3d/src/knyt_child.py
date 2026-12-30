"""Anatomy of the four harbour children. Drawing units use a 0.85 m child. Geometry helpers follow m211."""
from form import *
from mathutils import Euler, Matrix

U = .85/900
def xyz(p): return Vector(p)*U
def rot(e):
    return e if isinstance(e,Matrix) else Euler(e or (0,0,0)).to_matrix()
def at(p,e,q): return Vector(p)+rot(e)@Vector(q)
def sph(p,r,c,n=14,m=8,e=None):
    if isinstance(e,Matrix): e=e.to_euler()
    ball(xyz(p),tuple(xyz(r)) if hasattr(r,'__len__') else r*U,c,n,m,e)
def blk(p,d,c,b=0,e=None):
    if isinstance(e,Matrix): e=e.to_euler()
    box(xyz(p),xyz(d),c,b*U,e)
def seg(a,b,r,s,c,n=12): link(xyz(a),xyz(b),r*U,s*U,c,n)
def pipe(ps,r,c,n=7,k=1,cl=False):
    f=[q*U for q in r] if isinstance(r,list) else r*U
    ps=[xyz(p) for p in ps]
    if k==1: tube(ps,f,c,n,cl)
    else: curve(ps,f,c,n,k,cl)
def circle(p,rx,ry,r,c,e=None,n=24):
    pipe([at(p,e,(rx*cos(a*tau/n),ry*sin(a*tau/n),0)) for a in range(n)],r,c,6,cl=True)
def disc(p,rx,rz,h,c,e=None,n=24):
    seg(at(p,e,(0,h/2,0)),at(p,e,(0,-h/2,0)),rx,rz,c,n)
def surround(p,rx,rz,r,c,e=None,n=24):
    circle(p,rx,rz,r,c,rot(e)@rot((pi/2,0,0)),n)
def faceplate(p,pts,d,c,e=None,border=None,r=1.6):
    vs=[at(p,e,(x,y,z)) for y in (d/2,-d/2) for x,z in pts]
    n=len(pts)
    fs=[list(range(n)),list(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    mesh([xyz(v) for v in vs],fs,c,False)
    if border: pipe(vs[n:],r,border,6,cl=True)
def spow(x,e): return copysign(abs(x)**e,x)
def skin(rows,c,n=28,smooth=True,closed=False):
    vs=[xyz(v) for row in rows for v in row]
    fs=[]; cs=[]
    for j in range(len(rows) if closed else len(rows)-1):
        for i in range(n):
            a=j*n; b=(a+n)%len(vs); u=(i+1)%n
            fs.append((a+i,a+u,b+u,b+i))
            if callable(c): cs.append(c(j,i))
    if not closed:
        fs+=[list(range(n)),list(range(len(vs)-n,len(vs)))]
        if callable(c): cs.extend([c(0,0),c(len(rows)-2,0)])
    mesh(vs,fs,cs if cs else c,smooth)
def shape(rows,c,n=28,exp=1,wr=0,f=6,seed=.4,p=(0,0,0),e=None):
    def point(a,j,row):
        z,w,d,x,y,q=(*row,0,0,0)[:6]
        wv=q or wr
        u=a*f+seed+j*.87
        b=1+wv*(sin(u)+.45*sin(3*a-j*1.14)+.15*sin(2*u))
        return at(p,e,(x+w*spow(sin(a),exp)*b,y-d*spow(cos(a),exp)*b,z+wv*min(w,d)*(sin(3*a+j*1.6)*1.3+sin(2*a-j*.53))))
    skin([[point(i*tau/n,j,row) for i in range(n)] for j,row in enumerate(rows)],c,n)
def stitch(ps,c,r=1,steps=9):
    for a,b in zip(ps,ps[1:]):
        a,b=Vector(a),Vector(b)
        nn=max(1,round((b-a).length/(steps*1.22)))
        for i in range(nn):
            seg(a.lerp(b,(i+.17)/nn),a.lerp(b,(i+.68)/nn),r,r,c,5)
def band(ps,w,d,c,edge=None,sew=None,out=(0,-1,0)):
    rows=[]
    for j,p in enumerate(ps):
        u=(Vector(ps[min(len(ps)-1,j+1)])-Vector(ps[max(0,j-1)])).normalized()
        v=u.cross(Vector(out)).normalized(); normal=v.cross(u)
        rows.append([Vector(p)+w*x*v/2+d*y*normal/2 for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]])
    skin(rows,c,4,False)
    for t in (0,1):
        if edge: pipe([a[2+t] for a in rows],1.4,edge,5)
        if sew: stitch([a[2+t].lerp(a[3-t],.11) for a in rows],sew,.74)
def buckle(p,w,h,r,c,e=None,prong=True):
    ps=[(w*x/2,0,h*z/2) for x,z in [(-.84,-1),(.84,-1),(1,-.82),(1,.82),(.84,1),(-.84,1),(-1,.82),(-1,-.82)]]
    pipe([at(p,e,v) for v in ps],r,c,7,cl=True)
    if prong: seg(at(p,e,(-w*.54,-r*.5,0)),at(p,e,(w*.05,-r*.5,0)),r*.48,r*.48,c,7)
def pin(p,r,c,e=None):
    sph(p,(r,r*.48,r),c,9,5,e)


def head(code):
    rng=random.Random(code)
    w,eye,tilt,green,light,iris={
        213:(102,59,1,'7c8b32','a9ac42','ffc52c'),
        223:(111,63,4,'708c39','b3ad44','f8ad21'),
        233:(106,57,-1,'859434','b6b747','eca030'),
        243:(112,62,7,'6b8c37','b5b844','ffa625')
    }[code]
    section('Nape and throat')
    shape([(628,42,45),(660,45,46),(681,51,53),(706,50,53)],'c7ab66',22)
    section('Round skull')
    profile=[(661,25,33,-29),(671,61,72,-23),(691,87,91,-12),(711,w-3,99,-6),
             (731,w,104,0),(754,w-2,105,1),(779,w-7,100,2),(803,w-15,88,4),
             (826,w-33,67,5),(842,45,44,6),(849,11,11,6)]
    def edge(z,a,d=0):
        for (h,x,y,c),(v,m,n,k) in zip(profile,profile[1:]):
            if z<=v:
                t=(z-h)/(v-h)
                return Vector(((x+t*(m-x)+d)*sin(a),c+t*(k-c)-(y+t*(n-y)+d)*cos(a),z))
    skin([[edge(z,tau*i/40) for i in range(40)] for z,*_ in profile],
         lambda j,i:'debf83' if j<2 and min(i,39-i)<10 else green,40)
    section('Cheek and crown scales')
    for j in range(10):
        z=698+j*14
        for i in range(38):
            a=tau*(i+.48*(j%2))/38
            if cos(a)>.42 and z<794:continue
            if code!=243 and cos(a)<.08 and z>=788:continue
            b=max(0,(z-765)*.014)
            p=edge(z,a,-1.7)
            sph(p,(rng.uniform(6,9),3.7,8),rng.choice([green,green,light,'8f9c41','697937']),7,4,(-b,0,a))
    if code==243:
        section('Dorsal beads')
        for i in range(10):
            a=-.75+i*.27
            sph((0,100*sin(a),750+98*cos(a)),(12,13,16),light,11,7,(-a,0,0))
        for s in (-1,1):
            sph((s*40,6,838),(11,12,15),light)
    section('Pale jaw')
    sph((0,-69,706),(85,68,43),'e1c383',28,14)
    sph((0,-73,730),(86,67,28),green,28,12)
    for s in (-1,1):
        sph((s*65,-67,721),(35,40,28),green,16,10)
        pipe([(s*x,y,z) for x,y,z in [(0,-137,716),(34,-132,718),(60,-116,722),(79,-101,729),(93,-80,735)]],
             [2,2,2,1.8,.4],'55301d',7,4)
        sph((s*15,-135,741),(6,4,6),light,12,7)
        sph((s*15,-138,742),(3,2,3.8),'412d17',10,6)
        for j in range(6):
            sph((s*(30+5*j),-133+2.7*j,734+3*sin(j*2.7)),(2.6,2.4,2.5),light,7,4)
        section(('Right' if s<0 else 'Left')+' amber eye')
        e=(0,0,s*.45)
        def gaze(x,y,z):
            return at((s*eye,-86,762+tilt),e,(s*x,y,z))
        sph(gaze(0,5,0),(35,22,36),green,24,12,e)
        sph(gaze(0,-6,0),(29,19,29),'4b3015',24,13,e)
        sph(gaze(0,-10,0),(26,18,26),mat('Amber '+str(code),iris,.03,.24),24,14,e)
        sph(gaze(-3,-22,0),(14,9,20),mat('Pupil','251213',.05,.17),18,12,e)
        sph(gaze(-7,-30,8),(4,2,5),'fff9ed',10,6,e)
        sph(gaze(4,-30,3),1.8,'ffeab3',8,5)
        pipe([gaze(31*cos(i*pi/14),-10,32*sin(i*pi/14)) for i in range(15)],5.4,light,8)
        pipe([gaze(28*cos(i*pi/14),-14,-25*sin(i*pi/14)) for i in range(15)],3.8,light,8)
        section('Pale jaw')
    for i in range(3):
        sph((0,-107+5*i,773+i*11),(5+i,6,6+i),light,9,6)


def hand(s,side,x,y,z):
    section(side+' gripping hand')
    def p(a,b,c):return (s*(x+a),y+b,z+c)
    skincol='829538'
    shape([(z-57,12,20,s*(x+6),y),(z-42,18,26,s*(x+5),y),(z-23,19,24,s*(x+3),y),
           (z-6,16,19,s*x,y),(z+13,16,17,s*x,y)],skincol,18)
    for j in range(3):
        b=(j-1)*15
        h=[-90,-98,-85][j]
        tip=p(4,b*1.22,h)
        pipe([p(7,b,-40),p(12,b*1.12,-61),p(9,b*1.23,h+9),tip],[9.1,8,7.2,6],skincol,10,3)
        sph(tip,(7,7,8),'a3a748',10,7)
        sph(p(20,b,-37),(3,6,7),'a3aa43',8,5)
    pipe([p(-5,-12,-23),p(-13,-23,-39),p(-20,-29,-55),p(-17,-31,-65)],
         [12,11,9,7],skincol,10,3)
    sph(p(-17,-31,-65),8,'a3a748',10,7)
