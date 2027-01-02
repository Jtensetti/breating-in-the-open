"""721 · The Courier Across the Salt Flats. Foxfolk stock and boot last adapted from V207. Local dimensions are in the scale of the wardrobe plate."""
from form import *

U = 1.793 / 906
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

def build():
    rust,verm='a4462b','bb5531'
    gold=mat('Antique gold','e1aa54',.65,.3)
    gilt,straw='efc27b','cc9151'
    cream,shade,white='fae6c6','d5a77b','fff2e1'
    black,walnut,leather,bright='23151b','42231e','66382a','8a4c30'
    dark=mat('Polished ebony','251b20',.08,.24)
    ochre,orange,garnet='d66b2b','bd4d21','873419'
    brass=mat('Aged brass','b27b3f',.55,.33)
    biscuit='6f5442'
    rng=random.Random(721)

    linen=mat('Salt flax','d9b786',0,.86)
    oat=mat('Turned linen','f0cf9f',0,.77)
    welt,umber,inside='b1804e','986742','9f744a'
    teal=mat('Sea glass','217e91',.13,.25)
    lapis,blue,silk='214960','436f95','65a1ba'
    gaiter=mat('Fawn suede','9e7554',0,.82)
    def stud(pos,n,r):
        p,v=Vector(pos),Vector(n).normalized()
        ball3(p,r,brass,12,8)
        ball3(p+v*r*.38,r*.84,lapis,12,8)
        ball3(p+v*r*.64,r*.81,teal,12,8)
        ball3(p+v*r*1.21+Vector((-.9,0,1.52)),r*.16,white,8,4)
    section('Riding breeches')
    # The seat narrows under the crossed coat fronts.
    hip=[(454,26,34,0,3),(471,61,52,0,6),(493,73,60,0,4),(515,68,60,0,4),
         (542,57,51,0,3),(561,47,45,0,3)]
    rows3(hip,biscuit,36)
    for a in [0,pi]:
        cord([surface(hip,a,z,1) for z,*_ in hip[:-1]],1.15,'49382c',6)
    for s in (-1,1):
        side='Right' if s<0 else 'Left'
        section('Riding breeches')
        leg=[(227,22,22,54,0),(243,26,26,53,0),(249,29,25,53,1),
          (259,26,27,52,1),(267,25,25,52,-1),(271,28,30,51,-2),
          (278,25,28,50,-3),(286,26,29,49,-2),(293,28,32,48,-4),
          (304,27,34,46,-7),(319,28,33,45,-8),(346,31,37,44,-6),
          (378,37,49,43,-3),(412,45,62,45,2),(440,49,70,46,7),
          (456,50,73,44,9),(477,47,70,43,9),(500,43,65,41,8),
          (519,34,53,38,5),(540,22,37,35,4),(547,12,27,30,3)]
        leg=[(z,x*.871,y*.87,s*d*.943,e*.82) for z,x,y,d,e in leg]
        def lp(a,z,h=0): return surface(leg,s*a,z,h)
        legrows=[]
        for i,(z,x,y,d,e) in enumerate(leg):
            row=[]
            for j in range(32):
                a=tau*j/32
                p=Vector(lp(a,z))
                if 2<=i<=9:
                    f=sin(3*a+.8*i+s)*.6+cos(a+2*i)
                    p.z+=3.1*f
                    p+=Vector((s*sin(a),-cos(a),0))*sin(5*a+2*i)*1.5
                row.append(p)
            legrows.append(row)
        grid(legrows,biscuit)
        for a in (.55,pi-.56):
            cord([lp(a+.06*sin(z*.028),z,.6) for z,*_ in leg[1:-2]],1.03,'513a30',6)
        section(side+' riding boot')
        boot=[(32,18,23,60,8),(44,21,30,60,4),(61,20,25,60,3),
              (72,21,24,60,3),(80,18,19,60,4),(88,20,22,60,5),
              (99,16,17,59,4),(116,14,15,59,4),
              (124,14,14,59,3)]
        boot=[(z,x,y,s*d,e) for z,x,y,d,e in boot]
        rows3(boot,leather,24,5,.021)
        def bp(a,z,h=0): return surface(boot,s*a,z,h)
        cord([bp(pi,z,.9) for z,*_ in boot],1.26,bright,6)
        # The toe is turned out, the back of the heel sits under the shin.
        def foot(x,y,z):
            return Vector((s*(60+x-y*.108),y+.108*x,z))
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
            for y,w,z,top in shoe],lambda i,j: bright if i<=3 else leather)
        for s1 in (-1,1):
            cord([foot(w*s1*.99,y,z+7) for y,w,z,t in shoe],1.3,straw,5)
            sweep([foot(s1*x,y,z) for x,y,z in [(20,28,44),(23,9,38),(22,-2,31),(21,-12,21)]],1.7,bright)
        cord([foot(27.5*sin(a),-59-4*cos(a),7+27*max(0,cos(a))**.67)
            for a in [-pi/2+pi*j/16 for j in range(17)]],1.55,walnut)

        for a in (-1.63,1.63):
            cord([bp(a,z,1.27) for z,*_ in boot],1.27,bright)
        for z in [59,73,88]:
            sweep([bp(.45*j,z+2*sin(1.82*j+s*z),1.6) for j in range(-3,4)],
                  [.32,1.5,2.1,2.66,1.7,1.45,.31],bright)
        section(side+' four buckle gaiter')
        wrap=[(88,19,21,59,4),(92,21,22,59,4),(101,21,23,59,4),(112,18,20,58,4),
            (123,23,24,57,3),(135,22,22,56,3),(144,25,26,56,3),
            (162,26,27,55,2),(171,29,30,54,1),(182,28,30,54,1),
            (190,31,34,53,1),(202,32,34,53,1),(212,30,32,52,1),(219,31,33,52,1),
            (224,30,31,52,1),(229,32,32,52,1)]
        def fold(a,z,d=0):
            w,h,x,y=params(wrap,z)
            r=d+1.33*sin(z*.23+3*a+s)+.86*sin(z*.17+5*a-s)
            return Vector((s*(x+(w+r)*sin(a)),y-(h+r)*cos(a),z+3.3*sin(2*a+.13*z+s)+.64*cos(7*a)))
        grid([[fold(tau*j/32,z) for j in range(32)] for z,*_ in wrap],gaiter)
        for z,c,r in [(90,umber,1.3),(95,welt,1.37),(220,umber,1.9),(229,welt,2.1)]:
            cord([fold(j*tau/32,z,1.36) for j in range(32)],r,c,5,True)
        grid([[fold(1.4+j*.071,z,1.71) for j in range(9)] for z,*_ in wrap],inside,False)
        for a in (1.38,1.9):cord([fold(a,z,2.08) for z,*_ in wrap],1.35,walnut)
        for z in (102,133,164,203):
            p=fold(1.48,z,4)
            ball3(p,(3,6.6,7),walnut,12,7)
            ball3(p+Vector((s*2.7,0,0)),(2.4,5.25,5.62),brass,12,7)
            ball3(p+Vector((s*3.89,0,0)),(1.48,3.55,3.5),gold,10,7)
            ball3(p+Vector((s*5.2,0,0)),1.57,walnut,8,5)

    section('Fitted linen torso')
    body=[(557,53,50,0,1),(580,48,44,0,1),(598,46,43,0,0),(614,48,46,0,-1),
          (631,53,52,0,-3),(648,57,60,0,-6),(664,60,64,0,-7),
          (677,62,60,0,-6),(690,64,55,0,-4),(701,68,49,0,-2),
          (717,72,42,0,1),(722,64,41,0,2),(729,45,36,0,2),(738,31,31,0,2)]
    def bod(a,z,d=0):
        p=Vector(surface(body,a,z,d))
        p.y+=exp(-((z-665)/28)**2)*max(0,cos(a))**2*(7*exp(-(p.x/15)**2)-3)
        p.z+=exp(-((z-594)/15)**2)*2.1*sin(6*a+z*.41)
        return p
    grid([[bod(i*tau/52,z) for i in range(52)] for z,*_ in body],linen)
    for a in (-2.44,-1.02,1.02,2.44,pi):
        cord([bod(a,z,.75) for z,*_ in body],1.14,welt)
        cord([bod(a+.046,z,.97) for z,*_ in body],.71,oat)
    # The upper facing starts beneath the belt and broadens across the chest.
    flap=[(570,-.99,-.21),(593,-.90,-.075),(616,-.82,.12),(636,-.81,.32),
          (654,-.8,.51),(679,-.68,.7),(693,-.48,.81),(709,.029,.99),(724,.46,.88)]
    def front(u,z,d=0):
        a,b=params(flap,z)
        return bod(a+(b-a)*u,z,2.4+d)
    grid([[front(j/18,z) for j in range(19)] for z in range(570,725,3)],linen,False)
    for u in (0,1):
        cord([front(u,z) for z in range(570,725,3)],2.61,welt)
        cord([front(u,z,2.28) for z in range(570,725,3)],1.44,oat)
        cord([front(.042+.916*u,z,.77) for z in range(570,725,3)],.83,welt,5)
    cord([front(i/20,724) for i in range(21)],1.9,welt)
    section('Six sea glass fastenings')
    for i,z in enumerate([599,623,647,670,689,707]):
        x=params(flap,z)[1]-.17
        cord([bod(x-.21+.051*j,z,4.76) for j in range(6)],1.11,umber)
        stud(bod(x,z,6),(sin(x),-cos(x),0),7.31-i*.277)
    section('Rolled storm collar')
    for s in (-1,1):
        def collar(u,t,d=0):
            a=s*(pi*u+.81*t*(1-u))
            r=31+4*cos(pi*t*2)+6*t+6*t**4+d
            return Vector((r*sin(a),1-r*cos(a),710+18*sin(pi*u*.5)+t*(42-6*u)+4*sin(t*pi)+3*cos(4*a)))
        grid([[collar(i/30,j/10) for i in range(31)] for j in range(11)],oat,False)
        for j in (0,1):
            cord([collar(i/30,j,.3) for i in range(31)],2.15,welt)
        cord([collar(0,j/10,1.3) for j in range(11)],2.25,welt)
        cord([collar(i/30,.89,2.86) for i in range(31)],1.2,inside)
        leaf((0,-34,711),(s*23,-34,748),8.35,white,(s*4,-4,2))
        edgepts=[(s*x,y,z) for x,y,z in [(0,-52,706),(13,-50,717),(23,-39,728),(32,-30,742),(36,-26,752)]]
        sweep(edgepts,[1.34,2.4,2.22,2.9,2.12],umber)
        sweep([(x,y-1.42,z+1.86) for x,y,z in edgepts],[.96,1.28,1.64,1.83,1.32],oat)
        for t in (0,.25,.5,.75,1):
            p=Vector(edgepts[1]).lerp(Vector(edgepts[2]),t)
            ball3(p+Vector((0,-1.26,.46)),.81,white,6,4)

    section('Buckle and leather belt')
    def belt(a,z,h=0):
        q=47.5+.285*(594-z)+h
        return Vector((q*sin(a),1-(q-3)*cos(a),z-3*cos(a)))
    grid([[belt(j*tau/48,z,2) for j in range(48)] for z in (572,575,584,589)],walnut)
    for z,col in [(572,black),(575,bright),(586,bright),(589,black)]:
        cord([belt(j*tau/48,z,2.88) for j in range(48)],1.05,col,5,True)
    for a in (-1.12,1.12,pi):
        cord([belt(a,z,3.5) for z in (570,578,590)],3.16,leather)
    for a in [-.79,-.56,.36,.63]:
        ball3(belt(a,580,3.4),1.8,brass,8,5)
    cord([(x,-55,z+578) for x,z in [(-8,-9),(8,-9),(11,-6),(11,6),(8,9),(-8,9),(-11,6),(-11,-6)]],2.42,gold,8,True)
    cord([(-3,-57,578),(11,-57,578),(17,-53,577)],1.74,brass)

    # The lower coat is split at both centre lines. The back is cut wider to
    # leave room for fur all the way to the opening above the haunches.
    cut=[(235,116,100,0,3),(295,112,97,0,4),(351,107,93,0,5),
         (403,101,90,0,6),(456,95,88,0,6),(487,89,82,0,5),(511,82,76,0,4),
         (535,73,67,0,2),(555,61,57,0,1),(579,51,47,0,1)]
    def panel(a,z,d=0):
        k=max(0,(556-z)/340)
        return Vector(surface(cut,a,z,d+k*(2.25*sin(8*a+.005*z)+1.4*cos(11*a+.02*z))))
    def edge(z,rear):
        w=params(cut,z)[0]
        gap=max(2.42,min(66,.259*(555-z))) if rear else max(2.42,.36*(539-z))
        return asin(min(.91,gap/w))
    def hem(a):return 296+66*cos(a)+6*sin(3*a)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' split coat skirt')
        def cutpoint(u,v,d=0):
            z=576-v*(232+85*u)
            for _ in range(5):
                a=(1-u)*edge(z,False)+u*(pi-edge(z,True))
                z=576-v*(576-hem(a))
            return panel(s*a,z,d)
        for d,col in [(0,linen),(-2.87,inside)]:
            grid([[cutpoint(i/28,j/29,d) for i in range(29)] for j in range(30)],col,False)
        for u in (0,1):
            grid([[cutpoint(u,j/40,d) for d in (-2.87,0)] for j in range(41)],inside,False)
            cord([cutpoint(u,j/45,.24) for j in range(46)],2.21,welt)
            cord([cutpoint(abs(u-.021),j/44,.59) for j in range(45)],1.24,oat)
        for t in (1,.979):
            cord([cutpoint(i/42,t,.6) for i in range(43)],1.78,welt if t==1 else oat)
        for a in (.95,pi-.98):
            cord([panel(s*a,z,.84) for z in range(int(hem(a)),575,4)],.82,welt)
        # Angled hip flaps shed rain and interrupt the waist seam.
        def hipflap(u,t,d=0):
            a=u*1.66+.11
            z=572-t*(25+56*u+8*sin(u*pi*s))
            return panel(s*a,z,d+2.7+3*t)
        grid([[hipflap(i/26,j/8) for i in range(27)] for j in range(9)],linen,False)
        cord([hipflap(i/26,1) for i in range(27)],2.26,welt)
        cord([hipflap(i/26,.91,.96) for i in range(27)],1.37,oat)
        cord([hipflap(0,j/10) for j in range(11)],1.81,welt)
        if s>0:
            grid([[panel(.159+i*.034,572-28*j/7,8.35) for i in range(13)] for j in range(8)],oat,False)
            cord([panel(.159+i*.034,544,8.57) for i in range(13)],1.65,welt)
            ball3(panel(.351,552,9),3.29,brass)
        section(side+' blue flax spray')
        def sprig(x,z,h=0):
            return panel(s*(pi-.661-x/97-.0008*(485-z)),z,3.1+h)
        normal=(.77*s,.71,.12)
        sweep([sprig(x,z) for x,z in [(0,408),(-3,433),(3,461),(-1,476),(-11,506)]],[1.77,1.64,1.34,1.16,.78],lapis)
        for x,z,dx,dz in [(-2,431,-14,23),(-3,427,14,24),(2,448,19,12),(2,461,18,9),(3,463,-18,17),(0,477,14,17),(-8,495,-5,13)]:
            q=sprig(x+dx,z+dz,1.28)
            sweep([sprig(x,z),sprig(x+.47*dx,z+dz*.6,1),q],[1.27,1.05,.44],lapis)
            leaf(sprig(x+dx*.38,z+dz*.48),sprig(x+dx*.89,z+dz*.85+7),4.12,teal,normal,normal)
            if z>=448:
                rosette(q,10.6 if z>471 else 8.67,6,[lapis,blue,silk,blue],gold,normal)

        section(side+' long gathered sleeve')
        sleeve=[(479,16,15,118,-19),(496,18,16,114,-17),(518,20,19,108,-11),
          (540,21,21,104,-6),(555,20,20,99,-2),(566,23,22,96,0),(575,21,21,96,1),
          (582,22,23,94,5),(594,19,21,92,7),(601,21,23,90,8),(608,19,23,90,8),
          (617,20,23,88,7),(640,20,24,84,5),(664,21,24,81,3),(680,23,26,79,2),
          (692,23,27,77,2),(703,21,25,76,2),(714,16,20,75,1),(721,9,10,74,1),(722,4,7,72,1)]
        def cloth(a,z,d=0):
            w,h,x,y=params(sleeve,z)
            elbow=exp(-((z-580)/35)**2)
            r=d+1.06*sin(7*a+.013*z)+.61*cos(9*a-.044*z)+elbow*1.72*cos(3*a+.26*z)
            return Vector((s*(x+(w+r)*sin(a)),y-(h+r)*cos(a),z+elbow*4.76*sin(2*a+.13*z+s)))
        heights=[z for z,*_ in sleeve]
        grid([[cloth(j*tau/32,z) for j in range(32)] for z in heights],linen)
        for a in (1.45,-1.47):
            cord([cloth(a,z,.82) for z in heights],1.16,welt)
        for z in [565,579,596]:
            pts=[cloth(t*.26,z+6*sin(2*t*.26+s),2.02) for t in range(-5,6)]
            cord(pts,[.12,.84,1.58,2,2.4,2.34,2.1,1.89,1.61,.87,.16],oat)
        for a in [.31,.84,1.32,1.97,2.53]:
            sweep([cloth(a,z,1.01) for z in (667,691,703,714,721)],[.18,1.29,1.78,1.27,.14],welt)
        section(side+' folded linen cuff')
        def cuff(a,z,d=0):
            t=(z-479)/51
            r=18.4+3.09*t+d
            return Vector((s*(118-11*t+r*sin(a)),-20+12*t-r*cos(a),z+4.86*sin(a)-3*cos(a)))
        grid([[cuff(tau*j/36,z) for j in range(36)] for z in (479,491,519,530)],oat)
        for z,c,r in [(479,welt,1.9),(483,linen,.95),(525,linen,1.43),(530,welt,2.11)]:
            cord([cuff(tau*j/36,z,.92) for j in range(36)],r,c,5,True)
        grid([[cuff(.94+.072*j,z,2.72) for j in range(15)] for z in (479,506,530)],linen,False)
        for a in (.94,1.92):
            cord([cuff(a,z,3.3) for z in (479,512,530)],1.27,welt)
        for z in (492,514):
            stud(cuff(1.29,z,4.76),(s*.9,-.35,.1),5.58)
        section(side+' dark paws')
        paw=[(417,7,9,126,-26),(422,10,14,126,-26),(434,11,16,126,-25),
             (443,11,14,126,-24),(453,9.3,11,125,-23),(463,10,11,123,-22),
             (479,12,12,118,-19),(499,14,14,113,-16)]
        rows3([(z,w,h,x*s,y) for z,w,h,x,y in paw],walnut,22)
        for j in range(13):
            a=tau*j/13
            p=Vector(surface(paw,a,493,-1))
            end=453+4*sin(3*a)
            q=Vector(surface(paw,a+.14,end,1.2))
            normal=Vector((s*sin(a),-cos(a),0))
            p.x*=s
            q.x*=s
            leaf(p,q,4.55,verm if j%2 else rust,normal*3,normal,.49)
        for i in range(4):
            y=-37+i*7.29
            t=[389,381,382,389][i]
            sweep([(s*126,y,429),(s*129,y,417),(s*129,y-1,t+19),(s*123,y-3,t+9),(s*119,y-5,t+6)],
                  [4.65,4.43,4.06,3.96,3.39],walnut,9)
            sweep([(s*124,y-4,t+11),(s*119,y-5.3,t+6),(s*113,y-6,t+1)],[3.3,2.41,.2],dark)
            ball3((s*132,y,410+i*.87),(2.09,2.62,6.83),leather,9,6)
        sweep([(s*122,-33,446),(s*116,-39,435),(s*110,-41,419),(s*109,-41,409)],[7,6.56,5.32,4.1],walnut,10)
        sweep([(s*109,-41,412),(s*109,-42,407),(s*112,-40,403)],[4,2.51,.3],dark)
    section('Red brush with ivory tip')
    tail=[(113,1,1,-2,119),(143,15,17,0,124),(174,30,31,2,125),(201,38,38,3,124),
          (228,42,45,3,122),(247,45,48,3,119),(276,45,47,3,118),
          (311,43,45,2,116),(352,38,40,1,113),(392,31,34,0,104),
          (425,24,29,0,98),(458,17,23,0,88),(485,11,17,0,74),(504,7,11,0,54)]
    grid([[surface(tail,a*tau/36,z,1.12*sin(a*2.7+.022*z)) for a in range(36)] for z,*_ in tail],
        lambda i,j: cream if i<=3 else orange)
    for layer,z in enumerate([491,463,433,397,361,325,286,258,224,193,166]):
        for i in range(16):
            a=tau*(i+.48*(layer%2))/16
            p=Vector(surface(tail,a,z,-3))
            end=max(112,z-rng.uniform(53,91)) if layer!=7 else rng.uniform(202,236)
            v=Vector((sin(a),-cos(a),0))
            q=Vector(surface(tail,a+.09,end,2.17))+v*1.45
            col=rng.choice([ochre,'ce5d29',orange,'d26a35',verm]) if layer<8 else rng.choice([white,cream,'f4cea8'])
            if layer==6:q.z+=14
            leaf(p,q,min(9.7,params(tail,z)[0]*.325),col,v*3.1,v,.29)

    section('Cream throat and V ruff')
    neck=[(705,18,19,0,-12),(723,27,28,0,-6),(741,24,26,0,-4),
          (759,28,29,0,-1),(775,34,35,0,0),(788,38,38,0,1)]
    rows3(neck,cream,28,11,.026)
    for i in range(22):
        a=tau*i/22
        norm=Vector((sin(a),-cos(a),0))
        v=Vector(surface(neck,a,774,-5))
        q=Vector(surface(neck,a,722+15*(1-cos(a)),1.44))
        leaf(v,q,7.63,white if i%2 else cream,norm*5,norm,.52)
    section('Copper mask and whisker pads')
    skull=[(758,11,15,0,-20),(767,27,34,0,-9),(782,43,43,0,-4),(797,49,49,0,-1),
           (808,48,51,0,1),(820,47,49,0,3),(834,44,47,0,3),
           (845,36,37,0,3),(853,21,25,0,2),(856,6,9,0,1)]
    grid([[surface(skull,a*tau/40,z) for a in range(40)] for z,*_ in skull],
         lambda i,j: cream if i<2 and min(j,39-j)<=9 else (ochre if i<=3 else orange))
    for k in range(23):
        a=.72+(tau-1.44)*k/22
        v=Vector((sin(a),-cos(a),0))
        for i,z in enumerate((830,816,804,787)):
            p=Vector(surface(skull,a,z,-7))
            q=Vector(surface(skull,a,[801,788,775,769][i],7.65))+Vector((0,5,-2*i+3*sin(6*a)))
            if i==3:q+=v*(-7)
            col=(cream if i>=2 and cos(a)>-.24 else [ochre,'b4441e',orange][(i+k)%3])
            leaf(p,q,9.4,col,v*7.6,v,.57)
    for s in (-1,1):
        for j in range(5):
            p=(s*(2+3.6*j),-47+j*.82,809+j*.99)
            q=(s*(2+10*j),-36+2.7*j,844-1.35*j)
            leaf(p,q,3.38,rust if j%2 else ochre,(s*2,-6,2))
    # Tapered snout, chin and paired pale whisker cushions.
    muzzle=[(-24,31,26,791),(-42,26,23,786),(-59,21,15,783),
            (-74,14,11,781),(-83,9,8,778),(-88,5,5,779)]
    grid([[(x*sin(a*tau/32),y,z+h*cos(a*tau/32)) for a in range(32)] for y,x,h,z in muzzle],
         lambda i,j: (ochre if i<3 else 'd98c50') if min(j,31-j)<max(2,7-i) else white)
    ball3((0,-61,767),(15,23,8),cream,18,9)
    for s in (-1,1):
        ball3((s*10.4,-66,775),(10.7,21,7.2),white,16,8,(.09,0,s*.27))
        ball3((s*23,-37,780),(17,14,10),cream,14,8,(.1,-s*.2,s*.32))
        sweep([(s*x,y,z) for x,y,z in [(0,-86,772),(8,-83,770),(16,-67,769),(22,-53,773),(25,-48,776)]],
              [1.1,1.12,1.18,1.05,.2],walnut)
        for i in range(3):
            ball3((s*(13.9+i*2.2),-79+4*i,775+i%2*2),1.06,bright,7,5)
            sweep([(s*(14+2.2*i),-78+4*i,776),(s*26,-76+4*i,777+i),
                   (s*(39+2*i),-73+3*i,772+4*i)],[.49,.4,.06],shade,5)
    rows3([(775,2,2.6,0,-88),(779,7,5,0,-88),(783,8.75,5.3,0,-87),(785,6,4,0,-86),(786,2,2,0,-86)],dark,18)
    cord([(0,-89,778),(0,-87,772)],1.05,walnut)
    for s in (-1,1):
        section('Copper mask and whisker pads')
        ball3((s*4,-92,782),(2,.9,1.4),'100e11',8,5)
        section('Slanted gold eyes')
        def eye(x,d,z):
            return Vector((s*(20.3+.87*x+.49*d),-43+.49*x-.87*d,812+z+.275*x))
        for x,d,z,r,c in [(0,-.8,0,(15.7,6.8,11.1),garnet),(0,1,0,(12.4,6,8.35),black),
                           (0,3.8,0,(10.2,4,6.43),'f2b856'),(-.6,5.8,0,(6.83,3.5,6.74),'ffae22'),
                           (-1,7.52,.46,(3.12,2.4,6.12),dark)]:
            ball3(eye(x,d,z),r,c,16,9,(0,-s*.2,s*.51))
        ball3(eye(-2.2*s-1.2,9.42,2),2.1,white,10,6)
        ball3(eye(2.2,9,-1.7),.71,gilt,8,5)
        sweep([eye(-11,3,0),eye(-4,6.8,5.9),eye(4,6.8,5.8),eye(10,3.5,2.95),eye(15,1,4.2)],
            [.78,1.71,2.13,1.75,.12],black)
        sweep([eye(-13,.4,9),eye(-4,3.2,12.5),eye(4,2,12.7),eye(13,-1,9.3)],
            [1.05,2.38,2.72,.6],cream)
        sweep([eye(-10,1.9,-1),eye(-5,5,-5.7),eye(4,5,-5.3),eye(10,2,-1)],
            [.3,1.1,1.55,.55],garnet)

        for j in range(3):
            sweep([eye(6+j*2,5-j,5.14),eye(11+j*2,5.3-j,5.35),eye(15+j*2,4-j,8.22+j*.52)],
                [1.01,.92,.07],black,5)
        for j in range(6):
            p=(s*(10+2*j),-51+1.15*j,785+j*2.13)
            q=(s*(39+2.44*j),-34+2.4*j,771+j*3.1)
            leaf(p,q,4.2,white if j%2 else cream,(s*4,-5,3))
        section(('Right' if s<0 else 'Left')+' cupped fox ear')
        ears=[(820,15,10,34,1),(837,18.75,11.51,36.98,2),(852,18.96,10.65,37.64,2),
              (862,19.57,10,38,2),(875,16,8.67,42,3),(891,10,6,48,4),(903,3,2.51,54,5),(906,1,1,55,5)]
        def ear(t,z,h=0):
            w,d,x,y=params(ears,z)
            return Vector((s*(x+w*t),y-d*sqrt(max(0,1-t*t))+t*5.2-h,z))
        grid([[(s*(x+w*sin(a*tau/20)),y-d*cos(a*tau/20)+5.2*sin(a*tau/20),z) for a in range(20)] for z,w,d,x,y in ears],
             lambda i,j: walnut if i>=4 else orange)
        p=[(834,.43),(850,.8),(872,.79),(890,.66),(901,.12)]
        grid([[ear((j/6-1)*f,z,1.2+2.1*(j/6-1)**2) for j in range(13)] for z,f in p],'a95541',False)
        for i in (-1,1):
            sweep([ear(i*f,z,2.8) for z,f in p],[2.5,2.96,2.8,2.1,.8],walnut)
        for j in range(7):
            t=(j/3-1)*.52
            leaf(ear(t*.8,838,3),ear(t,899-26*abs(t),3),5,cream if j%2==0 else shade,(0,-2.7,0))

    # Each half of the crown is an annulus bounded by an ear opening
    # inside and the hat rim or the centre seam outside. No cap seals an ear.
    cane,honey,reed,sun='d9944d','eaae65','bb7331','ffd78a'
    section('Perforated straw crown')
    radius=68
    def crown(u,t,s,d=0):
        dx=cos(t)*26.21
        dy=sin(t)*26.21-1
        a=dx*dx+dy*dy
        b=39*dx
        lim=(-b+sqrt(b*b+a*(radius**2-39**2)))/a
        if dx<0:lim=min(lim,-39/dx)
        k=1+u*(lim-1)
        x=39+k*dx
        y=k*dy
        slope=max(0,1-(x*x+y*y)/(radius*radius))
        z=828+51*slope**.61-.33*y+d
        return Vector((s*x,y+3,z))
    for s in (-1,1):
        grid([[crown(i/15,tau*j/48,s) for j in range(48)] for i in range(16)],
             lambda i,j: [honey,cane,honey,sun,cane][(i+j//8)%5],True,False)
        cord([crown(0,tau*j/48,s) for j in range(48)],1.75,reed,5,True)
        cord([crown(.052,tau*j/48,s,1.1) for j in range(48)],1.07,sun,5,True)
        for i in range(6):
            cord([crown(.1+i*.153,tau*j/48,s,.45) for j in range(48)],.94,cane if i%2 else honey,4,True)
        for j in range(11):
            cord([crown(i/12,tau*j/11+.019*sin(i),s,.79) for i in range(13)],.59,sun,4)
    # The inner sweat pads nest on the crown of the skull, leaving both
    # free ear channels open at the sides.
    for sign in (-1,1):
        for d in (-1,1):
            sweep([(d*7,sign*26,837),(d*7,sign*29,845),(d*7,sign*37,856-9*sign),
                   (d*7,sign*45,865-14*sign)],[7,7,5.25,4],inside,8)
    section('Wide woven brim')
    # The front sweeps up over the eyes. Crossings and a rolled binding
    # leave a visible rim around the linked rings of cane.
    def brim(t,a,d=0):
        k=68+55*t
        z=828-.33*k*cos(a)-15*t**1.6+10*t**2*max(0,-cos(a))+t*(1.1*cos(7*a)+1.4*cos(4*a))+d
        return Vector((k*sin(a),3+k*cos(a),z))
    grid([[brim(i/14,j*tau/72,.11) for j in range(72)] for i in range(15)],
         lambda i,j:[reed,honey,cane,sun,cane][(i+j%2)%5],True,False)
    for i in range(15):
        t=i/14
        cord([brim(t,tau*j/72,.72*sin(tau*j*18/72+pi*i)) for j in range(72)],
             1.98 if i<14 else 2.45,[cane,honey,sun,cane,reed,honey][i%6],4,True)
    for j in range(46):
        a=tau*j/46
        cord([brim(i/14,a+.003*sin(i),1.42*cos(pi*(i+j))) for i in range(15)],
             .91,sun if j%2 else honey,4)
    cord([brim(1,tau*j/112,.98*cos(j*pi)) for j in range(112)],1.52,cane,4,True)

    section('Sea blue twisted hatband')
    peacock,marine,edgeblue='346469','234850','62969a'
    def sash(a,k,d=0):
        z=830-.33*68*cos(a)+k*18+1.66*sin(a*3+4*k)
        r=69-4.1*k+2.42*sin(k*pi)+d
        return Vector((r*sin(a),3+r*cos(a),z))
    grid([[sash(tau*j/48,i/10) for j in range(48)] for i in range(11)],
         lambda i,j: marine if i%5==1 else peacock,True,False)
    for k,c,r in [(.02,marine,1.72),(.18,edgeblue,1.28),(.44,peacock,2.1),(.72,marine,1.35),(.89,edgeblue,1.52),(1,peacock,1.68)]:
        cord([sash(tau*j/48,k,.77) for j in range(48)],r,c,5,True)
    section('Knotted scarf and silk ends')
    ball3((0,76,814),(11,11,14),peacock,18,11,(.12,.31,.14))
    for i in (-1,0,1):
        sweep([(-9,78,820+2*i),(-5,83,817+2*i),(0,86,813+2*i),(6,84,809+2*i),(10,81,807+2*i)],
              [1.01,1.87,2.47,1.84,.77],edgeblue if i==0 else marine)
    for s in (-1,1):
        def ribbon(x,t,h=0):
            w=6+8*sin(t*pi)+4*t
            x0=s*(3+11*t+sin(t*pi*1.52)*5.32)
            y=76+59*sin(min(t,.68)*pi/1.36)+10*t
            z=813-(86 if s>0 else 116)*t+4*sin(2*t*pi)
            z+=x*7*t**3+11*sin(pi*t)
            return Vector((x0+x*w,y+sin(2*pi*x+3*t)*2.1+4*x*t+h,z))
        grid([[ribbon(j/7-1,i/29) for j in range(15)] for i in range(30)],
            lambda i,j: edgeblue if j in (0,12) else (marine if j==5 else peacock),False)
        for x in (-1,-.8,.89):
            cord([ribbon(x,i/26,.58) for i in range(27)],.87,edgeblue if x<0 else marine,4)
        for j in range(13):
            p=ribbon(j/6-1,1,.45)
            cord([p,p+Vector((.37*sin(j),.13,-2.61-1.6*cos(j)))],[.51,.26],edgeblue,4)
