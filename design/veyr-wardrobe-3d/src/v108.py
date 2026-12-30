"""V108 · The Cold Store by the Harbour. Coordinates use the height of the painted plate."""
from form import *
from mathutils import Euler, Matrix

U = 2.12/906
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
        nn=max(1,round((b-a).length/steps))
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
    rng=random.Random(108)
    fur='6e4027'; amber='935731'; cinnamon='a56739'; shade='4b291f'; brown='582f20'
    wheat='cf9b64'; sand='e7bb84'; gold='d7ab72'; nose='2c2121'; lip='341d19'
    cap='29304a'; stitchblue='3e4969'
    sage='939f81'; light='a8b699'; deep='737f67'; moss='606349'; leaf='797c5b'
    pipegreen='c6b388'; seam='776346'; flax='d7bc87'
    leather='554539'; dark='322b2a'; hide='69533d'; coffee='43332d'
    belt='51463a'; trim='876445'
    rubber='332c2e'; rim='4d4140'
    orange='ce641f'; peel='eb8230'; rust='8e401f'
    steel=mat('Pewter','b4a896',.71,.32)
    rimsteel=mat('Silver trim','e7d8bd',.65,.29)
    tin=mat('Dark tin','78716a',.61,.39)
    brass=mat('Dull brass','c89655',.55,.38)
    graphite=mat('Graphite shell','443e3d',.25,.48)
    eye=mat('Brown glass','261513',.08,.14)
    claw=mat('Horn','2f201e',.05,.32)
    def lock(p,axis,width,length,c,depth=.68,normal=None):
        d=Vector(axis).normalized()
        u=d.cross(Vector(normal) if normal else Vector((p[0],p[1],0)).normalized()).normalized()
        v=d.cross(u)
        p=Vector(p)
        rows=[]
        for t,k,q in [(0,.25,0),(.28,1,-.28),(.65,.72,-.34),(1,.05,-.86)]:
            a=p+t*length*d+width*q*v
            rows.append([a+width*k*(cos(j*tau/6)*u+sin(j*tau/6)*depth*v) for j in range(6)])
        skin(rows,c,6)
    section('Bear head and ruff')
    shape([(721,68,72,0,3),(748,77,74,0,0),(779,74,72,0,-1),(791,77,77,0,-2),
           (804,77,78,0,-2),(822,72,75,0,-4),(839,65,68,0,-7),(856,59,61,0,-5),
           (867,54,55,0,-2),(878,45,46,0,0),(886,28,30),(889,8,11)],fur,40,wr=.022,f=13)
    for z,rx,ry,count,l in [(790,73,71,39,33),(807,74,74,42,37),(821,71,73,37,35),(834,65,69,34,32),(846,58,64,33,24),(859,56,58,32,28)]:
        for i in range(count):
            a=tau*(i+rng.random()*.54)/count+.03*z
            x=rx*sin(a); y=-ry*cos(a)-4
            if y<-33 and abs(x)<(31 if z<838 else 35): continue
            c=rng.choice([brown,fur,'7b4828','845030',amber if z>813 else fur])
            w=rng.uniform(5.4,8.8)
            lock((x,y,z+rng.uniform(-2,3)),(.21*sin(a)+rng.uniform(.08,.38)*copysign(1,x),.33-.22*cos(a),-1),w,l*rng.uniform(.8,1.3),c)
    for i in range(30):
        x=rng.uniform(-28,28); y=-76-6*cos(x*.055); z=rng.uniform(786,804)
        lock((x,y,z),(x*.018,-.22,-1),rng.uniform(4.5,8),rng.uniform(17,29),rng.choice([brown,shade,fur,amber]))
    section('Muzzle and nose')
    # Elliptical sections running along the snout, with narrower bridge and jowls.
    def snout(rows,c,n=28):
        skin([[Vector((sin(a*tau/n)*w,y,z-d*cos(a*tau/n))) for a in range(n)] for y,z,w,d in rows],c,n)
    snout([(-50,818,35,31),(-70,820,34,28),(-88,816,31,24),(-107,816,25,19),(-117,814,17,14),(-120,815,7,9)],wheat)
    snout([(-48,832,32,38),(-65,836,28,29),(-87,831,25,24),(-104,830,24,20),(-119,830,21,15),(-126,831,14,9),(-129,832,6,6)],gold)
    for s in (-1,1):
        sph((s*11,-111,818),(14,16,11),sand,18,10,(0,.12*s,0))
        pipe([(0,-126,813),(s*9,-126,809),(s*19,-119,808),(s*26,-108,812),(s*31,-91,817)],[1.6,1.9,1.7,1.4,.4],lip,7,3)
        for k in range(6):
            x=s*(9+k%3*3.1); z=822-4*(k//3)-k%3*.65
            sph((x,-126.5+(k%3)*.65,z),.87,amber,7,4)
        for k in range(12):
            q=rng.uniform(0,1)
            lock((s*(22+q*7),-108+q*28,814+rng.random()*14),(s*.45,.68,-.65),3,13,rng.choice([wheat,gold,'bd8a55']))
    shape([(819,3,4,0,-126),(824,10,7,0,-127),(833,16,10,0,-127),(840,15,9,0,-126),
           (843,11,7,0,-125),(844,6,5,0,-124)],mat('Satin nose','392929',0,.32),22,.86)
    for s in (-1,1):
        sph((s*8,-135,833),(4.5,2.4,5.1),'1a1011',14,8,(.1,s*.57,0))
        pipe([(s*3,-135,842),(s*9,-135,840),(s*14,-132,838)],[.4,1.1,.2],'694c41',6,3)
    pipe([(0,-131,828),(0,-129,820),(0,-126,812)],1.2,lip,6)
    section('Eyes and brows')
    for s in [-1,1]:
        p=(s*24,-65,851); e=(0,0,s*.35)
        def face(x,y,z): return at(p,e,(s*x,y,z))
        sph(face(1,1,-.5),(19,10,15),brown,19,12,e)
        sph(face(.5,-3,1),(12,9.5,9),shade,18,10,e)
        sph(face(0,-6,0),(8.2,7.3,7.9),eye,18,11,e)
        sph(face(-1,-11,0),(5,3.8,5.7),mat('Umber iris','864728',0,.2),15,9,e)
        sph(face(-2,-13,0),(3.8,2.3,4.7),'1c1010',13,9,e)
        sph(face(-3,-15,2.5),1.25,'ffeacf',9,6)
        pipe([face(*v) for v in [(-11,-9,-1),(-7,-12,4),(-1,-11,7),(7,-11,5),(12,-9,0),(17,-7,0)]],[.5,1.7,2.4,2.4,1,.2],shade,7,3)
        pipe([face(*v) for v in [(-11,-9,-1),(-5,-11,-5),(2,-11,-6),(8,-10,-4),(12,-8,-1)]],[.4,1.5,2,1.7,.3],cinnamon,7,3)
        pipe([face(*v) for v in [(-14,-4,4),(-8,-5,10),(0,-4,13),(11,-3,10),(21,0,5),(27,6,1)]],[1,4,5,6,4,.2],amber,8,3)
        for j in range(9):
            lock(face(3+j*1.35,-6-j*.2,-10+j*2),(s,.75,-.55),2.5,14,rng.choice([fur,amber,cinnamon]),normal=(s*.45,-1,.1))
    section('Rounded ears')
    for s in [-1,1]:
        p=(s*53,-14,878); e=(0,s*.23,s*.46)
        def ear(x,y,z): return at(p,e,(x,y,z))
        sph(p,(20,15,22),fur,18,11,e)
        sph(ear(0,-10,0),(15,6,17),shade,14,9,e)
        sph(ear(0,-15,0),(9,2,12),'7d4934',14,9,e)
        surround(ear(0,-8,0),15,17,4,amber,e)
        for j in range(24):
            a=tau*j/24
            lock(ear(14*sin(a),-8,16*cos(a)),rot(e)@Vector((sin(a),.34,cos(a))),3.4,rng.uniform(6,10),rng.choice([fur,amber,'7c4629',cinnamon]),normal=(.1,-1,.1))
    section('Ribbed watch cap')
    p=(0,2,859); e=(-.34,0,0)
    knit=[(-8,60,62),(4,63,64),(15,58,59),(26,48,50),(35,34,37),(40,18,21),(42,6,7),(42,1,1)]
    shape(knit,cap,72,wr=.013,f=24,p=p,e=e)
    for j in range(36):
        a=tau*j/36
        pipe([at(p,e,((w-.5)*sin(a),-(d-.5)*cos(a),z)) for z,w,d in knit[1:-1]],[2.5,2.7,2.4,1.95,1.5,.4],stitchblue if j%2 else '333b5a',6,2)
    shape([(-11,60,60),(-9,65,66),(-5,66,67),(8,66,66),(12,64,64),(14,60,61)],'222943',60,p=p,e=e)
    for j in range(63):
        a=tau*j/63
        pipe([at(p,e,(w*sin(a),-w*cos(a),z)) for z,w in [(-10,62),(-7,66),(1,67),(9,66),(13,62)]],[1,2.6,2.9,2.6,1],stitchblue if j%3==0 else '303858',6,2)
    sph(at(p,e,(0,0,41)),(7,7,4),cap,12,7,e)
    section('Pressure seal')
    c0=(0,0,763); tilt=rot((.34,0,0))
    def collar(a,r,h): return at(c0,tilt,(r*sin(a),-r*cos(a),h))
    profile=[(77,-16),(80,-20),(99,-20),(103,-17),(103,9),(100,14),(92,14),(91,9),(84,9),(81,12),(78,11)]
    skin([[collar(tau*j/64,r,h) for j in range(64)] for r,h in profile],lambda j,i: [rubber,leather,rimsteel,steel,rimsteel,tin,steel,graphite,tin,leather,rubber][j],64,False,True)
    for r,h,c in [(101,11,rimsteel),(103,-16,tin),(89,10,rimsteel),(79,8,leather)]:
        circle(at(c0,tilt,(0,0,h)),r,r,1.9,c,tilt,48)
    for j in range(8):
        a=j*tau/8; e=tilt@rot((0,0,a)); p=collar(a,105,-2)
        def gasket(x,y,z): return at(p,e,(x,y,z))
        w=51 if j%4==0 else 22
        blk(p,(w+5,16,39),leather,4,e)
        blk(gasket(0,-4,0),(w,18,36),steel,4,e)
        blk(gasket(0,-13,1),(w-9,6,23),tin,2,e)
        buckle(gasket(0,-16,1),w-10,23,2,rimsteel,e,False)
        if j%4==0:
            blk(gasket(0,-17,1),(w-22,5,14),steel,2,e)
            for x in (-19,19):
                for z in (-12,12): pin(gasket(x,-14,z),2,brass,e)
        else:
            blk(gasket(0,-17,2),(9,4,15),steel,2,e)
        for a1 in [a+.24,a+.51]:
            pin(collar(a1,103,2),2.6,brass,tilt@rot((0,0,a1)))
    # Offset cross sections create the diagonal buckling of the cold-weather shell.
    def quilt(rows,n=36,seed=1.2,f=7,c=sage):
        def q(i,j):
            x,y,z,rx,ry,w=rows[j]
            w*=1.17
            a=tau*i/n; u=a*f+seed+j*.98
            b=1+w*(.92*sin(u)+.45*sin(4*a-j*1.14)+.23*sin(2*u+j))
            z+=w*min(rx,ry)*(1.36*sin(3*a+j*1.51)+1.4*sin(2*a-j*.53)+.6*sin(a+j*.55))
            v=Vector((x+rx*sin(a)*b,y-ry*cos(a)*b,z))
            if rows[0][2]==514 and z>708:
                ceiling=740+.35*v.y
                if z>ceiling-18: v.z=ceiling-18*exp(-(z-ceiling+18)/18)
            if rows[0][2]==585:
                bottom=609+.31*(abs(v.x)-157)
                if z<bottom+20: v.z=bottom+20*exp((z-bottom-20)/20)
            if rows[0][2]==462:
                ceiling=542+.29*(abs(v.x)-183)-.08*(v.y+5)
                if z>ceiling-15: v.z=ceiling-15*exp(-(z-ceiling+15)/15)
            return v
        skin([[q(i,j) for i in range(n)] for j in range(len(rows))],c,n)
        return q
    def stud(p,e=None,r=8):
        disc(p,r,r,4,leather,e,14)
        disc(at(p,e,(0,-3,0)),r*.86,r*.79,3,tin,e,14)
        pin(at(p,e,(0,-4,0)),r*.58,rimsteel,e)
    def patch(p,e,w,h,c,edge=pipegreen,d=10):
        pts=[(-w*.5,h*.47),(w*.48,h*.5),(w*.5,-h*.35),(w*.36,-h*.49),(-w*.4,-h*.48),(-w*.51,-h*.31)]
        faceplate(p,pts,d,c,e,edge)
        for s in (-1,1):
            stitch([at(p,e,(s*w*.43,-d*.5-1,z*h)) for z in (.41,-.29)],seam,.73,10)
    section('Insulated jacket')
    coat=quilt([(0,2,514,98,89,.03),(0,0,545,103,92,.03),(0,-2,564,102,93,.04),
          (2,-3,575,110,102,.064),(1,-1,586,99,97,.043),(0,-6,606,106,108,.076),
          (1,-9,626,103,108,.043),(0,-8,653,115,113,.043),(0,-4,683,133,106,.038),
          (0,0,705,145,98,.044),(0,3,727,137,94,.028),(0,7,743,119,89,.032),
          (0,13,763,100,81,.025),(0,23,780,84,68,.018),(0,38,790,60,48,.008)],40)
    for k in (-3.15,5.07,20):
        ps=[coat(k,j) for j in range(1,11)]
        pipe(ps,2.4,seam,6,2)
        pipe([coat(k+.12,j) for j in range(1,11)],1.9,pipegreen,6,2)
    ps=[(12,-96,528),(23,-104,557),(26,-112,577),(34,-110,590),(37,-123,616),(45,-119,639),
        (50,-117,659),(61,-106,678),(72,-98,703),(80,-83,722)]
    band(ps,29,12,light,seam,flax)
    for k in (2,6,8): stud(Vector(ps[k])+Vector((0,-8,0)),(0,0,.25),10)
    section('Storm flap and shoulder yoke')
    # The outer storm flap follows the fall of the shoulders around the back.
    rear=[]
    for j in range(6):
        t=j/5; row=[]
        for i in range(33):
            a=2.16*(i/16-1)
            x=(91+61*t)*sin(a)
            y=(99+22*t)*cos(a)+6
            z=743+36*cos(a)-t*(38+72*max(0,cos(a)))+5*sin(a*8)*t
            row.append(Vector((x,y,z)))
        rear.append(row+[v+Vector((-v.x*.09,-v.y*.14,-9)) for v in reversed(row)])
    skin(rear,light,66)
    pipe(rear[-1][:33],3,seam,7,2)
    pipe([p+Vector((0,0,3)) for p in rear[-1][:33]],1.8,pipegreen,6,2)
    for s in (-1,1):
        a=16+4*s
        stud(rear[-1][a]+Vector((0,2,10)),(0,0,pi-.5*s),8)
        band([(s*107,-60,700),(s*114,-35,726),(s*117,0,735),(s*112,33,734),(s*108,62,727),(s*99,85,716)],40,19,moss,seam,pipegreen,(0,0,1))
        band([(s*94,-35,552),(s*109,-36,598),(s*111,-47,639),(s*121,-55,667),(s*116,-66,690),(s*102,-65,704)],
             38,13,moss,seam,pipegreen,(s*.75,-.4,0))
    section('Seat and tail')
    seat=quilt([(0,2,369,75,69,.035),(0,3,391,103,84,.05),(0,3,424,132,108,.038),
        (0,4,449,138,121,.041),(0,2,475,135,118,.05),(0,2,511,119,100,.037),
        (0,0,541,109,91,.024)],40,.25,9)
    pipe([seat(0,j) for j in range(1,7)],2.2,seam,6,2)
    pipe([seat(20,j) for j in range(1,7)],2,seam,6,2)
    sph((0,132,448),(20,21,24),fur,18,11)
    for i in range(39):
        a=tau*i/13; z=i//13
        lock((14*sin(a),135+14*cos(a),453+z*6),(.33*sin(a),.25+.3*cos(a),-.8),rng.uniform(4.5,6.6),rng.uniform(14,26),rng.choice([brown,fur,amber,'89512c']),normal=(sin(a),cos(a),.08))
    section('Two piece utility belt')
    shape([(477,109,97),(483,119,107),(505,119,109),(532,113,102),(546,111,100),(551,103,96)],belt,44)
    for z in (488,542): circle((0,0,z),116 if z==488 else 111,107 if z==488 else 101,2.5,trim,None,44)
    shape([(505,119,109),(507,123,111),(524,120,110),(527,118,107)],leather,40)
    for z in (507,523): circle((0,0,z),122,111,1.3,pipegreen,None,40)
    for s in [-1,1]:
        for t in (.62,.93,1.87,2.50):
            a=t*s; e=(.08,0,a)
            p=(122*sin(a),-109*cos(a),514)
            blk(p,(21,13,62),hide,4,e)
            blk(at(p,e,(0,-6,0)),(14,6,53),tin,2,e)
            for z in (-22,22): pin(at(p,e,(0,-10,z)),3.3,brass,e)
    for a in (0,pi):
        e=(0,0,a); p=(0,-113*cos(a),518)
        blk(p,(39,13,50),dark,5,e)
        buckle(at(p,e,(0,-7,0)),35,46,3.8,steel,e,False)
        blk(at(p,e,(0,-9,0)),(23,7,37),steel,3,e)
        blk(at(p,e,(0,-14,0)),(8,3,24),graphite,1,e)
        blk(at(p,e,(0,-16,0)),(6,5,21),rimsteel,1,e)
    section('Orange tool cases')
    def case(p,e,w,h,d):
        def pt(x,y,z): return at(p,e,(w*x,y,h*z))
        blk(p,(w,d,h),rust,10,e)
        blk(pt(0,-5,0),(w*.94,d-1,h*.91),orange,7,e)
        blk(pt(0,-6,.3),(w*1.008,d+6,h*.32),peel,6,e)
        front=-d*.5-10
        pipe([pt(-.46,front,.145),pt(.46,front,.145)],2.1,trim,6)
        for s in (-1,1):
            pipe([pt(s*.39,front+4,-.41),pt(s*.39,front+4,.13)],1.3,rust,5)
            for z in (-.31,.27):
                pin(pt(s*.409,front if z>0 else front+4,z),2.6,steel,e)
        blk(pt(0,front+1,-.07),(.2*w,7,.76*h),hide,3,e)
        blk(pt(0,front-3,.04),(.24*w,7,.55*h),dark,4,e)
        buckle(pt(0,front-8,.05),w*.2,h*.46,2.4,steel,e,False)
        blk(pt(0,front-9,.075),(.145*w,6,.29*h),steel,2,e)
    case((4,-128,492),(0,-.02,0),113,81,44)
    for s in (-1,1):
        case((s*108,-67,496),(.04,s*.09,s*1.14),55,68,35)
        case((s*87,89,502),(.08,-s*.13,s*2.35),71,68,37)
    e=(0,0,pi*.48)
    for x,r,d,c in [(124,26,26,orange),(140,22,10,steel),(146,18,5,tin),(149,15,4,steel),(152,6,4,brass)]:
        disc((x,8,498),r,r,d,c,e)
    for s in (-1,1):
        side='Right' if s<0 else 'Left'
        section(side+' upper sleeve')
        def garment(rows,seed):
            return quilt([(s*x,y,z,w,d,a) for x,y,z,w,d,a in rows],32,seed)
        sleeve=garment([(160,0,585,43,48,.036),(157,1,602,51,53,.037),(156,1,616,54,57,.048),
            (153,1,624,50,53,.064),(151,0,635,57,58,.061),(141,1,666,49,61,.05),(131,3,694,46,54,.046),
            (118,2,716,40,47,.043),(109,0,728,27,34,.025),(101,0,734,10,13,.017)],.17*s)
        pipe([sleeve(s*5,j) for j in range(1,9)],1.9,pipegreen,6,2)
        e=rot((0,0,s*1.1))@rot((-.41,0,0))
        patch((s*173,-27,663),e,64,69,moss if s<0 else light,seam,15)
        patch((s*177,-34,665),e,49,45,light,pipegreen,10)
        blk((s*181,-38,680),(47,11,14),moss,3,e)
        if s<0:
            blk((s*183,-41,665),(14,7,48),leather,3,e)
            pin((s*186,-42,671),3.7,steel,e)
        section(side+' elbow bellows')
        p=(s*170,-1,577); e=(-.115,s*-.34,0)
        shape([(-51,41,46),(-43,44,49),(39,46,52),(50,44,49)],rubber,26,p=p,e=e)
        for k in range(9):
            z=-38+k*9.5
            circle(at(p,e,(0,0,z)),45+k*.23,50+k*.25,4.4,'453b3b' if k%2 else rim,e,28)
        for z in (-44,46):
            circle(at(p,e,(0,0,z)),47,51,5,leaf,e,28)
        section(side+' gauntlet')
        forearm=garment([(189,-25,462,29,33,.033),(191,-21,473,37,42,.038),(189,-17,484,45,49,.052),
            (187,-14,493,42,50,.061),(190,-11,507,55,60,.072),(189,-9,525,53,56,.061),
            (188,-6,537,49,53,.042),(182,-5,551,50,55,.032),(180,-3,560,39,45,.025)],1.75*s)
        pipe([forearm(9*s,j) for j in range(7)],1.8,pipegreen,6,2)
        patch((s*227,-33,508),(.06,-.12,s*1.05),43,47,deep,seam,12)
        p=(s*189,-25,468); e=(0,-s*.14,0)
        shape([(-16,31,34),(-12,35,38),(11,35,38),(16,33,36)],leaf,24,p=p,e=e)
        for z in (-14,14): circle(at(p,e,(0,0,z)),33,36,2,pipegreen,e)
        e=(0,-.17*s,s*.45); p=(s*204,-58,466)
        blk(p,(35,10,25),leather,2,e)
        buckle(at(p,e,(0,-6,0)),24,26,3.2,steel,e)
        section(side+' paw')
        shape([(403,19,17,s*186,-28),(417,28,25,s*187,-30),(433,30,27,s*191,-31),
               (451,24,24,s*189,-31),(465,23,22,s*188,-26)],brown,20,wr=.03)
        for j in range(4):
            x=s*(170+j*12); y=-41-5*sin(j*.95); z=[385,379,382,392][j]
            pts=[(x,-40,423),(x+s*3,y,411),(x+s*2,y+2,z+9),(x-s*2,y+4,z+3)]
            pipe(pts,[10,9,7.5,6.6],fur,9,3)
            pipe([pts[-1],(x-s*6,y+3,z-3),(x-s*14,y+3,z-8)],[5.3,4,.45],claw,8,3)
            for i in range(3):
                lock((x+s*(i-1)*3,-47,428+i*4),(s*.15,-.32,-1),3.4,23,rng.choice([amber,fur,brown]),normal=(0,-1,.1))
        pipe([(s*176,-31,436),(s*166,-45,422),(s*163,-48,411),(s*164,-48,406)],[13,11,8,6],fur,9,3)
        pipe([(s*164,-48,407),(s*163,-48,400),(s*165,-48,395)],[5,4,.4],claw,8,2)
        for j in range(19):
            a=j*tau/19
            lock((s*190+21*sin(a),-30-21*cos(a),455),(.4*sin(a),-.4*cos(a),-1),5.5,rng.uniform(26,38),rng.choice([brown,fur,'825035']),normal=(sin(a),-cos(a),.02))
        section(side+' insulated trouser leg')
        leg=garment([(99,-1,97,46,48,.025),(100,0,122,50,55,.03),(102,2,136,68,72,.086),
            (101,0,147,74,80,.091),(99,-3,161,67,72,.056),(99,-2,179,82,84,.086),
            (101,0,194,81,76,.071),(96,0,208,75,81,.06),(95,1,222,70,72,.081),
            (91,2,233,77,74,.065),(91,-5,251,73,81,.047),(89,-7,268,77,86,.049),
            (86,-4,288,81,88,.045),(84,0,308,79,85,.067),(80,1,324,74,79,.073),
            (77,4,341,82,87,.059),(74,2,363,84,93,.055),(70,0,393,83,98,.044),
            (68,5,429,79,98,.041),(64,3,460,79,89,.03),(58,3,484,73,78,.028),
            (56,2,494,55,67,.023)],s*.53)
        ps=[leg(s*6.2,j) for j in range(11,21)]
        pipe(ps,2,seam,7,2)
        pipe([leg(s*6.34,j) for j in range(11,21)],1.5,pipegreen,6,2)
        for k in (8,13):
            pipe([leg(s*k,j) for j in range(1,11)],1.6,deep,6,2)
        # Angled cargo pocket left, zipped service panel on the right.
        e=rot((0,0,s*1.08))@rot((-.13,.12*s,0))
        patch((s*140,-44,393),e,73,115,moss,seam,20)
        patch((s*151,-51,373),e,66,79,deep,pipegreen,21)
        pt=(s*153,-59,404)
        patch(pt,e,75,32,light,pipegreen,13)
        for k in [-25,25]:
            stud(at(pt,e,(k,-8,-4)),e,4.5)
        if s<0:
            e=(0,.07,-.74)
            p=(-146,-72,348)
            patch(p,e,66,66,sage,seam,14)
            patch(at(p,e,(0,-7,24)),e,69,32,light,pipegreen,11)
            for k in (-23,23): stud(at(p,e,(k,-14,19)),e,4)
        else:
            e=(.08,-.13,1.26)
            patch((169,-28,201),e,46,51,leaf,seam,14)
            patch((174,-32,211),e,43,29,light,pipegreen,14)
        section(side+' knee shell')
        p=(s*89,-85,265); e=rot((0,0,s*.14))@rot((-.11,-s*.14,0))
        def shield(x,y,z): return at(p,e,(x,y,z))
        outline=[(-39,54),(-10,65),(30,63),(48,48),(54,17),(48,-26),(29,-46),(2,-52),(-28,-48),(-47,-31),(-54,8),(-52,37)]
        faceplate(shield(0,6,-18),[(x*1.06,z*1.09) for x,z in outline],31,leather,e,trim,2.4)
        skin([[shield(x*f,y,z*f) for x,z in outline] for f,y in [(1,11),(1.05,-10),(.99,-16),(.93,-19),(.7,-25),(.38,-27),(.1,-28)]],graphite,len(outline))
        pipe([shield(x,-16,z) for x,z in outline],2.2,trim,7,2,True)
        for x,z in [(-40,31),(33,44),(-34,-26),(36,-23)]:
            stud(shield(x,-22,z),e,5.5)
        section(side+' fitted gaiter')
        p=(s*103,0,106); e=(0,s*.12,0)
        shape([(-19,46,51),(-15,53,57),(13,55,60),(19,50,55)],deep,26,p=p,e=e)
        for z in (-15,14): circle(at(p,e,(0,0,z)),53,58,2,pipegreen,e)
        for a in (0,pi):
            u=(0,s*.12,a)
            blk(at(p,u,(0,-58,4)),(18,9,46),sage,2,u)
        e=(0,s*.14,s*.94); p=(s*147,-35,102)
        blk(p,(55,11,22),leather,3,e)
        buckle(at(p,e,(0,-7,0)),33,24,3.6,steel,e)
        section(side+' winter boot')
        p=(s*108,0,0); e=(0,0,s*.18)
        def boot(x,y,z): return at(p,e,(x,y,z))
        def mk(rows,c,q=.65): shape(rows,c,24,q,p=p,e=e)
        mk([(7,54,89,0,-28),(21,55,90,0,-28),(28,54,88,0,-28)],dark)
        for j in range(16):
            a=tau*j/16
            x=44*spow(sin(a),.62); y=-28-79*spow(cos(a),.62)
            angle=atan2(sin(a)**3,cos(a)**3*.69)
            blk(boot(x,y,8),(21,22,16),coffee,1.6,(0,0,angle+e[2]))
        for y in range(-92,54,25): blk(boot(0,y,5),(75,15,10),dark,2,e)
        mk([(25,55,89,0,-28),(29,54,90,0,-28),(32,53,88,0,-28)],hide)
        mk([(30,52,87,0,-28),(44,51,86,0,-28),(57,49,74,0,-19),(69,45,61,0,-10),
            (83,44,48,0,-1),(109,42,46,0,0)],coffee)
        mk([(31,48,37,0,-78),(46,47,37,0,-78),(56,44,35,0,-77),(62,36,27,0,-76),
            (65,20,19,0,-74)],'ab8966')
        mk([(30,38,12,0,-107),(45,38,12,0,-107),(50,33,11,0,-106),(53,18,8,0,-103)],steel)
        blk(boot(0,57,45),(66,12,28),tin,4,e)
        for k in (-1,1): pin(boot(k*26,-117,42),2.6,brass,e)
        for j in range(3):
            blk(boot(0,-81+14*j,65+8*j),(54,13,9),hide,2,(.43,0,s*.18))
            blk(boot(0,-82+14*j,68+8*j),(39,7,6),leather,2,(.43,0,s*.18))
        for t in (-1,1):
            ps=[boot(t*x,y,z) for x,y,z in [(40,-99,52),(48,-71,52),(48,-42,55),(45,-19,69),(43,-11,89)]]
            band(ps,16,6,'937259',trim,flax,(t,0,0))
