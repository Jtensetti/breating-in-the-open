"""422 · The Winter Herdsman. Stormkin, Tavara.
Anatomy derives from the Shadowfolk studies 412 and 421, boot last from 322.
Pattern coordinates follow the elevation. The front is negative Y.
"""
from form import *

U = 1.905 / 915
def xyz(p):
    return (p[0]*U,p[1]*U,(926-p[2])*U)
def b(p,r,c,n=12,m=7,rot=None):
    if isinstance(r,(int,float)): r=(r,)*3
    ball(xyz(p),tuple(U*t for t in r),c,n,m,rot)
def l(pts,r,c,n=5,cl=False,k=1):
    rr=r*U if isinstance(r,(int,float)) else [t*U for t in r]
    if k==1: tube([xyz(p) for p in pts], rr, c, n, closed=cl)
    else: curve([xyz(p) for p in pts], rr, c, n, steps=k, closed=cl)
def skinmesh(pts,faces,c):
    mesh([xyz(p) for p in pts],faces,c)

def grid(f,N,M,c,loop=False,seal=False):
    """Sample a sewn cloth panel, or its entire circumference."""
    w=N if loop else N+1
    pts=[f(i/N,j/M) for j in range(M+1) for i in range(w)]
    faces=[]
    colours=[]
    for j in range(M):
        for i in range(N):
            a=j*w+i
            h=j*w+(i+1)%w
            faces.append((a,h,h+w,a+w))
            if callable(c): colours.append(c((i+.5)/N,(j+.5)/M))
    if seal:
        faces.extend([tuple(range(w-1,-1,-1)), tuple(range(w*M,w*M+w))])
        if callable(c): colours.extend([c(0,0),c(0,1)])
    skinmesh(pts,faces,colours or c)
def profile(rows):
    a=[tuple(r)+(0,)*(6-len(r)) for r in rows]
    def get(t):
        if t<=a[0][0]: return a[0][1:]
        if t>=a[-1][0]: return a[-1][1:]
        i=1
        while t>a[i][0]: i+=1
        p,q,r,s=a[max(0,i-2)],a[i-1],a[i],a[min(len(a)-1,i+1)]
        h=r[0]-q[0]
        u=(t-q[0])/h
        w=u*u*(3-2*u)
        j=h*u*(1-u)**2/(r[0]-p[0])
        k=h*u*u*(1-u)/(s[0]-q[0])
        return tuple(q[z]*(1-w)+r[z]*w+(r[z]-p[z])*j-(s[z]-q[z])*k for z in range(1,6))
    return get
def shape(rows,col,n=32,sub=2,folds=0,mod=None):
    sample=profile(rows)
    def point(a,t,d=0):
        rx,ry,x,y,m=sample(t)
        if folds:
            d+=m*(1.53 if t>410 else 1)*(cos(a*folds+.006*t)+.43*sin(a*(folds-2)-.009*t)+.23*sin(a*2*folds-.02*t))
        p=(x+(rx+d)*sin(a),y-(ry+d)*cos(a),t)
        return mod(*p,a,d) if mod else p
    def at(u,v):
        j=min(len(rows)-2,int(v*(len(rows)-1)))
        t=rows[j][0]+(rows[j+1][0]-rows[j][0])*(v*(len(rows)-1)-j)
        return point(tau*u,t)
    grid(at,n,(len(rows)-1)*sub,col,True,True)
    return point
def loop(f,t,r,c,d=0,n=40):
    l([f(tau*i/n,t,d) for i in range(n)],r,c,6,True)
def leaf(f,x,y,xx,yy,r,c,h=1.6,sway=0):
    """A domed stitch with a raised central vein, tapering at both ends."""
    dx=xx-x
    dy=yy-y
    a=max(.001,hypot(dx,dy))
    vx,vy=-dy/a,dx/a
    pp=[f(x,y,.4), f(xx,yy,.35)]
    ff=[]
    for j in range(1,5):
        t=j/5
        w=sin(pi*t)**.86
        X,Y=x+dx*t+vx*sway*w,y+dy*t+vy*sway*w
        for sign,d in [(-1,0),(0,h),(1,0),(0,-.8)]:
            pp.append(f(X+sign*r*w*vx,Y+sign*r*w*vy,.55+d*w))
        for i in range(4):
            i0=2+4*(j-1)+i
            i1=i0+1 if i<3 else i0-3
            ff.append((0,i1,i0) if j==1 else (i0-4,i1-4,i1,i0))
            if j==4: ff.append((i0,i1,1))
    skinmesh(pp,ff,c)

