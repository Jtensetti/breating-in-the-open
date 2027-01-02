"""412 · The Rope Maker. Close cowl, short open jerkin and a high Y brace."""
from form import *
from m411 import profile

# Draft from the full figure with the sole at 716 and centre seam at zero.
U=1.902/710

def point(p):
    x,y,z=p
    return (U*x,U*y,U*(716-z))

def bead(p,r,c,n=10,m=6,rot=None):
    if isinstance(r,(float,int)): r=(r,)*3
    ball(point(p),tuple(U*t for t in r),c,n,m,rot)

def cord(path,r,c,n=6,closed=False,steps=1):
    p=[point(q) for q in path]
    r=U*r if isinstance(r,(float,int)) else [t*U for t in r]
    if steps==1:tube(p,r,c,n,closed=closed)
    else:curve(p,r,c,n,steps=steps,closed=closed)

def panel(fn,n,m,c,loop=False,seal=False):
    w=n if loop else n+1
    vs=[point(fn(i/n,j/m)) for j in range(m+1) for i in range(w)]
    faces=[]
    cols=[]
    for j in range(m):
        for i in range(n):
            a=j*w+i
            b=j*w+(i+1)%w
            faces.append((a,b,b+w,a+w))
            if callable(c):cols.append(c((i+.5)/n,(j+.5)/m))
    if seal:
        faces.extend([tuple(range(w-1,-1,-1)),tuple(range(w*m,w*m+w))])
        if cols:cols.extend([c(0,0),c(0,1)])
    mesh(vs,faces,cols or c)

def body(rows,c,n=32,sub=2,fold=None):
    f=profile(rows)
    def surf(a,t,d=0):
        rx,ry,x,y,m=f(t)
        if fold:d+=m*fold(a,t)
        return x+(rx+d)*sin(a),y-(ry+d)*cos(a),t
    def at(u,v):
        j=min(len(rows)-2,int(v*(len(rows)-1)))
        t=rows[j][0]+(rows[j+1][0]-rows[j][0])*(v*(len(rows)-1)-j)
        return surf(tau*u,t)
    panel(at,n,sub*(len(rows)-1),c,True,True)
    return surf

def trim(f,z,r,c,d=0,n=44):
    cord([f(tau*i/n,z,d) for i in range(n)],r,c,6,True)

