"""V312. The Organ Bellows Treader. Head and hands adapted from 432."""
from m432 import *

CLARET='701326'
TRIM='a83829'
CUFF='57101b'
GOLD='e1a54d'
GREEN='606233'
CREAM='edd0a3'
EDGE='c8986d'
NAVY='29253c'


def leaf(f,x,y,X,Y,r,dye):
    a=atan2(Y-y,X-x)
    def stitch(u,v):
        w=r*sin(.05+3.04*u)**.73*(2*v-1)
        return f(x+(X-x)*u-w*sin(a),y+(Y-y)*u+w*cos(a),1.2+1.6*sin(pi*u)*sin(pi*v))
    panel(stitch,6,4,dye)


def daisy(f,x,y,r):
    for i in range(6):
        a=tau*i/6
        leaf(f,x,y,x+r*sin(a),y-r*cos(a),r*.23,TRIM if i%2 else 'b52e28')
    bead(f(x,y,2.8),r*.22,GOLD,8,4)


def vine(f,x,y,r,dy,c=GREEN):
    cord([f(x+r*.16*sin(2*pi*i/12),y+dy*i/12,1.1) for i in range(13)],max(.74,.079*r),c)
    for i in range(6):
        t=i/8+.15
        d=1 if i%2 else -1
        leaf(f,x+.15*r*sin(2*pi*t),y+t*dy,x+d*.98*r,y+(t+.16)*dy,.18*r,c)


