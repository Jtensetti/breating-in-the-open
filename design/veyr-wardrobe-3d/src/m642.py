"""642 · The Bell Singer. Crane head, open throat and a single falling vine."""
from form import *
from m611 import (pt, ball3, cord, sweep, binding, rows3, grid, params,
                  surface, leaf, feather, stitch)

def patch(f,n,m,c,closed=False):
    grid([[f(i/n,j/m) for i in range(n if closed else n+1)]
          for j in range(m+1)],c,closed,False)

def edge(f,r,c,n=36,ringed=False):
    cord([f(i/n) for i in range(n if ringed else n+1)],r,c,5,ringed)

def build():
    rng=random.Random(642)
    charcoal=mat('Black hackles','211d26',.0,.62)
    shadow,ash,slate,iron='16141b','363038','4d4345','736863'
    ruby=mat('Vermilion crown','bf271c',0,.66)
    wine,scarlet,sienna='711a1b','e54729','912419'
    iris=mat('Amber iris','ffb732',.14,.28)
    obsidian=mat('Jet pupil','0f0b12',.0,.21)
    gold=mat('Gilt bronze','ba7b38',.55,.37)
    glint=mat('Worn gold edge','f9c271',.54,.34)
    thread=mat('Pale silk embroidery','fad492',.16,.52)
    plumage=mat('Dove white','dfccc1',0,.74)
    ivory,white,pale,clay,smoke='f3e5d7','fff3df','cbb7ae','9d857a','857370'
    talon,scute,earth='8d654c','c09472','55382e'
    horn=mat('River claw','3d2c2d',.02,.37)
    bill=mat('Polished culmen','a2714b',.09,.41)
    beak,nares,straw='634235','312120','d6a467'
    skin=mat('Ochre shoulder','bf7952',.0,.59)
    linen=mat('Unbleached robe','e0c7a6',0,.75)
    oat,sand,welt,buff='f0dbbb','c6a381','af8057','f5dfc2'
    blue=mat('Vesper silk','2a2a46',.0,.57)
    navy,lapis,ink='23233c','414066','141427'

    # The dark throat has its own mesh for a later breathing target.
    section('Black singing throat')
    neck=[(674,29,34,0,-12),(697,32,35,0,-13),(719,30,34,0,-12),
          (746,25,30,0,-7),(772,21,24,0,6),(795,19,23,0,14),
          (815,21,25,0,13),(829,23,28,0,5),(842,25,33,0,3),
          (848,13,16,0,1),(852,6,9,0,1)]
    rows3(neck,charcoal,32,10,.019)
    for k in range(4):
        for i in range(17):
            a=tau*(i+.33*k)/17
            n=Vector((sin(a),-cos(a),0))
            z=703+35*k
            p=surface(neck,a,z+19,-2.62)
            q=surface(neck,a+.054*sin(i),z-23+4*sin(2.6*i),2.72)
            feather(p,q,6.47,[ash,charcoal,shadow,charcoal,ash][i%5],n*4.74,n,None,.48)
    for i in range(-5,6):
        a=.209*i
        n=Vector((sin(a),-cos(a),0))
        feather(surface(neck,a,748,-3),surface(neck,.44*a,677+4*abs(i),5),6.21,
                ash if i%2 else charcoal,n*6.5,n,slate)

    section('Head and cheek fans')
    ball3((0,-4,851),(35,52,36),charcoal,26,15)
    ball3((0,20,842),(30,33,32),ivory,24,14)
    for s in (-1,1):
        for j in range(12):
            a=j/11
            p=(s*(11+17*a),-43+33*a,844+25*a)
            q=(s*(21+9*a),36+23*a,804+45*a)
            feather(p,q,8.52,[ivory,white,pale,ivory][j%4],(s*12,2,-1),(s,-.29,0),ivory,.52)
        for j in range(6):
            a=j/5
            feather((s*18,-39,842+12*a),(s*(35+3*a),11+15*a,832+24*a),
                    6.43,white if j%2 else ivory,(s*7,1,1.3),(s,-.48,0),pale,.54)
        for j in range(5):
            feather((s*4,-45,848+j*2),(s*(18+4*j),-13+6*j,866+j*2),7.3,
                    charcoal,(s*6,-9,4),(s*.6,-.81,.1),ash,.61)
    section('Saffron eyes')
    for s in (-1,1):
        p=Vector((s*14,-44,853))
        n=Vector((s*.683,-.73,.02))
        ball3(p,(11.5,12.5,12.1),shadow,17,11)
        ball3(p+n*6.11,(7.97,8.26,8.31),iris,16,10)
        ball3(p+n*9.84,(5.83,6.1,5.97),obsidian,14,9)
        ball3(p+n*15.51+Vector((-1.4,0,2.38)),1.44,white,8,6)
        ball3(p+n*15.24-Vector((-.9,0,1.77)),.63,white,7,5)
        sweep([(s*x,y,z) for x,y,z in [(7,-58,852),(15,-55,860),
               (23,-49,865),(31,-33,860),(32,-30,855)]],[.93,2.21,2.75,2,.56],ash,7)
    section('Decurved bill')
    # Both halves share the same swept mouth line from gape to point.
    billrows=[(-136,.29,798,.71,.25),(-133,1.75,804,3.8,1.11),
        (-124,3.69,813,5.11,2.98),(-108,6.41,823,7.63,4.52),
        (-87,9.12,831,10.36,5.11),(-65,12.42,836,12.23,6.88),
        (-54,15.41,837,12.69,8.37),(-37,17.41,838,10.62,8.28)]
    for k in (0,1):
        pts=[]
        for y,w,z,topdepth,depth in billrows:
            h=-depth if k else topdepth
            pts.append([(w*cos(pi*j/14),y,z+h*sin(pi*j/14)**.81-.72*k) for j in range(15)])
        grid(pts,lambda i,j:beak if i==0 or k else bill if j<5 or j>8 else 'c69063')
    for s in (-1,1):
        cord([(s*w,y,z-.23) for y,w,z,h,b in billrows],[.16,.33,.51,.73,.96,1.21,1.34,.68],nares,6)
        ball3((s*10.56,-70,841.45),(1.6,10.56,2.08),nares,11,7,(.32,0,-s*.08))
        sweep([(s*x,y,z) for x,y,z in [(10,-63,842),(15,-53,842),(17,-45,843),(17,-37,844)]],
              [1.01,1.9,1.61,.12],straw,6)
    section('Red crown')
    ball3((0,3,871),(27,40,16),wine,21,11)
    for i in range(-7,8):
        a=i/7
        p=(a*31,-49+17*a*a,859+8*abs(a))
        q=(a*25,32+8*abs(a),884-14*a*a)
        feather(p,q,6.32,[ruby,wine,scarlet,ruby][i%4],(a*7,-1,18-6*a*a),(a*.45,-.2,1),sienna,.65)
        feather((a*24,7,877),(a*28,49,846+22*a*a),6.42,
                ruby if i%3 else wine,(a*6,7,9),(a*.29,.97,.18),scarlet)
    for i in range(-5,6):
        feather((i*3,-49,854+abs(i)),(i*3.93,-10,889-abs(i)),
                4.9,ruby if i%2 else sienna,(1,-4,2),(0,-.8,.4),scarlet,.65)
    section('Trailing crest')
    for i,(dx,dy,z,h) in enumerate([(-67,110,893,26),(-84,126,862,25),(-86,118,837,20),
                 (-73,102,815,15),(-57,96,807,10),(-46,86,824,14),(-21,102,912,21),
                 (-8,74,910,16),(15,88,908,11),(-46,119,887,17),(-62,131,866,14)]):
        p=Vector((-8,17,877-i%3))
        q=Vector((dx,dy,z))
        t=(q-p).normalized()
        a=t.cross(Vector((.79,.61,.09))).normalized()
        n=a.cross(t)
        rows=[]
        for j in range(16):
            u=j/15
            g=sin(pi*u)
            point=p.lerp(q,u)+Vector((.21*dx,.067*dy,h+max(0,(879-z)*.53)))*g
            w=8.33*(.15*(1-u)+g**.81+.011)
            rows.append([point+w*(a*sin(k*tau/6)+.52*n*cos(k*tau/6)) for k in range(6)])
        grid(rows,[slate,ash,iron,shadow,ash,pale][i%6])
        cord([r[0] for r in rows],[.33+.56*sin(pi*j/15) for j in range(16)],pale if i%2 else charcoal,4)

    section('Waist and shoulders')
    body=[(378,44,47,0,5),(441,61,51,0,3),(492,63,53,0,4),(546,54,49,0,2),
          (610,56,52,0,-2),(654,62,54,0,-4),(704,61,48,0,-2),
          (720,54,41,0,1),(735,26,27,0,0)]
    rows3(body,clay,36)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' tarsus and talons')
        x=s*53
        shank=[(14,11,15,x,1),(27,14,18,x,2),(44,10,12,x,4),
               (74,8,9,x,5),(114,10,11,x,5),(134,14,16,x,7),(162,19,21,x,6)]
        rows3(shank,talon,20)
        for z in range(32,143,9):
            w,h,d,y=params(shank,z)
            binding((d,y,z),w-.83,h-.9,1.72,earth,16)
            ball3((d,y-h+1,z+3.45),(w*.76,2.45,3.88),scute,8,5)
        for j,(xx,yy) in enumerate([(14,-89),(36,-52),(-35,-48),(1,54)]):
            v=Vector((xx*s,yy,0))
            w=v.normalized()
            lateral=w.cross(Vector((0,0,1)))
            def toe(t,z):
                return Vector((x,4,z))+v*t+lateral*(sin(t*pi)*(-4 if j==2 else 4))
            base=[toe(t,z) for t,z in [(0,28),(.2,22),(.44,14),(.68,10),(.82,10),(1,12)]]
            sweep(base,[12.1,11,9.51,8,9,7.62],talon,8,2)
            count=10 if not j else 7
            for i in range(1,count):
                t=i/count
                centre=toe(t,10+17*(1-t)**2.4+1.4*t)
                r=11-3.1*t
                pts=[centre+r*(lateral*cos(pi*k/6)+Vector((0,0,sin(pi*k/6)))) for k in range(7)]
                cord(pts,1.51,earth,4)
                cord([v+w*2.15 for v in pts[1:-1]],1.11,scute,4)
            p=base[-1]
            sweep([p-w*3,p+w*4+Vector((0,0,1)),p+w*13+Vector((0,0,-1)),
                  p+w*19+Vector((0,0,-6)),p+w*22+Vector((0,0,-11.5))],[6.5,7.3,5.3,3.1,.42],horn,9)
            sweep([p+Vector((0,0,7)),p+w*9+Vector((0,0,6)),p+w*17+Vector((0,0,1))],[1,1.08,.22],clay,5)

        section(side+' gathered undertrousers')
        leg=[(132,17,21,s*53,4),(137,31,37,s*53,4),(146,42,46,s*53,4),
          (161,45,51,s*54,4),(194,44,50,s*53,3),(264,39,47,s*52,1),
          (331,39,46,s*49,2),(398,37,43,s*43,4),(463,31,40,s*34,5)]
        rows3(leg,sand,36,9,.087)
        binding((53*s,4,137),29,33,2.3,welt)
        section(side+' exposed shoulder')
        shoulder=[(612,23,22,s*101,0),(639,24,26,s*99,0),(665,25,28,s*94,1),
                  (692,23,30,s*88,1),(709,17,24,s*84,1),(719,8,14,s*82,2)]
        rows3(shoulder,skin,24)
        sweep([(s*41,0,686),(s*58,0,683),(s*73,1,685),(s*92,1,677)],
              [18,20,20.2,17.4],skin,12)
        ball3((s*91,-1,685),(23,31,32),skin,20,12)
        section(side+' folded wing')
        root=[(416,20,29,s*151,7),(467,31,35,s*150,7),
              (520,32,38,s*140,5),(574,31,36,s*127,3),
              (611,26,33,s*113,0),(644,22,30,s*102,0),(655,16,22,s*100,0)]
        rows3(root,smoke,26)
        def vane(p,q,w,c,bend,n,shaft=None):
            def mirror(v):return (s*v[0],v[1],v[2])
            feather(mirror(p),mirror(q),w,c,mirror(bend),mirror(n),shaft,.47)
        section(side+' black primaries')
        for f in (-1,1):
            for i in range(7):
                a=i/6
                vane((131+29*a,17*f,486-29*a),(127+24*a,f*24+12,407-182*a+9*sin(i)),
                     14.32,[ash,shadow,charcoal,slate][i%4],(15+19*a,f*9,8),(.42*a,f,0),iron)
        for i in range(7):
            a=i/6
            vane((151+14*a,43*a-21,494),(142+18*a,62*a-22,310-67*a),
                 16.66,[ash,charcoal,shadow][i%3],(24,7,0),(1,a*.35,0),slate)
        for f in (-1,1):
            section(side+(' front coverts' if f<0 else ' rear coverts'))
            for k,(z,h,x,wid,pnt) in enumerate([(532,417,125,61,83),(582,475,115,74,86),
                                                (624,536,94,83,91),(652,587,85,81,75),
                                                (666,616,81,56,47)]):
                for i in range(7):
                    a=i/6
                    vane((x+25*a,f*(26-13*a),z-31*a),
                         (x+wid*a,f*(45-21*a)+7,h-a*pnt-11*sin(8*a)),
                         15.68-k*.81,[plumage,pale,'c6b3ac',ivory,'d9c6bc'][(i+k+1)%5],
                         (7,f*16,0),(.38*a,f,0),white if i%3 else pale)
        section(side+' leading edge')
        for i in range(9):
            a=i/8
            vane((94+49*a,0,650-129*a),(133+59*a,9+7*a,575-198*a),
                 18,pale if i%2 else plumage,(11,0,0),(1,0,0),ivory)

        # Small scapular vanes tile the outboard face. The folded joint
        # is deliberately narrower here than the front and back rows.
        for j in range(5):
            for i in range(6):
                a=(i-2.5)*.49+.15*sin(j*2.7)
                n=Vector((cos(a),sin(a),0))
                z=649-47*j-18*abs(a)
                x,y,c,d=params(root,z)
                p=Vector((s*c,d,z))+n*(x-3)
                z2=z-93-11*cos(2*i+1.23*j)
                x2,y2,c2,d2=params(root,z2)
                q=Vector((s*c2,d2,z2))+n*(x2+13)
                q.x+=3*j
                vane(p,q,15.88,[plumage,'c3aba0',pale,'b6a49f',ivory,'d9c4b8'][(i+j*2)%6],n*11.2,n,ivory)
    section('Tail socket')
    ball3((0,64,410),(16,29,20),plumage,20,11)
    section('Long graded tail')
    for k in range(4):
        for i in range(-5,6):
            a=i/5
            feather((i*2.7,85+k*1.1,423+2*k),
                    (a*(56-5*k),174-18*a*a-12*k,138+89*a*a+k*51),15.41-k*1.12,
                    ([shadow,ash,charcoal][i%3] if k==0 else [iron,smoke,clay][i%3]
                     if k==1 else [pale,plumage,ivory][i%3]),(a*7,22,14),
                    (a*.42,1,0),clay if k<2 else white,.43)

    # The upper robe is assembled from four panels. The low wrap crosses
    # below the vibrating throat. Upper edges stop short of the exposed arms.
    dress=[(493,81,69,0,3),(520,73,61,0,3),(561,64,59,0,1),
           (584,64,59,0,0),(604,69,61,0,-1),(634,74,67,0,-3),
           (660,78,71,0,-4),(686,81,68,0,-4),(711,75,63,0,0),
           (729,62,54,0,3),(748,45,46,0,5),(764,40,44,0,5)]
    def cut(a,z,d=0):
        q=exp(-((z-570)/32)**2)
        r=d+1.37*cos(9*a+.028*z)+1.19*sin(7*a+.036*z)+q*2.37*cos(4*a+.147*z)
        return Vector(surface(dress,a,z,r))
    def opening(z):
        return .011+1.132*max(0,(z-663)/100)**1.11
    def seam(z):
        return pi/2-.511*sqrt(max(0,1-((z-680)/56)**2))
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' robe bodice')
        for back in (False,True):
            def front(u,v,d=0):
                z=501+262*v
                gap=0 if back else opening(z)
                a=gap+(seam(z)-gap)*u
                return cut(s*(pi-a if back else a),z,d)
            patch(front,18,27,linen)
            edge(lambda v:front(0,v,1.04),1.71,sand,29)
            edge(lambda v:front(.996,v,1.12),1.42,welt,29)
            edge(lambda u:front(u,1,1.31),2.29,oat)
            if back:
                edge(lambda v:front(.032,v,1.61),.81,thread)
            else:
                edge(lambda v:front(.041,v,1.31),1.56,welt)
        section(side+' shoulder binding')
        def rim(a,v,d=0):
            q=cos(a)
            x=96-27*q+v*5.12
            y=(34+4.71*v+d)*sin(a)
            z=678+39*q+7.13*sin(2*a)-v*6
            return Vector((s*(x+d),y,z))
        patch(lambda u,v:rim(tau*u,v),40,4,linen,True)
        for k,r,c in ((0,3.54,oat),(.68,2.1,sand),(1,2.54,buff)):
            edge(lambda u:rim(tau*u,k,1.22),r,c,40,True)
        section(side+' crossed lapel')
        def lapel(u,v,d=0):
            z=661+101*v
            a=opening(z)+(u-.49)*(.241+.051*v)
            p=cut(s*a,z,3.75+1.86*sin(u*pi)+d)
            p.x-=s*7.7*(1-v)**3
            p.y-=(s+1)*2.44*(1-v)**2
            return p
        patch(lapel,6,22,oat)
        for k,r,c in ((0,2.09,welt),(.186,1.03,buff),(.82,1.36,sand),(1,2.36,buff)):
            edge(lambda v:lapel(k,v,.81),r,c,29)
        stitch([lapel(.922,i/27,1.62) for i in range(28)],thread,.71,6.17)
    section('Independent standing collar')
    def collar(a,v,d=0):
        q=1.078+a*(tau-2.156)
        return cut(q,740+22*v,2.46+2.17*sin(pi*v)+d)
    patch(collar,36,5,oat)
    for k in (0,1):
        edge(lambda u:collar(u,k,1.43),2.4,sand if not k else buff)
    section('Five gold bars')
    for i in range(5):
        h=663-24.3*i
        w=params(dress,h)[0]
        def clasp(x,z,d=0):
            return cut(asin(x/w),h+z,9.61+d)
        for s in (-1,1):
            p=clasp(s*21,0,-4.97)
            ball3(p,(6.14,7.77,6.15),gold,9,6)
            ball3(clasp(s*21,0,2.21),(3.25,2.32,3.44),glint,9,5)
            for k in (-1,1):
                cord([clasp(s*x,k*1.52,1.12) for x in (0,7,13,16,19)],1.26,gold,6)
        ball3(clasp(0,0,1.56),5.81,gold,9,6)
        ball3(clasp(0,0,6.51),2.71,glint,9,5)

    # A two-layer skirt opens around the fan, rather than passing under
    # the quills. The two hems rise to different points on the outside.
    skirt=[(118,121,96,0,6),(180,116,94,0,5),(228,112,92,0,5),
           (278,107,88,0,5),(330,101,83,0,4),(400,93,76,0,4),
           (469,86,69,0,3),(510,76,64,0,2),(554,66,59,0,1)]
    def cloth(a,z,d=0):
        h=min(1,max(0,(540-z)/390))
        r=d+(1.51+3.46*h)*(sin(10*a+.007*z)+.61*cos(6*a-.016*z))
        return Vector(surface(skirt,a,z,r))
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' split undercoat')
        def under(u,v,d=0):
            hem=135+33*sin(pi*u)+18*sin(2*pi*u)+9*s+2*cos(5*u)
            z=hem+(524-hem)*v
            fly=.098*(1-v)**1.27
            slit=.692*min(1,max(0,(470-z)/108))**.84
            return cloth(s*(fly+(pi-slit-fly)*u),z,d)
        patch(under,34,22,linen)
        for k in (0,1):
            edge(lambda v:under(k,v,1.72),2.27,welt,39)
            edge(lambda v:under(.029+.942*k,v,1.52),1.37,buff,39)
        for v in (0,.026):
            edge(lambda u:under(u,v,1.31),1.92,sand if not v else oat,39)
        section(side+' sloping overskirt')
        def overlap(u,v,d=0):
            hem=179+20*s+51*sin(pi*u)+79*u+113*u**4
            z=hem+(523-hem)*v
            fly=(.194-.046*s)*(1-v)-.093*s*v
            slit=.635*min(1,max(0,(470-z)/96))
            return cloth(s*(fly+u*(pi-slit-fly)),z,5.61+1.93*s+d)
        patch(overlap,34,24,linen if s<0 else oat)
        for v in (0,.038):
            edge(lambda u:overlap(u,v,1.24),2.16,sand if not v else welt,45)
        for u in (0,.036,.981,1):
            edge(lambda v:overlap(u,v,1.53),1.68,welt if u in (0,1) else buff,40)
        for j in range(16):
            p=overlap(.017,.068+j*.052,2.01)
            q=overlap(.027,.107+j*.052,1.69)
            leaf(p,q,2.66,thread,(0,-1,0),(0,-1,0))
        section(side+' side pleat')
        def pleat(u,v,d=0):
            a=s*(.366+1.98*u)
            t=515-v*(11+64*u+47*sin(pi*u))
            return cloth(a,t,d+7.13+1.69*sin(v*pi))
        patch(pleat,26,8,linen)
        edge(lambda u:pleat(u,1),2.19,sand)
        edge(lambda u:pleat(u,.879,1.12),1.26,thread)

    # A shallow inverted arch fills the gap above the quills. The open
    # centre leaves the socket, fan and trailing shaft ends unrestricted.
    section('Arched rear facing')
    def keyhole(u,v,d=0):
        x=(2*u-1)*39
        z=474-(35+42*(x/39)**2)*v-7*abs(x/39)**2
        y=78-.0058*x*x+2.55*sin(pi*v)+d
        return Vector((x,y,z))
    patch(keyhole,20,8,linen)
    edge(lambda u:keyhole(u,1,1.22),1.96,sand,20)
    edge(lambda u:keyhole(u,.904,1.46),1.17,thread,20)
    section('Indigo sash')
    def sash(a,v,d=0):
        z=502+60*v-11*cos(a)+6*sin(3*a+.18*v)
        return cut(a,z,9.34+d)
    patch(lambda u,v:sash(tau*u,v),48,8,navy,True)
    for j in range(5):
        def wrap(u,v,d=0):
            a=tau*u
            t=.09+j*.202+.295*(v-.5)+.095*cos(a+.51*j)+.063*sin(2*a+1.42*j)
            return sash(a,t,d+2.62+5*sin(pi*v)+1.74*sin(4*a+.77*j))
        patch(wrap,36,4,blue if j%2 else navy,True)
        edge(lambda u:wrap(u,.32,1.13),1.37,lapis,40,True)
        edge(lambda u:wrap(u,.97,.72),1.53,ink,42,True)
    section('Left sash knot and fringed ends')
    ball3((39,-72,533),(18,19,17),navy,17,10)
    for i in range(3):
        cord([(34+6*i+7*sin(a),-72+18*cos(a),532+16*sin(a))
             for a in (tau*j/28 for j in range(28))],3.71,lapis if i==1 else blue,6,True)
    for k in range(3):
        def ends(u,v,d=0):
            a=.527+.173*u+(.08+.058*k)*v-.12*k
            t=533-v*(261-71*k)+(u*9+5*sin(u*4))*v
            return cloth(a,t,17+11*k+2.25*sin(u*7)+d-8*k*exp(-(v/.19)**2))
        patch(lambda u,v:ends(2*u-1,v),14,17,blue if k%2 else navy)
        for v in (.87,.94,.987):
            edge(lambda u:ends(u*2-1,v,1.46),1.23,thread,16)
        for u in (-1,1):
            edge(lambda v:ends(u,v,1.19),1.63,lapis,22)
        for j in range(-8,9):
            p=ends(j/8,1)
            cord([p,p+Vector((.4,-1.7,-6)),p+Vector((rng.uniform(-1,2),0,-rng.uniform(10,17)))],[1.11,.98,.46],thread,5)

    # Front and back are one long reversible ribbon across the shoulder.
    # Its outside edge remains in front of the wing on the way down and
    # behind it on the return, leaving the elbow and tips independent.
    section('Falling blue panel')
    rails=[
        (0,130,-81,105,19),(.084,139,-89,157,24),(.161,125,-91,246,26),
        (.22,123,-91,319,27),(.30,108,-96,423,26),(.371,102,-89,546,26),
        (.43,81,-78,676,25),(.469,68,-55,733,19),
        (.5,62,0,752,18),(.532,66,54,732,20),
        (.574,78,77,674,25),(.646,99,93,535,27),(.71,110,101,421,27),
        (.793,114,91,328,28),(.891,125,91,224,25),(.95,136,88,162,20),(1,133,85,108,13)]
    def rail(t):
        j=0
        while j<len(rails)-2 and rails[j+1][0]<t:j+=1
        a,b,c,d=[Vector(rails[max(0,min(i,len(rails)-1))]) for i in (j-1,j,j+1,j+2)]
        v=(t-b[0])/(c[0]-b[0])
        return .5*(2*b+(-a+c)*v+(2*a-5*b+4*c-d)*v*v+(-a+3*b-3*c+d)*v**3)
    def stole(u,v,d=0):
        _,x,y,z,w=rail(v)
        phi=max(0,min(1,(v-.44)/.125))*pi
        h=1-min(1,min(v,1-v)/.28)
        a=1.64*h*cos(v*42)
        r=2.57*sin(7*u+v*9)+2.23*cos(4*u-21*v)+d
        return Vector((-x+w*u*cos(a),y-w*u*sin(a*.6)-r*cos(phi),
                       z+u*(21*cos(v*27)+9)*h+r*sin(phi)))
    for k,c in ((0,blue),(-3.3,navy)):
        patch(lambda u,v:stole(2*u-1,v,k),12,76,c)
    for k in (-1,1):
        patch(lambda u,v:stole(k,u,-3.3*v),80,1,shadow)
        edge(lambda v:stole(k,v,.9),1.83,lapis,98)
        edge(lambda v:stole(k*.921,v,1.82),1.04,thread,98)
    section('Rising gold vine')
    def vine(v):
        return .43*sin(51*v)+.168*cos(93*v)
    edge(lambda t:stole(vine(t),t,2.28),1.59,thread,146)
    for j in range(42):
        v=.014+.0235*j
        s=-1 if j%2 else 1
        p=stole(vine(v),v,2.42)
        q=stole(.76*s,v+.016,3.14)
        n=Vector((0,-1 if v<.5 else 1,.23))
        if abs(.5-v)<.04:n=Vector((0,0,1))
        leaf(p,q,5.49,thread,n*1.23,n)
        cord([p+n*.64,(p+q)*.5+n*3.13,q+n*.27],[.43,.88,.11],welt,4)
        if j%2:ball3(stole(vine(v+.011),v+.011,3.22),1.74,thread,7,5)
    for i in range(2):
        section('Falling blue panel')
        for j in range(-9,10):
            p=stole(j/9,i)
            cord([p,p+Vector((1,1.5,-8)),p+Vector((rng.uniform(-1,2),0,-rng.uniform(12,21)))],[1.23,1.06,.57],thread,5)
