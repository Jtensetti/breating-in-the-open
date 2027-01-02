"""711 · The Tracker in the Snow Pass. Local dimensions follow the plate."""
from form import *

U = 1.81 / 910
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
    rng=random.Random(711)
    russet,ginger,tawny,fox='b04619','d36525','e9863d','9b3c18'
    cream,shade,white='fae6c6','d5a77b','fff2e1'
    black,walnut,leather,bright='23151b','39272a','4a3935','89614b'
    dark=mat('Polished ebony','251b20',.08,.24)
    ochre,orange,garnet='bf5d28','9e401b','6f2917'
    brass=mat('Antique brass','ae7841',.58,.36)
    gold=mat('Burnished edge','e2ae61',.58,.35)
    gilt,straw='efc27b','c3986c'
    red=mat('Madder quilted canvas','902e21',0,.8)
    brick,lining,seam='89271c','662325','762319'
    welt,tan,rose='a75832','c27f56','b5654e'
    flax=mat('Waxed linen straps','f2d5a5',0,.72)
    soot,stone,fold='373030','463d39','544740'
    suede,wool,cocoa='67483a','795b47','48302b'

    section('Seat and fly')
    hip=[(403,19,32,0,-1),(427,62,54,0,0),(457,81,62,0,3),
         (497,81,76,0,5),(540,69,66,0,4),(579,46,46,0,2)]
    rows3(hip,soot,32)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' snow trousers')
        leg=[(186,23,24,46,3),(199,27,29,46,3),(207,36,37,47,3),(221,40,44,47,2),
             (236,35,38,47,1),(245,40,43,48,-1),(260,41,43,49,-6),(275,50,53,50,-7),
             (296,48,53,50,-6),(321,47,54,49,-4),(358,49,60,48,-3),
             (403,51,61,46,0),(446,50,67,44,4),(489,42,66,41,4),(530,34,53,37,2)]
        leg=[(z,x,y,s*d,e) for z,x,y,d,e in leg]
        def lp(a,z,h=0):
            k=exp(-((z-245)/57)**2)
            v=1.94*sin(8*a+.016*z+s)+1.4*sin(5*a-.018*z)+k*3.4*sin(3*a+z*.13)
            p=Vector(surface(leg,s*a,z,v+h))
            p.z+=k*(5.7*sin(2*a+.093*z)+3*cos(5*a-.084*z))
            return p
        grid([[lp(j*tau/32,z) for j in range(32)] for z,*_ in leg],stone)
        for a in (0,1.52,pi):
            path=[lp(a,z,.8) for z,*_ in leg]
            cord(path,1.25,fold)
            stitch(path,bright,.75)
        # A bias-cut knee reinforcement sits over an unbroken trouser leg.
        def knee(u,t,d=0):
            a=.334*(u+t)
            z=266+21.5*(t-u)
            return lp(a,z,6+d+3*cos(u*pi/2)*cos(t*pi/2))
        grid([[knee(i/6,j/6) for i in range(-6,7)] for j in range(-6,7)],suede,False)
        for k in (-1,1):
            for path in [lambda t:knee(k,t),lambda t:knee(t,k)]:
                edge=[path(i/6) for i in range(-6,7)]
                cord(edge,1.75,leather)
                grid([edge,[p+Vector((0,13,0)) for p in edge]],cocoa,False)
                stitch([p+Vector((0,-1.7,0)) for p in edge],straw,.69,6.8)
        for i in (-.6,0,.6):
            cord([knee(i,k/5,1) for k in range(-5,6)],.77,bright,5)
            cord([knee(k/5,i,1) for k in range(-5,6)],.77,bright,5)
        section(side+' ribbed gaiter')
        legwrap=[(100,21,21,47,4),(107,24,24,47,4),(113,21,21,47,4),
            (122,25,24,47,4),(131,22,22,47,4),(138,25,26,47,4),(147,24,26,47,4),
            (165,29,29,47,3),(186,30,31,46,3),(193,29,29,46,3),(202,31,31,46,3)]
        legwrap=[(z,x,y,s*d,e) for z,x,y,d,e in legwrap]
        def wrap(a,z,d=0):
            p=Vector(surface(legwrap,s*a,z,d+1.4*sin(a*22+.065*z)))
            p.z+=2.9*sin(2*a+.071*z+s)
            return p
        grid([[wrap(j*tau/66,z) for j in range(66)] for z,*_ in legwrap],wool)
        for a in range(22):
            cord([wrap(tau*(a+.19)/22,z,.27) for z,*_ in legwrap],1.2,bright,5)
        for z in [103,112,138,186,197]:
            cord([wrap(j*tau/44,z,1.7) for j in range(44)],2.3,cocoa,6,True)
            cord([wrap(j*tau/44,z+2,2.1) for j in range(44)],1.26,bright,5,True)
        section(side+' laced boot')
        boot=[(32,18,23,47,8),(44,21,30,47,4),(61,20,25,47,3),
              (72,21,24,47,3),(80,18,19,47,4),(88,20,22,47,5),
              (99,21,23,47,5),(112,20,22,47,4)]
        boot=[(z,x,y,s*d,e) for z,x,y,d,e in boot]
        rows3(boot,leather,24,5,.021)
        def bp(a,z,h=0): return surface(boot,s*a,z,h)
        for z,r,c in [(98,2.1,walnut),(101,2.6,bright)]:
            x,y,d,e=params(boot,z)
            binding((d,e,z),x,y,r,c)
        # The toe is turned out, the back of the heel sits under the shin.
        def foot(x,y,z):
            return Vector((s*(47+x-y*.108),y+.108*x,z))
        heel=[(0,18,17),(4,19,17),(16,17,16),(22,18,17)]
        grid([[foot(rx*sin(tau*j/22),13-ry*cos(tau*j/22),z) for j in range(22)]
            for z,rx,ry in heel],lambda i,j: black if i==0 else walnut)
        shoe=[(-102,4,0,9),(-99,18,0,17),(-92,25,0,24),(-79,28,0,29),(-59,28,0,34),
              (-41,25,3,41),(-23,22,13,51),(-4,21,17,56),(13,22,17,52),(27,17,17,40),(31,6,17,34)]
        out=[]
        for y,w,z,top in shoe:
            out.append([foot(x*w,y,z+h) for x,h in [(1,3),(.93,0),(-.93,0),(-1,3),(-1,7),(-.96,9),(.96,9),(1,7)]])
        grid(out,lambda i,j: '362019' if j in (0,1,2,3,7) else bright)
        grid([[foot(.97*w*sin(tau*j/20),y,z+6+max(0,top-5-z)*max(0,cos(tau*j/20))**.62)
            if j<6 or j>14 else foot(.95*w*sin(tau*j/20),y,z+5+3*cos(tau*j/20)) for j in range(20)]
            for y,w,z,top in shoe],lambda i,j: soot if i<=3 else leather)
        for s1 in (-1,1):
            cord([foot(w*s1*.99,y,z+7) for y,w,z,t in shoe],1.3,straw,5)
            sweep([foot(s1*x,y,z) for x,y,z in [(20,28,44),(23,9,38),(22,-2,31),(21,-12,21)]],1.7,bright)
        cord([foot(27.5*sin(a),-59-4*cos(a),7+27*max(0,cos(a))**.67)
            for a in [-pi/2+pi*j/16 for j in range(17)]],1.55,walnut)
        vamp=[(x,-y,z) for x,y,z in [(0,57,37),(9,52,39),(10,39,45),(8,29,54),(7,23,69)]]
        for j in (-1,1):
            cord([foot(j*x,y,z) for x,y,z in vamp]+[bp(j*.37,z,1.2) for z,*_ in boot[4:-1]],1.55,walnut)
        lace=[]
        for x,y,z in vamp[1:-1]:
            lace.append([foot(j*x*.72,y,z+1) for j in (-1,1)])
        for z in [62,75,88]:
            lace.append([Vector(bp(j*.28,z,1.9)) for j in (-1,1)])
        for pair in lace:
            for p in pair: ball3(p,2.68,brass,8,5)
        for a,b in zip(lace,lace[1:]):
            for j in (0,1):
                p,q=a[j],b[1-j]
                cord([p,(p+q)*.5+Vector((0,-2.8-j,1)),q],1.25,straw,5)
        cord(lace[-1],1.42,straw)

    # The coat has separate skirts and a real open vent, cut wider than the
    # brush at every row. The breast narrows abruptly into the waist belt.
    bod=[(327,122,105,0,9),(387,115,98,0,10),(440,108,95,0,8),
        (482,101,91,0,6),(523,88,77,0,4),(552,75,68,0,1),(573,56,56,0,0),
        (591,54,55,0,0),(604,58,56,0,0),(612,56,55,0,0),(630,61,61,0,-4),
        (654,71,71,0,-9),(677,73,71,0,-9),(702,79,63,0,-5),(719,89,55,0,-1),
        (730,76,48,0,2),(745,45,38,0,2),(750,36,32,0,2)]
    def cut(s,t,z,d=0):
        v=max(0,(580-z)/253)
        start=.012+.255*v**.72+.012*max(0,z-686)
        end=pi-.565*min(1,max(0,(575-z)/142)**.69)
        a=start+t*(end-start)
        r=4.2*(abs(sin(t*pi*10))**.61)+2.4*sin(2*a+.162*z)*exp(-((z-596)/40)**2)
        r+=v*(1.9*sin(a*8+z*.017)+1.4*cos(a*12-z*.023))
        p=Vector(surface(bod,s*a,z,d+r))
        p.y+=max(0,-cos(a))**5*(exp(-((z-500)/43)**2)*9+3)
        p.z+=v**1.95*(22*cos(a)-4+2.6*sin(a*5))
        return p
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' channel quilt and split skirt')
        levels=[327+12*i for i in range(20)]+[z for z,*_ in bod if z>=573]
        levels.extend([565,680,694])
        levels.sort()
        outer=[[cut(s,i/50,z) for i in range(51)] for z in levels]
        grid(outer,red,False)
        grid([[cut(s,i/30,z,-5) for i in range(31)] for z in levels[:22]],lining,False)
        for i in range(1,10):
            path=[cut(s,i/10,z,.71) for z in levels]
            cord(path,1.02,seam,5)
            stitch([cut(s,.008+i/10,z,.73) for z in levels],tan,.64,13)
        for t,k in [(0,1),(1,-1)]:
            edge=[row[int(t*50)] for row in outer]
            grid([edge,[cut(s,t,z,-5) for z in levels]],seam,False)
            cord(edge,2.77,seam)
            sz=levels if t==0 else levels[:22]
            grid([[cut(s,t+k*h*.031,z,1.2) for h in (0,.5,1)] for z in sz],welt,False)
            for h in (.2,.89):
                stitch([cut(s,t+k*h*.031,z,2.25) for z in sz],straw,.87,8)
        grid([outer[0],[cut(s,i/50,327,-5) for i in range(51)]],seam,False)
        cord(outer[0],2.96,welt)
        grid([[cut(s,i/50,z,1.3) for i in range(51)] for z in (327,338)],welt,False)
        stitch([cut(s,i/50,336,2) for i in range(51)],straw,.8,8)
        section(side+' bellows pocket')
        def pkt(u,v,d=0):
            return cut(s,.198+u*.129,441+v*95,11+4*sin(v*pi)+d)
        grid([[pkt(i/9,j/9) for i in range(-9,10)] for j in range(10)],red,False)
        for k in (-1,0,1):
            path=[pkt(k,i/12) for i in range(13)]
            cord(path,1.87,seam,6)
            if k:grid([path,[pkt(k,i/12,-17) for i in range(13)]],brick,False)
        grid([[pkt(i/9,0,d) for i in range(-9,10)] for d in (-17,0)],brick,False)
        cord([pkt(i/9,0) for i in range(-9,10)],2.3,seam)
        def flap(u,v):
            return pkt(u,1.04-(.38-.086*u*u)*v,3.8+1.6*v)
        grid([[flap(i/9,j/5) for i in range(-9,10)] for j in range(6)],brick,False)
        cord([flap(i/9,1) for i in range(-9,10)],2.3,welt)
        stitch([flap(i/9,.88) for i in range(-9,10)],straw,.89,7)
        ball3(flap(0,.78),5.6,brass)
        ball3(pkt(0,.74,9),3.22,gold,9,5)

    section('Storm plackets')
    for s in (-1,1):
        def placket(u,v):
            z=433+151*v
            return Vector(surface(bod,s*(u*.19+.016+.07*(1-v)),z,-7+1.6*sin(pi*u)))
        grid([[placket(i/4,j/14) for i in range(5)] for j in range(15)],brick,False)
        cord([placket(0,j/14) for j in range(15)],2.3,welt)
        stitch([placket(.09,j/14) for j in range(15)],straw,.7)
        for k in range(5):
            ball3(placket(.14,.08+k*.186),2.88,brass,9,6)
    section('Throat wrap')
    rows3([(658,21,24,0,-8),(696,37,48,0,-10),(726,39,45,0,-5),
           (751,42,42,0,-4),(779,34,32,0,-3),(795,31,34,0,0)],fold,32,7,.046)
    for i in range(6):
        d=(-1)**i
        sweep([(d*x,y,z+6*i) for x,y,z in [(29,-30,729),(16,-49,719),(-5,-52,718),(-33,-33,731)]],
            [6,7,5,4],stone if i%2 else leather,7)
    section('Standing wind collar')
    def high(t,v,h=0):
        a=.13+.87*v+t*(tau-2*(.13+.87*v))
        r=53+13*v**2+h+2.4*sin(12*a)+2*cos(12*v)
        return Vector((r*sin(a),4-r*.95*cos(a),696+86*v-31*max(0,cos(a))**2))
    for k,c in [(0,red),(-5,lining)]:
        grid([[high(j/54,i/12,k) for j in range(55)] for i in range(13)],c,False)
    for t in (0,1):
        cord([high(t,i/16) for i in range(17)],3.8,welt)
        stitch([high(.01 if t==0 else .99,i/16,1.4) for i in range(17)],straw,.8,8)
    cord([high(i/64,1,-1.7) for i in range(65)],4.64,welt)
    stitch([high(i/64,.93,2.6) for i in range(65)],straw,.96,8)
    for v in (.35,.64):
        cord([high(i/64,v,.5) for i in range(65)],1.86,seam)

    section('Waist belt and double keepers')
    def bp(a,z,d=0):
        return (sin(a)*(61+d),-cos(a)*(62+d),z)
    grid([[bp(j*tau/56,z,d) for j in range(56)] for z,d in [(574,-5),(574,2),(578,3),(591,3),(596,2),(596,-6)]],suede,True,False)
    for z in (575,595):cord([bp(j*tau/56,z,3) for j in range(56)],1.7,cocoa,6,True)
    for s in (-1,1):
        for t in (.77,pi-.77,1.58):
            cord([bp(s*(t+.081*i),z,6) for i,z in [(-1,576),(-1,594),(1,594),(1,576)]],2.31,brass)
        for y in (-1,1):
            for x in (22,30):ball3((s*x,y*sqrt(65**2-x*x),585),2.46,black,8,5)

    section('Harness yoke and sternum strap')
    def web(points,w,d,n):
        p=list(map(Vector,points))
        rows=[]
        for i,k in enumerate(p):
            t=(p[min(i+1,len(p)-1)]-p[max(0,i-1)]).normalized()
            u=t.cross(Vector(n)).normalized()
            v=u.cross(t)
            rows.append([k+w*.5*x*u+d*.5*y*v for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]])
        grid(rows,flax,True,True,False)
        for k in (2,3):
            cord([r[k] for r in rows],1.45,straw,5)
            stitch([r[k].lerp(r[5-k],.18) for r in rows],white,.82,8)
    for s in (-1,1):
        route=[(6,-86,666),(21,-79,687),(36,-68,701),(46,-53,718),
            (54,-33,731),(59,-15,738),(60,7,738),(56,25,734),(47,45,718),
            (36,53,701),(21,60,682),(7,66,665)]
        web([(s*x,y,z) for x,y,z in route],17.5,5,(s,0,0))
        for z,y,x in [(710,-63,41),(716,-58,45)]:
            cord([(s*(x+u*7.7),y+u*.44,z-u*6) for u in (-1,1)],2.5,brass)
    web([(0,-87,668),(0,-86,649),(0,-75,629),(0,-66,609),(0,-69,586)],19,5,(0,-1,0))
    web([(0,67,667),(0,65,652),(0,62,634),(0,66,606),(0,69,580),(0,76,547)],19,5,(0,1,0))
    for sign,yy in ((-1,-89),(1,69)):
        for y,z,p in [(yy,664,[(-10,-12),(10,-12),(15,0),(7,12),(-7,12),(-15,0)]),
                      (70*sign,585,[(-14,-11),(14,-11),(14,11),(-14,11)])]:
            rows=[[(x,y+sign*d,z+h) for x,h in p] for d in (-4,3)]
            grid(rows,flax,True,True,False)
            cord(rows[-1],1.92,brass,6,True)
            for s in (-1,1):stitch([(-8,y+sign*3.67,z+s*8),(8,y+sign*3.67,z-s*8)],bright,.8,5.1)
    section('Diamond tail flap')
    # A bias-cut panel with its own underside. Its apex hangs from the central
    # linen tab and the lower point skims the top of the white-tipped brush.
    def diamond(u,v,d=0):
        a,b=(u+v)*.5,(u-v)*.5
        w=40-14*max(0,a)
        z=496+45*a+25*max(0,a)+8*abs(b)
        x=w*b
        y=74+.72*(566-z)-.002*x*x+d
        y+=3.7*abs(sin(tau*u)*sin(tau*v))**.61
        return Vector((x,y,z))
    for d,c in [(0,rose),(-5,lining)]:
        grid([[diamond(i/12,j/12,d) for i in range(-12,13)] for j in range(-12,13)],c,False)
    for j in range(-2,3):
        for path in [lambda u:diamond(j/2,u),lambda u:diamond(u,j/2)]:
            pts=[path(i/12) for i in range(-12,13)]
            if abs(j)==2:
                grid([pts,[p+Vector((0,-5,0)) for p in pts]],suede,False)
                cord(pts,2.54,welt)
                stitch([p+Vector((0,2.75,0)) for p in pts],straw,.87,6)
            else:cord(pts,1,lining,5)
    section('Winter brush')
    tail=[(108,2,2,0,153),(131,14,15,0,159),(166,28,30,0,162),
        (220,44,44,0,164),(255,46,46,0,163),(297,50,53,0,159),
        (335,47,51,0,155),(390,41,43,0,142),(431,31,34,0,126),
        (462,26,26,0,108),(487,21,24,0,93),(512,15,18,0,71)]
    grid([[surface(tail,a*tau/32,z,1.3*sin(13*a+.02*z)) for a in range(32)] for z,*_ in tail],
        lambda i,j: cream if i<=3 else orange)
    for layer,z in enumerate([488,449,408,367,332,305,264,224,195,160]):
        for i in range(18):
            a=tau*(i+.48*(layer%2))/18
            p=Vector(surface(tail,a,z,-4))
            end=max(107,z-rng.uniform(56,83))
            v=Vector((sin(a),-cos(a),0))
            q=Vector(surface(tail,a+.064,end,1.48))+v*1.1
            q.z-=rng.uniform(1,7)
            col=rng.choice([ochre,ginger,russet,orange]) if layer<6 else rng.choice([white,cream,'f4cea8'])
            if layer==5:q.z+=9
            leaf(p,q,6.8 if z>430 or z<160 else 9.5,col,v*4.3,v,.47)

    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' storm sleeve')
        sleeve=[(468,17,18,135,-18),(491,20,20,133,-17),(501,25,26,130,-17),
          (514,22,22,128,-16),(524,28,27,125,-14),(537,24,24,122,-11),
          (547,30,30,118,-9),(562,25,26,113,-6),(572,31,31,111,-2),
          (584,26,28,103,1),(607,33,35,97,5),(627,29,30,93,3),
          (642,32,31,91,1),(681,28,32,83,-1),(698,26,29,79,-1),
          (714,21,22,74,0),(725,11,14,68,1)]
        sleeve=[(z,x,y,s*d,e) for z,x,y,d,e in sleeve]
        def sp(a,z,d=0):
            k=exp(-((z-550)/63)**2)
            v=1.62*sin(a*7+.02*z)+k*2*sin(a*3+z*.16+s)
            p=Vector(surface(sleeve,s*a,z,d+v))
            p.z+=k*(6*sin(a*2+z*.11)+4*sin(a+z*.08))
            return p
        grid([[sp(j*tau/32,z) for j in range(32)] for z,*_ in sleeve],red)
        for a in (0,1.59,pi):
            path=[sp(a,z,.8) for z,*_ in sleeve]
            cord(path,1.13,seam,5)
            stitch(path,rose,.69)
        for z in [685,700]:
            cord([sp(j*tau/32,z,1.3) for j in range(32)],1.9,brick,6,True)
        section(side+' lined cuff')
        def cuff(a,z,d=0):
            return Vector((s*(135-.25*(z-470)+(22+d)*sin(a)),-18-(22+d)*cos(a),z+6*sin(a)))
        grid([[cuff(j*tau/32,z,d) for j in range(32)] for z,d in [(464,-6),(464,1),(477,2),(489,1),(497,2),(497,-2)]],wool,True,False)
        for z in (465,478,496):
            cord([cuff(j*tau/36,z,2) for j in range(36)],2.27,bright,6,True)
            stitch([cuff(j*tau/36,z+2,3) for j in range(37)],straw,.83,7)
        section(side+' dark paw')
        rows3([(409,8,11,s*137,-23),(420,13,16,s*139,-22),(436,13,18,s*138,-20),
               (453,12,16,s*136,-19),(465,11,12,s*135,-18),(478,12,12,s*134,-19)],walnut,16)
        for i in range(4):
            y=-34+i*8.6
            t=[389,381,382,389][i]
            sweep([(s*139,y,425),(s*141,y,407),(s*136,y-1,t+11),(s*129,y-3,t+4)], [5.1,4.6,4,3.2],leather,8)
            sweep([(s*132,y-2,t+6),(s*128,y-3,t+3),(s*125,y-4,t+2)],[3.1,2.3,.4],dark)
            leaf((s*136,y,454),(s*147,y,413),4.8,leather,(s*5,0,0),(s,0,0),.5)
        sweep([(s*132,-28,444),(s*125,-36,434),(s*121,-42,417),(s*121,-41,408)],[7,6.7,5,4],leather,9)
        sweep([(s*121,-41,408),(s*121,-38,403),(s*124,-36,400)],[3.9,2.5,.4],black)
    section('Mask and ruff')
    neck=[(741,27,29,0,-1),(749,28,30,0,-1),(762,31,32,0,0),(769,36,35,0,0),(791,38,39,0,-1)]
    rows3(neck,cream,28,11,.026)
    skull=[(778,11,15,0,-18),(782,26,34,0,-9),(791,40,44,0,-2),(805,48,49,0,0),
           (817,47,51,0,1),(831,45,48,0,3),(842,43,46,0,3),
           (854,35,37,0,4),(866,21,25,0,3),(870,6,9,0,2)]
    grid([[surface(skull,a*tau/36,z) for a in range(36)] for z,*_ in skull],
         lambda i,j: cream if i<2 and min(j,35-j)<=8 else (ochre if i<=3 else orange))
    # Combed guard hairs fall from a single whorl between the ears.
    for i,z in enumerate([864,849,831,815,802]):
        for k in range(23):
            a=.92+(tau-1.84)*(k+.5*(i%2))/23
            v=Vector((sin(a),-cos(a),0))
            p=Vector(surface(skull,a,z,-6))
            h=z-rng.uniform(21,46)
            q=Vector(surface(skull,a+.06,max(793,h),rng.uniform(8,16)))
            q.z=h
            q.y+=4
            if i>=3 and cos(a)>.21:q.z+=9
            col=rng.choice([ochre,orange,russet,fox])
            leaf(p,q,8.2,col,v*4,v,.56)
    for i in range(-9,10):
        a=i*.085
        v=Vector((sin(a),-cos(a),0))
        leaf(surface(skull,a,834,-6),surface(skull,a*1.6,861+rng.uniform(-1,11),7),
            4.7,rng.choice([ginger,ochre,russet,fox]),v*5,v,.52)
        leaf((i*3.1,-28,790),(i*4.1,-44,747+abs(i)*3+rng.uniform(-4,5)),
            6,rng.choice([cream,white,shade]),(0,-6,0),(0,-1,0),.55)
    for s in (-1,1):
        for k in range(6):
            for j in range(4):
                z=814-5.3*k
                p=(s*(15+6*j),-44+4*j,z)
                q=(s*(47+5*j+rng.uniform(-3,4)),-29+j*5,z-rng.uniform(3,10))
                c=rng.choice([cream,white,shade]) if k>1 else rng.choice([ochre,fox,russet])
                leaf(p,q,5.6,c,(s*2,-6,3),(s*.58,-1,0),.56)
    # Tapered snout, chin and paired pale whisker cushions.
    muzzle=[(-24,29,25,805),(-42,26,22,802),(-63,20,16,799),
            (-77,14,10.6,797),(-83,9,8,796),(-88,5,5,797)]
    grid([[(x*sin(a*tau/32),y,z+h*cos(a*tau/32)) for a in range(32)] for y,x,h,z in muzzle],
         lambda i,j: (ochre if i<3 else 'd98c50') if min(j,31-j)<max(2,7-i) else white)
    ball3((0,-61,785),(15,23,8),cream,18,9)
    for s in (-1,1):
        ball3((s*10.4,-66,793),(10.7,21,7.2),white,16,8,(.09,0,s*.27))
        ball3((s*23,-37,798),(17,14,10),cream,14,8,(.1,-s*.2,s*.32))
        sweep([(s*x,y,z) for x,y,z in [(0,-86,790),(8,-83,788),(16,-67,787),(22,-53,791),(25,-48,794)]],
              [1.1,1.12,1.18,1.05,.2],walnut)
        for i in range(3):
            ball3((s*(13.9+i*2.2),-79+4*i,793+i%2*2),1.06,bright,7,5)
            sweep([(s*(14+2.2*i),-78+4*i,794),(s*26,-76+4*i,795+i),
                   (s*(39+2*i),-73+3*i,790+4*i)],[.49,.4,.06],shade,5)
    rows3([(793,2,2,0,-88),(797,7,5,0,-88),(801,8,5,0,-87),(803,6,4,0,-86),(804,2,2,0,-86)],dark,18)
    cord([(0,-89,796),(0,-87,790)],1.05,walnut)
    for s in (-1,1):
        ball3((s*4,-92,800),(2,.9,1.4),'100e11',8,5)
        section('Gaze')
        def eye(x,d,z):
            return Vector((s*(19+.92*x+.49*d),-45+.49*x-.87*d,822+z+.155*x))
        for x,d,z,r,c in [(0,-.8,0,(15,6.8,10.3),garnet),(0,1,0,(13,6.6,8.4),black),
                           (0,3.8,0,(9.8,4,5.7),'f2b856'),(-.6,5.8,0,(5.9,3.2,5.86),'bf631a'),
                           (-1,7.52,.46,(2.86,2.4,5.5),dark)]:
            ball3(eye(x,d,z),r,c,16,9,(0,-s*.2,s*.51))
        ball3(eye(-2.2*s-1.2,9.42,2),1.57,white,10,6)
        ball3(eye(2.2,9,-1.7),.71,gilt,8,5)
        sweep([eye(-11,3,0),eye(-4,6.8,5.9),eye(4,6.8,5.8),eye(10,3.5,2.95),eye(15,1,4.2)],
            [.78,1.71,2.13,1.75,.12],black)
        sweep([eye(-13,.4,9),eye(-4,3.2,12.5),eye(4,2,12.7),eye(13,-1,9.3)],
            [1.05,1.9,1.4,.6],tawny)
        sweep([eye(-10,1.9,-1),eye(-5,5,-5.7),eye(4,5,-5.3),eye(10,2,-1)],
            [.3,1.1,1.55,.55],garnet)
        section('Tufted ears')
        ears=[(834,18,12,35,2),(847,23,13,35,2),(861,21,11,37,2),
              (875,16,9,42,3),(892,9.5,6,48,5),(908,3,3,52,5),(910,1,1,52,5)]
        def ear(t,z,h=0):
            w,d,x,y=params(ears,z)
            return Vector((s*(x+w*t),y-d*sqrt(max(0,1-t*t))+t*6-h,z))
        grid([[(s*(x+w*sin(a*tau/20)),y-d*cos(a*tau/20)+6*sin(a*tau/20),z) for a in range(20)] for z,w,d,x,y in ears],
             lambda i,j: walnut if i>=2 else orange)
        p=[(845,.43),(855,.8),(872,.79),(890,.66),(901,.12)]
        grid([[ear((j/6-1)*f,z,1.2+2.1*(j/6-1)**2) for j in range(13)] for z,f in p],'a95541',False)
        for i in (-1,1):
            sweep([ear(i*f,z,2.8) for z,f in p],[2.5,3.5,2.8,2.1,.8],walnut)
        for j in range(7):
            t=(j/3-1)*.52
            leaf(ear(t*.8,849,3),ear(t,891-35*abs(t),3),5,cream if j%2==0 else shade,(0,-2.7,0))
