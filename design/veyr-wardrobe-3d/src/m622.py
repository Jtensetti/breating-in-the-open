"""622 · The Winter Migration. Stormkin, Tavara.
Toe articulation from 612. Vane sections and the skirt pattern derive from 621.
"""
from form import *

U = 1.975 / 908
def pt(p):
    return tuple(i*U for i in p)
def ball3(p,r,c,n=14,m=8,rot=None):
    ball(pt(p), pt(r) if isinstance(r,(tuple,list)) else r*U,c,n,m,rot)
def radii(r):
    return [v*U for v in r] if isinstance(r,(tuple,list)) else r*U
def cord(p,r,c,n=6,loop=False):
    tube([pt(v) for v in p],radii(r),c,n,closed=loop)
def sweep(p,r,c,n=6,k=3):
    curve([pt(v) for v in p],radii(r),c,n,steps=k)
def binding(p,x,y,r,c,n=32):
    ring(pt(p),x*U,y*U,r*U,c,n)
def rows3(rows,c,n=24,f=0,amp=0):
    loft([pt(row[:5])+tuple(row[5:]) for row in rows],c,n,folds=f,amp=amp)
def grid(rows,c,closed=True,caps=True,smooth=True):
    verts=[pt(v) for row in rows for v in row]
    n=len(rows[0])
    faces=[]
    cols=[]
    colour=lambda i,j: c(i,j) if callable(c) else c
    for i in range(len(rows)-1):
        for j in range(n if closed else n-1):
            a=i*n+j
            b=i*n+(j+1)%n
            faces.append((a,b,b+n,a+n))
            cols.append(colour(i,j))
    if closed and caps:
        faces.extend([tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))])
        cols.extend((colour(0,0),colour(len(rows)-2,0)))
    mesh(verts,faces,cols,smooth)

def params(rows,z):
    for a,b in zip(rows,rows[1:]):
        if z<=b[0]:
            f=max(0,(z-a[0])/(b[0]-a[0]))
            return [x+(y-x)*f for x,y in zip(a[1:],b[1:])]
    return rows[-1][1:]
def surface(rows,a,z,h=0):
    x,y,c,d=params(rows,z)[:4]
    return (c+(x+h)*sin(a),d-(y+h)*cos(a),z)
def leaf(p,q,w,c,bend=(0,0,0),normal=(0,-1,0),thick=.35):
    p,q=Vector(p),Vector(q)
    v=(q-p).normalized()
    u=v.cross(Vector(normal)).normalized()
    if u.length < .1: u=v.cross(Vector((1,0,0))).normalized()
    d=u.cross(v)
    rows=[]
    for t,b in [(0,.14),(.32,.93),(.58,1),(.85,.51),(1,.028)]:
        x=p.lerp(q,t)+Vector(bend)*sin(t*pi)
        rows.append([x+w*b*(u*sin(a*tau/6)+thick*d*cos(a*tau/6)) for a in range(6)])
    grid(rows,c)
def feather(p,q,w,c,bend=(0,0,0),normal=(0,-1,0),ridge=None,plump=.33):
    """A cambered vane with a raised shaft and a convex, tapering tip."""
    p,q,bend=Vector(p),Vector(q),Vector(bend)
    t=(q-p).normalized()
    x=t.cross(Vector(normal)).normalized()
    if x.length<.05: x=t.cross(Vector((1,0,0))).normalized()
    y=x.cross(t)
    rows=[]
    for f,r in [(0,.2),(.24,.91),(.45,1),(.67,.91),(.84,.68),(.953,.34),(1,.035)]:
        centre=p.lerp(q,f)+bend*sin(f*pi)
        rows.append([centre+w*r*(x*a+y*b*plump) for a,b in
            [(-1,-.15),(-.58,.63),(0,1.14),(.52,.63),(1,-.15),(0,-.95)]])
    grid(rows,c)
    if ridge:
        cord([rows[i][2] for i in range(1,7)],[.55,.72,.68,.51,.36,.15],ridge,4)