def build():
    rng=random.Random(412)
    skin=mat('Spangled amethyst','392942',.03,.59)
    night='271d30'
    shade='140e1d'
    star=mat('Mica fleck','f7cd8b',.26,.4)
    gold=mat('Aged bronze','b7783a',.58,.38)
    light=mat('Pin highlights','f2b368',.56,.31)
    bone=mat('Chalk bone','eed4af',.0,.41)
    edge='fff0d6'
    ochre='b48b60'
    belt=mat('Oxhide','422d29',0,.57)
    tab='75472c'
    linen='eabb82'
    wool=mat('Undyed smoke wool','907565',0,.89)
    buff='ad9076'
    shadow='645045'
    shirt=mat('Hot wax canvas','c8602e',0,.76)
    seam='873420'
    bright='e88a47'
    slacks=mat('Slate herringbone','5e5759',0,.83)
    welt='af8054'
    cloth='766459'
    boot=mat('Waxed boot','49332f',0,.53)

    def dust(f,z0,z1,count):
        for j in range(count):
            a=rng.random()*tau
            z=rng.uniform(z0,z1)
            bead(f(a,z,.07),rng.choice((.28,.33,.41,.62,.77)),star if j%4 else 'a18cac',5,3)

    section('Nape and speckled head')
    head=body([(6,4,5,0,1),(9,14,17,0,2),(17,24,26,0,1),(29,30,33),
      (42,31,34,0,-1),(55,29,30,0,-5),(70,25,26,0,-8),(85,20,20,0,-12),
      (96,12,16,0,-16),(101,5,7,0,-21)],skin,44)
    neck=body([(53,19,17),(68,22,22),(88,21,23,0,-1),(109,22,23),(128,32,28)],skin)
    dust(head,8,90,182)
    dust(neck,71,109,64)
    for s in (-1,1):
        ear=[(s*27,1,69),(s*30,2,63),(s*32,1,51),(s*30,-4,49),(s*27,-7,54),(s*28,-6,60)]
        bead((s*28,-3,58),(5,7,12),skin,14,9,(-.13,-s*.2,0))
        bead((s*31,-3,57),(3,4,8),night,10,8)
        cord(ear,[2.1,2,1.8,1.6,1.3,1.1],'594052',7,False,4)
        bead(ear[0],1.8,star)

    section('Mask seat')
    body([(7,2,3,0,-17),(12,15,12,0,-21),(22,25,14,0,-26),(45,31,15,0,-27),
      (63,28,14,0,-27),(81,21,12,0,-27),(95,13,9,0,-29),(103,3,5,0,-31)],night,42)
    section('Carved mask')
    f=profile([(9,1,2,0,-24),(13,14,9,0,-24),(25,23,16,0,-27),
      (42,27,19,0,-30),(57,26,18,0,-32),(77,20,15,0,-34),
      (91,13,11,0,-36),(102,4,6,0,-38),(104,.75,2,0,-39)])
    def mask(u,z,d=0):
        w,h,_,y,_=f(z)
        return (u*w,y-h*sqrt(max(0,1-u*u))-d,z)
    for s in (-1,1):
        def eye(u,v,d=0):
            t=min(1,max(0,(u-.16)/.65))
            return mask(s*u,61-9.2*t+(v-.5)*15.9*sin(t*pi)**.75,d)
        for k in (0,1):
            def face(u,v):
                z=eye(u,k)[2]
                return mask(s*u,z+((104 if k else 9)-z)*v)
            panel(face,32,19,bone)
            panel(lambda u,v:eye(.16+.65*u,k,-4*v),22,2,ochre)
            cord([eye(.16+.65*i/26,k,.18) for i in range(27)],1.2 if k else 1.7,edge,7)
        cord([mask(s,z) for z in range(10,105,2)],1.6,ochre)
        panel(lambda u,v:mask(s,9+95*u,-8*v),48,2,ochre)
        for j,(z,r) in enumerate([(30,11),(39,10),(47,9)]):
            def arc(t):return mask(s*t*.95,z-r*(1-t*t)**.84,1.4)
            cord([arc(i/25) for i in range(26)],[2.65-1.6*(i/25)**3 for i in range(26)],edge,9)
            cord([Vector(arc(i/25))+Vector((0,.3,2.38)) for i in range(25)],.77,ochre)
        for j in range(6):
            bead(mask(s*(.55+.14*sin(.7*j)),70+2.6*j,.4),.6,ochre,6,4)
        section('Azure sockets')
        panel(lambda u,v:eye(.16+.65*u,v,-3.48),23,9,mat('Obsidian','080b16',0,.25))
        bead(eye(.45,.5,-2.61),(2.62,2.1,3.33),mat('Cold enamel','0c899f',.17,.23),14,9)
        bead(eye(.45,.46,-1.21),1.45,'5ff5ff')
        bead(eye(.45-.03*s,.41,-.35),.73,'ecffff')
        section('Carved mask')
    cord([mask(0,z,d) for z,d in [(34,0),(41,1),(52,2),(60,3),(72,2),(94,.4),(102,0)]],
      [2,3,3.2,2.5,1.9,1,.4],edge,9,False,4)

    section('Violet torso')
    bust=body([(103,23,22),(118,47,30),(137,68,35),(155,64,39,0,-2),
        (172,59,39,0,-2),(190,52,36),(223,47,32),(256,46,32),
        (275,48,34),(303,53,36)],skin,48)
    for s in (-1,1):
        bead((s*25,-26,166),(28,16,18),skin,20,11,(0,.07*s,0))
        for j in range(4):
            bead((s*13,-28-(j==0)*3,193+j*19),(13,6.7,12),skin,20,10)
    dust(bust,144,272,259)
    # The outer roll turns down at the front. Underlapping rolls hide both ends.
    section('Tucked cowl')
    def fold(a,v,d=0):
        t=sin(v*pi)
        rx=26+61*v+2*t
        ry=28+24*v+9*t
        q=sin(5*pi*v+1.35*sin(2*a+.35)+.5*sin(5*a))
        z=88+44*v+(28+2*v)*abs(cos(a))**3*cos(a)+(11+11*v)*max(0,-cos(a))**3+4*sin(3*a+5*v)
        z+=19*max(0,cos(a))**1.57*(1-v)**1.37
        return ((rx+3*q+d)*sin(a),-(ry+3*q+d)*cos(a),z-4*q)
    panel(lambda u,v:fold(u*tau,v),80,36,lambda u,v:[wool,buff,wool,'967963',wool][int(5*v)],True)
    for j in range(4):
        v=.05+.305*j
        cord([fold(i*tau/84,v,1) for i in range(84)],2.3,buff,7,True)
        cord([fold(i*tau/84,v+.023,.38) for i in range(84)],.84,shadow,6,True)
    for v in (0,1):
        cord([fold(i*tau/84,v) for i in range(84)],2.35,wool,8,True)


    section('Gathered waist and fly')
    seat=body([(274,48,35),(289,52,36),(310,62,42,0,1,1.7),(345,71,48,0,2,2),
         (370,65,41),(402,27,25),(415,9,10)],slacks,56,3,lambda a,t:cos(15*a-.01*t))
    band=body([(270,50,37),(273,53,39),(286,54,40),(290,53,39)],cloth,48)
    for z in (272,288):trim(band,z,1.25,belt)
    cord([seat(a,z,1.5) for a,z in [(0,289),(-.01,312),(-.02,356),(.06,351),(.14,343),(.14,294)]],1.2,welt)
    bead((5,-40,282),(4.5,2.4,4.6),gold)
    bead((5,-42,282),1.6,tab)

    for s,side in [(-1,'Left'),(1,'Right')]:
        section(side+' open jerkin')
        # Between the chest and back panels, omit the side above the armpit.
        outer=profile([(116,71,37),(138,78,43),(166,71,49),(189,66,45),
                       (210,62,41),(238,63,45),(258,67,48)])
        def vest(u,v,d=0):
            a=.347+.065*v+(pi-.347-.065*v)*u
            z=128+v*(109+9*sin(a)**2-8*cos(a))+(60*exp(-((a-pi/2)/.57)**4)+8*cos(a))*(1-v)
            x,y,*_=outer(z)
            x-=10*sin(a)**6
            y+=5.5*max(0,cos(a))**2*exp(-((z-165)/33)**2)
            d+=1.3*sin(16*a+v*1.7)+.63*cos(21*a-2*v)
            return s*(x+d)*sin(a),-(y+d)*cos(a),z
        panel(vest,50,24,lambda u,v:bright if u<.039 or v>.96 else shirt)
        for u,r,c in [(0,2,bright),(.04,.96,seam),(.088,.77,bright),(.85,.76,seam)]:
            cord([vest(u,i/28,.75) for i in range(29)],r,c)
        for v,r,c in [(0,2.1,bright),(.026,.88,seam),(.96,.85,seam),(1,1.85,bright)]:
            cord([vest(i/64,v,.49) for i in range(65)],r,c)
        for v in (.46,.56):
            bead(vest(.036,v,1.2),2.65,gold)
        for k in (-1,1):
            cord([vest(.036+.03*k*(i/6-1),.456+.113*i/12,2.5) for i in range(13)],1.05,linen)
        section(side+' front brace')
        strap=profile([(124,42,-35),(155,34,-41),(176,31,-41),(192,30,-37),
            (213,30,-36),(242,31,-33),(258,31,-31),(282,31,-35)])
        def braces(u,v):
            x,y,*_=strap(124+158*v)
            return s*(x+10*u-5),y+4*u,124+158*v
        panel(braces,5,36,belt)
        for u in (0,1): cord([braces(u,i/32) for i in range(33)],1,tab)
        cord([(s*x,-34.7+.44*(x-31),z) for x,z in [(25,253),(37,253),(37,262),(25,262)]],1.4,gold,7,True)
        bead((s*31,-35,278),(4.7,3.8,11),tab)
        bead((s*31,-38,282),(3.45,2,3.45),light)
        section('Y back brace')
        def back(u,v):
            x=40*(1-v)+11*u-5.5
            z=122+74*v+5*u
            y=outer(z)[1]*sqrt(1-(x/outer(z)[0])**2)+2.4
            return (s*x,y,z)
        panel(back,4,25,belt)
        for u in (0,1):cord([back(u,i/24) for i in range(25)],1.1,tab)

        section(side+' bare arm')
        arm=body([(126,8,7,s*69),(133,17,18,s*72),(151,20,25,s*73),
           (170,17,22,s*75),(183,15,18,s*77),(199,16,19,s*78,-1),
           (225,13,16,s*80,1),(239,12,16,s*81,3),(249,15,18,s*84,1),
           (270,18,21,s*90,-2),(291,16,17,s*96,-6),(316,11,13,s*102,-10),
           (339,9,10,s*107,-15),(354,10,11,s*108,-17),(363,8,10,s*108,-17)],skin,30,3)
        dust(arm,133,354,179)
        section(side+' crescent hand')
        palm=body([(342,8,10,s*107,-15),(358,10,12,s*108,-16),
            (373,13,15,s*109,-17),(387,12,14,s*110,-18),(392,8,11,s*110,-18)],skin,24)
        dust(palm,358,389,39)
        def hand(u,w,z):
            return s*(110+u*.44+.898*w),-18+.898*u-.44*w,z
        for j,h in enumerate((415,424,420,411)):
            t=j*7.1-10.65
            p=[hand(t*.88,0,383),hand(t,1.5,392),hand(t,1,403-j*.6),
               hand(.98*t,-3,h-5),hand(.95*t,-8,h)]
            cord(p,[4.38,4,3.86,3.55,3.1],skin,9,False,4)
            bead(p[-1],3.1,skin)
            bead(p[1],(4.14,3.8,4.28),'45334d')
        p=[hand(-5,-4,365),hand(-11,-9,375),hand(-14,-14,385),hand(-12,-15,400)]
        cord(p,[8.2,6.6,4.8,4.1],skin,10,False,3)
        bead(p[-1],4.12,skin)
        cord([palm(s*(.55+.47*sin(i*.23)),375+6.6*cos(i*.23),.88) for i in range(-10,11)],
             [2.26*cos(i*pi/20)+.1 for i in range(-10,11)],star,7)

        section(side+' billowed trouser')
        def pleat(a,z):
            t=exp(-((z-514)/56)**2)
            return (1-t)*(.96*cos(a*9+.019*z*s)+.42*sin(a*5-.039*z)) + t*(
                 .71*sin(4*a-s*z*.105)+.47*sin(2*a+s*z*.167)+.3*cos(6*a-.08*z))
        leg=body([(289,25,31,25*s,0,1),(307,29,39,30*s,1,2.4),(344,37,48,35*s,3,4),
            (389,38,47,38*s,4,4),(426,39,47,40*s,1,4.4),(456,39,46,45*s,-2,5),
            (493,44,55,51*s,0,6),(524,42,50,50*s,3,7.1),(545,37,48,47*s,3,5.6),
            (556,31,37,43*s,2,4),(565,21,26,42*s,1,2.8)],slacks,56,4,pleat)
        cord([leg(s*(1.71+.1*sin(i/9)),296+i*4,.34) for i in range(66)],.94,cloth)
        if s==1:
            section('Gusseted thigh pocket')
            def pocket(u,v,d=0):
                a=.36+1.23*u
                z=366+82*v+3*sin(pi*u)
                return (39+(41+d+3*v)*sin(a),2-(51+d+2*v)*cos(a),z)
            panel(pocket,22,10,cloth)
            for u in (0,1):
                panel(lambda a,v:pocket(u,v,-10*a),2,11,slacks)
                cord([pocket(u,j/9) for j in range(10)],1.65,welt)
            panel(lambda u,v:pocket(u,1,-10*v),22,3,slacks)
            cord([pocket(i/20,1) for i in range(21)],1.16,welt)
            section('Flap and stud')
            def flap(u,v):return pocket(u,v*(.24+.05*sin(pi*u)**5),1+3*v)
            panel(flap,24,5,'826a56')
            for v in (0,1):cord([flap(i/24,v) for i in range(25)],1.53,welt)
            bead(pocket(.5,.2,5),4.3,gold)
            bead(pocket(.5,.2,7.8),2.3,light)

        section(side+' cross bindings')
        hose=body([(551,21,22,s*42),(569,23,26,s*42),(590,22,24,s*42,1),
          (631,15,18,s*40),(651,14,17,s*40),(667,17,19,s*41)],shadow)
        for k in (-1,1):
            def bandage(u,v):
                z=559+90*u+11*v
                return hose(k*u*tau*4+.3,z,1.56+k*.71)
            panel(bandage,112,4,wool if k==1 else 'a68667')
            for v in (0,1):
                cord([bandage(j/116,v) for j in range(117)],.98,buff if k==1 else '83624c')
        for z in (562,655):
            trim(hose,z,3.25,buff,2)
            trim(hose,z+4,1.45,shadow,2)
        section(side+' buckle boot')
        foot=body([(654,15,18,s*40),(671,18,21,s*40,1),(684,21,30,s*43,-7),
          (693,22,45,s*46,-19),(704,23,49,s*48,-21),(709,22,49,s*48,-21)],boot,40,3)
        sole=body([(701,22,47,s*48,-21),(706,24,50,s*48,-21),
          (714,24,50,s*48,-21),(716,23,49,s*48,-21)],'2a2022',40)
        trim(sole,706,1.83,welt)
        trim(sole,712,1.1,belt)
        trim(foot,664,2.8,belt,1)
        for h in (676,684):
            cord([foot(a,h+5*cos(a),1.2) for a in [tau*i/48 for i in range(48)]],1.37,tab,6,True)
        cord([foot(s*a,z,2.4) for a,z in [(1,676),(1.54,674),(1.54,684),(1,686)]],1.55,gold,7,True)
        bead(foot(1.25*s,680,3),2.37,light)

    section('Y back brace')
    p=[(0,49,191),(0,45,211),(0,49.5,237),(0,49,243),(0,38,254),(0,36,268),(0,42,279)]
    h=profile([(z,y) for x,y,z in p])
    def tail(u,v):return 11*u-5.5,h(191+87*v)[0],191+87*v
    panel(tail,4,28,belt)
    for u in (0,1):cord([tail(u,i/28) for i in range(29)],1,tab)
    bead((0,47,195),(10,4,11),tab)
    cord([(x,50,z) for x,z in [(0,183),(-10,192),(-6,204),(6,204),(10,192)]],1.26,gold,6,True)
    bead((0,41,270),(7,4.52,12),tab)
    bead((0,45,275),(4.3,1.8,4.3),gold)
    bead((0,47,275),1.9,light)

