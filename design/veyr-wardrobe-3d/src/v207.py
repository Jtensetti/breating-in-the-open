"""V207 · The Dust Rider. Local dimensions are in the scale of the wardrobe plate."""
from form import *

U = 1.75 / 906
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

def build():
    rust,verm,clay,hem='a4462b','bb5531','872f1e','642719'
    gold=mat('Antique gold','e1aa54',.65,.3)
    gilt,straw='efc27b','cc9151'
    cream,shade,white='fae6c6','d5a77b','fff2e1'
    black,walnut,leather,bright='23151b','42231e','66382a','8a4c30'
    dark=mat('Polished ebony','251b20',.08,.24)
    ochre,orange,garnet='d66b2b','bd4d21','873419'
    olive,lichen,fern='60502d','826940','9a9c51'
    brass=mat('Aged brass','b27b3f',.55,.33)
    biscuit,suede='d7aa75','905531'
    rng=random.Random(207)

    section('Riding breeches')
    # A shallow V under the belt joins the inner saddle patches.
    hip=[(454,26,34,0,3),(471,61,52,0,6),(493,76,63,0,6),(515,72,61,0,5),
         (542,63,54,0,4),(561,47,45,0,3)]
    rows3(hip,biscuit,36)
    for a in [0,pi]:
        cord([surface(hip,a,z,1) for z,*_ in hip[:-1]],1.15,'b7804e',6)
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
        leg=[(z,x,y,s*d,e) for z,x,y,d,e in leg]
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
        # Contrast leather on the inside of the knee and thigh.
        patch=[(272,.07),(294,.52),(319,.73),(346,.88),(378,1.02),
               (397,1.1),(412,.98),(425,.86),(440,.75),(453,.18)]
        pts=[[lp(-pi/2+w*(j/8-1),z,1.8) for j in range(17)] for z,w in patch]
        grid(pts,suede,False)
        for j in (0,-1):
            cord([p[j] for p in pts],1.22,straw,6)
        for a in (.55,pi-.56):
            cord([lp(a+.06*sin(z*.028),z,.6) for z,*_ in leg[1:-2]],1.03,'b7804e',6)
        sweep([lp(a,z,1.2) for a,z in [(1.26,486),(.88,492),(.52,500),(.18,517)]]+[(32*s,-47,544)],2.1,suede)
        sweep([lp(a,z,1.2) for a,z in [(.65,519),(.52,522),(.37,530)]]+[(42*s,-35,540)],1.4,straw)

        section(side+' riding boot')
        boot=[(32,18,23,60,8),(44,21,30,60,4),(61,20,25,60,3),
              (72,21,24,60,3),(80,18,19,60,4),(88,20,22,60,5),
              (99,17,19,59,5),(116,18,20,59,4),(147,23,25,58,4),
              (183,29,31,57,3),(209,31,33,56,1),(232,30,30,55,0),(244,28,28,54,0)]
        boot=[(z,x,y,s*d,e) for z,x,y,d,e in boot]
        rows3(boot,leather,24,5,.021)
        def bp(a,z,h=0): return surface(boot,s*a,z,h)
        for z,r,c in [(232,2.1,walnut),(239,3.8,walnut),(241,1.45,straw)]:
            x,y,d,e=params(boot,z)
            binding((d,e,z),x,y,r,c)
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
        seam=[(x,-y,z) for x,y,z in [(0,57,37),(9,52,39),(10,39,45),(8,29,54),(7,23,69)]]
        for j in (-1,1):
            cord([foot(j*x,y,z) for x,y,z in seam]+[bp(j*.37,z,1.2) for z,*_ in boot[4:]],1.55,walnut)
        lace=[]
        for x,y,z in seam[1:-1]:
            lace.append([foot(j*x*.72,y,z+1) for j in (-1,1)])
        for z in [66,80,96,113,131,150,169,188,207,226]:
            lace.append([Vector(bp(j*.28,z,1.9)) for j in (-1,1)])
        for pair in lace:
            for p in pair: ball3(p,2.68,brass,8,5)
        for a,b in zip(lace,lace[1:]):
            for j in (0,1):
                p,q=a[j],b[1-j]
                cord([p,(p+q)*.5+Vector((0,-2.8-j,1)),q],1.25,straw,5)
        cord(lace[-1],1.42,straw)

    section('Blouse and placket')
    body=[(540,45,42,0,0),(552,52,44,0,0),(564,48,42,0,1),(576,45,40,0,0),
          (595,42,39,0,-1),(620,46,43,0,-3),(639,59,56,0,-9),(655,65,61,0,-10),
          (676,68,54,0,-5),(695,70,46,0,-1),(707,66,40,0,0),(716,43,33,0,1),
          (726,29,29,0,1),(743,29,28,0,0),(750,31,29,0,0)]
    rows3(body,cream,56,18,.033)
    for s in (-1,1):
        for i in (0,1,2):
            cord([surface(body,s*(.092+.127*i),z,1.2) for z,*_ in body[1:]],1.22 if i==0 else .7,shade if not i else 'f1cfa0',5)
        sweep([(s*3,-30,730),(s*11,-29,739),(s*22,-20,745),(s*30,-6,748),(s*28,12,748)],1.65,white)
    for z in [567,590,613,636,659,682,705,725,738]:
        ball3(surface(body,0,z,2.5),3.05,brass,9,6)
    section('Saddle belt')
    def belt(a,z,h=0):
        return ((63+h-.34*(z-541))*sin(a),2-(55+h-.34*(z-541))*cos(a),z-3*cos(a)+2)
    grid([[belt(tau*j/40,z,h) for j in range(40)] for z,h in [(540,0),(541,3),(554,3),(556,0)]],walnut)
    for z in [542,554]:
        cord([belt(tau*j/40,z,3.2) for j in range(40)],.83,bright,6,True)
    for s in (-1,1):
        for a in (.69,1.81,2.66):
            cord([belt(s*a,z,4) for z in [538,558]],3.5,straw)
        for a in (.39,.55):
            ball3(belt(s*a,548,3.2),1.42,brass,8,5)
    cord([(x,-56,z+5) for x,z in [(-9,532),(9,532),(13,535),(13,550),(9,553),(-9,553),(-13,550),(-13,535)]],2.42,gold,8,True)
    cord([(-13,-56,547),(3,-58,548)],1.8,gold)

    section('Split riding jacket')
    coat=[(525,71,78,0,7),(542,63,68,0,4),(561,54,55,0,2),
          (582,55,49,0,1),(594,53,46,0,-1),(611,54,47,0,-3),(632,62,55,0,-6),
          (652,71,64,0,-10),(669,73,61,0,-8),(685,76,56,0,-3),
          (701,80,48,0,0),(709,74,45,0,2),(718,51,39,0,3),(734,33,33,0,2),
          (745,37,35,0,2),(750,36,35,0,2)]
    def cp(a,z,h=0): return surface(coat,a,z,h)
    def bottom(a):
        if a<1.53: return 598-13*(a/1.53)**1.85
        if a<2.1: return 585-(a-1.53)*74
        if a<2.84: return 543-18*(a-2.1)/.74
        return 525+56*(a-2.84)/(pi-2.84)
    for s in (-1,1):
        section('Split riding jacket')
        n=34
        panels=[]
        for z,opening in [(0,.54),(7,.54),(611,.51),(632,.40),(652,.355),(669,.38),
                         (685,.43),(701,.41),(709,.45),(718,.56),(734,.69),(745,.82),(750,.85)]:
            row=[]
            for i in range(n+1):
                a=opening+(pi-opening)*i/n
                start=bottom(a)
                alt=(start if z==0 else start+(611-start)*.42 if z==7 else z)
                row.append(cp(s*a,alt))
            panels.append(row)
        grid(panels,rust,False)
        # Double the wool at its exposed front and lower edges.
        for edge in [panels[0],panels[-1],[r[0] for r in panels]]:
            turn=[(x*.89,y*.9,z) for x,y,z in edge]
            grid([edge,turn],clay,False)
        edges=panels[0][::-1]+[p[0] for p in panels[1:]]+panels[-1][1:]
        cord(edges,3,hem)
        cord([(x*1.022,y*1.027,z+.8) for x,y,z in edges],1.4,gilt)
        # Turned front and velvet lapel.
        for a in (.98,2.2,3.124):
            cord([cp(s*a,z,1.1) for z in [bottom(a),582,611,632,652,669,685,701,709,718]],1.24,hem,6)
        for z in (605,620,636):
            p=Vector(cp(s*.76,z,1.8))
            ball3(p,6.1,hem,12,7)
            ball3(p+Vector((s*1.8,-1.9,0)),5.3,gold,12,7)
            ball3(p+Vector((s*3,-4.4,0)),3.45,brass,10,6)
        lapel=[(25,-70,647),(32,-70,669),(42,-60,698),(33,-44,721),
            (31,-30,741),(56,-34,710),(44,-47,704),(72,-47,677),(51,-62,670)]
        flap=[Vector((x*s,y,z)) for x,y,z in lapel]
        centre=Vector((s*43,-72,682))
        mesh([pt(p) for p in flap+[centre]],[(i,(i+1)%len(flap),len(flap)) for i in range(len(flap))],verm)
        grid([flap,[(x*.93,y*.8,z) for x,y,z in flap],[(x*.74,y*.68,z+4) for x,y,z in flap]],clay,True,False)
        cord(flap,2.65,clay,8,True)
        cord([v+Vector((0,-1.9,0)) for v in flap],1.45,gilt,6,True)
        sweep([(s*x,y,z) for x,y,z in [(29,-74,658),(37,-73,673),(43,-72,680),(46,-63,693)]],1.15,gilt)
        for a,b in [((36,-74,671),(58,-61,677)),((38,-74,676),(34,-70,690)),((43,-72,680),(53,-63,689))]:
            leaf((a[0]*s,*a[1:]),(b[0]*s,*b[1:]),3.2,gilt,(0,-.8,1.2))
        section('Cornflower embroidery')
        def back(a,z,h=1.6): return cp(s*(pi-a),z,h)
        sweep([back(a,z) for a,z in [(.23,591),(.2,624),(.28,653),(.44,692)]],1.85,gilt)
        for a,z,b,h in [(.2,604,.77,641),(.19,621,.94,659),(.24,638,1.01,677),(.30,657,.14,681)]:
            sweep([back(a,z),back((b+a)/2,z+(h-z)*.72),back(b,h)],1.22,straw)
            leaf(back((b+a)*.5,z+(h-z)*.72),back(b,h+3),3.3,fern,(0,1,2),(s*.6,1,0))
        rosette(back(.442,692,3),19.7,13,['516eac','7596d7','49568b'],gilt,(s*.32,.94,.13))
        for a,z in [(2.62,542),(2.36,550)]:
            leaf(cp(s*a,z,2),cp(s*(a+.11),z+13,2),2.6,gilt,(0,2,0),(s*.4,1,0))
        sweep([cp(s*a,z,2) for a,z in [(2.11,696),(2.27,707),(2.59,712),(2.91,718)]],1.45,gilt)

        side='Right' if s<0 else 'Left'
        section(side+' embroidered sleeve')
        sleeve=[(472,16,16,122,-28),(482,18,17,120,-26),(499,20,19,117,-22),(521,22,22,110,-18),
          (542,23,22,105,-13),(558,20,20,102,-7),(565,22,23,100,-3),(575,21,21,98,1),
          (583,23,23,95,5),(596,20,21,92,7),(612,18,23,88,7),(631,21,25,84,5),
          (650,23,27,80,2),(667,26,30,77,0),(678,25,30,76,0),(694,20,25,76,1),
          (707,14,16,75,0),(711,5,8,74,1)]
        sleeve=[(z,x,y,s*d,e) for z,x,y,d,e in sleeve]
        def sp(a,z,h=0): return surface(sleeve,a*s,z,h)
        rows3(sleeve,rust,28,8,.052)
        rows3([(460,16,15,124*s,-30),(468,13,13,123*s,-29),(482,15,16,121*s,-27)],cream,32,12,.075)
        for z,r,c in [(462,1.3,shade),(474,3.5,clay),(477,1.4,gilt),(518,1.35,straw),(520,2.2,clay)]:
            x,y,d,e=params(sleeve,z)
            binding((d,e,z),x,y,r,c,24)
        for z in (483,498,513):
            ball3(sp(1.06,z,2.4),4.45,gold,10,6)
        cord([sp(1.35,z,1.3) for z,*_ in sleeve[1:]],1.08,clay)
        for start,end in [(480,556),(574,664)]:
            def vine(a,t): return sp(a,start+t*(end-start),1.7)
            sweep([vine(a,t) for a,t in [(.22,0),(.04,.31),(.49,.69),(.31,1)]],1.24,gilt)
            for a,t,b in [(.13,.14,-.43),(.05,.35,.85),(.36,.54,-.22),(.47,.67,1.07)]:
                leaf(vine(a,t),vine(b,t+.28),3.6,fern,(0,-2,2),(s*.33,-1,0))
                sweep([vine(a,t),vine((a+b)*.5,t+.15),vine(b,t+.28)],.88,gilt,5)
        section(side+' gloved hand')
        rows3([(405,6,10,s*126,-34),(412,10,15,s*126,-34),(427,11,16,s*125,-33),
               (443,10,12,s*126,-31),(451,9.5,10,s*127,-30),(468,11,11,s*124,-29)],walnut,16)
        for i in range(4):
            y=-45+i*7.7
            t=[389,381,382,389][i]
            sweep([(s*127,y,418),(s*129,y,405),(s*124,y-1,t+11),(s*115,y-3,t+4)], [4.6,4.35,3.9,3.2],leather,8)
            sweep([(s*118,y-2,t+6),(s*114,y-3,t+3),(s*110,y-4,t+2)],[3.1,2.3,.4],dark)
        sweep([(s*121,-39,439),(s*114,-45,430),(s*111,-50,415),(s*111,-48,407)],[6.8,6.3,5,4],leather,9)
        sweep([(s*111,-48,407),(s*111,-45,403),(s*114,-43,400)],[3.9,2.5,.4],black)

    section('Brush')
    # The brush grows behind the split vent and sweeps towards the left hock.
    tail=[(144,1,1,37,97),(173,16,16,41,108),(201,28,30,44,114),
           (238,38,41,48,116),(276,43,48,46,118),(311,46,49,41,116),
           (349,43,46,34,113),(393,36,39,23,106),(439,28,31,11,101),
           (487,21,24,2,94),(527,16,17,0,81),(540,14,16,0,59)]
    grid([[surface(tail,a*tau/36,z,1.14*sin(a*2.7+.022*z)) for a in range(36)] for z,*_ in tail],
        lambda i,j: cream if i<=3 else orange)
    for layer,z in enumerate([534,496,455,408,367,322,291,264,224,200]):
        for i in range(15):
            a=tau*(i+.48*(layer%2))/15
            p=Vector(surface(tail,a,z,-3))
            end=z-rng.uniform(59,95)
            v=Vector((sin(a),-cos(a),0))
            q=Vector(surface(tail,a+.09,max(144,end),1.6))+v*2
            col=rng.choice([ochre,'ce5d29',orange,'d26a35']) if layer<7 else rng.choice([white,cream,'f4cea8'])
            if layer==6: q.z+=20
            leaf(p,q,6.8 if z>430 else 9.5,col,v*3.4,v,.31)

    section('Mask and ruff')
    neck=[(724,20,20,0,-1),(740,23,24,0,-1),(755,28,27,0,0),(769,36,35,0,0),(791,38,39,0,-1)]
    rows3(neck,cream,28,11,.026)
    skull=[(757,11,15,0,-18),(765,26,34,0,-9),(779,40,44,0,-2),(793,48,49,0,0),
           (806,47,51,0,1),(818,45,48,0,3),(830,43,46,0,3),
           (841,35,37,0,4),(849,21,25,0,3),(852,6,9,0,2)]
    grid([[surface(skull,a*tau/36,z) for a in range(36)] for z,*_ in skull],
         lambda i,j: cream if i<2 and min(j,35-j)<=8 else (ochre if i<=3 else orange))
    for k in range(19):
        a=.76+(tau-1.52)*k/18
        v=Vector((sin(a),-cos(a),0))
        for i,z in enumerate((820,803,785)):
            p=Vector(surface(skull,a,z,-9))
            q=Vector(surface(skull,a,784 if i==0 else 773,5))+Vector((0,6,-9*i))
            if i==2: q+=v*(-10)
            col=(cream if i==2 and cos(a)>-.1 else [ochre,'b4441e',orange][(i+k)%3])
            leaf(p,q,10,col,v*7,v,.68)
    # Tapered snout, chin and paired pale whisker cushions.
    muzzle=[(-24,29,25,787),(-42,26,22,784),(-59,20,16,781),
            (-74,14,10.6,779),(-83,9,8,778),(-88,5,5,779)]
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
    rows3([(775,2,2,0,-88),(779,7,5,0,-88),(783,8,5,0,-87),(785,6,4,0,-86),(786,2,2,0,-86)],dark,18)
    cord([(0,-89,778),(0,-87,772)],1.05,walnut)
    for s in (-1,1):
        ball3((s*4,-92,782),(2,.9,1.4),'100e11',8,5)
        section('Gaze')
        def eye(x,d,z):
            return Vector((s*(21+.87*x+.49*d),-42+.49*x-.87*d,804+z+.23*x))
        for x,d,z,r,c in [(0,-.8,0,(15,6.8,10.3),garnet),(0,1,0,(12,6,7.65),black),
                           (0,3.8,0,(9.8,4,5.7),'f2b856'),(-.6,5.8,0,(5.9,3.2,5.86),'bf631a'),
                           (-1,7.52,.46,(2.86,2.4,5.5),dark)]:
            ball3(eye(x,d,z),r,c,16,9,(0,-s*.2,s*.51))
        ball3(eye(-2.2*s-1.2,9.42,2),1.57,white,10,6)
        ball3(eye(2.2,9,-1.7),.71,gilt,8,5)
        sweep([eye(-11,3,0),eye(-4,6.8,5.9),eye(4,6.8,5.8),eye(10,3.5,2.95),eye(15,1,4.2)],
            [.78,1.71,2.13,1.75,.12],black)
        sweep([eye(-13,.4,9),eye(-4,3.2,12.5),eye(4,2,12.7),eye(13,-1,9.3)],
            [1.05,2.38,2.72,.6],cream)
        sweep([eye(-10,1.9,-1),eye(-5,5,-5.7),eye(4,5,-5.3),eye(10,2,-1)],
            [.3,1.1,1.55,.55],garnet)
        section('Tufted ears')
        ears=[(821,18,12,35,2),(840,23,13,35,2),(855,21,11,37,2),
              (875,16,9,42,3),(892,9.5,6,48,5),(904,3,3,52,5),(906,1,1,52,5)]
        def ear(t,z,h=0):
            w,d,x,y=params(ears,z)
            return Vector((s*(x+w*t),y-d*sqrt(max(0,1-t*t))+t*6-h,z))
        grid([[(s*(x+w*sin(a*tau/20)),y-d*cos(a*tau/20)+6*sin(a*tau/20),z) for a in range(20)] for z,w,d,x,y in ears],
             lambda i,j: walnut if i>=3 else orange)
        p=[(835,.43),(850,.8),(872,.79),(890,.66),(901,.12)]
        grid([[ear((j/6-1)*f,z,1.2+2.1*(j/6-1)**2) for j in range(13)] for z,f in p],'a95541',False)
        for i in (-1,1):
            sweep([ear(i*f,z,2.8) for z,f in p],[2.5,3.5,2.8,2.1,.8],walnut)
        for j in range(7):
            t=(j/3-1)*.52
            leaf(ear(t*.8,838,3),ear(t,891-35*abs(t),3),5,cream if j%2==0 else shade,(0,-2.7,0))
    section('Upturned felt hat')
    def brim(a,t,d=0):
        k=sin(a)
        h=840-8*t+36*t**2.5*k**4-12*t*t*max(0,-cos(a))**2
        return Vector((102*k*t*(1-.073*t**5),-104*cos(a)*t+4,h+d))
    grid([[brim(a*tau/64,t,d) for a in range(64)] for t,d in
          [(.32,-2),(.55,-2),(.75,-2),(.87,-2),(.94,-2),(1,-1.8),(1,1.8),(.94,2),(.87,2),(.75,2),(.55,2),(.32,2)]],
         lambda i,j: '56462b' if i<5 else olive,True,False)
    for t,d,r,c in [(1,0,2.25,lichen),(.98,1.93,.96,gilt),(.97,-2,.94,straw)]:
        cord([brim(a*tau/64,t,d) for a in range(64)],r,c,6,True)
    hat=[(832,50,53,0,2),(839,53,57,0,2),(850,49,52,0,5),(868,38,46,0,9),(878,27,35,0,9),
        (884,13,19,0,8),(881,4,6,0,7)]
    rows3(hat,olive,36,4,.075)
    for z,x,y,r,c in [(841,54,57,4,walnut),(844,53,56,2,straw),(840,54,58,1.2,gilt)]:
        binding((0,2,z),x,y,r,c,56)
    for s in (-1,1):
        sweep([brim(s*a,t,2.4) for a,t in [(.53,.71),(.75,.77),(1,.81),(1.33,.81),(1.48,.9)]],1.53,straw)
        for a,b in [(.8,.65),(1.09,.92),(1.23,1.4)]:
            leaf(brim(s*a,.79,2.8),brim(s*b,.925,2.8),3.7,gilt,(0,0,1),(0,0,1))
        sweep([brim(s*a,t,-2.2) for a,t in [(.94,.89),(1.04,.79),(1.21,.86),(1.29,.95)]],1.25,gilt)
    rosette((37,-44,853),21,6,[verm,clay,orange],gold,(.43,-.89,.16))
    leaf((38,-45,848),(59,-29,856),6.2,fern,(2,-4,1))
    leaf((32,-45,851),(17,-53,849),5.5,straw,(1,-2,-1))
    section('Braided chin cord')
    for s in (-1,1):
        path=[(s*49,-22,836),(s*46,-27,790),(s*33,-41,746),(s*17,-58,712),(3,-74,688)]
        for k in range(2):
            pts=[]
            for j in range(77):
                i=min(j//19,3)
                f=j/19-i
                t=j*.91+pi*k
                pts.append(Vector(path[i]).lerp(Vector(path[i+1]),f)+Vector((1.28*cos(t),1.4*sin(t),0)))
            cord(pts,1.61,walnut if k else straw,5)
        x=s*4+4
        sweep([(3,-74,688),(x,-79,676),(x+2,-77,647),(x-2,-61,624),(x,-50,605+s*6)],2.21,bright)
        ball3((x,-50,605+s*6),4.3,gold,10,6)
        for i in range(6):
            a=tau*i/6
            sweep([(x,-50,604+s*6),(x+3*cos(a),-51+3*sin(a),596+s*6),(x+5*cos(a)+1,-51+5*sin(a),576+s*6)],
                [1.8,2.1,1.5],straw if i%2 else bright,5)
    ball3((3,-74,688),7.3,leather,12,8)
    for z in [685,690]:
        binding((3,-74,z),7,7,1.4,gold,16)
