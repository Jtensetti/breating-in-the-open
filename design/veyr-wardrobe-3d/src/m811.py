"""811 · The Ice Rescuer of Hullfast. Snow bear in a load-bearing coat."""
from form import *
from mathutils import Euler, Matrix

U = 2.16/905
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
    rng=random.Random(811)
    fur,amber,cinnamon,shade,brown='f4debd','fff1d4','e7c89e','705442','d4ae83'
    wheat,sand,gold,lip='e3c392','f1debe','f2d9af','382725'
    red=mat('Weatherproof madder','9b3929',0,.76)
    brick,lining,welt,rose='863022','642522','8b3c2b','be5942'
    ochre,flax,thread='c28535','e8c28c','bd8553'
    cloth,patch,seam='575051','6b5b54','483b36'
    leather,dark,hide,coffee='554539','322b2a','69533d','43332d'
    belt,trim='453b37','956841'
    web=mat('Graphite webbing','383234',0,.79)
    rubber,rim='302c30','4d4140'
    tin=mat('Dark tin','78716a',.61,.39)
    brass=mat('Brushed brass','ca9145',.63,.32)
    glint=mat('Brass high points','e5bd75',.54,.38)
    eye=mat('Brown glass','261513',.08,.14)
    claw=mat('Horn','2f2522',.05,.32)
    def lock(p,axis,width,length,c,depth=.68,normal=None):
        d=Vector(axis).normalized()
        u=d.cross(Vector(normal) if normal else Vector((p[0],p[1],0)).normalized()).normalized()
        v=d.cross(u)
        p=Vector(p)
        rows=[]
        for t,k,q in [(0,.25,0),(.28,1,-.28),(.65,.72,-.34),(1,.05,-.86)]:
            a=p+t*length*d+width*q*v
            # Tuck the lower ruff inside the sides of the raised hood.
            if 755<p.z<845 and abs(p.x)>40 and p.y>-45 and p.y<63:
                a.x*=1-.275*min(1,max(0,(832-a.z)/44))
            rows.append([a+width*k*(cos(j*tau/6)*u+sin(j*tau/6)*depth*v) for j in range(6)])
        skin(rows,c,6)
    section('Bear head and ruff')
    shape([(721,66,72,0,3),(748,71,74,0,0),(779,69,72,0,-1),(791,67,77,0,-2),
           (804,66,78,0,-2),(822,65,75,0,-4),(839,62,68,0,-7),(856,59,61,0,-5),
           (867,54,57,0,-2),(879,45,47,0,0),(891,32,34),(898,10,12)],fur,40,wr=.022,f=13)
    for z,rx,ry,count,l in [(790,66,71,39,33),(807,65,74,42,37),(821,65,73,37,35),(834,60,69,34,32),(846,58,64,33,24),(859,56,58,32,28),(880,43,48,31,34)]:
        for i in range(count):
            a=tau*(i+rng.random()*.54)/count+.03*z
            x=rx*sin(a); y=-ry*cos(a)-4
            if y<-33 and abs(x)<(31 if z<838 else 35): continue
            c=rng.choice([brown,fur,'f2e1cd','edcea3',amber if z>813 else fur])
            w=rng.uniform(5.4,8.8)
            lock((x,y,z+rng.uniform(-2,3)),(.21*sin(a)+rng.uniform(.08,.38)*copysign(1,x),.33-.22*cos(a),-1),w,l*rng.uniform(.8,1.3),c)
    for i in range(30):
        x=rng.uniform(-28,28); y=-76-6*cos(x*.055); z=rng.uniform(786,804)
        lock((x,y,z),(x*.018,-.22,-1),rng.uniform(4.5,8),rng.uniform(17,29),rng.choice([cinnamon,amber,fur,amber]))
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
            lock((s*(22+q*7),-108+q*28,814+rng.random()*14),(s*.45,.68,-.65),3,13,rng.choice([wheat,gold,'e8c797']))
    shape([(819,3,4,0,-126),(824,10,7,0,-127),(833,16,10,0,-127),(840,15,9,0,-126),
           (843,11,7,0,-125),(844,6,5,0,-124)],mat('Satin nose','392929',0,.32),22,.86)
    for s in (-1,1):
        sph((s*8,-135,833),(4.5,2.4,5.1),'1a1011',14,8,(.1,s*.57,0))
        pipe([(s*3,-135,842),(s*9,-135,840),(s*14,-132,838)],[.4,1.1,.2],'694c41',6,3)
    pipe([(0,-131,828),(0,-129,820),(0,-126,812)],1.2,lip,6)
    section('Eyes and brows')
    for s in [-1,1]:
        p=(s*25,-63,855); e=(0,0,s*.35)
        def face(x,y,z): return at(p,e,(s*x,y,z))
        sph(face(1,1,-.5),(16,9,13),brown,19,12,e)
        sph(face(.5,-3,1),(10,8.5,8),shade,18,10,e)
        sph(face(0,-6,0),(7.6,6.8,7.1),eye,18,11,e)
        sph(face(-1,-11,0),(5,3.8,5.7),mat('Umber iris','864728',0,.2),15,9,e)
        sph(face(-2,-13,0),(3.8,2.3,4.7),'1c1010',13,9,e)
        sph(face(-3,-15,2.5),1.25,'ffeacf',9,6)
        pipe([face(*v) for v in [(-11,-9,-1),(-7,-12,4),(-1,-11,7),(7,-11,5),(12,-9,0),(17,-7,0)]],[.5,1.7,2.4,2.4,1,.2],shade,7,3)
        pipe([face(*v) for v in [(-11,-9,-1),(-5,-11,-5),(2,-11,-6),(8,-10,-4),(12,-8,-1)]],[.4,1.5,2,1.7,.3],cinnamon,7,3)
        pipe([face(*v) for v in [(-14,-4,4),(-8,-5,10),(0,-4,13),(11,-3,10),(21,0,5),(27,6,1)]],[1,3,4,5,3,.2],amber,8,3)
        for j in range(9):
            lock(face(3+j*1.35,-6-j*.2,-10+j*2),(s,.75,-.55),2.5,14,rng.choice([fur,amber,cinnamon]),normal=(s*.45,-1,.1))
    section('Rounded ears')
    for s in [-1,1]:
        p=(s*51,-14,879); e=(0,s*.23,s*.46)
        def ear(x,y,z): return at(p,e,(x,y,z))
        sph(p,(20,15,22),fur,18,11,e)
        sph(ear(0,-10,0),(15,6,17),shade,14,9,e)
        sph(ear(0,-15,0),(9,2,12),'896645',14,9,e)
        surround(ear(0,-8,0),15,17,4,amber,e)
        for j in range(24):
            a=tau*j/24
            lock(ear(14*sin(a),-8,16*cos(a)),rot(e)@Vector((sin(a),.34,cos(a))),3.4,rng.uniform(6,10),rng.choice([fur,amber,'f9dbb3',cinnamon]),normal=(.1,-1,.1))
    section('Healed brow cut')
    # A thin seam of pale scar tissue interrupts the fur over her left eye.
    pipe([(5,-61,865),(12,-59,872),(20,-55,875),(30,-53,871),(39,-48,863)],
         [.3,1.3,1.6,1.4,.25],'a76646',6,3)
    for x,y,z in [(16,-57,873),(24,-54,873),(32,-52,869)]:
        pipe([(x-2,y+2,z+3),(x,y-1,z),(x+1,y-3,z-3)],[.4,.96,.43],welt,5)
    section('Chest ruff')
    for j in range(34):
        a=-1.42+2.84*j/33
        lock((66*sin(a),-72*cos(a)-4,793+sin(a)*2),(sin(a)*.11,-cos(a)*.19,-1),
             rng.uniform(5,9),rng.uniform(34,57),rng.choice([amber,cinnamon,fur,fur]))

    def grid(rows,c):
        n=len(rows[0])
        verts=[xyz(v) for row in rows for v in row]
        faces=[(a,a+1,a+n+1,a+n) for a in range((len(rows)-1)*n) if (a+1)%n]
        mesh(verts,faces,c,True)
    def params(rows,z):
        for a,b in zip(rows,rows[1:]):
            if z<=b[0]:
                f=max(0,(z-a[0])/(b[0]-a[0]))
                return [x+(y-x)*f for x,y in zip(a[1:],b[1:])]
        return rows[-1][1:]
    # Offset cross sections create the diagonal buckling of the cold-weather shell.
    def quilt(rows,n=36,seed=1.2,f=7,c=red):
        def q(i,j):
            x,y,z,rx,ry,w=rows[j]
            w*=.87 if c==cloth else 1.18
            a=tau*i/n; u=a*f+seed+j*.98
            b=1+w*(.92*sin(u)+.45*sin(4*a-j*1.14)+.23*sin(2*u+j))
            z+=w*min(rx,ry)*(1.36*sin(3*a+j*1.51)+1.4*sin(2*a-j*.53)+.6*sin(a+j*.55))
            v=Vector((x+rx*sin(a)*b,y-ry*cos(a)*b,z))
            return v
        skin([[q(i,j) for i in range(n)] for j in range(len(rows))],c,n)
        return q
    section('Padded seat')
    shape([(298,52,61),(336,121,84),(369,127,90,0,4),(409,123,95,0,2),
           (483,119,97),(532,90,81)],cloth,32,wr=.025)
    section('Pale tail')
    shape([(348,3,5,0,118),(355,14,13,0,116),(366,22,18,0,110),
           (379,24,21,0,102),(396,16,13,0,101),(405,9,8,0,98)],fur,20,wr=.025)
    for i in range(19):
        a=tau*i/19
        lock((17*sin(a),109+14*cos(a),376),(sin(a)*-.47,.38,-1),5.4,rng.uniform(21,29),
             rng.choice([fur,amber,cinnamon]),normal=(sin(a),cos(a),.3))

    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' snow trousers')
        def garment(rows,seed):
            return quilt([(s*x,y,z,w,d,a) for x,y,z,w,d,a in rows],32,seed,c=cloth)
        leg=garment([(99,-1,126,40,44,.025),(100,0,145,50,55,.03),(102,2,152,68,72,.086),
            (101,0,163,74,80,.091),(99,-3,173,67,72,.056),(99,-2,187,82,84,.086),
            (101,0,194,81,76,.071),(96,0,208,75,81,.06),(95,1,222,70,72,.081),
            (91,2,233,77,74,.065),(91,-5,251,73,81,.047),(89,-7,268,77,86,.049),
            (86,-4,288,81,88,.045),(84,0,308,79,85,.067),(80,1,324,74,79,.073),
            (76,4,341,77,81,.041),(71,2,363,75,79,.036),(65,0,393,71,77,.031),
            (59,2,429,66,73,.026),(51,3,460,61,73,.025),(46,3,484,58,66,.021),
            (56,2,494,55,67,.023)],s*.53)
        ps=[leg(s*6.2,j) for j in range(11,21)]
        pipe(ps,2,seam,7,2)
        pipe([leg(s*6.34,j) for j in range(11,21)],1.3,trim,6,2)
        for k in (8,13):
            pipe([leg(s*k,j) for j in range(1,11)],1.6,seam,6,2)
        # Cross-tacked knee pads follow the curvature of the gathered legs.
        def knee(u,v,h=0):
            return Vector((s*(100+u*44+v*1.5),-101+11*u*u+8*v*v-h,249+39*v+2*u))
        def pad(d):return [[knee(j/6,i/6,d) for j in range(-6,7)] for i in range(-6,7)]
        grid(pad(0),patch)
        grid(pad(-26),seam)
        for t in (-1,1):
            for f in [lambda k:knee(k,t),lambda k:knee(t,k)]:
                path=[f(j/6) for j in range(-6,7)]
                pipe(path,2.4,seam,6)
                grid([path,[v+Vector((0,26,0)) for v in path]],leather)
                stitch([v+Vector((0,-2.5,0)) for v in path],trim,.92)
            path=[knee(j/6,t*j/6,1) for j in range(-6,7)]
            pipe(path,1.2,coffee,5)
            stitch([v+Vector((0,-1.23,0)) for v in path],thread,.86)
        section(side+' studded ice boot')
        p=(s*97,0,0); e=(0,0,s*.175)
        def boot(x,y,z): return at(p,e,(x,y,z))
        def mk(rows,c,q=.71):shape(rows,c,32,q,p=p,e=e)
        mk([(7,51,89,0,-29),(13,54,91,0,-29),(23,54,91,0,-29),(27,52,89,0,-29)],rubber)
        mk([(13,55,92,0,-29),(24,55,92,0,-29),(27,54,91,0,-29)],hide)
        for j in range(22):
            a=tau*j/22
            x=55*spow(sin(a),.71); y=-29-92*spow(cos(a),.71)
            theta=atan2(spow(sin(a),1.29),spow(cos(a),1.29)*.6)
            f=(0,0,theta+e[2])
            blk(boot(x*.83,(y+29)*.90-29,6),(15,18,12),dark,1.45,f)
            # Forged spikes are interleaved with brass keepers at the sole.
            u=boot(x,y,19)
            disc(u,6.7,6,4,trim,f,10)
            sph(at(u,f,(0,-2,0)),(5.3,4.4,5.3),tin if j%2 else brass,10,6,f)
            pin(at(u,f,(0,-6,0)),2.65,glint,f)
        for y in range(-94,56,25):blk(boot(0,y,5),(75,14,10),dark,1.8,e)
        mk([(24,52,90,0,-29),(33,51,89,0,-29),(49,49,82,0,-22),
            (61,45,66,0,-11),(72,45,54,0,-1),(83,42,49),(95,43,45),
            (107,44,47),(123,47,50),(134,51,55),(145,48,51)],coffee)
        mk([(26,47,36,0,-80),(42,45,36,0,-80),(51,39,33,0,-77),(56,21,24,0,-75)],leather)
        mk([(98,47,50),(101,50,53),(118,51,54),(121,49,52)],hide)
        for z,r,h in [(99,49,51),(119,50,53),(137,51,55)]:
            circle(boot(0,0,z),r,h,2.4,trim,e,28)
        a=s*1.04
        f=(0,0,e[2]+a)
        u=boot(s*45,-29,109)
        blk(u,(38,7,23),coffee,2,f)
        buckle(at(u,f,(0,-5,0)),26,26,3.8,brass,f)
        for t in (-1,1):
            route=[boot(x*t,y,z) for x,y,z in [(31,-106,42),(44,-86,43),(48,-48,48),(45,-23,48),(43,7,41),(35,40,27)]]
            pipe(route,2.2,trim,6,2)
            f=(0,0,e[2]+pi*.5*t)
            pin(boot(t*49,-22,61),8,brass,f)
        for k in (0,1):
            route=[boot(x,y+20*k,z+10*k) for x,y,z in [(-46,-27,46),(-43,-45,57),(-29,-54,62),(0,-58,65),(29,-54,62),(43,-45,57),(46,-27,46)]]
            band(route,16,5,leather,trim,None,(0,-.46,1))

    # The centre back is lifted to clear the tail. Each of the four yellow
    # expansion gores is a full panel beneath two independently piped edges.
    bod=[(316,185,143,5),(358,175,139,3),(410,160,132,2),(464,145,120,0),
         (501,131,110,0),(539,113,99,0),(561,98,88,0),(584,100,89,0),
         (596,109,98,0),(606,107,99,-2),(624,120,112,-4),(648,129,121,-6),
         (667,131,117,-4),(693,139,108,-1),(719,143,96,0),(741,125,83,4),
         (758,106,72,8),(773,84,66,8),(781,62,55,8)]
    def coat(a,z,d=0):
        w,h,y=params(bod,z)
        k=max(0,(556-z)/240)
        wr=exp(-((z-607)/25)**2)
        r=d+(1.6+2.3*k)*sin(a*15+.008*z)+1.2*sin(9*a+.04*z)+wr*3.1*cos(7*a+.146*z)
        lift=k**1.7*(12-14*sin(a)**2+61*max(0,-cos(a))**2.5+3*sin(a*6))
        # Compress the shoulder seam beneath the broad canvas.
        drop=10*min(1,max(0,(z-694)/50))*min(1,abs(sin(a))**2*1.6)
        drop+=9*exp(-((z-728)/34)**2-((acos(cos(a))-2.36)/.56)**2)
        return Vector(((w+r)*sin(a),y-(h+r)*cos(a),z+lift-drop+wr*(3.7*sin(a*4+.11*z))))
    section('Broad padded shoulders and body')
    body=[540,564,584,596,606,614,624,638,648,667,682,693,719,741,758,773,781]
    skin([[coat(i*tau/64,z) for i in range(64)] for z in body],red,64)
    for a in (0,pi):
        path=[coat(a,z,1.3) for z in body]
        pipe(path,2.1,welt,6)
        stitch([coat(a+.025,z,1.3) for z in body],thread,.86)
    for s,side in [(-1,'Right'),(1,'Left')]:
        def halfgap(v):return .167*max(0,(.833-v)/.833)**1.43
        for i,(l,r) in enumerate([(0,.96),(.96,pi-.96),(pi-.96,pi)]):
            section(('Front apron','Side panels','Short back skirt')[i])
            def panel(u,v,d=0):
                a=l+(halfgap(v) if i else 0)
                b=r-(halfgap(v) if i!=2 else 0)
                return coat(s*(a+(b-a)*u),316+239*v,d)
            outer=[[panel(j/18,k/16) for j in range(19)] for k in range(17)]
            grid(outer,red)
            inner=[[panel(j/18,k/16,-7) for j in range(19)] for k in range(17)]
            grid(inner,lining)
            grid([outer[0],inner[0]],welt)
            pipe(outer[0],3.7,welt)
            stitch([panel(j/18,.063,1.4) for j in range(19)],thread,.98,9)
            for k in (0,1):
                edge=[p[k*18] for p in outer]
                grid([edge,[p[k*18] for p in inner]],lining)
                pipe(edge,2.39,welt,6)
                stitch([panel(.033 if not k else .967,j/16,1.5) for j in range(17)],rose,.86)
        section(side+' ochre gores')
        for a in (.96,pi-.96):
            def gore(u,v):
                return coat(s*(a+(.052+halfgap(v))*u),326+202*v,-9+2.6*cos(u*pi))
            grid([[gore(i/5,j/16) for i in range(-5,6)] for j in range(17)],ochre)
            pipe([gore(i/5,0) for i in range(-5,6)],2.3,trim)
            stitch([gore(i/5,.056) for i in range(-5,6)],flax,.88,7)
            for z in (458,515):
                path=[coat(s*(a+.028*i),z,4) for i in range(-4,5)]
                band(path,23,5,leather,trim,None,(s*sin(a),-cos(a),0))
                p=coat(s*a,z,9)
                f=(0,0,s*a)
                disc(p,10,9,5,brass,f)
                pin(at(p,f,(0,-4,0)),5,glint,f)
    section('Large front patch pocket')
    def pocket(u,v,d=0):
        return coat(u*(.54+.049*v),402+120*v,12+d+5*sin(v*pi))
    grid([[pocket(i/12,j/12) for i in range(-12,13)] for j in range(13)],red)
    for t in (-1,1):
        path=[pocket(t,j/12) for j in range(13)]
        grid([path,[pocket(t,j/12,-23) for j in range(13)]],brick)
        pipe(path,3.8,welt)
        stitch([pocket(t*.94,j/12,1.5) for j in range(13)],thread,.96)
    path=[pocket(i/12,0) for i in range(-12,13)]
    grid([path,[pocket(i/12,0,-18) for i in range(-12,13)]],brick)
    pipe(path,3.6,welt)
    def lid(u,v):
        return pocket(u,1.043-.35*v,5+1.6*v)
    grid([[lid(i/12,j/5) for i in range(-12,13)] for j in range(6)],brick)
    for v in (0,1):pipe([lid(i/12,v) for i in range(-12,13)],3,welt)
    stitch([lid(i/12,.83) for i in range(-12,13)],thread,1)
    for s in (-1,1):
        pipe([lid(s,j/6) for j in range(7)],3,welt)
        pin(lid(.82*s,.69),8.6,brass,(0,0,s*.47))
        pin(lid(.82*s,.69)+Vector((s*2,-3,0)),4.36,glint,(0,0,s*.47))

    section('Integral fur lined hood')
    # A full folded hood over the back, opened to a V over the throat.
    def hood(a,t,h=0):
        n=(1-cos(a))/2
        w=81+22*sin(t*pi)+21*t
        r=w+5*sin(9*a+10*t)+3.6*cos(14*t)+h-26*abs(sin(a))**1.5-6*exp(-((acos(cos(a))-1.94)/.44)**2)
        return Vector((r*sin(a),-r*cos(a)+17*n+13*n*sin(pi*t),
            734+41*t+n*(53*t-15)+12*sin(a)**2-32*n**6*(1-t)-16*max(0,cos(a))**9))
    rimrows=[[hood(i*tau/64,j/14) for i in range(64)] for j in range(15)]
    rimrows.extend([[hood(i*tau/64,j/14,-11) for i in range(64)] for j in range(14,-1,-1)])
    skin(rimrows,lambda j,i: red if j<15 else lining,64,True,True)
    for t in (.04,.42,.675,1):
        pipe([hood(i*tau/64,t,1) for i in range(64)],5 if t==1 else 3.4,welt,7,cl=True)
    stitch([hood(i*tau/64,.91,2.5) for i in range(65)],rose,1.1)
    pipe([hood(pi,k/16,2) for k in range(17)],2.31,lining)
    section('Laced bib and drawcords')
    def bib(u,v):
        return coat(u*(.151+.064*v),692+v*48,6)
    grid([[bib(i/6,j/8) for i in range(-6,7)] for j in range(9)],brick)
    for s in (-1,1):
        pipe([bib(s,j/8) for j in range(9)],2,welt)
        for t in (.23,.68):
            p=bib(s*.62,t)
            surround(p,4,4,1.65,brass)
            pipe([p,(0,-122+17*t,p.z-3),bib(-s*.62,t-.15)],1.9,flax,7,3)
        p=hood(s*.51,.75,5)
        surround(p,5,5,1.8,brass,(0,0,s*.51))
        route=[p,(s*56,-108,740),(s*62,-123,726),(s*76,-133,712),
              (s*84,-134,692),(s*88,-132,675),(s*92,-130,660)]
        pipe(route,3.35,flax,8,4)
        for i in (-1,1):
            t=route[-1]
            sph((t[0],t[1],t[2]+3*i),(5.14,4.7,5.1),thread,11,6)
            pipe([t,(t[0]+i*3,t[1],t[2]-14)],2.2,flax,6)

    section('Load belt and returns')
    def bp(a,h,d=0):
        return Vector(((105+d)*sin(a),-(97+d)*cos(a),575+h))
    skin([[bp(i*tau/56,z,d) for i in range(56)] for z,d in [(-18,-6),(-18,1),(-14,4),(14,4),(18,1),(18,-6)]],web,56,True,True)
    for z in (-16,16):
        pipe([bp(i*tau/56,z,3) for i in range(56)],2.1,dark,6,cl=True)
        stitch([bp(i*tau/56,z*.83,4.4) for i in range(57)],trim,1.05,12)
    for a in (.6,-.6,1.57,-1.57,pi-.62,pi+.62):
        f=(0,0,a)
        blk(bp(a,0,6),(15,8,39),belt,2.4,f)
        for t in (-1,1):
            pin(bp(a+t*.176,0,4),2.6,brass,f)
    section('Shoulder webbing')
    # Rotate the webbing's outward face as it goes from the breast around
    # the deltoid to the upper back. Its broad face stays against the coat.
    def shoulder(pts,normals):
        rows=[]
        for i,p in enumerate(pts):
            t=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
            u=t.cross(normals[i]).normalized()
            v=u.cross(t)
            rows.append([p+u*x+v*y for x,y in [(-16,-5),(16,-5),(16,5),(-16,5)]])
        skin(rows,web,4,False)
        for k in (2,3):
            pipe([r[k] for r in rows],1.7,dark,6)
            stitch([r[k].lerp(r[5-k],.11) for r in rows],trim,1,11)
        for i in (0,1,len(rows)-3,len(rows)-2):
            for k in (2,3):
                x=rows[i][k].lerp(rows[i][5-k],.16)
                y=rows[i+1][5-k].lerp(rows[i+1][k],.16)
                stitch([x,y],thread,.86,6.8)
    for s in (-1,1):
        ps=[(16,-136,637),(35,-134,663),(56,-115,686),(77,-96,711),
            (95,-81,731),(111,-53,748),(114,-23,760),(114,0,764),(111,28,761),
            (102,58,745),(85,86,722),(66,105,703),(45,118,683),(22,129,674)]
        normals=[(.12,-1,0),(.28,-1,0),(.4,-1,.3),(.55,-.84,.5),(.54,-.74,.61),
            (.4,-.44,.86),(.26,-.21,.93),(.27,0,1),(.28,.29,.88),(.4,.57,.65),
            (.5,.85,.39),(.42,1,.28),(.29,1,.12),(.18,1,0)]
        shoulder([Vector((s*x,y,z)) for x,y,z in ps],[Vector((s*x,y,z)) for x,y,z in normals])
    section('Front buckle and breast tab')
    band([(0,-104,551),(0,-105,576),(0,-111,598),(0,-123,617),(0,-132,633),(0,-135,645)],38,11,web,dark)
    buckle((0,-140,623),48,23,4,brass,prong=False)
    pipe([(-21,-145,624),(21,-145,624)],4.3,belt,8)
    for y,z in [(-113,576),(113,576)]:
        section('Front buckle and breast tab' if y<0 else 'Back load tab')
        blk((0,y,z),(42,9,47),belt,4)
        d=y+copysign(5,y)
        for k in (-1,1):
            stitch([(-15,d,z+k*15),(15,d,z-k*15)],thread,1.2,6)
        pipe([(x,d,z+q) for x,q in [(-16,-17),(16,-17),(16,17),(-16,17)]],1.22,trim,6,cl=True)
    section('Back load tab')
    band([(0,104,556),(0,105,586),(0,115,606),(0,124,631)],38,11,web,dark,None,(0,1,0))
    section('Brass rescue ring')
    pipe([(33*sin(i*tau/48),129,652+33*cos(i*tau/48)) for i in range(48)],6.55,brass,12,cl=True)
    for s in (-1,1):
        for a in (.96,2.63):
            pipe([(33*sin(s*(a+i*.018)),135.1,652+33*cos(s*(a+i*.018))) for i in range(22)],.92,glint,5)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' storm sleeve')
        sleeve=[(201,-26,474,33,37,.02),(200,-21,496,40,47,.032),
            (196,-17,510,46,52,.054),(194,-12,524,41,46,.062),(192,-7,542,48,55,.07),
            (188,-2,561,53,60,.063),(179,3,575,51,54,.068),(177,6,589,48,55,.064),
            (175,8,605,51,60,.072),(169,7,623,56,65,.054),(161,6,641,54,64,.041),
            (151,4,663,56,67,.04),(139,3,690,51,62,.039),(125,0,713,48,51,.031),
            (110,0,735,39,45,.023),(102,3,750,25,24,.02)]
        sp=quilt([(s*x,y,z,w,h,d) for x,y,z,w,h,d in sleeve],36,s*.4)
        path=[sp(i,12) for i in range(37)]
        pipe(path,2.3,lining,6)
        stitch([sp(i,12)+Vector((0,0,3)) for i in range(37)],thread,.86)
        pipe([sp(s*9,j) for j in range(2,13)],1.8,welt,6)
        section(side+' strapped cuff')
        p=(201*s,-25,491)
        f=(.14,-s*.23,0)
        shape([(-22,37,42),(-18,40,43),(5,42,45),(21,42,47)],brick,28,p=p,e=f)
        shape([(-10,43,47),(8,44,48)],welt,28,p=p,e=f)
        for z,r,h in [(-20,39,43),(-9,43,47),(8,44,48),(20,42,47)]:
            circle(at(p,f,(0,0,z)),r,h,2.3,lining,f)
        for a in (.82,1.58):
            u=at(p,f,(s*44*sin(a),-48*cos(a),0))
            g=rot(f)@rot((0,0,s*a))
            disc(u,8.5,8,4,brass,g,13)
            pin(at(u,g,(0,-3,0)),5,glint,g)
        section(side+' paw and claws')
        shape([(403,16,24,214*s,-28),(422,27,34,214*s,-28),(447,31,34,210*s,-26),
               (470,29,30,205*s,-25),(488,22,25,200*s,-25)],fur,24,wr=.025)
        for j in range(4):
            y=-51+j*14.8
            x=s*(212+8*sin(j*pi/3)); z=[386,377,379,390][j]
            pts=[(x,y,426),(x+s*3,y,409),(x,y+1,z+11),(x-s*7,y+2,z+3)]
            pipe(pts,[11,10,9,7.36],fur,10,3)
            pipe([pts[-1],(x-s*11,y+2,z-3),(x-s*23,y+4,z-10)],[6.3,5,.65],claw,9,3)
            for i in range(4):
                lock((x+s*(5+i),y-6,437+i*4),(s*.14,-.12,-1),4.6,31,rng.choice([amber,fur,cinnamon]),normal=(s,0,.1))
        pipe([(s*197,-42,446),(s*184,-50,433),(s*179,-54,423),(s*178,-54,415)],[14,12,11,9],fur,10,3)
        pipe([(s*178,-54,416),(s*178,-54,406),(s*182,-53,399)],[6,4,.5],claw,9,3)
        for j in range(22):
            a=j*tau/22
            lock((s*206+26*sin(a),-25-27*cos(a),477),(.36*sin(a)+s*.16,-.36*cos(a),-1),7,rng.uniform(29,48),rng.choice([fur,amber,cinnamon]),normal=(sin(a),-cos(a),.02))