def build():
    rng=random.Random(622)
    gold=mat('Antique gold','e6a544',.63,.32)
    light=mat('Gold thread','ffd770',.18,.52)
    ochre=mat('Silk welt','bf8030',.18,.62)
    brass=mat('Burnished brass','b2722e',.67,.43)

    navy=mat('Midnight broadcloth','28283f',0,.86)
    ibex=mat('Outer facing','33334e',0,.84)
    lining=mat('Shadow felt','181724',0,.90)
    hide=mat('Dark harness hide','543328',0,.62)
    oil='331d17'
    thread='ab7044'
    leather='6c4029'
    sand='b38f6d'
    biscuit='cda376'
    cream='e6c399'
    oat='f4d4a0'
    ankle='71503b'
    drab='cba577'
    tall='573322'
    walnut='412519'
    quill='38211a'
    umber='4a2b20'
    umbra='331c14'
    red='75391c'
    bark='64331e'
    tawny='904e29'
    buff='ac6839'
    wheat='d29855'
    ember='9b412b'
    ruby='853324'
    madder='b34a2c'
    talon,clay,cere='d18429','975620','f5b345'
    horn=mat('Dark talons','301d1a',.09,.32)
    dove='715347'
    ink=mat('Upper bill','3a2a27',.07,.31)
    slate='554343'
    black=mat('Obsidian','100d12',.0,.22)
    iris=mat('Honey iris','fe9b14',.11,.24)
    def stitch(ps,c,r=.84,step=9):
        for a,b in zip(ps,ps[1:]):
            a,b=Vector(a),Vector(b)
            n=max(1,round((b-a).length/step))
            for i in range(n):
                link(pt(a.lerp(b,(i+.17)/n)),pt(a.lerp(b,(i+.67)/n)),r*U,r*U,c,4)
    section('Seat')
    hip=[(385,14,24,0,1),(402,47,44,0,1),(431,65,56,0,2),
         (471,75,63,0,3),(495,73,64,0,2),(535,58,50,0,1)]
    rows3(hip,drab,32)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' foot and talons')
        # The three forward toes spread under the landing load. The hallux
        # curves behind the foot with a short, strongly hooked claw.
        dx=s*68
        shank=[(14,15,20,dx,4),(23,19,23,dx,5),(32,16,21,dx,7),(48,13,16,dx,7),
               (65,14,15,dx,7),(76,16,17,s*68,8),(90,14,16,s*68,7),(117,14,17,s*68,7),(163,18,19,s*68,5)]
        rows3(shank,talon,20)
        for z in range(33,67,8):
            x,y,c,d=params(shank,z)
            binding((c,d,z),x-1,y-1,2.1,clay,17)
            ball3((c,d-y+1,z+2.35),(x*.73,2.9,3.8),cere,9,5)
        for j,(xx,yy) in enumerate([(4,-91),(44,-53),(-40,-52),(2,49)]):
            v=Vector((xx*s,yy,0));w=v.normalized()
            lateral=w.cross(Vector((0,0,1)))
            def toe(t,z):
                return Vector((dx,6,z))+v*t+lateral*(sin(t*pi)*(-4 if j==2 else 4))
            base=[toe(t,z) for t,z in [(0,28),(.2,22),(.44,14),(.68,10),(.82,10),(1,12)]]
            sweep(base,[14,13,10.8,9,10,8.5],talon,10)
            count=12 if not j else 9
            for i in range(1,count):
                t=i/count
                centre=toe(t,10+17*(1-t)**2.4+1.4*t)
                r=12-3.1*t
                pts=[centre+r*(lateral*cos(pi*k/7)+Vector((0,0,sin(pi*k/7)))) for k in range(8)]
                cord(pts,1.51,clay,5)
                cord([v+w*2.15 for v in pts[1:-1]],1.11,cere,4)
            p=base[-1]
            sweep([p-w*3,p+w*4+Vector((0,0,1)),p+w*13+Vector((0,0,-1)),
                  p+w*19+Vector((0,0,-6)),p+w*24+Vector((0,0,-11.5))],[6.5,7.3,5.3,3.1,.42],horn,10)
            sweep([p+Vector((0,0,7)),p+w*9+Vector((0,0,6)),p+w*17+Vector((0,0,1))],[1,1.08,.22],dove,5)

        section(side+' crossed leather wraps')
        shank=[(65,17,18,dx,7),(73,18,19,dx,7),(103,18,20,dx,7),(126,20,23,dx,7),
              (144,24,28,dx,6),(163,25,30,dx,4),(180,29,33,dx,3),(195,32,34,dx,2)]
        rows3(shank,hide,26,4,.02)
        for z in [69,185]:
            cord([surface(shank,i*tau/28,z,1.5) for i in range(28)],3.16,leather,6,True)
        for k in (-1,1):
            def bindingpoint(i,v):
                t=i/74
                z=74+105*t+v*5.38
                return surface(shank,tau*(.29+k*t*2.08),z,2.7+.67*k)
            grid([[bindingpoint(i,j) for j in [-1,0,1]] for i in range(75)],leather if k>0 else hide,False)
            for v in (-1,1):
                cord([bindingpoint(i,v) for i in range(75)],1.26,thread,5)
        ball3((s*99,4,175),(4.5,6.6,6.61),brass,12,6)
        ball3((s*102,4,175),(3,3.8,3.8),oil,9,6)
        section(side+' canvas breeches')
        leg=[(179,26,32,68,5),(188,38,44,68,6),(198,53,54,68,7),
             (216,57,65,66,2),(233,54,63,66,2),(264,50,60,66,3),
             (291,49,60,61,4),(315,48,57,59,2),(359,44,55,53,0),
             (414,44,57,44,1),(458,41,53,41,3),(483,36,49,36,3),(507,24,36,32,3)]
        leg=[(z,x,y,s*d,e) for z,x,y,d,e in leg]
        def lp(a,z,d=0):
            k=exp(-((z-213)/46)**2)
            v=2.61*sin(10*a+.017*z)+2.17*sin(6*a-.016*z)+k*5.45*sin(4*a+z*.094)
            p=Vector(surface(leg,s*a,z,v+d))
            p.z+=k*(6*sin(2*a+.066*z)+3*cos(6*a-.091*z))
            return p
        grid([[lp(j*tau/32,179+i*8) for j in range(32)] for i in range(42)],drab)
        for a in (1.51,2.71):
            path=[lp(a,189+i*8,1) for i in range(27)]
            cord(path,1.34,sand)
            stitch(path,cream,.79,11)
    section('Tail socket')
    ball3((0,60,472),(14,24,25),walnut,18,9)
    section('Long tail fan')
    for j in range(-4,5):
        a=j/4
        feather((j*1.1,62,482),(a*42,172-10*a*a,158+53*abs(a)),14.23,
                bark if j%2 else tall,(a*2.1,8,2),(a*.23,1,0),buff,.4)
    section('Cream tail band')
    for j in range(-3,4):
        a=j/3
        feather((j,69,482),(a*36,155-8*a*a,267+34*abs(a)),13.87,
                cream if j%2 else biscuit,(a*1.73,12,0),(a*.22,1,0),oat,.49)
    section('Chestnut tail coverts')
    for i in range(2):
        for j in range(-3,4):
            a=j/3
            feather((j*.89,73,482),(a*(36-10*i),135-11*a*a-13*i,307+42*abs(a)+i*54),
                    12.35-i*3.1,tawny if (i+j)%3==0 else tall,(a,11,0),(a*.19,1,0),buff,.53)
    # Front and back diverge at the saddle. The rear opening widens at the
    # tail root to allow the upper coverts to emerge ahead of the long fan.
    cut=[(201,157,129,0,11),(251,151,121,0,10),(292,143,118,0,9),(349,132,110,0,7),
         (398,122,99,0,4),(444,108,90,0,2),(486,90,80,0,1),(516,76,68,0,1),
         (543,65,61,0,0)]
    def opening(z,back):
        if back:
            return max(2.2,.22*(515-z)+18*exp(-((z-411)/71)**2))
        return max(1.7,(517-z)*.203)
    def hem(a):return 251+22*cos(a)
    def panel(a,z,d=0):
        k=max(0,(556-z)/344)
        return Vector(surface(cut,a,z,d+k*(1.12*sin(7*a+.007*z)+.8*cos(4*a+.02*z))))
    def edge(z,back):
        return asin(min(.96,opening(z,back)/params(cut,z)[0]))
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' storm skirt')
        def cutpoint(u,v,d=0):
            z=541-v*(271+40*u)
            for _ in range(4):
                a=(1-u)*edge(z,False)+u*(pi-edge(z,True))
                z=541-v*(541-hem(a))
            return panel(s*a,z,d)
        n=30
        def row(j):
            return ([cutpoint(i/n,j/34) for i in range(n+1)]+
                    [cutpoint(i/n,j/34,-4) for i in range(n,-1,-1)])
        grid([row(j) for j in range(35)],lambda i,j:navy if j<n else leather if j in (n,2*n+1) else lining,caps=False)
        for j in (0,34):
            grid([[cutpoint(i/n,j/34,d) for i in range(n+1)] for d in (-4,0)],hide,False)
        section(side+' stitched facings')
        for u in (0,1):
            cord([cutpoint(u,j/51,.31) for j in range(52)],2.21,ochre)
            stitch([cutpoint(abs(u-.021),j/44,1.02) for j in range(45)],light,.93,9)
        cord([cutpoint(i/60,1,.35) for i in range(61)],2.4,ochre)
        stitch([cutpoint(i/42,.973,1.11) for i in range(43)],light,1.01,8)
        section(side+' golden wheat')
        def W(x,z,d=1.6):
            return panel(s*(pi-edge(z,True)-x/params(cut,z)[0]),z,d)
        def barley(x,z,X,Z,n,w):
            sweep([W(17,254),W(x*.43+7,(254+z)*.5),W(x,z),W(X,Z)],[1.68,1.48,1.26,.48],ochre,6,5)
            for k in range(n):
                u=k/n
                h=x+(X-x)*u
                t=z+(Z-z)*u
                for m1 in (-1,1):
                    q=(.18+m1*.09)/n
                    a=W(h,t+q*7,1.94)
                    b=W(h+m1*w+(X-x)/n*.72,t+1.6*(Z-z)/n,2.05)
                    leaf(a,b,w*.39,light if (m1+k)%3 else gold,(0,1,0),(s*.58,1,0),.63)
            leaf(W(X,Z),W(X+1,Z+13),2.3,light,(0,1,0),(s*.35,1,0))
        barley(43,379,22,448,6,8.04)
        barley(56,335,28,381,4,7)
        barley(42,313,21,345,3,7)
        barley(66,368,77,414,4,6.8)
        barley(63,321,87,382,5,7.3)
        barley(53,297,89,336,3,6.6)

    section('Breast undercoat')
    blouse=[(522,64,59,0,0),(542,66,60,0,0),(557,67,61,0,0),(570,74,68,0,0),
            (583,75,70,0,-1),(599,71,68,0,-2),(626,79,73,0,-3),(657,87,83,0,-6),
            (685,90,81,0,-6),(712,98,68,0,-4),(738,105,62,0,-2),(748,94,58,0,-1),
            (756,72,49,0,1),(766,57,43,0,2)]
    def bod(a,z,d=0):
        k=exp(-((z-594)/41)**2)
        return Vector(surface(blouse,a,z,d+k*(1.86*sin(9*a+.053*z)+1.4*cos(4*a-.122*z))))
    rows3([(z,w*.86,h*.88,x,y) for z,w,h,x,y in blouse],walnut,36)
    section('Open armholes')
    # The upper sheet is actually cut away over both folded joints.
    def aperture(z):
        return .027+.71*max(0,1-((z-676)/63)**2)**.61
    def V(z):
        return .008+.82*max(0,(z-685)/81)
    levels=[524,537,551,561,570,577,583,591,599,607,613,621,632,645,660,676,691,705,719,730,736,739,745,748,753,757,760,766]
    for s in (-1,1):
        for j in range(2):
            def width(z):
                g=aperture(z)
                if j==0:return V(z),pi/2-g
                return pi/2+g,pi
            def flap(z,i,d=0):
                a,b=width(z)
                return bod(s*(a+i*(b-a)),z,d)
            grid([[flap(z,i/22) for i in range(23)] for z in levels],navy,False)
            for k in (0,1):
                if k==1-j:
                    ps=[flap(z,k,.57) for z in levels]
                    cord(ps,2.61,oil,6)
                    cord([flap(z,k,2.1) for z in levels],1.61,ochre,6)
                else:
                    cord([flap(z,k,.67) for z in levels],1.54,lining)
            if j:continue
            for z0,z1 in ((524,613),(739,766)):
                grid([[bod(s*(pi/2+h*aperture(z)),z) for h in (-1,1)] for z in levels if z0<=z<=z1],navy,False)
    section('Double breast and crook clasps')
    lap=[(551,-.49),(573,-.54),(606,-.39),(642,-.23),(671,-.04),(681,.04),(703,.31),(725,.62)]
    def facing(a,z,d=0):
        return bod(params(lap,z)[0]+a,z,d+2.9)
    grid([[facing(j*.026,z) for j in range(26)] for z in range(550,712,4)],ibex,False)
    cord([facing(0,z,.54) for z in range(554,711,3)],2.64,ochre)
    stitch([facing(.062,z,1.11) for z in range(560,712,6)],thread)
    for i,z in enumerate([571,607,640,673]):
        def latch(x,h,d=0):return facing(x/78,z+h+(x*.33 if i==3 else .03*x),d+4)
        w=[14,16,19,22][i]
        sweep([latch(j*w,0) for j in (-1,-.5,0,.5,1)],3.44,hide,8)
        for k in (-1,1):
            sweep([latch(k*(w-5),0,1.42),latch(k*w,0,2.41),latch(k*(w+4),0,1.35)],[3.3,4.99,2.7],gold,8)
            ball3(latch(k*w,0,5),2,light,8,5)
        cord([latch(-w+4,0,3.12),latch(0,0,4.61),latch(w-4,0,3.12)],1.72,gold,6)

    section('Crossed saddle belts')
    def belt(a,t,j=0,d=0):
        z=543+11*t-8*sin(a) if j==0 else 519+9*t+18*sin(a-.66)
        w,h=params(cut,z)[:2] if z<526 else (68,61)
        return Vector(((w+6+d)*sin(a),-(h+8+d)*cos(a),z))
    for j in (0,1):
        grid([[belt(i*tau/56,t,j) for i in range(56)] for t in [-1,0,1]],hide,True,False)
        for t in (-1,1):
            cord([belt(i*tau/56,t,j,.25) for i in range(56)],1.9,thread if j==1 else leather,5,True)
        for i in range(15):ball3(belt(i*tau/15,.138,j,1.04),2.1,oil,8,4)
    for k in (-1,1):
        grid([[belt(.11+u*.84,t,0,3.8) for u in [i/16 for i in range(17)]] for t in (k*.61,k*.79)],leather,False)
    section('Buckle and tether ring')
    def buckle(x,z,h=0):return belt(.079+x/74,z/11,0,7+h)
    cord([buckle(x,z) for x,z in [(-14,-10),(-13,-14),(13,-14),(15,-10),(15,10),(12,14),(-12,14),(-14,10)]],2.65,gold,7,True)
    sweep([buckle(x,0,d) for x,d in [(-16,1),(-13,4),(-4,1)]],1.61,gold)
    for x in (-14,14):
        sweep([buckle(x,h,d) for h,d in [(-10,-9),(-7,0),(0,2),(7,0),(10,-9)]],3.05,leather)
    grid([[(44+u*6-15*v,-87+u*2+26*v**1.95,491+46*v) for u in (-1,1)] for v in (0,.22,.46,.7,.87,1)],leather,False)
    ball3((31,-68,530),3.7,gold,10,6)
    cord([(44+11*sin(i*tau/26),-87+3*sin(i*tau/26),491+12*cos(i*tau/26)) for i in range(26)],2.41,gold,7,True)
    section('Madder sash')
    for j in (0,1):
        def sash(x,t,d=0):
            z=534-t*(197-57*j)-6*x
            a=-.46+.085*j-.113*t+x*.167+.239*j*t
            r=6+3*t+6*j+1.62*sin(x*8+t*4)+d
            return panel(a,z,r)
        grid([[sash(i/7-1,v/24) for i in range(15)] for v in range(25)],ruby if not j else ember,False)
        for k in (-1,1):
            cord([sash(.93*k,i/21,.51) for i in range(22)],1.15,madder)
        for z in (.931,.99):
            cord([sash(i/8,z,.8) for i in range(-8,9)],1.16,ochre)
        for k in range(4):
            t=.17+.216*k
            cord([sash(x,t+q*.087,.96) for x,q in [(-.75,0),(0,1),(.75,0),(0,-1)]],1.12,ochre,5,True)
            ball3(sash(0,t,1.11),2.28,ochre,8,4)
        for k in range(-6,7):
            a=sash(k/7,1)
            sweep([a,a+Vector((1,-2,-6)),a+Vector((-1,-4,-rng.uniform(13,23)))],[1.54,1.28,.72],ember if k%3 else ochre,5,2)
    sweep([(-48,-53,533),(-41,-66,537),(-31,-75,532),(-25,-77,526)],[3.5,6.32,7.23,3.4],ruby,9)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' joint')
        ball3((94*s,0,667),(38,41,61),bark,24,12)
        socket=[(467,12,16,157,15),(512,31,34,147,9),(558,36,39,132,5),
                (622,33,40,112,0),(679,26,34,102,-2),(708,16,21,98,1)]
        rows3([(z,w,h,s*x,y) for z,w,h,x,y in socket],tall,24)
        def vane(p,q,w,c,bend=(0,0,0),normal=(0,-1,0),ridge=None,t=.44):
            def mirror(v):return (s*v[0],v[1],v[2])
            feather(mirror(p),mirror(q),w,c,mirror(bend),mirror(normal),ridge,t)
        section(side+' long primaries')
        for j in range(10):
            a=j/9
            y=-36+86*a
            x=165+17*cos(a*pi)
            z=270+114*abs(2*a-1)+23*sin(12*a)
            vane((143+9*a,y*.6,542+16*a),(x,19+y,z),16.6,
                  quill if j%2 else umbra,(23,9,0),(1,.42*a-.21,0),bark,.51)
        for d in (-1,1):
            for i in range(6):
                a=i/5
                vane((133+24*a,13+21*d,546-34*a),(130+61*a,22+d*(40-15*a),415-125*sin(a*2.7)+18*sin(i*1.6)),
                    15.8,walnut if i%2 else umber,(19,12*d,0),(.45,d,0),tawny,.58)
        section(side+' brown secondaries')
        for j,(x,z,length,w) in enumerate([(135,603,187,17),(119,648,167,16),(111,674,132,15.3),
                                           (108,696,93,13),(104,718,66,11)]):
            for i in range(11):
                a=i*pi/10
                d=-cos(a)
                m=sin(a)
                p=(x+22*m,18*d,z-23*m)
                q=(x+21+35*m,44*d+6+9*m,z-length-17*m+9*sin(i*3.1+j))
                n=Vector((m,d,0))
                bend=n*(15 if j<3 else 11)
                c=[tawny,bark,red,tall][(i+j)%4]
                vane(p,q,w,c,bend,n,buff,.52)
        section(side+' root coverts')
        for d in (-1,1):
            for i in range(5):
                a=i/4
                vane((85+6*a,d*14,718-7*a),(88+23*a,d*39,630+29*a),12.8,
                     wheat if i%2 else tawny,(7,9*d,0),(.16,d,0),buff,.53)
    section('Throat and skull')
    neck=[(674,16,23,0,-28),(708,40,44,0,-22),(739,51,54,0,-15),
          (760,52,55,0,-8),(781,45,49,0,-4),(803,35,39,0,-4),(816,35,45,0,-9),
          (831,45,55,0,-14),(847,43,56,0,-16),(861,39,54,0,-14),
          (876,30,40,0,-9),(881,18,24,0,-5),(883,7,13,0,-1)]
    rows3(neck,tall,36)
    section('Rufous gorget')
    for j in range(3):
        for i in range(18):
            a=pi*(i-8.5)/13
            n=Vector((sin(a),-cos(a),0))
            z=763+31*j
            low=z-rng.uniform(58,72)+16*abs(a)
            p=Vector(surface(neck,a,z,-4))
            q=Vector(surface(neck,a+.05,low,3.1))
            feather(p,q,10.36,[red,bark,tall,walnut][(i+j)%4],n*4,n,tawny,.59)
    section('Streaked nape')
    for j in range(3):
        for i in range(13):
            a=pi+(i-6)*.231
            n=Vector((sin(a),-cos(a),0))
            z=837+13*j
            low=766+23*j+5*sin(i*2.43)
            p=Vector(surface(neck,a,z,-5))
            q=Vector(surface(neck,a+.03,low,9+4*j))+Vector((0,21,0))
            feather(p,q,13.3,([cream,biscuit,oat][i%3] if j<2 else [wheat,cream,buff][i%3]),
                    n*(11+j*3),n,buff,.46)
    section('Cream fur crossing')
    def fleece(a,v,h=0):
        c=cos(a)
        r=58+50*v
        x=(r+h)*sin(a)
        y=-(60+21*v+h)*c
        z=781-34*v-5*sin(a*4)-54*max(0,c)**2.4-14*max(0,c)**4*v
        return Vector((x,y,z))
    grid([[fleece(i*tau/48,t) for i in range(48)] for t in (0,.4,.8,1)],sand,True,False)
    for j in range(3):
        for i in range(54):
            a=(i+rng.random()*.7)*tau/54
            f=j*.32
            p=fleece(a,f)
            q=fleece(a+.026,f+.44)+Vector((0,0,rng.uniform(-7,1)))
            n=Vector((sin(a),-cos(a),.8)).normalized()
            leaf(p,q,rng.uniform(5.5,9.7),rng.choice([sand,biscuit,'b3895e','b68458']),n*6.8,n,.91)
    section('Hooked upper bill and cere')
    rows=[(-49,19,835,11),(-61,18,834,13),(-72,16,835,15),
          (-82,14,837,13),(-91,12,834,12),(-101,10,830,11),
          (-108,8,823,10),(-111,6,813,8),(-110,3.7,805,5),(-104,.67,799,1)]
    def billpoint(row,t):
        y,w,z,h=row
        return Vector((w*sin(t),y,z+h*(1.17 if cos(t)>0 else .7)*cos(t)))
    grid([[billpoint(row,tau*j/28) for j in range(28)] for row in rows],
         lambda i,j:cere if i<3 else (slate if min(j,27-j)<7 else ink))
    for s in (-1,1):
        cord([billpoint(row,s*pi/2) for row in rows[:8]],[2.5,2.5,2.3,1.7,1.1,.78,.62,.2],black,7)
        cord([billpoint(row,s*.69) for row in rows[3:10]],[.78,1.1,1.12,.96,.68,.44,.17],dove,5)
        ball3((s*13.4,-74,844),(3.86,7,5.26),talon,14,9,(-.2,.09,s*.31))
        ball3((s*15.3,-75,845),(2.3,4,2.86),horn,12,8,(-.2,.14,s*.31))
        sweep([(s*25,-56,836),(s*22,-67,836),(s*17,-75,834),(s*12,-80,834)],
              [2.4,2.7,2.4,1.2],cere,8)
    cord([billpoint(row,0) for row in rows[3:9]],[1.24,1.1,1,.8,.54,.27],dove,6)
    section('Lower mandible')
    lower=[(-55,18,830,7),(-64,16,829,7),(-74,14,827,6),(-86,12,825,5),
           (-94,10,822,4),(-105,4,816,2)]
    grid([[billpoint(row,tau*j/20) for j in range(20)] for row in lower],ink)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' golden eye')
        def eye(x,d,z):
            return Vector((s*(23+.72*x+.69*d),-59+.69*x-.72*d,852+z+.28*x))
        for d,r,c in [(-2,(21,10,19),quill),(1,(16,8,14),umbra),(4,(12.5,6.51,11.87),black),
                      (5.9,(8.8,6.42,8.74),iris),(8.2,(5.5,5,6.16),black)]:
            ball3(eye(-1 if d>6 else 0,d,0),r,c,18,11,(0,-s*.19,s*.76))
        ball3(eye(-1.61*s-1,13.06,2.85),1.31,cream,11,6)
        sweep([eye(-11,3,1),eye(-4,7.4,9),eye(5,6,9),eye(15,2,7)],
               [1.32,2.46,2.16,.52],black)
        sweep([eye(-13,.4,-1),eye(-7,6,-9),eye(4,5,-11),eye(16,0,-7)],
              [.66,1.81,2.07,.27],walnut)
        for i in range(3):
            p=eye(-17,5+i,3+3*i)
            q=eye(23,1-i,10+4*i)
            feather(p,q,4+i,tawny if i!=1 else tall,
                 (3*s,-4,4),(s*.6,-.8,0),buff,.62)
        section(side+' cheek feathers')
        for i in range(9):
            p=eye(-5+3*i,1,(-10+i*.5))
            q=(s*(41+14*sin(i*.36)),6*i-16,802+8*i)
            feather(p,q,9.7,[tall,red,walnut,bark][i%4],(s*7,-14,9),(s*.78,-.46,0),tawny,.66)
        section(side+' swept crest')
        for i in range(9):
            q=i/8
            start=(s*(2+33*q),-67+32*q,855+8*q)
            end=(s*(14+52*q+11*sin(3*i)),88+25*cos(1.7*i),901-55*q+12*sin(i*2.1+s))
            feather(start,end,10.86,rng.choice([bark,walnut,red,tawny]),
                (s*14,-6,12+9*q),(s*.49,-.13,1),buff,.41)
        for i in range(6):
            p=(s*(14+5*i),-43+4*i,865-4*i)
            q=(s*(38+5*sin(i)),95+13*sin(i*2.1),828-10*i)
            feather(p,q,12.11,cream if i%3==0 else biscuit,
                    (s*6,2,9),(s*.91,0,.2),buff,.47)
