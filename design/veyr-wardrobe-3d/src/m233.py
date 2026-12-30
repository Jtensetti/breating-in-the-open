"""233 · Market Day. A flower cap, working clogs and divided market apron."""
from knyt_child import *


def patch(surface,w,h,col):
    vs=[xyz(surface(i/w,j/h)) for j in range(h+1) for i in range(w+1)]
    fs=[]; cs=[]
    for j in range(h):
        for i in range(w):
            a=j*(w+1)+i
            fs.append((a,a+1,a+w+2,a+w+1))
            cs.append(col(i,j) if callable(col) else col)
    mesh(vs,fs,cs)


def build():
    head(233)
    russet,brick,edge,wine='8f3526','732218','ad4922','56201a'
    petal,stem,straw='ffe1af','ca9348','ebbd6e'
    cream,tea,flax='f3d9ae','dcc295','c79a65'
    brass=mat('Antique pin','d5973e',.58,.36)
    reed,fern,lime='959e3e','838a33','bbbb5e'
    twill,khaki,thread='6a5a27','897236','a79554'
    oak,wood,grain,hide='ad622c','d79445','844520','63371f'
    def bud(p,q,w,c):
        p,q=Vector(p),Vector(q)
        pipe([p,p.lerp(q,.31),p.lerp(q,.60),q],[.6,w,w*.93,.6],c,6)
    def flower(f,x,z,r):
        for j in range(6):
            a=tau*j/6
            bud(f(x+2*sin(a),z+2*cos(a)),f(x+r*sin(a),z+r*cos(a)),.18*r,petal)
        sph(f(x,z),.23*r,brass,8,5)

    # Pitch the rim back over the nape, then gather eight gores at a button.
    section('Gathered cap')
    def cap(a,z,r):
        return at((0,5,755),(-.7,.07,.02),(r*sin(a),-r*cos(a)*.981,z))
    crown=[(12,117),(26,127),(50,129),(68,121),(96,96),(115,68),(128,39),(132,15),(131,4)]
    def gore(a,z,r):return cap(a,z,r*(1-.086*(.5+.5*cos(a*8))**3))
    skin([[gore(i*tau/72,z,r) for i in range(72)] for z,r in crown],russet,72)
    for i in range(8):
        ps=[gore(i*tau/8,z+1,r+.7) for z,r in crown[:-1]]
        pipe(ps,1.8,brick,6)
        stitch(ps,edge,.98,8)
    sph(cap(0,134,0),(13,13,9),brick,e=(-.7,0,0))
    section('Embroidered brim')
    skin([[cap(i*tau/56,z,r) for i in range(56)] for z,r in
          [(-16,113),(-13,127),(-8,132),(8,136),(23,134),(29,127),(28,112)]],russet,56,closed=True)
    for z in (-10,24):
        pipe([cap(i*tau/56,z,132) for i in range(56)],2.3,brick,6,cl=True)
    def oncap(x,z):return cap(x/136,8+z,136-z*z*.012)
    for j in range(10):
        n=tau*136/10
        x=(j+.5)*n
        flower(oncap,x,0,15)
        pipe([oncap(x+16+7.5*i,4*sin(i*.92)) for i in range(8)],1.35,stem,5)
        for k in (0,1,2):
            u=x+17+k*16
            bud(oncap(u,0),oncap(u+13,11*(-1)**k),3.12,straw)

    section('Seat')
    shape([(302,35,43),(322,86,60),(354,105,73),(389,110,78),(428,98,73),(457,89,66)],twill,28,wr=.018)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' leggings')
        leg=[(132,39,41,58,1),(148,45,43,59,1),(161,50,53,60,2),(184,55,59,61,1),
             (210,55,62,62,0),(232,58,61,63,-4),(251,57,65,63,-1),(286,57,68,61,0),
             (329,55,67,58,1),(365,53,67,55,2),(410,48,59,50,2),(433,45,54,49,2)]
        shape([(z,w,d,x*s,y) for z,w,d,x,y in leg],twill,28,wr=.047,f=7,seed=s*.46)
        pipe([(s*(x+w),y,z) for z,w,d,x,y in leg],2,khaki,5)
        section(side+' deep turn-up')
        shape([(115,43,42),(118,51,48),(124,53,51),(139,52,52),(145,50,48),(146,42,45)],
              khaki,26,wr=.03,p=(60*s,2,0))
        for z in (121,143):circle((60*s,2,z),51,49,1.53,thread)
        section(side+' ankle')
        shape([(38,26,27),(68,25,26),(83,23,24),(118,29,30),(137,32,31)],reed,20,p=(60*s,0,0))
        for i in range(12):
            q=tau*i/12
            sph((60*s+24*sin(q),-25*cos(q),88+9*cos(i*pi)),(4.5,4.2,6),[fern,lime,reed][i%3],7,4)

        # A continuous wooden shoe curves up from the floor into a blunt toe.
        section(side+' carved clog')
        p=(60*s,0,0); e=(0,0,s*.22)
        def shoe(x,y,z):return at(p,e,(x,y,z))
        profile=[(-114,9,26,53),(-109,28,16,63),(-99,39,6,64),(-83,43,0,59),(-64,45,0,60),
                 (-41,44,2,65),(-20,40,13,67),(-5,38,14,59),(2,37,0,55),(34,35,0,58),
                 (46,31,3,57),(52,19,13,55),(54,4,22,47)]
        def mould(y,w,b,t,q):
            return shoe(w*spow(sin(q),.81),y,(b+t)/2+(t-b)*spow(cos(q),.7)/2)
        skin([[mould(y,w,b,t,tau*i/20) for i in range(20)] for y,w,b,t in profile],
             lambda i,j: grain if 7<=j<=12 else oak,20)
        for k in (-1,1):
            for d in (.21,.45,.69):
                pipe([shoe(k*w*.978,y,b+(t-b)*d) for y,w,b,t in profile[1:-1]],1.2,wood,5)
        circle(shoe(0,4,58),32,38,4,grain,e)
        band([shoe(42*sin(a*.157),-5-27*cos(a*.157),49+30*cos(a*.157)) for a in range(-10,11)],
             19,5,hide,grain,flax,out=(0,-1,.3))
        for k in (-1,1):
            sph(shoe(k*42,-5,49),(7,10,10),grain,10,6)
            sph(shoe(k*47,-5,49),(3,6,6),brass,10,6)


    section('Market shirt')
    torso=[(420,93,76),(456,92,77),(486,86,73),(541,82,72),(584,84,72),(609,86,68),
           (633,78,56),(648,59,49),(662,40,43)]
    shape(torso,cream,32,wr=.013,f=11)
    shape([(633,50,51),(643,48,49),(664,46,46),(673,49,49)],tea,28,wr=.018)
    circle((0,0,668),49,49,2.1,cream)
    for z,y in [(645,-50),(625,-62)]:
        sph((0,y,z),(6,4,6),brass,10,6)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' gathered sleeve')
        sleeve=[(430,20,20,158,-13),(439,28,25,156,-12),(447,40,39,153,-11),
                (469,47,45,149,-9),(491,48,47,144,-6),(512,42,45,138,-4),
                (539,38,43,127,-2),(572,34,41,113,0),(604,33,38,98,1),
                (619,30,30,88,0),(629,24,27,83,0),(632,11,15,76,0)]
        def fold(a,z,w,d,x,y,h=0):
            k=.044+.055*exp(-((z-454)/26)**2)
            v=k*sin(12*a+z*.023+s*.58)+.017*cos(5*a-z*.064)
            return Vector((s*(x+(w*(1+v)+h)*sin(a)),y-(d*(1+v)+h)*cos(a),z+1.6*cos(a*6)))
        skin([[fold(j*tau/48,*row) for j in range(48)] for row in sleeve],
             lambda i,j: cream if (j+i//4)%4 else tea,48)
        section(side+' cuff')
        shape([(404,26,25,161*s,-14),(408,27,25,160*s,-14),(433,26,25,157*s,-13),(437,24,25,156*s,-13)],tea,22,wr=.012)
        for z,d in [(405,161),(433,157)]:
            circle((d*s,-13,z),26,25,1.87,cream)
        sph((182*s,-26,417),5.6,brass,9,6)
        hand(s,side,162,-14,410)

    # The front skirt and the two shorter wings meet above the deep turn-ups.
    section('Apron waistband')
    shape([(421,104,88),(426,107,91),(454,102,87),(459,97,82)],tea,32,wr=.011)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' divided apron')
        def apron(t,u,d=0):
            a=2.56*t
            r=d+3.1*cos(28*a+.38*u)+2.4*sin(13*a+.2*u)
            return Vector((s*(100+65*u**.76+r)*sin(a),-(86+50*u**.77+r)*cos(a),442-226*u+u*7*sin(a)))
        def dye(i,j):
            return ['ead3aa','cfad84','ecce9f','b47450','cd996c','eecf9e','f4daac','b48c6a',
                    'e7bb87','faf0cd','d7b48b','a78f74'][i%12]
        patch(apron,108,10,dye)
        pipe([apron(j/108,1,1) for j in range(109)],2.8,tea,6)
        pipe([apron(1,j/12,0) for j in range(13)],3.3,tea,6)
        ps=[apron(j/108,.913+.009*cos(j*pi/4),2.1) for j in range(109)]
        pipe(ps,1.79,edge,5)
        for j in range(3,106,4):
            for k in (-1,1):
                bud(ps[j],apron((j+2)/108,.913+.035*k,2.68),2.46,edge)

    # Spiral in an oblique plane keeps the curl visible from the back and profile.
    section('Tail socket')
    pipe([(0,41,383),(0,78,374),(0,99,357)],[21,20,17],fern,13,3)
    section('Curl')
    curl=[Vector((0,101,357)),Vector((3,113,336)),Vector((5,127,313)),Vector((1,139,300))]
    size=[18.4,17.2,15.8,14.4]
    for i in range(57):
        a=-.78+1.49*tau*i/56
        r=53-47*i/56
        curl.append(Vector((-30-.68*r*sin(a),180+.733*r*sin(a),330-r*cos(a))))
        size.append(14-9*i/56)
    pipe(curl,size,reed,14)
    for i in range(4,54,3):
        q=curl[i]+Vector((.745,.665,0))*size[i]
        sph(q,(3.7,3.8,3.5),lime,7,5)
    section('Cream apron bow')
    for s in (-1,1):
        ps=[(s*x,y,z) for x,y,z in [(0,91,446),(19,110,440),(38,115,424),(53,114,409),
                                      (46,101,399),(22,94,418),(0,89,439)]]
        band(ps,23,6,cream,tea,None,(0,1,0))
        ps=[(s*x,y,z) for x,y,z in [(5,99,444),(22,108,422),(33,112,396),(40,107,362),(43,96,344+s*7)]]
        band(ps,24,5,tea,cream,None,(0,1,0))
    sph((0,103,443),(15,14,16),tea,13,8)
    band([(0,97,427),(0,117,435),(0,117,453),(0,99,457)],15,5,cream,tea,None,(0,1,0))

    # Broad armholes and a real open front reveal narrow lines of the shirt.
    vest=[(418,112,98),(444,109,96),(467,100,86),(508,94,83),(560,92,81),
          (590,93,78),(617,94,73),(634,89,67),(649,61,57),(655,51,53)]
    def param(z):
        for (lo,w,d),(hi,x,y) in zip(vest,vest[1:]):
            if z<=hi:
                u=max(0,(z-lo)/(hi-lo))
                return w+(x-w)*u,d+(y-d)*u
        return vest[-1][1:]
    def front(s,t,z,d=0):
        w,h=param(z)
        a0=.101+max(0,(z-591)/71)*.81+max(0,(450-z)/32)*.093
        a1=1.57-.53*max(0,sin(pi*min(1,max(0,(z-472)/184))))**.48
        a=a0+(a1-a0)*t
        return Vector((s*(w+d)*sin(a),-(h+d)*cos(a),z+max(0,(454-z)/36)*(11*t+12*(1-t)**8)))
    def back(t,z,d=0):
        w,h=param(z)
        a=t*(1.57-.53*max(0,sin(pi*min(1,max(0,(z-472)/184))))**.48)
        return Vector(((w+d)*sin(a),(h+d)*cos(a),z+max(0,(454-z)/36)*(17-6*t*t)))
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' waistcoat')
        patch(lambda t,u:front(s,t,418+237*u),19,29,brick)
        for k in (0,1):
            ps=[front(s,k,418+237*j/29) for j in range(30)]
            pipe(ps,4.2,wine,7)
            stitch([front(s,.04+.91*k,418+237*j/29,3.1) for j in range(30)],stem,1.51,7)
        ps=[front(s,j/24,418) for j in range(25)]
        pipe(ps,4.7,wine,8)
        pipe([front(s,j/24,426,2.1) for j in range(25)],1.9,stem,5)
        def vine(t,z):return front(s,t,z,3.4)
        ps=[vine(.51+.22*exp(-((z-449)/24)**2),z) for z in range(449,624,5)]
        pipe(ps,1.96,stem,5)
        for j in (1,5,10,15,20,25,29):
            for k in (-1,1):
                bud(ps[j],vine(.51+.18*k,ps[j].z+18+k*3),4.6,straw)
    section('Waistcoat back')
    patch(lambda t,u:back(2*t-1,418+237*u),42,29,brick)
    pipe([back(j/20,418) for j in range(-20,21)],4.8,wine)
    pipe([back(j/20,427,2.1) for j in range(-20,21)],1.91,stem,5)
    for s in (-1,1):
        pipe([back(s,418+237*j/29) for j in range(30)],4.3,wine)
        stitch([back(.951*s,418+237*j/29,3) for j in range(30)],stem,1.4,7)
        pipe([back(s,647),back(s,655),front(s,1,655),front(s,1,647)],5,brick)
    section('Flower on back')
    def stempt(x,z):return back(x/98,z,3.28)
    pipe([stempt(0,z) for z in range(460,614,6)],2.25,stem,6)
    for s in (-1,1):
        for j in range(5):
            z=462+25*j
            bud(stempt(0,z),stempt(s*(31+6*sin(2*j)),z+20+j*2),5.01,straw if j%2 else stem)
    flower(stempt,0,614,19)

    for i,z in enumerate([465,522,578]):
        h=param(z)[1]
        level=('Lower','Middle','Upper')[i]
        section(level+' loop')
        for s in (-1,1):
            sph((s*29,-h+3,z),(7,6,9),hide,10,6)
            pipe([(s*29,-h,z+4),(s*22,-h-8,z+5),(0,-h-12,z),(s*22,-h-8,z-5),(s*29,-h,z-4)],
                 2.26,hide,6)
        section(level+' toggle')
        pipe([(x,-h-13,z+.041*x) for x in (-27,-24,-14,0,14,24,27)],
             [3,6,8,7.5,8,6,3],wood,12)
        section(level+' loop')
        circle((0,-h-13,z),9.2,9.2,2.1,hide,(0,pi/2,0),18)
        pin((0,-h-22,z),2.88,brass)

