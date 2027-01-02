"""V214 · The Wind Reader. Local dimensions are in the scale of the wardrobe plate."""
from form import *

U = 1.95 / 834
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
def rosette(p,r,n,col,heart,normal=(0,-1,0)):
    p,ax=Vector(p),Vector(normal).normalized()
    u=ax.cross(Vector((0,0,1))).normalized()
    v=u.cross(ax)
    for i in range(n):
        t=tau*i/n
        e=u*cos(t)+v*sin(t)
        x=p+e*r*(1 if i%2 else .91)
        leaf(p,x,1.96*r/n,col[i%len(col)],ax*r*.12,ax,.42)
    ball3(p+ax*r*.093,.205*r,heart,12,7)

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
    salt,ivory,flax,ash='ffefda','f2ddbf','ddbc91','b4916a'
    wine,sienna,russet,dark='773f27','a95c32','89462b','3b231f'
    straw,reed,pale,honey='d49a53','b6773b','f2ce86','e8b257'
    pine,moss,sage,green='203b31','344937','667344','21342c'
    jet,quill,ink,silver='232029','36323a','171620','555056'
    gold=mat('Compass gold','f6b747',.55,.29)
    bronze=mat('Old bronze','b37838',.53,.39)
    leather=mat('Polished hide','73402b',.05,.44)
    horn=mat('Horn','39292a',.04,.29)
    black=mat('Obsidian','15121a',.03,.22)
    

    section('Gathered trousers')
    rows3([(359,34,41,0,3),(394,74,60,0,7),(427,72,61,0,5),(482,48,38,0,2)],ivory)
    for s in (-1,1):
        side='Right' if s<0 else 'Left'
        section(side+' foot and talons')
        # Low, scaly tarsus and three spreading toes opposed by the rear hallux.
        dx=s*81
        shank=[(16,12,17,dx,7),(23,19,21,dx,6),(33,16,20,dx,7),
               (43,13,16,dx,7),(55,12,13,dx,8),(72,10,12,78*s,10),
               (88,10,12,76*s,12),(104,12,14,74*s,12),(119,12,14,74*s,12)]
        rows3(shank,'80543c',18)
        for z in range(35,108,8):
            x,y,c,d=params(shank,z)
            binding((c,d,z),x-1,y-1,2.1,dark,16)
            ball3((c,d-y+1,z+2.35),(x*.73,2.9,3.8),'b98556',10,5)
        for j,(xx,yy) in enumerate([(7,-78),(47,-36),(-48,-34),(2,53)]):
            a=Vector((dx,6,27))
            v=Vector((xx*s,yy,0))
            w=v.normalized()
            lateral=w.cross(Vector((0,0,1)))
            def toe(t,z):
                return Vector((dx,6,z))+v*t+lateral*(sin(t*pi)*(-4 if j==2 else 4))
            base=[toe(t,z) for t,z in [(0,28),(.2,22),(.44,14),(.68,10),(.82,10),(1,12)]]
            sweep(base,[14,13,10.8,9,10,8.5],'8d5d3c',10)
            count=12 if not j else 9
            for i in range(1,count):
                t=i/count
                centre=toe(t,10+17*(1-t)**2.4+1.4*t)
                r=12-3.1*t
                pts=[centre+r*(lateral*cos(pi*k/8)+Vector((0,0,sin(pi*k/8)))) for k in range(9)]
                cord(pts,1.7,dark,5)
                cord([v+w*2.15 for v in pts[1:-1]],1.25,ash,5)
            p=base[-1]
            sweep([p-w*3,p+w*4+Vector((0,0,1)),p+w*13+Vector((0,0,-1)),
                  p+w*19+Vector((0,0,-6)),p+w*22+Vector((0,0,-11.5))],[6.5,7.3,5.3,3.1,.42],horn,10)
            sweep([p+Vector((0,0,7)),p+w*9+Vector((0,0,6)),p+w*17+Vector((0,0,1))],[1,1.08,.22],silver,5)

        section('Gathered trousers')
        trousers=[(201,21,23,63,7),(215,23,25,61,5),(223,30,31,59,3),(231,27,30,58,1),
          (237,34,35,55,-1),(248,34,34,54,-2),(254,28,30,52,-6),(264,31,35,51,-8),
          (273,35,38,50,-10),(291,39,42,49,-11),(310,42,48,47,-8),
          (340,43,53,45,-4),(376,44,55,43,1),(414,39,49,39,5),(454,28,34,33,5)]
        trousers=[(z,x,y,s*d,e) for z,x,y,d,e in trousers]
        rows=[]
        for i,(z,x,y,c,d) in enumerate(trousers):
            row=[]
            for j in range(32):
                a=tau*j/32
                amp=1.2*sin(9*a+s*.04*z)+1.55*sin(6*a-.016*z)
                if i in range(2,8): amp+=1.38*sin(4*a+z*.13)
                p=Vector(surface(trousers,a,z,amp))
                if i in range(2,9):
                    p.z+=3.8*sin(2*a+z*.125)+1.78*sin(4*a-z*.094)
                row.append(p)
            rows.append(row)
        grid(rows,ivory)
        cord([row[8*s] for row in rows],1.22,ash,6)
        for z,a in [(236,-.8),(253,-.47),(279,.79),(283,-.86)]:
            p=surface(trousers,a*s,z,1)
            q=surface(trousers,(a*.36)*s,z-19,1)
            leaf(p,q,3.6,flax,(0,-2.5,0))

        section(side+' floral greave')
        guard=[(93,15,16,74,11),(98,16,17,74,11),(113,16,19,72,10),
               (136,20,22,70,10),(159,25,27,67,10),(182,29,30,65,8),
               (201,28,29,64,7),(214,26,28,63,6),(218,24,26,63,6)]
        guard=[(z,x,y,s*d,e) for z,x,y,d,e in guard]
        rows3(guard,leather,28)
        def gp(a,z,h=0): return surface(guard,s*a,z,h)
        for z,r,c in [(94,2.6,dark),(97,1.6,straw),(211,2.8,dark),(214,1.45,honey)]:
            x,y,d,e=params(guard,z)
            binding((d,e,z),x,y,r,c,28)
        for a in [pi,-1.23,1.23]:
            cord([gp(a,z,.85) for z,*_ in guard[1:-1]],1.02,sienna,5)
        for z in [105,195]:
            grid([[gp(.93+tau*j/28,z+dz,h) for j in range(28)]
                  for dz,h in [(-6,.5),(-5,2.7),(5,2.7),(6,.5)]],
                  lambda i,j: dark if (j<18 and i==1) else russet,True,False)
            cord([gp(.99+a,z+h,3.4) for a,h in [(-.26,-5),(-.18,-7),(.18,-7),(.26,-5),
                   (.26,5),(.18,7),(-.18,7),(-.26,5)]],1.65,gold,6,True)
            cord([gp(.74,z,4.2),gp(1.02,z,4.5)],1.26,honey)
        sweep([gp(a,z,1.32) for a,z in [(-.08,104),(.11,130),(-.07,157),(0,190)]],1.23,honey,6)
        for i,(a,z) in enumerate([(-.6,145),(.72,154),(-.61,171),(.62,175)]):
            p=gp(.02,z-31,1.65)
            q=gp(a,z,1.9)
            leaf(p,q,3.8,'97a04e' if i%2 else 'b2a05b',(0,-2,2),(s*.26,-1,0))
            sweep([p,gp(a*.29,z-12,2.5),q],[1,.95,.45],honey,5)
        for a,z,r in [(0,193,10.8),(-.6,177,6),(.56,170,5.5)]:
            rosette(gp(a,z,2.5),r,8,['cd7060','f0a27c'],gold,(s*a,-1,.1))

    section('Wrap tunic')
    tunic=[(295,109,91,0,4),(321,106,88,0,4),(350,99,81,0,4),(388,89,73,0,4),
           (423,78,66,0,4),(449,65,57,0,4),(470,56,48,0,3),(486,54,46,0,1),
           (500,58,49,0,1),(512,55,48,0,2),(539,58,53,0,2),
           (568,67,58,0,-.5),(595,74,60,0,-2),(618,82,56,0,1),
           (630,82,50,0,2),(638,66,46,0,2),(646,43,37,0,2),
           (654,36,32,0,2),(675,40,36,0,2)]
    def tp(a,z,h=0): return surface(tunic,a,z,h)
    def hem(a,s):
        if a<1.6: return (296 if s>0 else 321)+(21 if s>0 else 13)*sin((a-.34)*pi/1.26)
        if a<2.22: return 313+47*(a-1.6)
        return 342+109*(a-2.22)/.92
    # Deep side vents in the skirt free the tail fan and meet at the back belt.
    for s in (-1,1):
        panels=[]
        for j in range(10):
            row=[]
            for i in range(34):
                t=i/33
                a=.39+(pi-.39)*t
                b=hem(a,s)
                v=j/9
                z=b+(485-b)*v
                edge=.39*(1-v)+v*(.34 if s<0 else -.28)
                start=edge+(pi-edge)*t
                row.append(tp(s*start,z,1))
            panels.append(row)
        grid(panels,moss,False)
        edge=panels[0][::-1]+[p[0] for p in panels[1:]]
        grid([edge,[(x*.93,y*.91,z+3) for x,y,z in edge]],green,False)
        cord(edge,3.6,green)
        cord([(x*1.022,y*1.022,z) for x,y,z in edge],1.83,honey)
        cord([(x*1.015,y*1.016,z+6) for x,y,z in panels[0]],1.02,straw,5)
        for a,h,t in [(.6,315 if s>0 else 340,1.),
                      (1.13,324 if s>0 else 337,.89),(2.02,352,.84),(2.45,385,.73)]:
            def grass(dx,dz):
                return tp(s*(a+dx*t),h+t*dz,2.5)
            sweep([grass(0,0),grass(-.035,23),grass(-.12,53)],[1.75,1.38,.54],gold,6)
            for x,z,d in [(.22,37,1),(-.23,44,8),(.24,58,13),(-.21,64,29)]:
                leaf(grass(-.04,d),grass(x,z),3.7*t,honey,(0,0,4),
                     (s*sin(a),-cos(a),0),.5)
        # Angled hip pocket with leather flap and brass piping.
        path=[tp(s*a,z,3.5) for a,z in [(.68,442),(1.19,456),(1.43,448),(1.37,411),
              (.99,398),(.75,407),(.68,442)]]
        mesh([pt(p) for p in path[:-1]+[tp(s*1.03,429,8)]],[(i,(i+1)%6,6) for i in range(6)],wine)
        cord(path[:-1],1.45,bronze,6,True)
        sweep([path[0],tp(s*.99,424,9),path[2]],2.2,sienna)
        ball3(tp(s*.99,426,10),3.6,gold,10,6)
    rows3(tunic[6:16],pine,44,8,.014)
    rows3(tunic[15:],pine,40)
    for s in (-1,1):
        cord([tp(s*(pi-a),z,1.4) for a,z in [(.34,493),(.42,514),(.48,542),(.64,568),(.93,585),(1.28,596)]],1.4,bronze)
        # Rolled and lined wing openings.
        # The raised shoulder cap is cut away over the leading edge.
        panels=[]
        for u in [0,.38,.77,1]:
            row=[]
            for j in range(32):
                t=tau*j/32
                row.append((s*(55+21*u+15*cos(t)),3+(42-3*u)*sin(t),581+(56-5*u)*cos(t)))
            panels.append(row)
        grid(panels,pine,True,False)
        for i in (0,-1): cord(panels[i],3.24,leather,7,True)
        cord([(x+s*1.7,y,z) for x,y,z in panels[-1]],1.61,honey,6,True)
        sweep([tp(s*a,z,2) for a,z in [(.9,630),(.78,621),(.62,613),(.57,600)]],1.3,bronze)
    section('Stand collar and fastening')
    # The front of the wrap rises diagonally to the throat.
    flap=[(-.89,520),(-.72,569),(-.52,590),(-.09,608),(.41,627),(.63,645)]
    outer=[tp(a,z,3) for a,z in flap]
    cord(outer,3.8,green)
    sweep([tp(a,z,5) for a,z in flap],1.82,honey)
    for s in (-1,1):
        band=[]
        for z,slit in [(624,.03),(640,.14),(654,.35),(676,.56)]:
            band.append([tp(s*(slit+(pi-slit)*i/22),z,2.6) for i in range(23)])
        grid(band,moss,False)
        cord([r[0] for r in band]+band[-1][1:],2.55,bronze)
        for i in range(4):
            leaf(tp(s*(.75+i*.39),655,3.45),tp(s*(1.12+i*.39),666,3.45),2.88,gold,
                 (0,0,3),(s*sin(.9+i*.39),-cos(.9+i*.39),0))
    p=Vector(tp(-.58,584,6))
    for k in (-1,1):
        ball3(p+Vector((7*k,-3*k,-5*k)),4.36,gold,10,6)
    cord([p+Vector((-8,4,6)),p+Vector((0,-2,0)),p+Vector((8,-3,-6))],2.04,gold)

    section('Compass and wind embroidery')
    # Faceted eight-point compass rose set above two winds.
    def chest(x,z,h=2):
        return Vector(tp(asin(x/params(tunic,z)[0]),z,h))
    ox,oz=35,580
    star=[]
    for i in range(16):
        a=tau*i/16
        length=6 if i%2 else (23 if i%4==0 else 16)
        star.append(chest(ox+length*sin(a),oz+length*cos(a)*1.24,3))
    mesh([pt(p) for p in star+[chest(ox,oz,9)]],[(i,(i+1)%16,16) for i in range(16)],
         [gold if i%2 else pale for i in range(16)],False)
    ball3(chest(ox,oz,8),3.5,honey,10,6)
    cord([chest(ox+14*sin(tau*i/32),oz+14*cos(tau*i/32),2.8) for i in range(32)],.95,straw,5,True)
    def embroidery(path,h=2.3):
        sweep([chest(x,z,h) for x,z in path],[.48]+[1.4]*(len(path)-2)+[.36],honey,6)
    embroidery([(-38,530),(-19,544),(3,546),(26,541),(43,548),(46,557)])
    embroidery([(-45,517),(-28,531),(-8,536),(9,530),(30,530),(45,535)])
    embroidery([(-32,492),(-39,505),(-22,520),(-9,522),(-5,515),(-14,511),(-16,516)])
    embroidery([(-32,554),(-9,568),(14,574),(22,585)])
    # Two small galloping horses worked in bullion.
    for x,z in [(-7,552),(18,508)]:
        def hm(a,b,h=3): return chest(x+a,z+b,h)
        leaf(hm(-11,1),hm(8,4),4.3,gold,(0,-1,1))
        sweep([hm(4,3),hm(9,10),hm(14,10),hm(16,8)],[2.5,2.8,2.3,.8],honey,6)
        for sign in (-1,1):
            sweep([hm(6*sign,2),hm(10*sign,-1),hm(15*sign,-1.5),hm(18*sign,-4)],
                  [1.73,1.22,.96,.46],gold,5)
        sweep([hm(-7,4),hm(-13,6),hm(-19,3)],[1.6,1.7,.3],honey,5)
    def rear(x,z,h=2.5):
        return Vector(tp(pi-asin(x/params(tunic,z)[0]),z,h))
    def wind(path):
        sweep([rear(x,z) for x,z in path],[.3]+[1.6]*(len(path)-2)+[.38],honey,6)
    wind([(-60,614),(-41,607),(-24,609),(-16,621),(-25,626),(-32,620),(-24,618)])
    wind([(-55,594),(-31,596),(-13,605),(0,618),(-10,631),(-33,633),(-43,626)])
    wind([(-56,589),(-28,586),(-4,598),(17,619),(39,625),(54,615)])
    wind([(-2,591),(12,603),(29,615),(47,610),(61,613)])
    wind([(54,597),(44,602),(26,598),(14,585),(22,577),(36,579),(38,588),(28,588)])
    wind([(-29,578),(-11,581),(2,587),(10,575),(26,567),(43,571)])

    section('Belt and tassels')
    def belt(a,z,h=0): return tp(a,z,h+2)
    grid([[belt(j*tau/44,z,r) for j in range(44)] for z,r in [(475,0),(477,3),(490,3),(492,0)]],dark)
    for z in (477,490):
        cord([belt(j*tau/44,z,3.6) for j in range(44)],1.14,sienna,6,True)
    for a in [-2.56,-1.35,-.73,.62,1.48,2.47]:
        cord([belt(a,z,4) for z in [471,496]],3.8,wine)
        ball3(belt(a,480,7),2.14,gold,8,5)
    for i in range(-10,11):
        ball3(belt(i*.29,484,3.2),1.43,bronze,7,4)
    cord([(x,-55,z) for x,z in [(-9,472),(9,472),(13,476),(13,490),(9,494),
         (-9,494),(-13,490),(-13,476)]],2.36,gold,7,True)
    cord([(-13,-55,483),(3,-57,485)],1.75,gold)
    for i in range(2):
        x,z=60+12*i,414-16*i
        sweep([(45,-38,487),(x,-41,464-i*5),(x-3,-47,z+13),(x,-51,z)],2.3,honey)
        for t in (0,8):
            ball3((x,-51,z+t),4,gold,9,5)
        for k in range(8):
            a=tau*k/8
            sweep([(x,-51,z),(x+3*cos(a),-51+3*sin(a),z-8),
                (x+5.7*cos(a),-51+5.7*sin(a),z-28)],[1.9,2,1.46],straw if k%2 else honey,5)

    section('Tail fan')
    for layer,(z0,z1,length,spread,col) in enumerate([(430,246,39,66,jet),(426,288,52,61,ivory),
                                                       (439,338,59,49,salt)]):
        for i in range(-4,5):
            a=i/4
            feather((i*5.2,54+layer*5,z0-9*abs(a)),(spread*a,128-7*layer-22*abs(a),z1+length*a*a),
                15.1-layer*1.35,col if i%2 else [quill,salt,ivory][layer],
                (a*4,11+layer,0),(a*.4,1,0),silver if not layer else flax,.4)
    for s in (-1,1):
        side='Right' if s<0 else 'Left'
        section(side+' wing')
        # Compact flight musculature, then primaries, secondaries and coverts.
        wing=[(410,10,14,145,22),(442,25,30,136,18),(484,35,34,120,14),
              (520,36,37,106,9),(557,34,35,95,5),(591,29,30,85,2),
              (611,21,24,81,1),(623,11,14,78,2),(625,3,7,76,2)]
        rows3([(z,x,y,d*s,e) for z,x,y,d,e in wing],ivory,24)
        def vane(p,q,w,c,bend=(0,0,0),normal=(0,-1,0),ridge=None,t=.44):
            def mirror(v):return (s*v[0],v[1],v[2])
            feather(mirror(p),mirror(q),w,c,mirror(bend),mirror(normal),ridge,t)
        # Pale undersides fan out well behind the dark leading edge.
        for j in range(7):
            a=j/6
            vane((89+45*a,5+22*a,519-50*a),(99+40*a,82+35*a,402-124*a),17.8,
                 ivory if j%2 else salt,(-3,6,0),(-.83,.56,0),flax,.55)
        for j in range(9):
            a=j/8
            x=149+23*cos(a*pi)-10*a
            y=-27+98*a
            vane((133-15*a,y*.6,465+36*a),
                  (x-21*a,y+21,337-112*sin(a*pi*.95)+22*a),20.5,quill if j%3 else jet,
                  (20-2*a,2,0),(1,.5*a-.2,0),silver,.55)
        for d in (-1,1):
            # Two shingled paths of long and short flight feathers on each face.
            for j in range(6):
                a=j/5
                vane((88+35*a,5+d*(21-7*a),531-46*a),
                     (127+48*a,16+d*(36-18*a),323+43*a-34*sin(a*pi)),
                     16,jet if j%2 else quill,(16,d*6,0),(a*.45,d,0),silver,.52)
            for j in range(7):
                a=j/6
                vane((87+28*a,2+d*21,545-25*a),
                     (110+64*a,13+d*(36-13*a),404-39*a+8*sin(a*7)),
                     14.5,quill if j%2 else jet,(8,d*11,0),(.29*a,d,0),silver,.53)
            for j in range(8):
                a=j/7
                vane((75+34*a,3+d*(31-14*a),580-13*a),
                     (91+72*a,12+d*(42-18*a),492-62*a-14*sin(2*a*pi)+7*cos(6*a*pi)),
                     13.7,ivory if j%3 else salt,(5,d*15,0),(a*.31,d,0),flax,.59)
            for j in range(7):
                a=j/6
                vane((75+14*a,2+d*19,607), (78+61*a,6+d*(35-10*a),515-12*a+9*sin(2*a*pi)),
                     12.5,salt if j%2 else ivory,(8,d*13,0),(a*.5,d,0),flax,.59)
            for j in range(5):
                a=j/4
                vane((74+9*a,3+d*11,616),(73+46*a,1+d*29,559-10*a+9*sin(2*a*pi)),
                     10,salt if j%2 else ivory,(5,d*10,0),(a*.6,d,0),flax,.62)
        # Smaller leading-edge feathers fold around the elbow.
        for j in range(5):
            a=j/4
            vane((93+28*a,-7,604-64*a),(121+37*a,9+7*a,533-87*a),15.5,salt if j%2 else ivory,
                 (5,0,0),(1,-.12,0),flax,.6)

    section('Crest and gorget')
    neck=[(608,20,20,0,-12),(634,28,30,0,-9),(655,26,29,0,-5),(673,23,26,0,3),
          (689,21,23,0,7),(707,20,24,0,7),(724,23,27,0,2),
          (735,28,30,0,-5),(749,34,34,0,-11),(763,33,34,0,-12),
          (779,30,31,0,-10),(788,19,23,0,-8),(794,7,8,0,-8)]
    grid([[surface(neck,tau*j/32,z) for j in range(32)] for z,*_ in neck],
        lambda i,j: jet if i>=9 or (i>=7 and min(j,31-j)>10) else salt)
    for i in range(15):
        a=tau*i/15
        norm=Vector((sin(a),-cos(a),0))
        for z,end in [(708,642),(739,682)]:
            p=Vector(surface(neck,a,z,-5))
            q=Vector(surface(neck,a+.05,end+3*sin(a*3),1.8))
            leaf(p,q,6.6,ivory if i%3==0 else salt,norm*5,norm,.58)
    for s in (-1,1):
        for j in range(7):
            a=.57+j*.285
            norm=Vector((s*sin(a),-cos(a),0))
            feather(Vector(surface(neck,s*a,758,-3)),(s*(16+14*sin(a)),1+17*j/3,719-6*j/3),
                10.1,quill if j>3 else (ivory if j%2 else salt),
                norm*5,norm,silver if j>3 else flax,.43)
        for j in range(4):
            a=j/3
            feather((s*(21-11*a),8,767-17*a),(s*(31-6*a),108-15*a,692+42*a),
                     11.7,jet if j%2 else quill,(s*8,6,19),(s*.9,.2,.1),silver,.43)
    # Downcurved upper bill with a separate lower mandible, cere and nares.
    section('Bill')
    b=[(-30,18,742,18),(-43,14.4,738,15),(-60,11.3,732,11.1),
       (-79,9,723,8.35),(-99,6.7,711,6.8),(-115,5.2,700,5.15),
       (-129,3.8,688,4.35),(-140,2.4,676,3.38),(-148,1.3,664,2.1),(-151,.27,658,.5)]
    def billrow(row,a):
        y,w,z,h=row
        return Vector((w*sin(a),y,z+h*(1.12 if cos(a)>0 else .7)*cos(a)))
    grid([[billrow(row,j*tau/24) for j in range(24)] for row in b],
        lambda i,j: ('a24932' if i<4 else 'bc6037') if min(j,23-j)<6 else '883826')
    for s in (-1,1):
        cord([billrow(row,s*pi/2) for row in b],[1.68,1.48,1.17,1.05,.84,.71,.65,.49,.28,.13],dark,6)
        cord([billrow(row,s*.84) for row in b],[.84,.93,.76,.62,.56,.52,.45,.27,.12,.08],straw,5)
        ball3((s*10.4,-55,742),(1.2,5.6,1.7),dark,12,6,(.49,.12,s*.22))
    cord([billrow(row,0) for row in b],[2.6,2.1,1.9,1.6,1.3,1,.8,.54,.27,.1],russet,6)
    section('Gaze')
    for s in (-1,1):
        def eye(x,d,z):
            return Vector((s*(18+.8*x+.6*d),-39+.6*x-.8*d,753+z+.23*x))
        for x,d,z,r,c in [(0,-1,0,(12,6.1,10.4),ink),(0,1.7,0,(8.4,5.1,7.2),dark),
                           (0,3.5,0,(6.3,4.16,6.3),'f6ad39'),(-.8,5.61,0,(3.47,3.1,4.32),black)]:
            ball3(eye(x,d,z),r,c,16,9,(0,-s*.2,s*.64))
        ball3(eye(-1.6*s-1.25,8.43,1.7),1.39,salt,8,5)
        sweep([eye(-9,2,0),eye(-4,5.2,5.6),eye(3,5.6,6),eye(11,2,3)],[.8,1.77,2.16,.52],jet)
        sweep([eye(-10,1,8),eye(-4,2,12),eye(4,1,13),eye(17,-4,10)],[.7,2.43,2.61,.3],salt)
        sweep([eye(-9,1,-1),eye(-3,4,-7.3),eye(4,4,-7.1),eye(15,0,-4)],
              [.7,1.72,2.26,.32],jet)
        for j in range(3):
            leaf(eye(-4,0,-8-j*4),eye(17,-4,-4-j*6),3.7,ivory if j%2 else salt,
                 (s*1,-3,1),(s*.6,-.8,0))
        feather((s*5,-43,749),(s*10,-39,782),6.6,salt,(0,-3,0),(s*.25,-1,0),flax,.47)

    section('Woven brim')
    # Concentric straw courses on bowed, distinctly separated tiers.
    def brim(a,t,h=0,upper=False):
        if upper:
            x,y=81,77
            z=832-23*t*t+8*t*cos(a)+2*t*sin(3*a+.3)
        else:
            x,y=132,127
            z=787-17*t*t+19*t*cos(a)+3*t*t*sin(3*a)
        return Vector((x*t*sin(a),-5-y*t*cos(a),z+h))
    for upper in (False,True):
        n=54 if not upper else 40
        start=.014 if upper else .193
        th=1.6
        courses=6 if upper else 8
        rows=[]
        for d in (-1,1):
            for i in range(courses+1):
                t=start+(1-start)*(i/courses if d<0 else 1-i/courses)
                rows.append([brim(j*tau/n,t,d*th,upper) for j in range(n)])
        grid(rows,lambda i,j: [straw,'d9a25f','deac68'][i%3],True,upper)
        for t,r,c in [(1,2.4,reed),(.985,1.56,pale),(.94,1.15,reed)]:
            cord([brim(j*tau/n,t,1 if t<1 else 0,upper) for j in range(n)],r,c,6,True)
        for i in range(1,courses):
            t=start+(1-start)*i/courses
            cord([brim(j*tau/n,t,1.76,upper) for j in range(n)],.87,pale,5,True)
            if not upper and i%2==1:
                cord([brim(j*tau/n,t,-1.7,upper) for j in range(n)],.95,reed,5,True)
        for j in range(16 if upper else 24):
            a=tau*j/(16 if upper else 24)
            t0=.15 if upper else .31
            for sign in ([1] if upper else [-1,1]):
                cord([brim(a+.068*k/6,t0+(1-t0)*k/6,sign*1.72,upper) for k in range(7)],
                     1.12,reed if sign==1 else straw,5)
    section('Open crown')
    # Uprights bound to the underside of the smaller dome. Air passes between them.
    for i in range(18):
        a=tau*i/18
        p,q=brim(a,.43),brim(a,.62,0,True)
        cord([p,p.lerp(q,.14),p.lerp(q,.77),q],[4.2,3.55,3.23,4.89],straw,8)
        sweep([p.lerp(q,.52),brim(a+.037,.62,-6,True),brim(a+pi/18,.62,-3,True),
              brim(a+.31,.62,-6,True),brim(a+.349,.43).lerp(brim(a+.349,.62,0,True),.52)],
              [2.4,2.28,3.24,2.28,2.4],pale,5,2)
    for t,h,upper,c in [(.436,2.5,False,reed),(.44,5,False,pale),(.63,-3,True,reed)]:
        cord([brim(tau*j/48,t,h,upper) for j in range(48)],1.9,c,6,True)
    section('Hat strings and plumes')
    for s in (-1,1):
        for i in range(2):
            x=s*(56+13*i)
            z=684-17*i
            sweep([(s*33,-6+15*i,781),(s*39,-2+14*i,738),(x,16+18*i,z+15),(x,19+19*i,z)],
                  [2.1,2.44,2.25,1.88],wine,7)
            p=Vector((x,19+19*i,z))
            ball3(p,4.25,gold,10,5)
            for k in range(6):
                a=tau*k/6
                sweep([p,p+Vector((2.3*cos(a),2.3*sin(a),-6)),p+Vector((5*cos(a)+3*s,5*sin(a)+7,-24))],
                      [1.71,2.1,1.31],straw if k%2 else pale,5)
        for i in range(5):
            a=i/4
            feather((s*(9+14*a),20,760-4*i),(s*(13+25*a),132-8*i,733-9*i),
                    12.6,jet if i in (0,3) else (ivory if i==1 else quill),
                    (s*7,4,6+3*i),(s*.9,0,.54),silver if i!=1 else flax,.4)

    section('Wind pennants')
    # Every fly runs downwind. Flutter phase, length and staff rake differ.
    flags=[(-41,12,-72,38,858,108,10,'365e5a',-65),
           (-23,5,-67,17,895,112,11,'e6a530',-12),
           (7,-7,24,-19,908,92,11,'44748b',-15),
           (31,-9,57,-19,870,98,10,'486043',-26),
           (-8,28,-28,53,878,151,12,'f3dfb7',-36),
           (33,21,81,45,857,74,8,'9b5836',-12)]
    for i,(ax,ay,x,y,z,L,w,col,drop) in enumerate(flags):
        a=atan2(ax,-ay)
        t=hypot(ax/81,ay/77)
        base=brim(a,t,0,True)
        top=Vector((x,y,z))
        cord([base,top],1.93,wine,8)
        for t in (0,.75,.93,1):
            ball3(base.lerp(top,t),3.63 if t==1 else 2.64,gold,9,5)
        phase=i*2.35
        def flag(t,d,h=0):
            k=.92+.18*sin(pi*t)-.94*t**5
            v=top+Vector((-L*t, .63*L*t+6*sin(t*9+phase)*t,
                          -w-3+drop*t+8*sin(10*t+phase)*sin(t*pi*.88)))
            v+=Vector((.12*w*d*sin(7*t),-4*d*sin(t*8+phase)+h,d*w*k))
            return v
        rows=[]
        for j in range(25):
            t=j/24
            rows.append([flag(t,d,h) for d,h in [(-1,-.6),(0,-.8),(1,-.6),(1,.6),(0,.8),(-1,.6)]])
        grid(rows,col)
        for d in [-.93,.93]:
            cord([flag(j/24,d,-.68) for j in range(25)],.66,pale if i!=4 else straw,5)
        if i==4:
            cord([flag(j/24,.18*sin(2*pi*j/24),-1.09) for j in range(1,21)],1.08,sage,5)
            for k in range(2,17,3):
                leaf(flag(k/24,0,-1),flag((k+2)/24,.74*(-1)**k,-1.12),2.42,sage)
        else:
            for k in range(2,8,3):
                cord([flag(k/24,-.71,-1.03),flag((k+2)/24,0,-1.12),flag(k/24,.72,-1.03)],1.01,honey,5)
