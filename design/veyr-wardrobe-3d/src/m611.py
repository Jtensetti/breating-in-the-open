"""611 · The Mountain Rescuer. Folded falcon wings and a coiled snow line."""
from form import *

U = 1.872 / 893
def pt(p):
    return tuple(i*U for i in p)
def ball3(p,r,c,n=14,m=8,rot=None):
    ball(pt(p), pt(r) if isinstance(r,(tuple,list)) else r*U,c,n,m,rot)
def radii(r):
    return [v*U for v in r] if isinstance(r,(tuple,list)) else r*U
def cord(p,r,c,n=7,loop=False):
    tube([pt(v) for v in p],radii(r),c,n,closed=loop)
def sweep(p,r,c,n=7,k=3):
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


def banded(p,q,w,c,bend,normal,shaft,pale,tip):
    """Swept tail or flight feather with bands following its bowed centreline."""
    p,q,bend=Vector(p),Vector(q),Vector(bend)
    t=(q-p).normalized()
    x=t.cross(Vector(normal)).normalized()
    y=x.cross(t)
    rows=[]
    for i in range(18):
        u=i/17
        r=(sin(pi*u)**.5*(1.15-.26*u)+.17*(1-u)+.022)*w
        centre=p.lerp(q,u)+bend*sin(u*pi)
        rows.append([centre+r*(x*a+y*b*.37)+t*(r*.54*abs(a)) for a,b in
            [(-1,-.15),(-.58,.63),(0,1.14),(.52,.63),(1,-.15),(0,-.95)]])
    grid(rows,lambda i,j: tip if i>=14 else pale if i in (4,5,8,9,12) else c)
    cord([rows[i][2] for i in range(1,18,2)],[1.06,1.05,1,.89,.76,.58,.47,.3,.11],shaft,4)

def stitch(ps,c,r=.88,n=10):
    pts=list(map(Vector,ps))
    acc=[0]
    for a,b in zip(pts,pts[1:]):acc.append(acc[-1]+(b-a).length)
    count=max(1,int(acc[-1]/n))
    i=1
    def at(t):
        nonlocal i
        while acc[i]<t:i+=1
        return pts[i-1].lerp(pts[i],(t-acc[i-1])/max(.001,acc[i]-acc[i-1]))
    for j in range(count):
        cord([at((j+k)*acc[-1]/count) for k in (.04,.7)],r,c,4)