def build():
    rng=random.Random(312)
    skin=mat('Mulberry','302944',.03,.56)
    star=mat('Faint constellations','ffd796',.22,.37)
    gold=mat('Turned copper','bc733a',.67,.35)
    gilt=mat('Beaten highlights','ecaa5a',.58,.33)
    rim=mat('Horn backing','392426',.02,.52)
    mask=mat('Carved ivory','f5dec0',0,.43)
    eye=mat('Ink','0c0815',0,.22)
    chalk='ffedd0'
    wear='b58657'
    def speckle(f,z0,z1,count):
        for j in range(count):
            a=rng.uniform(-pi,pi)
            z=rng.uniform(z0,z1)
            bead(f(a,z,.14),rng.choice((.38,.49,.59,.78,1)),star if j%4 else 'a18cac',5,3)

    section('Nape and speckled head')
    head=body([(18,4,5,0,4),(20,17,17,0,4),(28,31,34,0,3),
       (42,42,45,0,3),(60,44,47,0,1),(76,42,45,0,-1),
       (98,36,39,0,-8),(117,32,28,0,-17),(133,22,18,0,-26),(139,9,10,0,-30)],skin,44,3)
    neck=body([(82,28,30),(95,34,35),(118,36,37),(140,38,38),
       (169,50,45),(185,43,37)],skin)
    speckle(head,20,126,207)
    speckle(neck,92,155,64)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' open ear')
        bead((s*42,-5,83),(6,11,17),skin,14,9,(-.13,-s*.2,0))
        bead((s*46,-6,82),(3,7,10),'1b1424',10,8)
        ear=[(s*41,-9,98),(s*45,-3,94),(s*48,3,83),(s*49,2,70),(s*47,-5,66),
              (s*45,-13,71),(s*46,-14,80),(s*47,-10,82)]
        cord(ear,[3.2,3,2.4,2.3,2.5,2,1.9,1.4],'574054',8,False,4)
        cord([(s*x,y,z) for x,y,z in [(46,-6,91),(48,-3,81),(48,-7,77),(47,-10,77)]],1.7,skin,7,False,3)

    section('Horn mask seat')
    # Leather padding between the concave horn shell and the brow.
    body([(22,6,6,0,-22),(37,26,13,0,-27),(61,39,19,0,-29),
          (77,37,21,0,-32),(102,34,18,0,-37),(122,23,16,0,-42),
          (139,9,10,0,-46)],rim,32)
    outline=profile([(12,1,1,0,-29),(15,15,12,0,-30),(25,29,20,0,-30),
        (41,39,28,0,-31),(61,43,33,0,-34),(80,42,35,0,-37),
        (98,38,34,0,-41),(117,31,29,0,-46),(133,21,21,0,-51),
        (144,9,10,0,-55),(146,.7,1,0,-56)])
    def face(u,z,d=0):
        w,h,_,y,_=outline(z)
        return u*w,y-h*sqrt(max(0,1-u*u))-d,z
    for s in (-1,1):
        section('Horn mask seat')
        panel(lambda u,v:face(s*u,12+134*v,-11),23,45,rim)
        panel(lambda u,v:face(s,12+134*v,-11*u),3,45,rim)
        cord([face(s,12+134*i/72,-2) for i in range(73)],3.3,rim,9)
        cord([face(s,12+134*i/72,-8.4) for i in range(73)],2.8,rim,8)
        def socket(u,v,d=0):
            t=max(0,min(1,(u-.255)/.477))
            return face(s*u,79-6*t+(v-.5)*18*sqrt(4*t*(1-t)),d)
        for k in (0,1):
            section('Ivory mask')
            def quadrant(u,v):
                z=socket(u,k)[2]
                return face(s*u,z+((146 if k else 12)-z)*v)
            panel(quadrant,40,20,mask)
            panel(lambda u,v:socket(.255+.477*u,k,-5*v),24,2,wear)
            cord([socket(.255+.477*i/24,k,.25) for i in range(25)],1.35,chalk)
        for j,z in enumerate([34,46,59]):
            def crest(t):
                return face(s*t*.95,z+3.1*cos(1.7*pi*t)+5.5*t**5,1.8)
            cord([crest(i/24) for i in range(25)],[3+.6*j-1.6*(i/24)**4 for i in range(25)],chalk,9)
            cord([Vector(crest(i/24))+Vector((0,.4,3.2+.6*j)) for i in range(25)],1.26,wear)
        for k in range(12):
            z=rng.uniform(91,133)
            x=rng.uniform(.09,.9)
            cord([face(s*(x+.018*sin(j)),z+2*j,.22) for j in range(4)],[.12,.54,.35,.08],'dfba91',5)
        section('Blue pin lights')
        panel(lambda u,v:socket(.255+.477*u,v,-4.8),25,10,eye)
        bead(socket(.48,.52,-4.2),(3.7,2.6,3.8),mat('Blue glass','117e9c',.12,.22),13,8)
        bead(socket(.48,.48,-2.62),1.6,'6be9fa')
        bead(socket(.46,.43,-1.47),.74,'ffffff')


        section("Wild rose cheeks")
        def cheek(x,z,d):
            return face(s*x/outline(z)[0],z,d)
        vine(cheek,18,123,6,-24)
        daisy(cheek,18,98,7.8)

    section('Burgundy waistcoat')
    jacket=body([(155,45,43),(162,79,51),(180,111,62),(204,118,69),
                 (237,110,74,0,-3),(271,100,72,0,-3),(301,91,67),(328,80,61),
                 (355,79,62),(377,88,65)],CLARET,52,3)
    for s,side in [(-1,'Right'),(1,'Left')]:
        for front in (0,pi):
            def twill(x,z,d):
                return jacket(front+s*(x/101+(319-z)*.0019),z,d)
            vine(twill,45,332,13,-113,GOLD)
            cord([jacket(front+s*.055,z,1.3) for z in range(187,337,3)],1.5,GOLD if front==0 else TRIM)
    for z in range(223,335,23):
        cord([jacket(.16*i,z+2*abs(i),1.9) for i in (-1,0,1)],2.3,GOLD)
        for i in (-1,1):
            bead(jacket(i*.16,z+2,3),4.6,GOLD)
    section('Gathered hood')
    # A short funnel at the shoulder, two cheek wings rising at the front only.
    def hood(a,v,d=0):
        bump=exp(-((abs(a)-1.03)/.44)**2)
        q=sin(5*pi*v+sin(3*a))*4
        r=78+10*v+8*sin(pi*v)+9*(1-v)*max(0,cos(a))+q+d
        z=148+39*v+36*cos(a)-112*bump*(1-v)+39*max(0,-cos(a))**5*v
        return (r-15*bump*(1-v))*sin(a),-r*cos(a),z-3*sin(6*a+v)-q
    panel(lambda u,v:hood(tau*u-pi,v),108,34,CREAM,True)
    for v in (0,.37,.76,1):
        cord([hood(i*pi/64,v) for i in range(-64,64)],4.4,CREAM,7,True)
        cord([hood(i*pi/64,v,4) for i in range(-64,64)],1.4,TRIM if not v else EDGE,6,True)
    panel(lambda u,v:hood(tau*u-pi,1,-40*v),96,3,EDGE,True)
    for s in (-1,1):
        def hoodface(x,z,d):
            return hood(s*(.87+x/70),.15+z/157,d)
        daisy(hoodface,0,11,11)
        vine(hoodface,0,56,8,-36)
    def back(x,z,d):
        return hood(copysign(pi-abs(x)/70,-x),.15+z/112,d)
    daisy(back,0,4,11)
    for i in (-1,1):
        vine(lambda x,y,d:back(i*y,x,d),5,59,9,-45,TRIM)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' balloon sleeve')
        sleeve=body([(187,15,12,s*104),(210,36,39,s*111,0,1),(245,40,47,s*127,0,2),
             (285,47,51,s*143,0,2.7),(323,56,61,s*155,0,4.4),(356,59,58,s*159,-2,5),
             (374,56,57,s*159,-2,5),(389,41,46,s*163,-5,4),(396,23,26,s*167,-7,3)],
             CREAM,54,3,lambda a,z:cos(11*a+.013*z)+.49*sin(6*a+.055*z))
        for o in (.22,1.52,2.83):
            def wrap(x,z,d):
                return sleeve(s*(o+x/49),z,d)
            vine(wrap,0,353,15,-58)
            daisy(wrap,0,295,17)
            vine(wrap,0,280,10,-34)
            daisy(wrap,0,246,11)
        section(side+' shoulder cap')
        cap=body([(177,19,18,s*87),(192,47,45,s*96),(209,50,54,s*101),
                  (225,48,57,s*105)],CLARET)
        for z in (198,214,224):trim(cap,z,2,GOLD)
        cord([cap(tau*i/96,206+7*cos(i*pi/3),1) for i in range(96)],1.35,GOLD,6,True)
        section(side+' cuff')
        cuff=body([(380,25,27,s*166,-9),(391,32,34,s*169,-10),(422,25,27,s*174,-15),
                   (436,28,30,s*175,-16),(442,25,27,s*175,-16)],CUFF)
        for z in (392,433,440):trim(cuff,z,2,GOLD)
        cord([cuff(tau*i/90,414+11*cos(i*pi/5),1) for i in range(90)],1.75,GOLD,6,True)
        section(side+' crescent hand')
        palm=body([(428,18,21,s*174,-15),(449,20,23,s*175,-17),
            (467,19,21,s*175,-21),(489,23,25,s*175,-25),
            (509,24,27,s*175,-27),(519,21,23,s*176,-27),(525,13,16,s*176,-27)],skin,30)
        speckle(palm,451,516,63)
        def digit(u,w,z):
            return s*(176+u*.68+w*.733),-27+.733*u-.68*w,z
        for j,h in enumerate((554,567,562,553)):
            t=j*11.5-17.25
            p=[digit(t*.89,3,508),digit(t,5,520),digit(t,3,536-j*1.2),
               digit(.98*t,-4,h-6),digit(.93*t,-11,h)]
            cord(p,[7,6.4,6,5.45,4.8],skin,10,False,4)
            bead(p[-1],4.8,skin)
            bead(p[1],(6.52,6,6.6),'44314a')
            bead(digit(t,9.3,535-j*1.2),.9,star,6,4)
        p=[digit(-9,-7,477),digit(-16,-13,490),digit(-21,-18,507),digit(-23,-20,534)]
        cord(p,[13.7,10.6,8.2,6.2],skin,10,False,4)
        bead(p[-1],6.3,skin)
        def moon(u,v):
            x=2*u-1
            arc=sqrt(max(0,1-x*x))
            return palm(s*(.75+.58*x),490+(11+9*v)*arc-6*x-.4*v,1.07)
        panel(moon,24,3,star)

        section(side+' leggings')
        leg=body([(384,39,47,s*46),(419,48,55,s*49),(496,51,59,s*52),
                  (552,49,56,s*52),(617,39,46,s*51,-3),(657,34,41,s*51,-6),
                  (691,32,38,s*53,-3),(741,38,44,s*59,5),(779,34,39,s*64,6),
                  (813,26,31,s*66,4),(853,20,26,s*66,2)],NAVY,34)
        section(side+' kneeband')
        def pad(a,v,d=0):
            r=41+3*sin(v*pi)+d
            return s*(51+r*sin(a)),-6-(r+8)*cos(a),650+v*52-9*cos(a*2)*(1-2*v)
        panel(lambda u,v:pad(tau*u,v),48,12,GREEN,True)
        for v in (0,1):
            cord([pad(tau*i/48,v) for i in range(48)],3,GOLD,7,True)
            panel(lambda u,t:pad(tau*u,v,-19*t),48,2,GREEN,True)
        def band(x,z,d):
            return pad(x/42,.5+z/62,d)
        daisy(band,0,0,15)
        for d in (-1,1):
            cord([band(d*(24+8*cos(t*.27)),12*sin(t*.27),2) for t in range(18)],1.9,GOLD)
            leaf(band,d*3,21,d*26,15,3,GOLD)
        section(side+' soft shoe')
        shoe=body([(812,29,30,s*66,3),(819,31,34,s*66,3,2),(833,26,29,s*66,3,2.4),
                   (841,29,31,s*66,2,2),(853,24,30,s*66,0),(866,28,34,s*67,-4,2),
                   (875,28,44,s*68,-11),(893,32,66,s*74,-29),(904,34,78,s*78,-39),
                   (914,35,79,s*78,-40),(917,35,79,s*78,-40),(927,34,78,s*78,-40)],
                   lambda u,v:TRIM if v<10/11 else '754a31',36,2,lambda a,z:sin(4*a+z*.13))
        trim(shoe,918,2,EDGE)
        for i in range(24):
            a=tau*i/24
            cord([shoe(a,911,1),shoe(a+.042,918,1)],1.2,CREAM)
        for z in (817,836,852,868):
            cord([shoe(i*tau/44,z+4*cos(i*tau/22+z),1) for i in range(44)],3.3,'8a2224',6,True)
        section(side+' pointed lapel')
        def lapel(u,v,d=0):
            a=.21*v+u*(1.36-.47*v)
            r=78+29*v+d
            return s*r*sin(a),-(r-12)*cos(a),355+v*(121-47*u)
        panel(lapel,42,19,CLARET)
        for v in (.94,1):
            cord([lapel(i/42,v,1) for i in range(43)],1.9,GOLD)
        cord([lapel(0,i/22,1) for i in range(23)],2.1,GOLD)
        for i in range(10):
            cord([lapel((i+t/8)/10,.94-.074*sin(pi*t/8),1) for t in range(9)],1.3,GOLD)
        section(side+' checked tail')
        def tail(u,v,d=0):
            a=.52+u*(pi-.52)+.62*v*(1-u)-.66*v**2*u
            r=78+43*v+14*sin(pi*v)+12*(1-exp(-14*v))*(1-v)+d+4*sin(14*a-4*v)
            z=365+v*(41+129*sin(pi*u)**1.11)+133*u*v
            return s*r*sin(a),-(r-12+8*v)*cos(a),z
        def checks(u,v):
            i=int(16*u)%2
            j=int(12*v)%2
            return (CREAM,'998666','353d35')[i+j]
        panel(tail,64,48,checks)
        for u in (0,1):cord([tail(u,i/28) for i in range(29)],3,EDGE)
        for v,c,r in ((1,CREAM,6),(.98,TRIM,2),(.94,EDGE,1.8)):
            cord([tail(i/88,v,1) for i in range(89)],r,c,7)
        for i in range(28):
            cord([tail((i+u)/28,v,5) for u,v in [(0,.975),(.5,1),(1,.975)]],1.3,TRIM)
    section('Seat')
    body([(369,82,61),(399,90,64),(445,95,64),(474,88,56),(497,59,39)],NAVY,36)
    section('Woven belt')
    sash=body([(326,77,59),(331,85,65),(347,83,67),(372,89,70),(378,89,71)],GREEN,64)
    for z in (332,339,369,375):trim(sash,z,1.8,CREAM)
    for j in range(14):
        a=j*tau/14
        for radius,c in ((1,CREAM),(.66,TRIM)):
            cord([sash(a+.22*i*radius,354+15*k*radius,2) for i,k in ((-1,0),(0,1),(1,0),(0,-1))],1.85,c,6,True)
        bead(sash(a,354,2),4,GOLD)