def build():
    rng=random.Random(422)
    indigo=mat('Deep indigo wool','32293e',0,.91)
    aubergine=mat('Purple facing','403148',0,.88)
    hood=mat('Blackberry gauze','432d45',0,.8)
    blackplum='231c2e'
    lining='2a2029'
    ochre='b78149'
    needle='d5864e'
    reed='ce3f28'
    carmine='a73624'
    ruby='e05a36'
    leather='58352b'
    cognac='7e472b'
    saddle='915933'
    soles='32211c'
    lace='cb8751'
    cream='e7bb87'
    butter='f8d3a5'
    milk='ffdfb4'
    biscuit='c69562'
    gold=mat('Burnished fastenings','d59c45',.68,.31)
    amber=mat('Polished amber','865027',.37,.19)
    silk=mat('Gilt silk','ffcc68',.29,.43)
    ivory=mat('Carved ivory','efd4af',0,.41)
    edge=mat('Pale ridge','ffefd5',0,.36)
    groove=mat('Etched bone','b38a64',0,.58)
    night=mat('Night violet','372842',0,.6)
    plum=mat('Palm and ears','534065',0,.55)
    star=mat('Stardust','bbbde1',.14,.36)
    ice=mat('Moonstone','25c6e7',.13,.23)
    black=mat('Pupil recess','0b0913',0,.37)
    tar=mat('Piping','2c2120',.1,.55)
    def stitch(ps,c,r=.78,step=9):
        for a,bp in zip(ps,ps[1:]):
            a,bp=Vector(a),Vector(bp)
            n=max(1,round((bp-a).length/step))
            for i in range(n):
                link(xyz(a.lerp(bp,(i+.16)/n)),xyz(a.lerp(bp,(i+.69)/n)),r*U,r*U,c,4)

    section('Nape and crown')
    neck=shape([(132,33,34),(169,35,38),(187,35,37),(217,39,42),(254,49,49)],night,32,2)
    head=shape([(61,11,15,0,9),(72,32,39,0,7),(88,44,52,0,6),(108,49,55,0,5),
                (123,51,55,0,5),(138,50,53,0,2),(152,49,49,0,1),(168,43,43,0,-3),
                (183,36,36,0,-6),(195,23,23,0,-12),(202,9,15,0,-17)],night,48,2)
    section('Stardust')
    for i in range(289):
        a=rng.uniform(0,tau)
        t=rng.uniform(84,186)
        if cos(a)>.58:continue
        p=head(a,t,.23)
        b(p,rng.uniform(.39,1.08),rng.choice([star,plum,plum,edge,groove]),5,3)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' open ear')
        b((s*50,4,149),(7.7,10,15),night,15,10,(-.23,-.17*s,.2*s))
        b((s*55,4,147),(2.6,6.6,10),tar,12,8,(-.27,0,s*.23))
        p=[(s*(55+1.5*sin(a)),4+7.5*sin(a)+2*cos(a),147-11*cos(a)) for a in [i*.31-.8 for i in range(19)]]
        l(p,[.7+1.33*sin(i*pi/19) for i in range(19)],plum,7)
        l([(s*57,1,152),(s*58,6,147),(s*58,4,143),(s*57,1,144)],[1,1.34,1.48,.5],plum,6,False,3)
    section('Violet mask seat')
    backing=shape([(72,4,8,0,-28),(81,26,19,0,-29),(97,42,26,0,-31),
                 (120,51,32,0,-31),(140,51,33,0,-32),(158,47,30,0,-34),
                 (179,38,27,0,-38),(195,25,20,0,-42),(205,13,13,0,-47),(211,4,6,0,-51)],blackplum,40,2)
    for s in (-1,1):l([backing(s*1.52,t,.65) for t in range(83,203,3)],2.3,hood)
    section('Ivory mask')
    sculpt=profile([(76,3,-36,3),(80,18,-35,16),(87,33,-35,28),(101,43,-35,35),
             (118,48,-36,38),(136,48,-37,39),(152,45,-38,37),(169,39,-40,34),
             (186,30,-43,31),(200,18,-46,24),(206,8,-49,17),(208,1,-53,7)])
    def face(x,t,d=0):
        w,y,h,*_=sculpt(t)
        u=max(-1,min(1,x/w))
        return x,y-h*sqrt(max(0,1-u*u))-.063*(1-u*u)*h*exp(-(x/7)**2)-d,t
    def rim(q,t,h=0):
        return face(q*sculpt(t)[0],t,h)
    def gap(u):
        v=max(0,min(1,(u-.196)/.569))
        w=sin(pi*v)**.83
        t=146-13*v-2.31*w
        return t-8.9*w,t+6.6*w
    for s in (-1,1):
        for k in (0,1):
            def shell(u,v):
                t=gap(u)[k]
                return rim(u*s,t+(208-t)*v if k else 76+(t-76)*v)
            grid(shell,28,16,ivory)
        def iris(u,v,d=0):
            w=.196+.569*u
            a,z=gap(w)
            return rim(w*s,a+(z-a)*v,d)
        grid(lambda u,v:iris(u,v,-2),26,8,black)
        for k in (0,1):
            grid(lambda u,v:iris(u,k,-2.4*v),26,2,groove)
            l([iris(i/24,k,.25) for i in range(25)],[.48+.65*sin(pi*i/24) for i in range(25)],edge,6)
        b(iris(.38,.57,-1.0),(2.29,1.82,2.57),ice,14,8,(0,0,s*.27))
        b(iris(.36,.48,.41),.58,edge,8,5)
        l([rim(s,j,.1) for j in range(76,209,2)],1.45,groove)

        grid(lambda u,v:rim(s,76+132*u,-8*v),41,1,groove)
        for i in range(3):
            leaf(lambda x,y,h:face(s*x,y,h*.65),8+i*6,188-i*10,13+i*7,174-i*10,1.14,edge,.96,2)
        for j in range(42):
            u=rng.uniform(.12,.87)
            t=rng.uniform(152,194)
            b(rim(s*u,t,.16),rng.uniform(.26,.65),rng.choice([groove,edge]),5,3)
    # Three nested raised chevrons. The lower stroke wraps around each temple.
    section('Tactile ridges')
    for j in range(3):
        def arc(u,d=0):
            return rim(u,96+13*j-(5.3+2*j)*sin(pi*abs(u)*.88)+d,1.2)
        l([arc(i/30,2.23) for i in range(-28,29)],1.43,groove,6)
        l([arc(i/30) for i in range(-28,29)],[2.55-.9*(i/28)**4 for i in range(-28,29)],edge,8)
    l([face(0,t,d) for t,d in [(120,1.4),(133,1.8),(150,2.2),(167,1.55),(182,.4),(201,.16)]],
      [2,3,3.41,2.28,1.1,.22],edge,9,False,4)
    section('Winter spire')
    cone=profile([(0,3,3,57,14),(.09,10,13,51,17),(.30,22,25,39,31),
               (.55,37,43,22,53),(.76,46,54,10,75),(1,56,63,5,99)])
    def cap(a,v,d=0):
        w,r,y,t,_=cone(v)
        wrinkle=1.27*sin(a*7+v*5)*sin(v*pi)
        return Vector(((w+d+wrinkle)*sin(a)-4*(1-v),y-(r+d+wrinkle)*cos(a),t-32*v*cos(a)))
    grid(lambda u,v:cap(tau*u,v),44,23,indigo,True)
    b((-4,57,14),(3.3,3.3,1.97),indigo)
    section('Swept brim')
    def brim(a,v,d=0):
        q=51+54*v
        return Vector((q*sin(a),5-(q+6)*cos(a),99+12*v-(31+6*v)*cos(a)+3*sin(a*3-.35)+3*sin(pi*v)+d))
    for k,c in [(-2,blackplum),(2,lining)]:
        grid(lambda u,v:brim(u*tau,v,k),56,6,c,True)
    for v,h in [(0,2.1),(1,3.3)]:
        l([brim(i*tau/56,v) for i in range(56)],h,leather,7,True)
    stitch([brim(i*tau/56,.95,-2.61) for i in range(57)],cognac,.91)
    section('Crimson chevron band')
    for t,col,r in [(1,leather,2.94),(.957,carmine,1.42),(.76,reed,1.5)]:
        l([cap(tau*i/52,t,2.22) for i in range(52)],r,col,7,True)
    for i in range(19):
        q=i*tau/19
        l([cap(q+tau/19*j/6,.93-.135*(1-abs(j/3-1)),2) for j in range(7)],1.34,reed,5)
        b(cap(q+.164,.905,2.1),1.46,ruby,7,4)
    section('Crossed throat cloth')
    def scarf(a,v,d=0):
        front=cos(a)
        top=172+41*front+9*front**2+4*sin(3*a)
        bottom=228+24*front+3*sin(a*5)
        z=top+(bottom-top)*v
        rr=3.1*cos(4*pi*v+.68*sin(a*5))+2*sin(a*3+v*5)
        return (56+18*v+2*sin(v*pi)+rr+d)*sin(a),-(63+20*v+rr+d)*front,z
    grid(lambda u,v:scarf(u*tau,v),52,18,hood,True)
    for h,c,r in [(0,blackplum,3),(.37,indigo,3),(.67,blackplum,2.5),(.94,aubergine,3)]:
        l([scarf(tau*i/62,h,1) for i in range(62)],r,c,7,True)
    for s in (-1,1):
        p=[(s*x,y,t) for x,y,t in [(45,43,171),(59,12,181),(61,-30,196),(39,-61,216),(15,-72,232),(-12,-79,243+s*4)]]
        l(p,[7,9,10,11,11,7],hood,12,False,4)
        l([(x+s*3,y-6,t-5) for x,y,t in p],[.5,2,2,2,2,1.4],plum,6,False,4)
    section('Chest')
    bust=shape([(211,43,43),(219,75,54),(238,129,71),(274,124,80,0,-3,1.4),(305,117,84,0,-3,2.4),
           (332,103,84,0,-4,2.6),(351,99,81,0,-2,2.8),(368,101,80,0,-1,3.5),(379,94,77,0,0,2.2),
           (390,90,75),(421,90,76)],indigo,48,2,8)
    for s in (-1,1):
        for a in (.96,2.2):
            ps=[bust(s*(a+.08*sin(t*.022)),t,1.21) for t in range(242,390,5)]
            l(ps,1.25,blackplum)
            stitch(ps,cognac,.76)
        stitch([bust(pi+s*.05,t,1.37) for t in range(254,396,7)],needle)
    l([bust(pi,t,.96) for t in range(258,396,6)],2.14,blackplum)
    section('Overlapping lapel')
    lap=profile([(242,.37),(266,.12),(294,-.32),(325,-.535),(349,-.633),(372,-.695),(392,-.68)])
    lapel2=profile([(242,1.4),(263,1.46),(289,1.15),(310,.79),(335,.32),(369,-.25),(392,-.434)])
    def lapel(u,t,d=0):
        a=lap(t)[0]*(1-u)+lapel2(t)[0]*u
        return bust(a,t,4+1.8*sin(u*pi)+d)
    grid(lambda u,v:lapel(u,242+150*v),18,38,aubergine)
    for u,c in [(0,ochre),(1,blackplum)]:
        l([lapel(u,t) for t in range(246,393,3)],3.16,c,7)
        stitch([lapel(.055+.89*u,t,2) for t in range(246,393,5)],needle,1.19)

    # Tangled staples follow four nested rolls. Each staple returns over its
    # own core, giving the collar an irregular silhouette from the rear.
    def staple(p,u,n,v,w,c):
        q=rng.uniform(-.42,.42)
        begin=rng.uniform(-1.3,1)
        twist=rng.choice([-1,1])*rng.uniform(2.5,5.6)
        b(p,(w*.97,w,w*1.14),c,7,4,(q,1.2*q,begin))
        lock=[]; glint=[]
        for i in range(10):
            t=i/9
            a=begin+t*twist
            r=(.83-.49*t)*w
            fore=w*(.46+.47*sin(t*pi)+.23*t)
            d=u*(cos(a)+q*sin(a))+v*(sin(a)+.72*(t-.5))
            lock.append(p+n*fore+d*r)
            glint.append(p+n*(fore+.23*w)+d*r*.82)
        l(lock,[w*(.18+.19*sin(i*pi/9)) for i in range(10)],rng.choice([cream,butter,butter]),5)
        if begin>.47:l(glint,[w*(.072+.035*sin(i*pi/9)) for i in range(10)],milk,4)
    section('Curled fleece collar')
    def mantle(a,v,h=0):
        c=cos(a)
        shape=6*sin(8*a+.7*v)+2*sin(17*a+2*v)
        x=(70+84*v+shape+h)*sin(a)
        y=-(71+33*v+shape*.55+h)*c
        t=198+64*v+5*sin(7*a)+max(0,c)**2.4*(54-46*v)+8*sin(14*a)*v
        return Vector((x,y,t))
    grid(lambda u,v:mantle(u*tau,v),64,9,biscuit,True)
    for i,(v,n,w) in enumerate([(0,28,12),(.36,35,13),(.67,40,14),(.994,48,13)]):
        path=[mantle(tau*k/n,v) for k in range(n)]
        l(path,w,biscuit,7,True)
        for k in range(n):
            a=tau*(k+.28*(i%2)+rng.uniform(-.18,.18))/n
            p=mantle(a,v+rng.uniform(-.06,.06))
            u=(mantle(a+.003,v)-mantle(a-.003,v)).normalized()
            down=(mantle(a,v+.01)-mantle(a,v-.01)).normalized()
            normal=u.cross(down).normalized()
            if v>.95:normal=(normal+down*.57).normalized()
            w0=w*rng.uniform(.8,1.22)
            staple(p+normal*(.45*w0),u,normal,normal.cross(u),w0,rng.choice([cream,biscuit,cream,butter]))
    l([mantle(pi+j*.061,-.03) for j in range(-19,20)],10.6,cream,8)
    for i in range(-9,10):
        p=mantle(pi+i*.11,-.03)
        b(p,(9.71,10.57,12.58),cream if i%2 else butter,6,4,(.25,.25*i,0))
    section('Riding breeches')
    brown='51332b'
    shape([(393,78,59),(419,85,61),(464,89,69),(498,88,60),(525,78,51),(570,58,33),(627,29,25)],brown,32,2)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' leg')
        def wrinkle(x,y,t,a,d):
            g=exp(-((t-768)/64)**2)
            return x,y,t+g*(10*cos(3*a+.077*t)+4*sin(4*a-.16*t))
        leg=shape([(433,33,44,40*s,1,1.6),(466,43,57,47*s,4,1.8),(521,51,59,51*s,3,2),
                   (599,54,60,55*s,1,2.4),(654,53,57,55*s,2,2),(703,53,56,s*57,2,2.7),
                   (745,57,61,s*60,-1,4.4),(763,52,55,61*s,-3,4.9),(778,46,53,s*63,-3,4.1),
                   (792,48,47,63*s,-2,3.8),(802,41,38,64*s,0,3.1),(817,33,34,s*65,1,2.3),
                   (833,28,30,s*65,0,1.2)],brown,30,2,7,wrinkle)
        l([leg(s*1.51,t,.57) for t in range(456,822,7)],1.36,leather)
        section(side+' ankle boot')
        boot=shape([(808,32,34,s*65,0,.7),(822,37,42,s*65,0,1),(839,36,39,s*65,1,1.5),
                    (848,30,32,s*65,-2,2.5),(857,34,32,s*65,-2,2.2),(866,28,30,s*65,-4,1.5),
                    (877,30,34,s*65,-4,1.6),(889,26,34,s*65,-5,1.6),(901,25,30,s*65,-5,1)],leather,28,2,6)
        for a in (.27,1.43,2.81):
            path=[boot(s*a,z,1.14) for z in range(822,897,6)]
            l(path,1.41,saddle,5)
            stitch(path,lace,.74)
        section(side+' boot fleece')
        loop(boot,823,8.3,biscuit,1.31,26)
        for j in range(18):
            a=tau*j/18
            p=boot(a,823+sin(a*5),1.7)
            w=rng.uniform(8.7,12)
            b(p,(w,w,w*1.49),rng.choice([cream,cream,biscuit,butter]),8,5,(.16,.46*sin(2*a),a))
            l([Vector(p)+Vector((sin(a)*w+cos(a)*(5*cos(t)),sin(a)*(5*cos(t))-cos(a)*w,7*sin(t))) for t in range(6)],2.1,butter,5)
        section(side+' walking shoe')
        def foot(x,y,z): return (s*(65+1.105*x-.195*y),y+.116*x,z)
        rows=[(-113,3,904,913,925),(-108,15,897,912,925),(-101,23,890,912,925),(-93,29,885,911,925),
             (-70,31,884,911,925),(-45,27,877,909,922),(-29,25,864,904,916),(-18,24,863,902,913),
             (0,24,871,904,916),(18,24,878,906,917),(26,16,886,907,917),(29,5,893,908,918)]
        def sole(y,w,t,m,h):
            return [foot(x*w,y,z) for x,z in [(-1,m),(-1.04,h-3),(-1,h),(1,h),(1.04,h-3),(1,m)]]
        for j in range(len(rows)-1):
            q=[sole(*row) for row in rows[j:j+2]]
            skinmesh(q[0]+q[1],[(k,(k+1)%6,(k+1)%6+6,k+6) for k in range(6)]+([(5,4,3,2,1,0)] if j==0 else [])+([(6,7,8,9,10,11)] if j==len(rows)-2 else []),soles)
        for j in (-1,1):
            ps=[foot(j*w,y,m+1) for y,w,t,m,h in rows]
            l(ps,2.2,saddle,6,False,2)
            stitch(ps,lace,.73)
        for y,w in [(-4,22),(10,22),(19,20)]:
            box(xyz(foot(0,y,916)),(w*U*2,15*U,20*U),leather,U*2,(0,0,s*.117))
        def upper(u,v):
            j=min(len(rows)-2,int(v*(len(rows)-1)))
            g=v*(len(rows)-1)-j
            y,w,t,m,h=[a+(bp-a)*g for a,bp in zip(rows[j],rows[j+1])]
            a=tau*u
            return foot(w*sin(a),y,m-(m-t)*max(0,cos(a))**.81+min(0,cos(a))*2)
        grid(upper,24,14,leather,True,True)
        for k in (-1,1):
            ps=[foot(x*k,y,z) for x,y,z in [(21,18,899),(23,11,890),(24,-6,878),(22,-22,886),(25,-30,901)]]
            l(ps,1.1,cognac,6,False,3)
        for v in (.35,.46):
            l([upper((i/24-.5)*.49,v) for i in range(25)],1.23,cognac,6)


    # Lower panels have a common offset at the belt and different trajectories
    # towards the lap. The back seam separates symmetrically below the seat.
    spread=profile([(404,91,77,0),(423,96,81,1),(460,113,91,1),(501,124,103,1),
                    (555,132,110,2),(613,143,118,3),(680,155,125,4),(753,168,132,6),
                    (801,177,139,7),(842,186,145,8)])
    front=profile([(405,-.648),(441,-.589),(496,-.414),(542,-.279),(579,-.126),(646,-.022),(708,.012),(830,.012)])
    def limits(s,t):
        x=max(0,(t-569)/261)
        y=max(0,(t-535)/295)
        return front(t)[0]+s*(.004+.487*x**1.25),s*(pi-.004-.485*y**1.05)
    def fall(s,u,t,d=0):
        start,end=limits(s,t)
        a=start+u*(end-start)
        k=(t-405)/425
        z=t+k**2*(10-52*(abs(cos(a))**4)-12*cos(a)-22*(abs(u-.5)*2)**8)
        w,h,y,*_=spread(z)
        q=(sin(9*a+.009*t)*1.2+sin(5*a-.018*t))*(.62+1.5*sin(k*pi))
        return Vector(((w+d+q)*sin(a),y-(h+d+q)*cos(a),z))
    def shoots(f,width,height,hand=1):
        # The stems branch alternately. Couched red strokes run up both edges.
        def p(x,t,d):return f(hand*x*width,-height*t,d)
        def x0(t):return 5*sin(t*5.2)+t*8
        l([p(x0(i/26),i/26,1.69) for i in range(27)],[1.8-i*.049 for i in range(27)],reed,6)
        def tip(a,b,d):return p(a,b/205,d)
        leaf(tip,x0(.82),168,18,202,2.4,ruby,1.3,4.2)
        leaf(tip,x0(.79),161,-7,188,1.9,carmine,1.22,-2.8)
        for j in range(9):
            t=.025+.083*j
            sign=1 if j%2 else -1
            r=(33-1.6*j)*sign
            y=t+.195-.014*j
            x=x0(t)
            v=x+r
            l([p(x,t,1.3),p(x+r*.26,t+.04,1.5),p(x+r*.62,y-.014,1.47),p(v,y,1.31)],[1.19,1.11,1.04,.36],reed,5,k=3)
            def frond(a,b,d):return p(a,b/205,d)
            leaf(frond,x+r*.23,(t+.029)*205,v,y*205,2.04,ruby,1.45,3.1*sign)
            leaf(frond,x+r*.51,(y-.041)*205,v-4*sign,(y-.037)*205,1.75,carmine,1.33,1.9*sign)
            if j in (0,2,5,8):
                leaf(frond,x+r*.46,(y-.031)*205,v-9*sign,(y+.049)*205,1.95,reed,1.55,4.21*sign)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' lined skirt')
        # Continuous edge walls turn the lining under both split edges.
        n=34
        rows=34
        w=2*(n+1)
        verts=[]; faces=[]; cols=[]
        for j in range(rows+1):
            t=405+425*j/rows
            verts.extend(fall(s,i/n,t) for i in range(n+1))
            verts.extend(fall(s,i/n,t,-5) for i in range(n,-1,-1))
        for j in range(rows):
            for i in range(w):
                a=j*w+i
                b1=j*w+(i+1)%w
                faces.append((a,b1,b1+w,a+w))
                cols.append((aubergine if s>0 else indigo) if i<n else leather if i in (n,w-1) else lining)
        for t in (0,rows*w):
            for i in range(n):
                faces.append((t+i,t+i+1,t+w-i-2,t+w-i-1))
                cols.append(leather)
        skinmesh(verts,faces,cols)
        section(side+' skirt piping')
        for q in (0,1):
            begin=533 if q else (405 if s>0 else 569)
            l([fall(s,q,t) for t in range(begin,832,5)],3.17 if q==0 else 2.85,ochre,6)
            if q==1 and s>0:
                l([fall(s,1,t) for t in range(405,540,6)],2.61,blackplum,6)
            stitch([fall(s,q+(1-2*q)*.018,t,1.55) for t in range(418,829,8)],needle,.87,10)
        l([fall(s,i/62,830,.13) for i in range(63)],3.47,ochre,7)
        stitch([fall(s,i/44,820,1.36) for i in range(45)],needle,.91,12)
        section(side+' scarlet shoots')
        for q in (0,1):
            def seeds(x,t,d=0):
                k=.122+x/420
                return fall(s,k if q==0 else 1-k,t,d)
            shoots(lambda x,z,d:seeds(x,814+z,d),.83,245,1)
            shoots(lambda x,z,d:seeds(62+x,815+z,d),.65,68,1)

    section('Five hammered buttons')
    for t in (311,341,374,451,497):
        if t<400:
            a=lap(t)[0]+.14
            p=Vector(bust(a,t,9.3))
        else:
            a=limits(1,t)[0]+.19
            p=fall(1,.19/(pi-limits(1,t)[0]),t,5.6)
        radial=Vector((sin(a),-cos(a),0))
        tangent=Vector((cos(a),sin(a),0))
        def disk(x,z,d):return p+tangent*x+radial*d+Vector((0,0,z))
        l([disk(-12,0,-1),disk(0,0,-1),disk(15,0,-1)],[1.1,3.8,1.3],leather,7)
        b(p,(9.1,5.4,9.1),amber,12,8,(0,0,a))
        l([disk(7.72*sin(i*tau/20),7.72*cos(i*tau/20),2.6) for i in range(20)],1.42,gold,7,True)
        b(disk(0,0,4),(4.5,2.4,4.5),gold,10,6,(0,0,a))
    section('Saddle belt')
    def belt(a,t,d=0):
        q=(t-386)/42
        return Vector(((98+4*q+d)*sin(a),-(87+4*q+d)*cos(a),t+3*sin(a+1.25)))
    grid(lambda u,v:belt(u*tau,386+42*v),52,4,leather,True)
    for t in (386,428):
        l([belt(i*tau/54,t,.62) for i in range(54)],2.55,cognac,6,True)
        stitch([belt(i*tau/54,t+(4 if t==386 else -4),1.2) for i in range(55)],lace,.83,10)
    def tab(u,v,d=0):return belt(-.17+(.99-.073*abs(v)**2)*u,407+17*v,d+4)
    grid(lambda u,v:tab(u,v*2-1),20,4,cognac)
    for v in (-1,1):
        l([tab(i/17,v) for i in range(18)],1.66,saddle,5)
    l([tab(1,i/7) for i in range(-7,8)],1.8,saddle,6)
    for a in [-.76,-.58,-.38,-.16,.06,.29,.51,.68]:
        e=(0,0,a)
        p=belt(a,407,4.4 if a>-.17 else .4)
        b(p,(3.4,1.81,3.4),soles,9,6,e)
    # Creases beside the keeper show where the leather turns on itself.
    for a in [-1.52,-1.47,-1.12,-.93,-.9,.61,.66,.69,1.32,1.37,2.63,2.67,3.11]:
        f=1 if a<0 else -1
        z=388 if rng.random()<.5 else 424
        h=1 if z<400 else -1
        d=5 if .54<a<.7 else 1.33
        l([belt(a,z,d),belt(a+.016*f,z+h*6,d),belt(a+.08*f,z+h*15,d)],[.31,1.18,.21],saddle,4,k=2)
    section('Rolled brass buckle')
    xy=[(-27,-16),(-25,-22),(-19,-24),(19,-24),(25,-22),(27,-16),(27,16),(25,22),(19,24),
        (-19,24),(-25,22),(-27,16)]
    l([(x+10,-98+.003*x*x,t+410) for x,t in xy],4.22,gold,9,True,2)
    for s in (-1,1):l([(10+4*s,-96,410+24*s),(10-4*s,-96,410+24*s)],5.2,amber,9)
    l([(-20,-100,410),(-15,-103,410),(-7,-102,410),(-2,-95,410)],2.7,gold,8,False,3)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' sleeve')
        def sleevefold(x,y,t,a,h):
            k=exp(-((t-368)/53)**2)
            q=4.5*sin(2*a+.13*t)*k
            return x+q*sin(a),y-q*cos(a),t+7*k*sin(a*3+.081*t)-7*max(0,(t-440)/40)*s*sin(a)
        sleeve=shape([(241,22,28,102*s,0,1.1),(252,40,44,s*111,0,1.5),
                      (275,46,54,118*s,0,1.6),(305,40,51,127*s,0,1.6),
                      (329,39,45,135*s,2,2.5),(349,43,47,142*s,4,3.3),(365,41,43,146*s,4,4.2),
                      (383,37,44,152*s,0,3.5),(396,41,47,156*s,-1,2.2),(425,39,47,161*s,-7,1.9),
                      (459,38,44,166*s,-13,.8),(480,37,44,169*s,-17,1)],indigo,28,2,6,sleevefold)
        loop(sleeve,478,3.76,ochre,1.32)
        stitch([sleeve(i*tau/36,470,1.45) for i in range(37)],needle,.93,10)
        section(side+' cuff shoots')
        shoots(lambda x,z,d:sleeve(s*(1.08+x/43),471+z,d),.89,102)
        section(side+' hand')
        wrist=shape([(450,20,20,s*168,-16),(473,18,19,s*168,-21),(491,17,20,168*s,-22),
                (514,21,24,168*s,-26),(530,19,23,168*s,-27),(542,14,18,167*s,-27)],night,22,2)
        def hand(u,w,z):
            return s*(168+u*.44+.898*w),-27+.898*u-.44*w,z
        for j,h in enumerate((579,588,583,574)):
            t=j*10.65-15.98
            p=[hand(t*.88,0,525),hand(t,1.5,540),hand(t,1,558-j*.6),
               hand(.98*t,-5,h-8),hand(.95*t,-13,h)]
            l(p,[6.23,6,5.72,5.19,4.16],night,8,False,3)
            b(p[-1],4.28,night,9,5)
            b(p[1],(5.96,5.64,6.42),plum,8,5)
        p=[hand(-9,-7,502),hand(-16,-13,519),hand(-19,-19,534),hand(-17,-21,555)]
        l(p,[11.8,9.5,7.63,5.72],night,9,False,3)
        b(p[-1],5.73,night,9,6)
        for i in range(94):
            b(wrist(rng.random()*tau,rng.uniform(470,536),.16),rng.uniform(.43,.88),rng.choice([star,plum,groove]),5,3)
        section(side+' crescent')
        l([wrist(s*(1.08+.577*sin(i*.225)),514+12.65*cos(i*.225),1.27) for i in range(-10,11)],
          [3.63*cos(i*pi/20)+.28 for i in range(-10,11)],edge,7)