def build():
    rng=random.Random(611)
    ash,slate,grey,dove='373444','464352','575362','726977'
    chalk,ivory,wheat,straw='fff0d3','f5ddba','d7b283','b39274'
    horn=mat('Polished horn','392d31',.04,.26)
    jet=mat('Wing tip','262532',0,.66)
    black=mat('Pupil','120e13',.02,.16)
    iris=mat('Sunlit iris','ffb927',.07,.27)
    talon,clay,cere='eea537','bc7027','ffd159'
    red=mat('Padded red shell','ba3b23',0,.72)
    seam,brick,amber='762419','d05a31','f79f57'
    charcoal,stone,fold='393339','554943','483b39'
    brass=mat('Antique brass','c99548',.6,.33)
    rim=mat('Polished rivet','edb969',.51,.3)
    hide,bark,walnut='704630','915733','472d24'
    tan,strap,edge='c7925c','edc489','ffe0a6'
    canvas=mat('Flax webbing','f1d19e',0,.72)
    hemp=mat('Rescue line','e4bc81',0,.79)

    section('Seat and fly')
    hip=[(305,16,30,0,7),(333,50,53,0,5),(370,88,68,0,4),(405,100,75,0,4),
         (437,103,84,0,3),(472,98,80,0,0),(506,85,69,0,0)]
    rows3(hip,charcoal,36)
    for a in (-.11,.11,pi):
        cord([surface(hip,a,z,1.9) for z,*_ in hip[1:]],1.34,stone)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' foot and talons')
        # The three forward toes spread under the landing load. The hallux
        # curves behind the foot with a short, strongly hooked claw.
        dx=s*67
        shank=[(14,15,20,dx,4),(23,19,23,dx,5),(32,16,21,dx,7),(48,13,16,dx,7),
               (65,14,15,dx,7),(76,16,17,s*66,8),(89,17,18,s*66,11)]
        rows3(shank,talon,20)
        for z in range(33,74,7):
            x,y,c,d=params(shank,z)
            binding((c,d,z),x-1,y-1,2.1,clay,17)
            ball3((c,d-y+1,z+2.35),(x*.73,2.9,3.8),cere,9,5)
        for j,(xx,yy) in enumerate([(14,-83),(35,-43),(-32,-42),(1,58)]):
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
                  p+w*19+Vector((0,0,-6)),p+w*22+Vector((0,0,-11.5))],[6.5,7.3,5.3,3.1,.42],horn,10)
            sweep([p+Vector((0,0,7)),p+w*9+Vector((0,0,6)),p+w*17+Vector((0,0,1))],[1,1.08,.22],dove,5)
        section(side+' gathered trouser leg')
        leg=[(147,24,24,62,7),(164,31,34,62,9),(174,42,45,62,10),(184,47,45,62,9),
          (207,40,41,62,6),(226,34,34,63,3),(246,32,33,63,0),(265,35,38,64,-4),
          (278,43,47,64,-6),(286,52,54,63,-7),(298,48,53,63,-5),
          (313,55,60,64,-5),(327,61,64,65,-3),(362,63,71,65,1),(390,64,72,61,6),
          (424,60,73,55,6),(457,51,70,51,3),(484,43,54,49,1)]
        leg=[(z,x,y,s*d,e) for z,x,y,d,e in leg]
        def lp(a,z,d=0):
            k=exp(-((z-302)/35)**2)
            v=1.96*sin(10*a+.017*z)+1.62*sin(6*a-.016*z)+k*3.42*sin(4*a+z*.13)
            p=Vector(surface(leg,s*a,z,v+d))
            p.z+=k*(6*sin(2*a+.096*z)+3*cos(6*a-.081*z))
            return p
        grid([[lp(j*tau/36,z) for j in range(36)] for z,*_ in leg],stone)
        for a in (1,1.87):
            cord([lp(a,z,.5) for z,*_ in leg],1.44,charcoal,5)
            stitch([lp(a-.055,z,1) for z,*_ in leg],tan,.72,13)
        section(side+' wool gaiter')
        gaiter=[(63,21,24,67,7),(69,24,26,67,7),(76,22,23,67,7),(83,27,27,67,7),
                (92,23,26,66,8),(102,26,26,66,9),(113,24,27,65,9),
                (130,30,31,64,9),(151,33,35,63,8),(165,35,37,62,7),(170,34,37,62,7)]
        gaiter=[(z,w,h,s*x,y) for z,w,h,x,y in gaiter]
        def gait(a,z,d=0):
            p=Vector(surface(gaiter,a,z,d+1.26*sin(11*a+.09*z)))
            p.z+=2.31*sin(3*a+.16*z)
            return p
        grid([[gait(j*tau/40,z) for j in range(40)] for z,*_ in gaiter],'876854')
        for z in [64,153]:
            grid([[gait(j*tau/36,z+t,d) for j in range(36)] for t,d in [(0,1),(2,3),(10,3),(13,1)]],bark,True,False)
            for k in (2,11):cord([gait(j*tau/36,z+k,3.12) for j in range(36)],1.26,seam,5,True)
            cord([gait(j*tau/32,z+6+2.9*(-1)**j,3.5) for j in range(32)],1.44,tan,5,True)
        section(side+' knee plate and straps')
        for z in (232,261):
            grid([[lp(j*tau/36,z+t,d) for j in range(36)] for t,d in [(-7,.5),(-6,4),(6,4),(7,.5)]],hide,True,False)
            for t in (-6,6):
                cord([lp(j*tau/36,z+t,4) for j in range(36)],1.1,tan,5,True)
        def shield(u,v,d=0):
            return Vector((s*(64+u*(34-5*v**6)), -66+16*u*u+12*v*v-d,
                           253+43*v-u*u*(11*v-2)))
        def panel(d):return [[shield(i/8,j/8,d) for i in range(-8,9)] for j in range(-8,9)]
        grid(panel(0),hide,False)
        grid(panel(-22),walnut,False)
        for k in [-1,1]:
            for path in [lambda t:shield(k,t),lambda t:shield(t,k)]:
                line=[path(i/8) for i in range(-8,9)]
                cord(line,2.1,bark,6)
                grid([line,[p+Vector((0,22,0)) for p in line]],walnut,False)
            for j in [-1,1]:ball3(shield(k*.73,j*.56,2),4.35,rim,10,6)
        for j in range(14):
            z=rng.uniform(-.52,.62);u=rng.uniform(-.72,.72)
            cord([shield(u,z,.62),shield(u+.12,z+.063,.52)],.53,bark,4)

    section('Barred tail fan')
    for j in range(-4,5):
        a=j/4
        banded((j*6,77,505-5*abs(a)),(a*84,143-22*abs(a),288+57*abs(a)),
               14 if j else 18,slate if j%2 else grey,(a*9,8,3),(a*.31,1,0),dove,straw,wheat)
    for j in range(-5,6):
        a=j/5
        feather((j*5,68,494),(a*62,122-12*abs(a),429+22*abs(a)),13,grey if j%2 else slate,
                (a*4,11,0),(a*.33,1,0),dove,.48)

    # The Y-harness sits on a shorter front and a rear hem rising over the tail.
    section('Quilted rescue vest')
    bod=[(444,118,99,0,6),(470,111,92,0,4),(511,97,82,0,3),(536,86,75,0,1),
          (550,82,71,0,0),(567,77,69,0,0),(584,80,71,0,-1),(609,80,75,0,-3),
          (634,84,83,0,-10),(651,86,85,0,-10),(676,84,74,0,-6),
          (702,88,63,0,-2),(722,85,52,0,1),(735,70,44,0,3),(744,48,40,0,3)]
    def outer(a,z,d=0):
        v=10*a/tau;t=(z-444)/58
        q=d+4.4*abs(sin(pi*(v+t))*sin(pi*(v-t)))**.68
        p=Vector(surface(bod,a,z,q))
        rise=max(0,(538-z)/94)**1.43
        p.z+=rise*(54*max(0,-cos(a))**3+3*cos(a*3))
        p.y+=rise*15*max(0,-cos(a))**2
        return p
    def cut(t,z,d=0):
        a=.025+.066*max(0,(533-z)/89)
        return outer(a+t*(tau-2*a),z,d)
    grid([[cut(j/90,444+300*i/52) for j in range(91)] for i in range(53)],red,False)
    for z in (445,729):
        path=[cut(j/100,z) for j in range(101)]
        cord(path,4.7,seam)
        cord([cut(j/100,z+4,2) for j in range(101)],2.3,brick)
    for side in (-1,1):
        for i in range(10):
            # Trace the concave channels, leaving the central opening free.
            line=[]
            for j in range(41):
                z=444+7.5*j
                a=((i+side*(z-444)/58)*tau/10)%tau
                if a<.07 or a>tau-.07 or (line and (outer(a,z)-line[-1]).length>29):
                    if len(line)>1:cord(line,.93,seam,5)
                    line=[]
                else:line.append(outer(a,z,.72))
            if len(line)>1:cord(line,.93,seam,5)
        path=[cut(0 if side==-1 else 1,444+5*j) for j in range(61)]
        cord(path,4.1,seam)
        stitch([p+Vector((0,-4,0)) for p in path],amber,.82)
    grid([[outer((j/8-1)*.118,z,-2.5) for j in range(17)] for z in range(495,718,6)],seam,False)
    for z in range(509,707,7):
        ball3(outer(0,z,.3),(2.42,2.47,2),brass,7,5)
    section('Hem pockets')
    for s in (-1,1):
        def pkt(u,v,d=0):
            a=s*(.757+.345*u)
            return outer(a,464+63*v,9+4*sin(v*pi)+d)
        grid([[pkt(i/7,j/8) for i in range(-7,8)] for j in range(9)],red,False)
        for k in (-1,1):
            line=[pkt(k,i/12) for i in range(13)]
            cord(line,2.1,seam)
            grid([line,[pkt(k,i/12,-15) for i in range(13)]],fold,False)
        cord([pkt(i/8,0) for i in range(-8,9)],2.4,seam)
        def flap(u,t):
            return pkt(u,1.02-(.45-.122*u*u)*t,4+.84*t)
        grid([[flap(i/9,j/6) for i in range(-9,10)] for j in range(7)],brick,False)
        cord([flap(i/9,1) for i in range(-9,10)],2.3,seam)
        stitch([flap(i/9,.86)+Vector((s,-1,0)) for i in range(-9,10)],edge)
        for j in (-1,0,1):ball3(flap(.76*j,.67),3.7 if j==0 else 2.46,brass,9,6)
    section('Cinch belt')
    grid([[outer(j*tau/64,z,4) for j in range(64)] for z in [537,543,552,555]],hide,True,False)
    for z in (538,554):cord([outer(j*tau/64,z,4.4) for j in range(64)],1.61,walnut,6,True)
    for a in (.64,-.64,1.81,-1.81,2.54,-2.54):
        cord([outer(a,z,6) for z in [535,542,553,557]],4.1,bark,7)
    section('Raised wind collar')
    def collar(a,t,d=0):
        r=61+14*t+1.8*sin(9*a)+d
        return Vector((r*sin(a),-r*.95*cos(a)+6,702+t*68-22*max(0,cos(a))**2))
    def collarpoint(u,t,d=0):
        f=.23+.79*t
        return collar(f+u*(tau-2*f),t,d)
    grid([[collarpoint(i/60,j/13) for i in range(61)] for j in range(14)],red,False)
    grid([[collarpoint(i/55,j/9,-4) for i in range(56)] for j in range(10)],seam,False)
    for u in [0,1]:
        cord([collarpoint(u,j/14) for j in range(15)],3.3,brick)
    cord([collarpoint(i/64,1) for i in range(65)],4,brick)
    stitch([collarpoint(i/64,.94,2) for i in range(65)],amber,.8)

    section('Harness yoke and sternum strap')
    def web(points,w,d,n):
        p=list(map(Vector,points))
        rows=[]
        for i,k in enumerate(p):
            t=(p[min(i+1,len(p)-1)]-p[max(0,i-1)]).normalized()
            u=t.cross(Vector(n)).normalized()
            v=u.cross(t)
            rows.append([k+w*.5*x*u+d*.5*y*v for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]])
        grid(rows,canvas,True,True,False)
        for k in (2,3):
            cord([r[k] for r in rows],1.47,tan,5)
            stitch([r[k].lerp(r[5-k],.18) for r in rows],edge,.9,8)
    for s,side in [(-1,'Right'),(1,'Left')]:
        # Drape over both shoulders without crossing the wing roots.
        route=[(9,-101,650),(22,-98,664),(35,-82,685),(52,-60,708),(68,-41,726),
               (75,-25,730),(77,-6,732),(77,9,732),(70,33,728),(58,48,719),
               (41,61,701),(26,74,683),(10,77,666)]
        web([(s*x,y,z) for x,y,z in route],19,6,(s,0,0))
    web([(0,-101,635),(0,-94,617),(0,-82,594),(0,-78,573),(0,-83,540),(0,-90,520)],21,6,(0,-1,0))
    for y,z in [(-102,641),(77,655)]:
        cord([(15*sin(i*tau/32),y,z+15*cos(i*tau/32)) for i in range(32)],3.1,brass,8,True)
    cord([(x,-85,z) for x,z in [(-12,551),(-15,555),(-15,573),(-12,576),
                              (12,576),(15,573),(15,555),(12,551)]],2.65,brass,8,True)
    cord([(-14,-86,564),(14,-86,564)],2.5,rim,7)
    for z in [528,582,616]:
        y={528:-92,582:-83,616:-98}[z]
        cord([(-8,y,z),(8,y,z)],1.48,tan,5)
    section('Snow line')
    # The coil uses one running cord. Turns rise on the rear-facing side of the
    # sheaf and narrow at the neck to leave the wing sockets unobstructed.
    def line(t):
        theta=tau*t
        z=573+5.5*t+(50-4.7*t)*cos(theta)
        # Tip the lower turns out to clear the quilted flare over the tail.
        return Vector(((42-3.85*t)*sin(theta),90+5*t+1.6*cos(theta+.8)+.189*max(0,559-z),z))
    count=290
    cord([line(i/58) for i in range(count+1)],6.6,hemp,10)
    for j in range(107):
        t=(j+.21)*5/107
        q=line(t)
        direction=(line(t+.009)-line(t-.009)).normalized()
        cross=direction.cross(Vector((0,1,0))).normalized()
        a=j*2.08
        cord([q+6.26*(cross*sin(a+.7*k)+Vector((0,cos(a+.7*k),0)))+
              direction*(k-2)*1.47 for k in range(6)],1.15,brick if j%2 else tan,5)
    sweep([line(0),(14,86,623),(23,85,613),(17,84,593),(14,84,580)],5.73,hemp)
    sweep([line(5),(-12,115,627),(-18,107,611),(-15,102,601),(-14,94,588)],5.61,hemp)
    section('Rope keeper and safety tab')
    web([(0,79,644),(0,89,634),(0,109,635),(0,119,633),
         (0,125,622),(0,121,595),(0,121,565),(0,108,558),(0,93,562),(0,80,575)],18,6,(0,1,0))
    def keeper(u,t):
        x=u*9
        y,z=params([(0,83,544),(.15,92,529),(.32,99,519),(.45,107,520),
                    (.69,114,534),(1,121,566)],t)
        return (x,y,z)
    grid([[keeper(i/4,j/18) for i in range(-4,5)] for j in range(19)],hide,False)
    for s in (-1,1):cord([keeper(s,i/18) for i in range(19)],1.65,bark)
    for y,z in [(115,536),(119,554)]:ball3((0,y,z),(3.1,1.97,3.1),brass,9,5)

    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' wing root')
        wing=[(467,8,11,149,22),(508,22,29,143,10),(561,31,40,130,3),
              (608,34,41,116,-1),(648,30,39,103,-2),(686,24,31,94,0),
              (710,18,24,90,1),(725,8,14,87,3),(728,2,4,86,3)]
        rows3([(z,x,y,d*s,e) for z,x,y,d,e in wing],slate)
        def mirror(v):return (s*v[0],v[1],v[2])
        def vane(p,q,w,c,bend=(0,0,0),normal=(0,-1,0),ridge=None,t=.44):
            feather(mirror(p),mirror(q),w,c,mirror(bend),mirror(normal),ridge,t)
        # Pale, speckled inner wing beneath a separate padded armhole.
        ball3((s*87,-1,655),(24,49,60),wheat,22,14)
        for j in range(8):
            a=j/7
            vane((89+26*a,5+18*a,610-52*a),(118+30*a,54+28*a,471-87*a),16.7,
                 ivory if j%2 else wheat,(-5,5,0),(-.86,.52,0),straw,.57)
        for j in range(9):
            a=j/8
            x=88+8*sin(a*8)
            vane((x,-39,681-71*a),(x+6,-42,660-65*a),6.1,
                 slate if j%2 else grey,(0,-3,1),(-.57,-1,0),None,.52)
        def opening(a,h=0):
            return (s*(84-14*max(0,cos(a))**2+4*sin(a)),
                    -(57+h)*sin(a)+1,656+(66+h)*cos(a))
        cord([opening(i*tau/52) for i in range(52)],6.6,seam,9,True)
        cord([opening(i*tau/52,4.7) for i in range(52)],4.3,brick,8,True)
        section(side+' long primaries')
        # A long arc of overlapping quarried-slate primaries, each with a
        # pale shaft. The lowest tips finish close to the knee guards.
        for j in range(10):
            a=j/9
            y=-27+99*a
            x=153+19*cos(pi*a)-13*a
            z=313+54*abs(2*a-1)-66*sin(pi*a)
            vane((146-17*a,y*.45,548+27*a),(x,31+y,z),
                 18.5,slate if j%3 else jet,(32,5,0),(.9,.38*a-.25,0),dove,.53)
        for j in range(4):
            a=j/3
            banded(mirror((128+19*a,-22+21*a,584)),
                   mirror((127+36*a,-28+23*a,365-78*a)),13.5,grey,
                   mirror((14,-11,0)),mirror((.2,-1,0)),dove,straw,wheat)
        section(side+' flight coverts')
        for d in (-1,1):
            for j in range(6):
                a=j/5
                vane((113+33*a,d*(23-12*a),597-23*a),(145+49*a,18+d*(50-21*a),344+51*a-19*sin(a*pi)),
                     16,jet if j%2 else slate,(16,d*6,0),(a*.65,d,0),dove,.51)
            for j in range(6):
                a=j/5
                vane((100+38*a,d*28,646-43*a),(125+66*a,9+d*(43-16*a),478-39*a+8*sin(a*7)),
                     16.8,slate if j%2 else grey,(12,d*14,0),(.55*a,d,0),dove,.56)
            for j in range(7):
                a=j/6
                vane((90+25*a,d*29,684-23*a),(108+65*a,5+d*(47-20*a),549-50*a-18*sin(2*a*pi)+7*cos(6*a*pi)),
                     15.1,grey if j%3 else slate,(6,d*16,0),(a*.4,d,0),dove,.54)
            for j in range(6):
                a=j/5
                vane((87+20*a,d*19,710-13*a),(99+53*a,6+d*(41-17*a),612-15*a+9*sin(2*a*pi)),
                     13.8,grey if j%2 else slate,(9,d*17,0),(a*.5,d,0),dove,.53)
            for j in range(5):
                a=j/4
                vane((84+12*a,d*13,721),(89+44*a,d*32,659-10*a+9*sin(2*a*pi)),
                     11.6,grey if j%2 else slate,(5,d*12,0),(a*.6,d,0),dove,.61)
        for j in range(5):
            a=j/4
            vane((93+27*a,-8,721-67*a),(131+29*a,10+7*a,629-79*a),
                 15.5,slate if j%2 else grey,(8,0,0),(1,-.12,0),dove,.57)

    section('Spotted throat and nape')
    neck=[(651,34,41,0,-12),(673,45,57,0,-15),(700,52,61,0,-11),
          (723,49,56,0,-8),(748,43,48,0,-6),(772,42,45,0,-7),(792,47,51,0,-12),
          (806,50,53,0,-17),(826,52,56,0,-19),(842,48,54,0,-18),
          (855,45,49,0,-15),(868,37,43,0,-10),(876,21,30,0,-6),(880,5,12,0,-4)]
    grid([[surface(neck,tau*j/48,z) for j in range(48)] for z,*_ in neck],
         lambda i,j: slate if i>=9 or min(j,47-j)>10 else ivory)
    # A cream throat patch extends onto the bib, with individual dark flecks.
    def cheek(a,z,d=0):
        p=Vector(surface(neck,a,z,d))
        p.y-=max(0,(749-z)/61)*16*cos(a)
        return p
    def bib(t,v):
        z=684+v*87
        return cheek(t*(.29+v*.85),z,1)
    grid([[bib(j/12,i/14) for j in range(-12,13)] for i in range(15)],ivory,False)
    for s in (-1,1):
        ps=[bib(s,i/18) for i in range(19)]
        cord(ps,3.8,seam)
        cord([p+Vector((s*2,-1.7,0)) for p in ps],1.51,brick)
    for j in range(4):
        for i in range(10-j*2):
            a=(i-(9-j*2)*.5)*.171+.033*(-1)**j+rng.uniform(-.041,.041)
            z=771-19*j+rng.uniform(-3.9,3.9)
            v=Vector((sin(a),-cos(a),0))
            p=cheek(a,z,-1);q=cheek(a+rng.uniform(-.065,.065),z-rng.uniform(11,17),1.3)
            leaf(p,q,rng.uniform(2.1,3.6),grey if i%2 else stone,v*3,v,.47)
    for s in (-1,1):
        for j in range(6):
            a=.68+.255*j
            v=Vector((s*sin(a),-cos(a),0))
            p=cheek(s*a,824,-2)
            q=cheek(s*(a+.19),768+7*sin(a*7),3)
            feather(p,q,11.44,ivory if j<4 else grey,v*8,v,wheat if j<4 else dove,.48)
        for i in range(3):
            a=.13+.154*i
            p=cheek(s*a,801,1.9)
            q=cheek(s*(a-.04),767+3*i,4.6)
            leaf(p,q,8.4,wheat if i%2 else ivory,(s*1,-3,0),(s*.45,-1,0),.49)
        for j in range(9):
            a=.45+.036*j
            p=cheek(s*a,825-1.6*j,1)
            q=cheek(s*(a+.18),780+1.6*j,2.6)
            leaf(p,q,6.3,jet if j%2==0 else ash,(5*s,-9,0),(s*.61,-.77,0),.44)
        for j in range(6):
            a=.71+.14*j
            p=cheek(s*a,818-.8*j,1)
            q=cheek(s*(a+.35),789+2*j,2)
            leaf(p,q,4.7,ivory if j%2==0 else wheat,(4*s,-5,0),(s*.61,-.77,0),.56)
    section('Swept falcon crest')
    for s in [-1,1]:
        for i in range(6):
            a=i/5
            feather((s*(9+27*a),-47+a*3,869-13*a),
                    (s*(18+22*a),57-13*a,891-45*a),10.4,
                    slate if i%2 else grey,(s*7,5,-11+7*a),(s*.48,.18,1),dove,.5)
        for j in range(3):
            for i in range(6):
                a=i/5
                t=.89+a*2.08
                p=cheek(s*t,866-20*j,-3)
                q=Vector((s*(54-10*j)*sin(t),60-59*cos(t*.85)-20*j,845-30*j+11*sin(t*4.1)))
                q.y=min(65-7*j,q.y)
                n=Vector((s*sin(t),-cos(t),.27))
                feather(p,q,10.8,slate if (i+j)%3 else ash,n*9,n,dove,.55)
        for i in range(4):
            a=i/3
            feather((s*(8+13*a),-59+2*a,843+a*11),(s*(41+5*a),18+15*a,859+8*a),10,
                    slate if i%2 else grey,(s*7,-7,7),(s*.64,-.25,1),dove,.51)
    for j in range(-3,4):
        x=j*8
        feather((x,-50,857-abs(x)*.25),(x-11,19+3*j,884+6*cos(1.7*j)),9.6,
                  grey if j%2 else slate,(-4,0,9),(0,-.17,1),dove,.44)

    section('Hooked upper bill and cere')
    bill=[(-57,23,813,10),(-69,23,816,13),(-81,18,818,15),(-89,15,818,14),
         (-98,12,815,12),(-105,10,810,10.4),(-110,7.8,804,9),
         (-114,5.4,798,7.3),(-115,3.4,792,4.7),(-113,1.9,787,3),(-111,.61,784,1)]
    def billpoint(row,t):
        y,w,z,h=row
        return Vector((w*sin(t),y,z+h*(1.17 if cos(t)>0 else .7)*cos(t)))
    grid([[billpoint(row,tau*j/28) for j in range(28)] for row in bill],
         lambda i,j: cere if i<3 and min(j,27-j)<=8 else (grey if i<5 else horn))
    for s in (-1,1):
        cord([billpoint(row,s*pi/2) for row in bill[:7]],[2.5,2.5,2.3,1.7,1.1,.78,.2],jet,7)
        cord([billpoint(row,s*.69) for row in bill[2:9]],[.78,1.1,1.12,.96,.68,.44,.17],dove,5)
        ball3((s*15.1,-85,823),(2.5,5,4.8),talon,14,9,(-.2,.09,s*.31))
        ball3((s*16.5,-86,824),(1.6,3.1,2.49),horn,12,8,(-.2,.14,s*.31))
        sweep([(s*25,-63,810),(s*23,-75,810),(s*17,-86,811),(s*12,-92,810)],
              [2.4,2.7,2.4,1.2],cere,8)
    cord([billpoint(row,0) for row in bill[3:9]],[1.24,1.1,1,.8,.54,.27],dove,6)
    section('Lower mandible')
    lower=[(-59,20,805,6),(-70,19,804,6),(-79,15,804,6),(-92,12,802,5),
           (-103,8,799,4),(-108,4,796,2)]
    grid([[billpoint(row,tau*j/20) for j in range(20)] for row in lower],horn)
    for s in (-1,1):
        section(('Right' if s<0 else 'Left')+' falcon eye')
        def eye(x,d,z):
            return Vector((s*(27+.78*x+.625*d),-65+.625*x-.78*d,834+z+.25*x))
        for d,r,c in [(-2,(21,10,18),ash),(1,(16,8,14),jet),(4,(12.5,6.51,11.87),black),
                      (5.9,(11.6,6.2,11.44),iris),(8.2,(7.1,5,7.53),black)]:
            ball3(eye(-1 if d>6 else 0,d,0),r,c,21,12,(0,-s*.19,s*.67))
        ball3(eye(-2.4*s-1.2,13.06,3.8),1.81,chalk,11,6)
        ball3(eye(2.6,12.78,-3.3),.87,cere,7,5)
        sweep([eye(-11,3,1),eye(-4,7.4,9),eye(5,6,9),eye(15,2,7)],
               [1.32,2.46,2.16,.52],jet)
        sweep([eye(-13,.4,-1),eye(-7,6,-9),eye(4,5,-11),eye(16,0,-7)],
              [.66,1.81,2.07,.27],jet)
        for i in range(3):
            p=eye(-17,5+i,3+3*i)
            q=eye(23,1-i,10+4*i)
            leaf(p,q,4+i,ivory if i==0 else (dove if i==1 else grey),
                 (3*s,-4,4),(s*.6,-.8,0),.62)
        feather((s*4,-70,834),(s*11,-43,871),6,grey,(0,-4,3),(s*.18,-1,0),dove,.45)
