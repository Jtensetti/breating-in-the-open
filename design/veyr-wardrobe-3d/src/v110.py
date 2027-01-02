"""V110 · The Lift Mechanic. Coordinates use the height of the painted plate."""
from form import *
from mathutils import Euler, Matrix

U = 1.16/865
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
    navy='303950'; night='202639'; twill='465069'; mid='394359'
    tape='9e8d73'; binding='594637'; welt='806448'; hem='d6b687'; flax='c5b08b'
    hide='4e362a'; worn='73543a'; boot='413332'; sole='30282a'; crease='221719'
    red='ad3726'; cherry='d55232'; ox='74251e'
    brass=mat('Aged brass','c38841',.62,.36)
    gold=mat('Turned brass','f0bb62',.62,.3)
    pewter=mat('Brushed aluminium','c4b39b',.65,.38)
    edge=mat('Polished edge','ecd9ba',.66,.3)
    iron=mat('Cast iron','463e3b',.62,.46)
    zinc=mat('Galvanised sleeve','928577',.57,.39)
    lens=mat('Smoke crystal','41556a',.58,.18)
    reed='779851'; lime='9bb45a'; fern='538661'; bay='446d55'; speck='b4c667'
    jaw='e6c690'; throat='cfa96f'
    rng=random.Random(110)
    section('Head and throat')
    shape([(592,55,49),(636,48,46),(660,54,49),(683,80,74)],throat)
    for i in range(3): circle((0,-2,632+i*10),49+i*1.6,45+i,2.4,jaw)
    # Continuous sculpt from throat to crown. A wave around the jaw raises the corners of the grin.
    skull=[(647,24,-51,9),(651,54,-87,38),(658,79,-111,69),(669,98,-129,84),
           (685,113,-146,97),(696,119,-150,101),(701,119,-151,104),(707,118,-150,106),
           (717,115,-141,108),(731,109,-124,109),(745,105,-112,108),(762,101,-103,105),
           (781,96,-95,99),(801,90,-84,90),(817,79,-69,76),(833,62,-55,59),
           (843,42,-36,38),(848,21,-18,20),(850,4,-3,4)]
    def head(j,a):
        i=min(int(j),len(skull)-2)
        z,w,lo,hi=[x+(j-i)*(y-x) for x,y in zip(skull[i],skull[i+1])]
        d=cos(a)
        y=lo*spow(d,.86) if d>0 else hi*(-d)
        z+=11*exp(-((j-6)/3.3)**2)*exp(-((acos(cos(a))-.85)/.32)**2)
        return Vector((w*spow(sin(a),.92),y,z))
    def facecolour(j,i):
        if j<6: return jaw if j>1 else throat
        if j<9 and cos(i*tau/48)>.05: return ('d7c579','b6be63','96af56')[j-6]
        return fern
    skin([[head(j,i*tau/48) for i in range(48)] for j in range(len(skull))],facecolour,48)
    # Each scute is a shallow faceted domed hexagon fitted to the head.
    def tile(p,t,b,n,c,r=1):
        vv=[p+t*(q*cos(a))+b*(q*sin(a))+n*e for q,e in ((1,-.8),(.68,r*.75)) for a in [tau*i/6 for i in range(6)]]
        vv.append(p+r*n)
        fs=[(0,1,2,3,4,5)]
        for i in range(6):
            k=(i+1)%6; fs+=[(i,k,k+6,i+6),(6+i,6+k,12)]
        mesh([xyz(v) for v in vv],fs,c)
    section('Facial scales and crest')
    for j in [3.1,4,4.87,6.83,7.63,8.33,9.1,9.98,10.8,11.65,12.41,13.2,14.04,14.82,15.63,16.4]:
        count=int(skull[round(j)][1]*tau/(13 if j<6 else 14))
        for i in range(count):
            a=(i+j*.56+rng.uniform(-.087,.087))*tau/count
            v=head(j,a); x,y,z=v
            if (y<0 and 31<abs(x)<98 and 718<z<782) or (z<700 and y>25): continue
            t=(head(j,a+.02)-head(j,a-.02)).normalized()
            b=(head(j+.1,a)-head(j-.1,a)).normalized()
            normal=t.cross(b).normalized()
            c=rng.choice([jaw,'eacd98','dbb77e']) if j<6 else rng.choice([reed,lime,'98ac5b',speck]) if (j<8.95 and y<-22) or (j<13 and y<-68 and abs(x)<48) else rng.choice(['65965d','73a06a','689369','79a463','5a8b61'])
            tile(v,t*rng.uniform(6,7.8),b*rng.uniform(5.5,8),normal,c,1.3 if j<6 else 2.4)
    for x,y,z,r in [(0,2,849,13),(-38,6,842,11),(38,6,842,11),(-65,8,826,9),(65,8,826,9),(0,40,842,12),(0,67,822,11),(0,86,805,10),(0,100,784,9)]:
        shape([(-r*.76,r*1.3,r*1.3),(0,r,r),(r*.7,r*.78,r*.78),(r*1.12,r*.48,r*.48),(r*1.22,r*.15,r*.15)],
              lambda j,i: (reed,lime,'d2b752','f0c668')[j],12,p=(x,y,z),e=(-.009*y,x*.009,0))
    section('Smile and eyes')
    lip=[head(6,i*.047) for i in range(-23,24)]
    pipe(lip,[.8+1.25*sin(i*pi/46) for i in range(47)],'562b1f',8)
    for s in (-1,1):
        a=.89*s; v=head(6,a)
        pipe([v+Vector((s*-10,-11,-1)),v+Vector((0,-1,1)),v+Vector((s*9,8,1)),v+Vector((s*14,15,-3))],[1,2.7,2.6,.3],'5d3123',7,3)
        p=(18*s,-135,728)
        sph(p,(9,6,8),'b2b65a',12,7,(-.3,0,s*.14))
        sph((s*18,-140,728),(3.1,2.8,5.5),'553d21',12,7,(-.55,s*.62,0))
        p=(s*63,-92,746); e=(0,0,s*.56)
        def eye(x,y,z): return at(p,e,(s*x,y,z))
        sph(p,(33,16,30),'6f803b',24,14,e)
        sph(eye(0,-8,0),(28,15,25),'4b2a1c',24,14,e)
        sph(eye(0,-11,0),(24,15,21),mat('Amber iris','dc7f10',.1,.22),28,16,e)
        sph(eye(-2,-18,-2),(18.5,9,16.7),mat('Honey iris','ffb813',.16,.22),24,14,e)
        sph(eye(-6,-25,0),(7.7,4.2,13.1),mat('Reptile pupil','301712',.1,.13),20,14,e)
        sph(eye(-8,-28,7),2.6,'fff5d8',10,7)
        sph(eye(-1,-27,4),1.25,'ffe697',8,6)
        for k in range(9):
            u=pi*(1+k/8); x=cos(u)*19; z=sin(u)*16-1
            sph(eye(x,-20,z),(1.2,1.2,1.7),'ffd766',7,4)
        pipe([eye(*v) for v in [(-36,-9,-5),(-29,-14,9),(-18,-11,23),(-3,-8,31),(14,-6,28),(28,-5,15),(35,-1,-1)]],[2,6,8,8,7,5,.5],lime,9,3)
        pipe([eye(*v) for v in [(-30,-10,-3),(-24,-13,11),(-13,-15,21),(3,-14,24),(18,-13,19),(25,-11,8),(29,-6,-2)]],[1,3,3.8,3.8,3.5,2,.8],'d3bd58',7,3)
        pipe([eye(*v) for v in [(-33,-21,-4),(-16,-19,-16),(1,-17,-21),(21,-12,-20),(29,-8,-10),(40,1,-14)]],[1,4,5,5,3,.8],'baca67',8,3)
        for k in range(6):
            q=pi*(.15+.13*k); sph(eye(cos(q)*30,-13,30*sin(q)+1),(3.8,2.5,3.8),speck,9,5,e)
    section('Leather goggle harness')
    def strap(a,k,b=0):
        z=786+40*cos(a)+k
        j=next(i+(z-q[0])/(skull[i+1][0]-q[0]) for i,q in enumerate(skull[:-1]) if q[0]<=z<skull[i+1][0])
        return head(j,a)+Vector(((b+4)*sin(a),-(b+4)*cos(a),0))
    skin([[strap(i*tau/56,k,b) for i in range(56)] for k,b in [(-15,-4),(-16,1),(-14,6),(13,6),(16,1),(14,-4)]],hide,56,True,True)
    for k in (-13,13):
        pts=[strap(i*tau/56,k,6.4) for i in range(57)]
        pipe(pts[:-1],1.7,worn,5,cl=True)
        stitch(pts,flax,.65,9)
    for a in [-1.46,1.46,pi]:
        p=strap(a,0,9); e=rot((0,0,a))@rot((-.28,-.34*sin(a),0))
        blk(p,(48,7,31),hide,2,e)
        buckle(at(p,e,(0,-5,0)),37,36,3.2,pewter,e)
        for t in [-36,36]:
            blk(at(p,e,(t,0,0)),(12,9,36),worn,2,e)
            pin(at(p,e,(t,-5,0)),2.5,brass,e)
    section('Twin inspection lenses')
    for s in (-1,1):
        p=(s*51,-62,818); e=rot((0,0,s*.60))@rot((-.83,0,0))
        def g(x,y,z): return at(p,e,(x,y,z))
        for y,r,t,h,c in [(4,44,43,17,hide),(-7,42,38,10,worn),(-15,38,37,11,iron),(-22,36,34,6,brass),(-25,32,31,3,iron)]:
            disc(g(0,y,0),r,t,h,c,e,32)
        surround(g(0,-25,0),34,34,2,edge,e,30)
        sph(g(0,-26,0),(30.8,5.5,30.8),lens,24,10,e)
        for k in range(10):
            a=k*tau/10; pin(g(38*cos(a),-13,38*sin(a)),1.9,brass,e)
        pipe([g(-20,-30,3),g(-17,-30,10),g(-10,-30,17),g(1,-30,20)],[.4,1.8,2,.3],'e1f3ea',6,3)
        sph(g(-17,-30,-8),(3,1,1.5),'fbe4b7',8,5,e)
    pipe([(-22,-81,814),(-14,-90,818),(0,-94,820),(14,-90,818),(22,-81,814)],6,hide,9,2)
    pipe([(-18,-87,818),(0,-95,823),(18,-87,818)],2,brass,7,3)
    section('Overalls and brass zip')
    shape([(268,55,61),(291,93,76),(331,121,99),(384,127,99),(414,116,94),(440,106,82),
           (463,103,84),(475,108,91),(485,99,89),(496,106,96),(519,108,94),(552,119,98),(588,131,84),(608,125,75),(624,99,66),(636,56,51)],navy,40,wr=.038,f=8)
    path=[(0,-80,315),(0,-102,364),(0,-101,407),(0,-88,453),(0,-96,475),(0,-94,485),(0,-102,501),(0,-99,522),(0,-104,552),(0,-94,583)]
    band(path,18,6,night,binding)
    for a,b in zip(path,path[1:]):
        nn=round((b[2]-a[2])/5)
        for j in range(nn):
            x,y,z=Vector(a).lerp(Vector(b),j/nn)
            blk(((j%2-.5)*3,y-3,z),(8,4,2.7),brass)
    blk((0,-98,557),(13,10,20),gold,2)
    buckle((0,-106,550),9,15,2,brass,prong=False)
    section('Storm collar and neckerchief')
    # The collar opens at the front. Its two wings have separate canvas facings.
    for s in [-1,1]:
        arows=[(574,93,84,.05,47),(598,94,83,.31,44),(623,94,78,.58,38),(644,106,84,.72,24),(654,110,86,.74,20)]
        def colpt(z,w,d,al,tilt,i,extra):
            a=al+(pi+.02-al)*i/22
            return (s*(w+extra)*sin(a),-(d+extra)*cos(a),z-tilt*cos(a))
        rows=[[colpt(*row,i,ext) for i in range(23)]+[colpt(*row,i,-6) for i in reversed(range(23))] for row in arows for ext in [1]]
        skin(rows,lambda j,i: navy if i<22 else mid,46)
        pipe(rows[-1][:23],2.7,tape,7)
        pipe([row[0] for row in rows],3.2,tape,7)
        stitch([colpt(*row,1,2.5) for row in arows],flax)
        pin(colpt(*arows[-2],1,3.5),4,brass)
    shape([(576,51,71),(597,70,72),(615,74,68),(632,71,64),(649,60,55)],red,30,wr=.04)
    for s in [-1,1]:
        pipe([(s*62,-31,637),(s*49,-56,630),(s*24,-73,612),(-s*9,-80,593),(-s*21,-77,590)],[12,13,11,10,3],red if s==1 else ox,10,3)
    section('Shoulder yoke and pockets')
    def canvas(t,q):
        z=493+127*t
        x=-93+155*t+(168-117*t)*q
        d=106+5*sin(pi*t)-32*t*t
        return Vector((x,d*sqrt(1-(x/132)**2),z))
    rows=[]
    for i in range(10):
        row=[canvas(i/9,j/12) for j in range(13)]
        rows.append(row+[a-Vector((0,21,0)) for a in reversed(row)])
    skin(rows,tape,26)
    for k in (0,12):
        pipe([r[k] for r in rows],2.3,binding,6,2)
        stitch([r[k+1 if k==0 else k-1] for r in rows],flax,1)
    pipe(rows[0][:13],2.3,binding)
    for s in (-1,1):
        blk((s*93,11,601),(66,138,20),tape if s>0 else mid,8,(0,s*.44,0))
        blk((s*105,1,600),(4,137,19),flax if s>0 else tape,1,(0,s*.44,0))
    def pocket(p,e,w,h,c,flap):
        def pt(x,y,z): return at(p,e,(x*w,y,z*h))
        blk(p,(w,20,h),c,8,e)
        blk(pt(0,-10,0),(w*.19,5,h*.89),binding if c==navy else worn,2,e)
        poly=[(-.54*w,.49*h),(.54*w,.49*h),(.48*w,.22*h),(.03*w,.11*h),(-.49*w,.21*h)]
        faceplate(pt(0,-14,0),poly,7,flap,e,welt)
        pin(pt(0,-19,.23),4.6,brass,e)
        for a in (-1,1): stitch([pt(.44*a,-10.7,.17),pt(.44*a,-10.7,-.39)],hem,.72,10)
        stitch([pt(-.43,-10.4,-.44),pt(.43,-10.4,-.44)],tape)
    pocket((-63,-84,523),(0,-.02,-.40),69,76,navy,tape)
    pocket((111,-57,367),(0,-.13,1.06),72,85,navy,tape)
    pocket((-107,-63,288),(0,.1,-.77),67,77,navy,tape)
    pocket((-127,40,353),(0,.08,-2.05),67,77,navy,mid)
    section('Belt and keepers')
    shape([(437,110,86),(440,118,92),(455,119,93),(468,116,92),(472,110,87)],night,34)
    for z in [440,469]: circle((0,0,z),116,92,1.6,binding)
    for a in [-2.7,2.7,1.65,-1.65,-.65,.65]:
        e=(0,0,a); p=(120*sin(a),-94*cos(a),455)
        blk(p,(21,12,46),tape,3,e)
        for z in (-13,13): pin(at(p,e,(0,-7,z)),4,brass,e)
    for s in [-1,1]:
        side='Right' if s<0 else 'Left'
        section(side+' trouser leg')
        shape([(125,42,49,82*s,0),(154,48,55,81*s,0),(164,55,63,79*s,0),(172,51,62,81*s,0),
               (184,64,69,77*s,-1),(194,68,72,76*s,0),(203,59,68,75*s,1),(215,64,81,73*s,-3),
               (238,61,73,71*s,0),(256,70,74,72*s,0),(273,67,75,73*s,0),(288,72,79,64*s,0),
               (308,66,79,65*s,0),(338,72,88,62*s,0),(368,68,80,61*s,0),(401,58,77,60*s,0)],navy,32,wr=.057,f=6,seed=.7*s)
        section(side+' shock absorber')
        for z,x,w,d in [(164,81,56,64),(256,72,71,80)]:
            shape([(-9,w-1,d-1),(-6,w+3,d+3),(6,w+3,d+3),(9,w,d)],hide,24,p=(s*x,0,z),e=(0,-s*.18,0))
            blk((s*(x-26),-d,z-4),(28,9,15),zinc,2,(0,-s*.18,s*-.17))
            pin((s*(x-26),-d-5,z-4),3,brass)
        a=Vector((s*117,-58,159)); b=Vector((s*98,-73,271))
        h=b-a; t=h.normalized(); u=t.cross(Vector((0,-1,0))).normalized(); v=t.cross(u)
        seg(a,b,8,7,iron)
        for k in [-1,1]:
            seg(a+h*.1+u*18*k,b-h*.12+u*18*k,3.4,3.4,pewter)
        for m in [.08,.75]:
            seg(a+h*m,a+h*(m+.14),23,23,zinc,16)
            seg(a+h*(m+.025),a+h*(m+.045),23.3,23.3,edge,16)
        seg(a+h*.89,b,9,8,pewter)
        seg(a+h*.976,b+t*1.7,7,7,brass)
        spring=[a+h*(.218+i/80*.53)+11.4*(u*cos(i*tau*6/80)+v*sin(i*tau*6/80)) for i in range(81)]
        pipe(spring,4.35,brass,8)
        section(side+' red toe boot')
        p=(s*87,1,0); e=(0,0,s*.123)
        def foot(x,y,z): return at(p,e,(x,y,z))
        def make(rows,c,q=.76): shape(rows,c,32,q,p=p,e=e)
        make([(7,71,114,0,-34),(13,74,116,0,-34),(28,74,116,0,-34),(36,72,114,0,-34)],sole,.58)
        for j in range(22):
            a=tau*j/22; x=63*spow(sin(a),.58); y=-34-101*spow(cos(a),.58)
            ang=atan2(sin(a)**3,cos(a)**3*.72)
            blk(foot(x,y,10),(19,25,20),boot,2,(0,0,ang+e[2]))
        for y in range(-127,60,32): blk(foot(0,y,6),(87,21,12),sole,2,e)
        make([(32,72,115,0,-34),(35,73,116,0,-34),(40,71,114,0,-34),(42,70,113,0,-34)],welt,.58)
        make([(39,68,111,0,-34),(57,67,108,0,-32),(77,64,98,0,-28),(93,58,82,0,-17),
              (104,55,62,0,-5),(122,52,55),(143,52,56),(151,51,55)],boot)
        make([(39,62,49,0,-97),(48,62,49,0,-97),(61,59,46,0,-97),(76,51,39,0,-97),(87,38,28,0,-97),(94,20,15,0,-97),(96,5,5,0,-97)],red,.89)
        pipe([foot(64*cos(a*pi/24),-98,40+57*sin(a*pi/24)) for a in range(25)],3.8,hide,7)
        pipe([foot(63*cos(a*pi/24),-101,40+57*sin(a*pi/24)) for a in range(25)],1.2,brass,6)
        for w in (-1,1):
            ps=[foot(w*x,y,z) for x,y,z in [(62,-76,50),(66,-48,66),(57,1,89),(51,11,116)]]
            band(ps,23,6,hide,worn,None,(w,0,0))
            pin(foot(w*69,-51,65),5,brass,(0,0,w*pi/2))
        make([(113,54,58),(117,58,62),(144,58,62),(149,55,57)],hide)
        for z in (117,145): circle(foot(0,0,z),58,62,2,worn,e)
        blk(foot(0,-62,130),(70,10,23),worn,4,e)
        buckle(foot(-s*22,-68,131),21,26,2.6,zinc,e)
        pin(foot(s*23,-68,131),4.6,brass,e)
        blk(foot(0,73,50),(75,12,24),zinc,4,e)
        for x in (-26,26): pin(foot(x,80,51),3,brass)
    section('Rolled sleeve')
    shape([(405,34,41,-178,-9),(428,38,47,-177,-7),(443,45,54,-173,-2),(458,47,51,-167,1),
           (470,45,52,-166,2),(483,43,50,-157,3),(499,50,53,-147,4),(516,49,55,-143,4),
           (536,46,53,-136,1),(568,50,54,-123,1),(589,38,49,-119,3),(603,25,26,-119,3)],navy,27,wr=.062)
    faceplate((-151,-47,517),[(-26,-13),(27,43),(30,28),(2,-9),(18,-36),(8,-48)],8,tape,(0,-.17,-.37),flax,1.7)
    faceplate((-170,4,557),[(-16,-11),(-15,14),(12,14),(16,-11)],8,brass,(0,.29,-1.23),worn)
    pipe([(-144,42,583),(-167,45,546),(-188,43,504),(-199,40,468),(-207,32,423)],2,tape,6,3)
    p=(-178,-11,418); e=(-.16,.19,0)
    shape([(-25,42,47),(-22,46,52),(18,47,54),(24,45,50),(26,41,48)],tape,30,.97,.014,p=p,e=e)
    for z in (-20,21): circle(at(p,e,(0,0,z)),46,53,1.8,flax,e,28)
    section('Right hand')
    shape([(340,18,19,-182,-38),(349,26,23,-181,-40),(364,31,26,-178,-37),(382,22,22,-177,-25),(405,21,24,-177,-18),(417,26,28,-176,-13)],reed,18)
    for j in range(4):
        x=-202+j*13; y=-45-j*.8; l=[42,62,70,53][j]; k=j*.4-.64
        ps=[(x,-41,364),(x+k*9,y,344),(x+k*17,y-5,348-l*.66),(x+k*12+4,y-8,350-l*.89),(x+k*5+10,y-7,351-l)]
        pipe(ps,[10,10.5,8,7.8,6.6],lime,10,3)
        for t in (1,2): sph(ps[t],(9.2,9,10),reed,10,6)
        sph(ps[-1],(6.7,7,9),'c4954d',11,6,(0,-.55,0))
        sph((ps[-1][0],y-12,ps[-1][2]-2),(5,3,7),jaw,9,6,(0,-.55,0))
    pipe([(-163,-40,368),(-151,-55,358),(-143,-57,344),(-139,-52,337)],[15,12,10,8],lime,10,3)
    sph((-139,-56,337),(8,7,11),throat,10,7,(0,-.4,0))
    for j in range(5):
        for i in range(-2,3):
            x=i*7+(j%2)*3; y=-24-5*j-23*sqrt(1-(x/23)**2)
            sph((-178+x,y,389-j*7),(4.5,3,4.6),rng.choice([reed,lime,speck]),7,4)
    section('Left shoulder and elbow')
    sph((126,0,565),(46,50,49),iron,20,12)
    shape([(544,46,49,135,0),(549,50,53,134,0),(572,48,50,131,0),(594,41,46,125,0),
           (607,32,38,123,0),(616,15,23,117,0)],pewter,28)
    circle((134,0,548),49,53,3.8,zinc)
    pipe([(114,-46,559),(124,-49,584),(130,-33,604),(131,0,615),(130,36,603),(124,48,581),(114,48,557)],2.3,zinc,7,3)
    for y in (-1,1):
        for x in [-23,21]:
            pin((134+x,47*y,558),4,brass)
    def alloy(a,b,w,end):
        a,b=Vector(a),Vector(b)
        l=(b-a).length; e=(b-a).to_track_quat('Z','Y').to_matrix()
        def q(x,y,z): return at(a,e,(x,y,z*l))
        seg(a,b,w*.83,end*.81,iron,14)
        for k,r in ((.05,w),(.93,end)):
            seg(q(0,0,k-.05),q(0,0,k+.04),r,r,zinc,16)
        shape([(0,w*.95,w*.95),(l*.07,w*1.03,w*1.02),(l*.87,end*1.05,end*1.02),(l,end*.9,end*.9)],
              pewter,12,.78,p=a,e=e)
        for k in range(4):
            u=e@rot((0,0,k*pi/2))
            t=(end-w)/l
            v=u@rot((-atan(t),0,0))
            pt=at(q(0,0,.5),u,(0,-(w+end)*.51,0))
            blk(pt,((w+end)*.31,5,l*.9),zinc,2,v)
            for s in (-1,1): pin(at(pt,v,(0,-2.8,l*.34*s)),2.6,brass,v)
    seg((136,0,558),(145,0,531),29,28,iron,16)
    alloy((141,0,541),(154,0,492),29,27)
    sph((160,-3,475),32,iron,18,10)
    for a in [0,pi/2,pi]:
        u=rot((0,0,a))
        for r,y,d,c in [(27,-22,15,zinc),(22,-30,6,pewter),(17,-34,6,iron),(13,-37,5,brass),(10,-40,2,zinc)]:
            disc(at((160,-3,475),u,(0,y,0)),r,r,d,c,u,16)
    section('Left forearm and digits')
    seg((163,-7,463),(185,-28,385),23,18,iron)
    alloy((167,-11,450),(183,-27,388),33,24)
    sph((184,-33,383),19,iron)
    e=(0,.13,.42); p=(187,-36,359)
    shape([(-24,28,19),(-19,31,22),(11,24,17),(25,19,15)],zinc,16,.68,p=p,e=e)
    for i in range(3):
        q=at(p,e,((i-1)*15,-19,0))
        blk(q,(13,10,40),pewter,4,e)
        pin(at(q,e,(0,-5,9)),2.7,brass,e)
    def digit(ps,r):
        for i,(a,b) in enumerate(zip(ps,ps[1:])):
            u=Vector(a); v=Vector(b); t=(v-u).to_track_quat('Z','Y').to_matrix()
            sph(a,r,iron,10,6)
            blk(u.lerp(v,.48),(r*1.82,r*2,(v-u).length*.89),pewter if i<2 else zinc,r*.42,t)
            pin(at(u,t,(0,-r,0)),r*.50,brass,t)
            r*=.91
        sph(ps[-1],r,zinc,10,6)
    for j in range(4):
        v=at(p,e,((j-1.5)*14,0,-22)); z=[41,54,49,36][j]
        digit([v,v+Vector((1,-3,-z*.39)),v+Vector((-3,-3,-z*.78)),v+Vector((-12,-5,-z*.97))],7.9)
    digit([(167,-56,367),(153,-58,345),(144,-58,327),(146,-53,315)],9.4)
    section('Cross-body webbing')
    band([(-66,-134,424),(-9,-115,481),(15,-103,506),(35,-101,532),(53,-92,553),(74,-77,577),(92,-58,594),
          (106,-30,613),(108,2,619),(107,33,615),(97,58,598)],34,10,hide,welt,flax)
    band([(101,48,607),(89,73,589),(64,91,566),(32,103,535),(0,109,507),(-31,102,480),(-60,88,454),(-92,63,426),(-113,21,413),(-115,-15,409)],34,10,hide,welt,flax,(0,1,0))
    for x,y,z in [(16,-111,507),(77,-82,580),(95,-62,597),(53,106,557),(-41,102,472)]:
        buckle((x,y,z),39,16,3,brass,(0,.72,.24 if y<0 else -.23),False)
    buckle((54,-104,552),44,53,3.6,pewter,(0,.72,.28))
    for j in range(3): pin((38+10*j,-110+j*3,536+11*j),2.3,brass)
    section('Vermilion tool satchel')
    p=(-53,-123,424); e=rot((0,0,-.27))@rot((.01,-.19,0))
    def bag(x,y,z): return at(p,e,(x,y,z))
    blk(p,(135,63,104),ox,13,e)
    blk(bag(0,-11,0),(133,55,96),red,10,e)
    blk(bag(0,-30,-7),(104,37,77),red,8,e)
    blk(bag(0,-39,31),(117,34,42),red,10,e)
    for s in (-1,1):
        blk(bag(s*66,-3,-2),(15,39,71),red,5,e)
        blk(bag(s*72,0,15),(10,32,24),hide,3,e)
        buckle(bag(s*60,9,47),21,29,3,brass,e@rot((0,0,s*pi*.5)),False)
    path=[bag(x,-56,z) for x,z in [(-55,39),(-53,16),(-45,12),(45,12),(53,16),(55,39)]]
    pipe(path,2.4,cherry,7,2)
    stitch([bag(x,-57,z) for x,z in [(-51,34),(-47,17),(46,17),(51,34)]],hem,.86,8)
    stitch([bag(x,-49,z) for x,z in [(-46,7),(-45,-38),(45,-38),(46,7)]],hem,.82,8)
    blk(bag(0,-52,-18),(25,12,60),worn,4,e)
    buckle(bag(0,-60,-5),26,28,3.2,brass,e)
    blk(bag(0,-62,2),(17,6,23),gold,2,e)
    pin(bag(0,-59,-31),3.7,brass,e)
    for s in (-1,1):
        for k in (21,-34): pin(bag(s*41,-57 if k>0 else -49,k),2.4,brass,e)
    section('Tail vent and prehensile tail')
    shape([(351,37,38,0,97),(365,37,37,0,97),(384,33,30,0,90),(400,29,26,0,86),(426,24,18,0,83),(438,23,13,0,80)],mid,24)
    circle((0,97,354),37,38,2,tape)
    for s in (-1,1): stitch([(s*29,117,355),(s*26,106,393),(s*21,92,434)],tape)
    start=[(0,93,371),(3,119,355),(11,145,347),(20,168,343),(27,182,339)]
    ps=[Vector(v) for v in start]
    radii=[25,24,22,19,17]
    for i in range(88):
        a=1.38-i*.105; radius=55*exp(-i*.025)
        ps.append(Vector((6+.71*radius*cos(a),211+.80*radius*cos(a),290+radius*sin(a))))
        radii.append(16.6*exp(-i*.019))
    pipe(ps,radii,reed,16)
    for i in range(1,len(ps)-1):
        if i%2: continue
        u=(ps[i+1]-ps[i-1]).normalized()
        v=u.cross(Vector((.82,-.67,0))).normalized(); w=u.cross(v)
        r=radii[i]
        for j in range(8):
            a=(j+i*.27)*tau/8; d=v*cos(a)+w*sin(a)
            tile(ps[i]+d*(r*.986),u*r*.39,u.cross(d)*r*.35,d,rng.choice([lime,fern,speck,reed]),r*.107)
    sph(ps[-1],radii[-1],lime)
