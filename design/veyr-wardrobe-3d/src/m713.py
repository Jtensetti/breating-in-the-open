"""713 · In the First Snowdrift. Foxfolk child in wool and waxed winter canvas."""
from form import *
from mathutils import Euler, Matrix

U = 1.18/910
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

def build():
    rng=random.Random(713)
    russet='c65b21'; fire='db752a'; amber='c75a1d'; copper='a5461c'
    cream='ffe7c0'; snow='fff3da'; honey='e1b580'; wheat='dfa86a'
    cocoa='502c21'; dark='362326'; soot='291a1a'; brown='75402b'; pink='b3755e'
    blue='537da0'; denim='476d8f'; dusk='34506e'; navy='2c3047'; sky='7799b5'; lace='cda473'
    saffron='e2940f'; sun='f3a927'; ochre='b66a1e'; lining='bf721e'
    vermilion='aa3c29'; scarlet='cf4830'; burgundy='802523'
    leather='554039'; sole='302523'; welt='977049'; hide='724930'; felt='8f633f'
    steel=mat('Aged bronze','927557',.53,.39)
    brass=mat('Mellow brass','cc8f3e',.64,.35)
    gilt=mat('Light brass','efd095',.6,.33)
    glass=mat('Glass pupil','271619',.05,.18)
    def tuft(a,b,w,c,normal=(0,-1,0),th=.57):
        a,b=Vector(a),Vector(b)
        u=(b-a).normalized().cross(Vector(normal)).normalized()
        v=u.cross((b-a).normalized())
        rings=[]
        for t,k in [(0,.25),(.3,1),(.62,.68),(1,.022)]:
            p=a.lerp(b,t)+v*w*.36*sin(pi*t)
            rings.append([p+w*k*(u*sin(i*tau/5)+v*cos(i*tau/5)*th) for i in range(5)])
        skin(rings,c,5)
    section('Cub head and neck')
    shape([(660,37,35),(701,36,35),(719,34,35),(746,42,38)],cream,24,wr=.03,f=12)
    head=[(714,14,17,0,-13),(720,35,36,0,-8),(730,53,47,0,-6),(739,65,56,0,-3),
          (751,73,61,0,0),(764,72,65,0,1),(777,68,66,0,2),(791,62,64,0,3),
          (804,56,58,0,4),(818,45,50,0,3),(829,31,34,0,1),(835,12,16,0,1),(836,4,5,0,1)]
    shape(head,lambda j,i: cream if j<3 and cos((i+.5)*tau/40)>-.18 else amber if j<6 else russet,40,wr=.013,f=11)
    for j in (3,4,5,6,7,8,9,10):
        z,w,d,x,y=head[j]
        for i in range(19):
            a=.68+4.94*(i+rng.random()*.62)/19
            if j<5 and cos(a)>.28: continue
            n=Vector((sin(a),-cos(a),0))
            p=Vector(((w-4)*sin(a),y-(d-5)*cos(a),z+2*rng.random()))
            c=rng.choice([amber,fire,russet,'df7026'])
            end=p+n*rng.uniform(9,17)+Vector((0,5,rng.uniform(-6,5)+(j-6)*3.1))
            tuft(p,end,rng.uniform(5,9),c,(n.x,n.y,.62),.65)
    # Continuous convex snout and a separate chin below the smile.
    snout=[(-28,40,31,755),(-50,33,26,754),(-65,27,22,753),(-83,23,17,751),(-101,18,14,751),(-108,12,10,750),(-111,3,5,750)]
    skin([[(w*sin(a*tau/32),y,z+h*cos(a*tau/32)) for a in range(32)] for y,w,h,z in snout],
         lambda j,i: (amber if j<3 else 'e99851') if min(i,31-i)<max(2,7-j) else snow,32)
    sph((0,-69,733),(29,36,12),cream,20,11)
    sph((0,-87,734),(21,20,9),snow,15,9)
    for s in (-1,1):
        sph((s*13,-87,748),(15,23,11),snow,20,12,(0,-.17*s,s*.35))
        sph((s*34,-51,742),(31,17,17),cream,20,11,(0,-.17*s,s*.36))
        for j in range(3):
            for i in range(8):
                t=i/7
                p=(s*(20+26*t),-65+19*t,733+8*j+rng.uniform(-3,4))
                q=(s*(43+33*t+5*j),-56+38*t,724+12*j+6*t+rng.uniform(-4,5))
                tuft(p,q,rng.uniform(5.1,7.5),rng.choice([honey,cream,snow]) if j<2 else rng.choice([fire,amber,'df843d']),normal=(s*.33,-1,0))
        pipe([(0,-111,745),(s*9,-111,739),(s*22,-101,741),(s*29,-84,747),(s*34,-69,752)],[1.3,1.45,1.15,1.25,.25],cocoa,7,4)
        for i in range(3):
            p=(s*(14+3*i),-107+4*i,749+i%2*3)
            sph(p,1.13,brown,8,4)
            pipe([p,(s*(31+i*2),-110+i*3,749+3*i),(s*(47+5*i),-116+4*i,741+6*i)],[.53,.43,.09],honey,5,3)
    shape([(745,2,2,0,-109),(748,6,4,0,-110),(753,10,6,0,-109),(757,10,5,0,-108),(760,6,3,0,-107),(761,1,1,0,-106)],
          mat('Soft black nose','39242a',.02,.29),20,.83)
    for s in (-1,1):
        sph((s*5,-114,753),(2.8,1.45,1.9),'180f12',10,6,(0,s*.44,0))
    pipe([(0,-111,750),(0,-110,744)],1.2,cocoa)
    section('Amber eyes')
    for s in (-1,1):
        def eye(x,d,z): return Vector((s*(27+.89*x+.44*d),-57+.44*x-.89*d,778+z+.102*x))
        for x,d,z,r,c in [(0,-1,0,(19,9,14),copper),(0,2,0,(15,8,11.8),cocoa),
            (0,5,0,(13,7,8.5),honey),(-2.2,8,.35,(10.6,5,10.75),soot),(-2.2,10,.5,(9,4.2,9.45),'dd8226'),
            (-2.9,12,1.3,(6.4,3.8,7.1),glass)]:
            sph(eye(x,d,z),r,c,18,10,(0,-s*.12,s*.45))
        sph(eye(-3*s-3,15.2,4.9),2.1,snow,10,6)
        sph(eye(1,15,1),.79,cream,8,5)
        pipe([eye(*v) for v in [(-15,5,-4),(-10,9,5),(0,10,9),(10,8,6),(15,3,2),(20,-1,3)]],[.5,2,2.4,2.1,1,.1],soot,7,3)
        pipe([eye(*v) for v in [(-14,5,-3),(-7,8,-8),(1,9,-9),(10,6,-6),(14,3,-2)]],[.6,1.3,1.2,1.1,.4],copper,7,3)
        pipe([eye(*v) for v in [(-17,2,7),(-8,4,18),(1,2,20),(11,0,16),(22,-3,10)]],[.5,4,5,4,.2],fire,8,3)
        pipe([eye(*v) for v in [(-10,5,16),(0,5,20),(10,2,17)]],[.2,2.7,.2],cream,7,4)
        for i in range(7):
            tuft(eye(7+1.6*i,-1,17-1.6*i),eye(20+i*2,-5,18-2*i),3.7,fire if i%2 else amber,(s*.5,-1,0))
    section('Crown and ear tufts')
    for i in range(-9,10):
        x=i*3.4
        tuft((x,-39+abs(x)*.25,806),(x*1.3+rng.uniform(-6,6),-10,839+rng.uniform(-6,7)-abs(x)*.18),5.5,rng.choice([amber,fire,russet]))
    ears=[(780,16,10,51,5),(798,30,17,55,5),(818,35,19,58,5),(837,34,19,63,4),(858,29,16,68,4),
          (874,22,13,74,3),(891,14,9,79,2),(903,7,5,83,2),(910,1,1,84,2)]
    for s in (-1,1):
        def ear(t,j,h=0):
            z,w,d,x,y=ears[j]
            return Vector((s*(x+w*t),y-d*sqrt(max(0,1-t*t))+t*min(w*.53,13)-h,z))
        skin([[(s*(x+w*sin(a*tau/24)),y-d*cos(a*tau/24)+min(w*.53,13)*sin(a*tau/24),z) for a in range(24)] for z,w,d,x,y in ears],
             lambda j,i: [russet,russet,copper,brown,cocoa,dark,soot,soot][j],24)
        fl=[(1,.31),(2,.72),(3,.80),(4,.83),(5,.76),(6,.68),(7,.48),(8,.03)]
        rows=[]
        for j,f in fl:
            row=[ear((i/8-1)*f,j,1.6) for i in range(17)]
            rows.append(row+[v+Vector((0,3,0)) for v in reversed(row)])
        skin(rows,lambda j,i: pink if j<4 else brown,34)
        for k in (-1,1):
            pipe([ear(k*f,j,3) for j,f in fl],[2,4,4,4,3.7,2.7,2,1],wheat,7,3)
            pipe([ear(k*f*1.14,j,1.5) for j,f in fl],[2,4,4,4,3.7,2.7,2,1],brown,7,3)
        for j in range(1,6):
            for t in [-.69,-.39,-.18]:
                tuft(ear(t,j,4),ear(t+.27,j+2,5),rng.uniform(3.2,5.3),rng.choice([cream,snow,honey]),(.2*s,-1,0))
            for i in range(7):
                a=tau*(.29+.42*i/6)
                z,w,d,x,y=ears[j]
                q=(s*(x+w*sin(a)),y-d*cos(a)+min(w*.53,13)*sin(a),z)
                z,w,d,x,y=ears[j+2]
                tuft(q,(s*(x+(w+2)*sin(a)),y-(d+3)*cos(a)+min(w*.53,13)*sin(a),z),6,cocoa if j>=3 else copper,(s*sin(a),-cos(a),0))
    def cloth(rows,c,n=36,seed=1):
        def fn(j,a,q=0):
            z,w,d,x,y,u=rows[j]
            phase=7*a+j*1.15+seed
            b=1+u*(sin(phase)+.47*sin(3*a-j*1.36)+.18*sin(2*phase))
            z+=min(w,d)*u*(1.9*sin(a*2+j*1.42)+1.4*cos(a*3-j*.9))
            return Vector((x+(w*b+q)*sin(a),y-(d*b+q)*cos(a),z))
        skin([[fn(j,tau*i/n) for i in range(n)] for j in range(len(rows))],c,n)
        return fn
    section('White-tipped brush')
    tail=[(144,1,1,0,131),(171,14,15,0,130),(208,31,34,0,132),(251,45,46,0,134),
        (279,49,47,0,133),(314,51,48,0,129),(340,48,46,0,122),(377,40,41,0,112),
        (414,29,30,0,103),(443,23,24,0,85),(471,21,20,0,54)]
    def brush(z,a,b=0):
        i=max(i for i,row in enumerate(tail[:-1]) if row[0]<=z)
        t=(z-tail[i][0])/(tail[i+1][0]-tail[i][0])
        x,y,c,d=[v+t*(w-v) for v,w in zip(tail[i][1:],tail[i+1][1:])]
        return Vector((c+(x+b)*sin(a),d-(y+b)*cos(a),z))
    skin([[brush(z,j*tau/32,1.8*cos(.02*z+3.1*j)) for j in range(32)] for z,*_ in tail],lambda j,i: cream if j<4 else amber,32)
    for k,z in enumerate([453,422,390,359,330,301,275,250,222,193]):
        for i in range(19):
            a=tau*(i+rng.random()*.42)/19
            w=rng.uniform(8,12) if z>210 else rng.uniform(5,8)
            h=max(144,z-rng.uniform(44,79))
            if k==5: h+=17
            c=rng.choice([cream,snow,'f4cf9a']) if k>=6 else rng.choice([fire,amber,russet,'df7026'])
            tuft(brush(z,a,-4),brush(h,a+rng.uniform(-.22,.22),4),w,c,(sin(a),-cos(a),.2),.59)
    section('Snow overalls')
    body=cloth([(403,37,48,0,3,.023),(422,66,61,0,4,.023),(452,83,73,0,1,.028),
          (472,86,74,0,1,.031),(502,78,67,0,1,.038),(524,70,62,0,0,.03),
          (540,69,62,0,0,.021),(553,74,65,0,0,.034),(575,78,69,0,-1,.033),
          (602,78,69,0,-1,.024),(627,82,65,0,0,.024),(653,84,58,0,0,.027),
          (677,69,48,0,0,.022),(693,48,40,0,0,.018)],blue,36)
    shape([(524,70,62),(526,74,65),(540,74,66),(544,70,63)],denim,28)
    for z in [526,542]: circle((0,0,z),74,65,1.3,dusk)
    band([body(j,0,3) for j in range(1,13)],21,5,blue,dusk,lace)
    def stud(p,r,c=brass,e=None):
        pin(p,r*1.25,leather,e)
        pin(at(p,e,(0,-r*.36,0)),r,c,e)
        pin(at(p,e,(0,-r*.73,0)),r*.39,steel,e)
    for j in (7,9,10): stud(body(j,0,8),4.8)
    section('Suspenders')
    for s in (-1,1):
        ps=[(s*29,-68,542),(s*34,-70,566),(s*37,-66,603),(s*43,-59,630),(s*51,-47,651),(s*57,-26,670),
            (s*54,0,677),(s*53,28,668),(s*45,51,644)]
        band(ps,16,6,leather,hide,welt)
        buckle((s*38,-72,604),20,12,2,brass,(0,s*.14,s*.2),False)
        buckle((s*34,-75,559),20,12,2,gilt,(0,s*.14,s*.2),False)
        blk((s*30,-72,542),(15,6,24),brass,3,(0,s*.15,0))
        stud((s*29,-77,538),3.7)
    for s in (-1,1):
        side='Right' if s<0 else 'Left'
        def suit(rows): return cloth([(z,w,d,x*s,y,u) for z,w,d,x,y,u in rows],blue,32,s*.76)
        section(side+' leg and cargo pocket')
        leg=suit([(118,26,29,55,0,.019),(141,27,30,55,0,.021),(154,30,34,56,0,.04),
          (165,42,45,56,0,.064),(177,48,49,56,0,.075),(189,45,48,55,0,.078),
          (204,51,54,55,-1,.077),(223,45,53,55,-1,.053),(243,43,51,55,-3,.039),
          (265,47,53,55,-3,.04),(285,48,54,54,-2,.039),(310,47,52,52,0,.035),
          (335,47,54,52,0,.033),(361,49,57,51,1,.031),(394,49,62,48,2,.032),
          (420,46,61,46,2,.032),(446,47,60,44,1,.037),(480,36,49,43,0,.032)])
        pipe([leg(j,1.42*s,1.1) for j in range(3,17)],1.55,denim,6,2)
        stitch([leg(j,1.38*s,1.2) for j in range(3,17)],lace,.65)
        shape([(144,27,31,s*55,0),(152,32,35,s*55,0),(161,36,38,s*55,0)],denim,28,wr=.044,f=13)
        p=(s*75,-42,372); e=(0,s*.04,s*.72)
        pot=[(-35,40),(35,40),(34,-30),(4,-45),(-30,-36)]
        faceplate(p,pot,23,blue,e,dusk,2.1)
        stitch([at(p,e,(x*.91,-12,z*.91)) for x,z in pot+[pot[0]]],lace,.76,9)
        flap=[(-35,15),(35,14),(33,-7),(4,-16),(-34,-8)]
        t=at(p,e,(0,-14,32))
        faceplate(t,flap,10,denim,e,dusk)
        stitch([at(t,e,(x*.94,-6,z*.91)) for x,z in flap],lace,.77)
        stud(at(t,e,(2,-6,-6)),3.1,steel,e)
        section(side+' stitched knee')
        p=(s*55,-49,267); e=(0,-s*.035,s*.05)
        blk(p,(70,17,81),dusk,8,e)
        blk(at(p,e,(0,-4,0)),(65,19,77),navy,8,e)
        pts=[(-25,35),(24,35),(29,30),(29,-29),(24,-34),(-24,-34),(-29,-29),(-29,30),(-25,35)]
        stitch([at(p,e,(x,-13.7,z)) for x,z in pts],wheat,1.08,9)
        section(side+' cuffed sleeve')
        sleeve=suit([(432,19,23,124,-26,.024),(449,21,25,124,-25,.035),(459,32,37,124,-21,.056),
          (468,35,38,124,-17,.08),(482,33,37,123,-12,.075),(493,28,34,121,-10,.061),
          (509,33,39,117,-7,.062),(524,30,38,112,-3,.049),(542,35,41,105,1,.051),
          (568,36,41,98,1,.031),(611,36,43,84,1,.026),(638,35,38,73,0,.021),(653,26,30,69,0,.024)])
        pipe([sleeve(j,1.48*s,1) for j in range(3,12)],1.35,denim,6)
        for k in (0,1):
            z=428 if not k else 662
            if k and s<0: continue
            p=(0,0,687) if k else (125*s,-26,z+11)
            d,w,h=(48,52,21) if k else (23,22,12)
            e=(0,0,0) if k else (-.17,-s*.14,0)
            shape([(-h,w-2,d-2),(-h+3,w,d),(h-3,w,d),(h,w-2,d-2)],denim,36,p=p,e=e)
            for i in range(24):
                a=tau*i/24
                pipe([at(p,e,((w+1)*sin(a),-(d+1)*cos(a),v)) for v in [-h,0,h]], [1.4,2.95 if k else 2.2,1.5],sky if i%3==0 else blue,6)
            for v in (-h,h): circle(at(p,e,(0,0,v)),w,d,1.6,dusk,e)
        section(side+' paw')
        shape([(387,10,13,s*131,-29),(399,17,19,s*131,-30),(414,16,18,s*129,-30),(438,12,15,s*126,-27)],cocoa,18)
        for j in range(4):
            x=s*(127+8*sin(j*.91)); y=-42+j*9; z=[365,359,363,371][j]
            pts=[(x,y,402),(x+s*3,y,389),(x+s*2,y-2,z+9),(x-s*4,y-4,z+3)]
            pipe(pts,[6.8,6,5.1,4.1],cocoa,9,3)
            pipe([pts[-1],(x-s*7,y-5,z),(x-s*10,y-5,z-2)],[3.6,2.6,.45],soot,7,3)
        pipe([(s*124,-34,414),(s*118,-44,402),(s*116,-46,389),(s*117,-45,383)],[10,8,6,4.4],cocoa,9,3)
        for i in range(9):
            a=tau*i/9
            tuft((s*128+11*sin(a),-31-13*cos(a),428),(s*131+18*sin(a),-29-20*cos(a),401+rng.random()*5),5,brown if i%3==0 else cocoa,(sin(a),-cos(a),0))
        section(side+' snow boot')
        p=(s*55,0,0); e=(0,0,s*.14)
        def foot(x,y,z): return at(p,e,(x,y,z))
        def mk(rows,c,q=.8): shape(rows,c,24,q,p=p,e=e)
        mk([(4,35,72,0,-34),(9,36,73,0,-34),(16,36,73,0,-34)],sole,.6)
        for j in range(13):
            y=-96+j*11
            blk(foot(0,y,4),(60 if j<7 else 54,7,8),sole,1.2,e)
        mk([(12,36,73,0,-34),(16,37,74,0,-34),(20,36,73,0,-34)],welt,.6)
        mk([(19,34,72,0,-34),(28,34,71,0,-34),(39,32,63,0,-27),(45,30,51,0,-17),
            (53,26,38,0,-6),(65,26,33,0,-4),(80,28,34,0,-2),(109,32,35),
            (129,34,37),(145,34,37),(150,32,35)],leather)
        mk([(138,35,38),(141,36,39),(149,36,39),(151,34,37)],welt)
        for z in (140,150): circle(foot(0,0,z),35,38,1.4,hide,e)
        mk([(106,34,38),(121,35,39)],hide)
        for z in (106,121): circle(foot(0,0,z),34,38,1.7,leather,e)
        u=rot(e)@rot((0,0,s*1.35))
        buckle(foot(s*34,-9,115),18,18,2.1,brass,u)
        pin(foot(s*34,10,115),3.7,steel,u)
        for k in (-1,1):
            ps=[foot(k*x,y,z) for x,y,z in [(28,25,20),(29,18,37),(27,9,47),(27,-6,57),(29,-21,48),(30,-32,23)]]
            pipe(ps,1.7,welt,6,3)
            stitch(ps,lace,.7)
        pipe([foot(x,y,z) for x,y,z in [(0,36,21),(0,33,60),(0,32,81),(0,35,103),(0,37,138)]],1.6,welt,6,2)
        section(side+' patterned mitten')
        # The diamond bands alternate two yarn colours on a single volume.
        cord=[(s*40,-84,679),(s*51,-107,654),(s*61,-112,612),(s*67,-99,568),(s*71,-82,515)]
        pipe(cord,4.2,vermilion,8,3)
        for i in range(len(cord)-1):
            a,b=Vector(cord[i]),Vector(cord[i+1])
            for j in range(5): seg(a.lerp(b,(.14+j)/5)+Vector((-1.4,-3.9,0)),a.lerp(b,(.67+j)/5)+Vector((1.4,-3.9,0)),.97,.97,cream,5)
        p=(72*s,-82,480); e=(0,-s*.10,s*.14)
        rows=[(-42,4,4),(-40,9,7),(-35,14,10),(-27,18,12),(-21,19,13)]
        rows+=[(-17+j*3,19-3*(j/13)**3,13-1.6*(j/13)**3) for j in range(14)]
        rows.extend([(25,14,10),(28,14,10),(35,14,10),(39,11,8),(41,4,4)])
        def yarn(j,i):
            if j<4: return cream
            if j>=17: return vermilion if (i%3 and j<22) else cream
            k=j-4; a=abs(i%8-4); b=abs(k%8-4)
            return vermilion if a+b in (0,1,4,5,8) else cream
        shape(rows,yarn,32,wr=.022,f=13,p=p,e=e)
        for z in [24,36]: circle(at(p,e,(0,0,z)),14,10,1.9,cream,e)
        for k in range(12):
            a=tau*k/12
            pipe([at(p,e,(14*cos(a),10*sin(a),z)) for z in (26,36)],1.35,wheat if k%2 else scarlet,5)
        sph(at(p,e,(-s*17,0,-6)),(7,8,14),cream,12,8,(0,-s*.27,.02))
    section('Split yellow cape')
    # Hem points specify the changing front opening, the folds beside the
    # mittens and the high back cut around the root of the brush.
    outline=[(0,-90,654),(21,-95,648),(40,-99,634),(66,-97,609),(94,-91,586),(123,-80,565),
             (145,-61,548),(155,-42,534),(162,-22,516),(164,5,490),(170,25,460),(183,41,421),
             (184,53,404),(175,65,387),(154,80,367),(140,91,352),(145,99,344),(138,108,335),
             (111,120,340),(85,128,331),(54,136,316),(47,133,343),(42,129,367),(34,125,395),
             (26,121,420),(19,116,444),(10,111,462),(0,106,468)]
    for s in (-1,1):
        def cape(i,j,r=0):
            t=j/14; f=i/27
            a=pi*(1-(1-f)**1.5)
            x,y,z=outline[i]
            w=sin(a)*86; d=-cos(a)*74
            q=sin(pi*t)**.88
            wave=2.2*sin(a*12+.6*t)+3.6*sin(a*7-t*.85)
            x=x*t+w*(1-t)+sin(a)*(r+wave*t+q*(14+10*sin(a)))
            y=y*t+d*(1-t)-cos(a)*(r+wave*t+q*18)
            z=z*t+(678+6*sin(3*a))*(1-t)+3*sin(a*7)*q
            return Vector((s*x,y,z))
        outer=[[cape(i,j) for i in range(28)] for j in range(15)]
        rows=[row+[cape(i,j,-5) for i in reversed(range(28))] for j,row in enumerate(outer)]
        skin(rows,lambda j,i: saffron if i<27 else lining,56)
        pipe(outer[-1],3.2,ochre,8,2)
        pipe([cape(i,14,2) for i in range(28)],1.8,sun,6,2)
        stitch([cape(i,14,2).lerp(cape(i,13,2),.42) for i in range(28)],snow,1.1,12)
        for i in [9,16]:
            pipe([cape(i,j,1) for j in range(2,15)],1.32,'dd8c19',6,2)
    section('Tail vent button tab')
    faceplate((0,115,473),[(-29,-16),(29,-16),(21,15),(-21,15)],14,sun,(0,0,pi),ochre,2.1)
    stitch([(-23,124,462),(23,124,462),(17,124,484),(-17,124,484),(-23,124,462)],snow,.86)
    stud((0,126,473),8,steel,(0,0,pi))
    section('Pointed hood')
    # A deep pouch resting behind the nape, the point folds down under its own weight.
    hood=[(550,4,4,0,144),(562,11,9,0,145),(592,31,17,0,143),(622,56,30,0,134),
          (648,80,43,0,117),(669,96,59,0,92),(686,96,69,0,81),(702,87,68,0,78),
          (711,79,59,0,80),(711,71,51,0,80),(690,68,46,0,82),(671,54,30,0,88)]
    shape(hood,lambda j,i: saffron if j<8 else ochre,36,.87,.027,6)
    ps=[(0,y+d+1,z) for z,w,d,x,y in hood[:9]]
    pipe(ps,2.2,ochre,7,3)
    stitch([Vector(p)+Vector((-3,2,0)) for p in ps],snow,.9)
    circle((0,80,709),79,58,4,sun,None,40)
    stitch([(83*sin(a*tau/44),80-63*cos(a*tau/44),704+1.4*sin(5*a*tau/44)) for a in range(45)],snow,1.2,10)
    for s in (-1,1):
        ps=[(0,-84,671),(s*27,-81,679),(s*55,-69,685),(s*79,-43,691),(s*87,-6,688),
            (s*86,31,689),(s*84,62,685),(s*82,98,675),(s*69,122,660)]
        pipe(ps,[12,12,13,14,14,15,16,16,11],sun,12,3)
        pipe([Vector(v)+Vector((3*s,-3,10)) for v in ps],2.7,saffron,6,3)
        stitch([Vector(v)+Vector((4*s,-5,12)) for v in ps],cream,1,11)
        pipe([(s*12,-80,674),(s*46,-63,690),(s*74,-26,704),(s*75,12,703),(s*71,48,704),(s*68,80,706)],[6,9,9,9,10,10],saffron,9,3)
    section('Round cape clasp')
    for y,r,h,c in [(-94,17,9,leather),(-99,15,7,brass),(-104,11,4,steel),(-107,8,4,welt)]:
        disc((0,y,668),r,r,h,c)
    surround((0,-107,668),11.5,11.5,1.5,gilt)
    stud((0,-110,668),3,gilt)
