"""V321. Glassblower. Furnace apron folded and tied below an open shirt.
Coordinate convention, hands and carved head are adapted from 432.
"""
from m432 import *
from v312 import leaf, vine, daisy

PLUM='492031'
EDGE='692f2d'
OCHRE='cb8038'
SUN='eda945'
FLAX='f2d4a9'
LINEN='dcc09d'
LEATHER=mat('Furnace hide','693c28',.04,.71)
WAX='ae6333'
WHEAT='dba366'
PANTS='3f3433'
DUSK='2a2224'
WOOD='83401e'


def build():
    rng=random.Random(321)
    skin=mat('Mulberry','403248',.03,.56)
    star=mat('Faint constellations','ffd796',.22,.37)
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
        (98,38,34,0,-41),(117,28,30,0,-46),(133,21,21,0,-51),
        (144,9,10,0,-55),(146,.7,1,0,-56)])
    def face(u,z,d=0):
        w,h,_,y,_=outline(z)
        return .91*u*w,y-h*sqrt(max(0,1-u*u))-d,z
    for s in (-1,1):
        section('Horn mask seat')
        panel(lambda u,v:face(s*u,12+134*v,-11),23,45,rim)
        panel(lambda u,v:face(s,12+134*v,-11*u),3,45,rim)
        cord([face(s,12+134*i/72,-2) for i in range(73)],3.3,rim,9)
        cord([face(s,12+134*i/72,-8.4) for i in range(73)],2.8,rim,8)
        def socket(u,v,d=0):
            t=max(0,min(1,(u-.255)/.477))
            return face(s*u,79-5.8*t+(v-.5)*18*sqrt(4*t*(1-t)),d)
        for k in (0,1):
            section('Ivory mask')
            def quadrant(u,v):
                z=socket(u,k)[2]
                return face(s*u,z+((146 if k else 12)-z)*v)
            panel(quadrant,40,20,mask)
            panel(lambda u,v:socket(.255+.477*u,k,-5*v),24,2,wear)
            cord([socket(.255+.477*i/24,k,.25) for i in range(25)],1.35,chalk)
        for j,z in enumerate([30,42,55]):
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


    section('Bare chest')
    chest=body([(152,44,40),(165,77,52),(178,100,57),(195,112,62),
                (215,112,66),(236,103,67,0,-1),(260,96,63),(286,85,57),
                (306,74,56),(325,74,56)],skin,36)
    speckle(chest,168,297,138)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section('Bare chest')
        cord([chest(s*a,z,1) for a,z in ((.05,192),(.15,187),(.38,184),(.55,179))],
             [.5,2.3,1.9,.5],'674952')
        section(side+' gathered linen')
        def shirt(u,t,d=0):
            a=s*(.38*(1-t**1.95)+u*(pi-.38*(1-t**1.95)))
            z=157+t*190+9*sin(4*a+t*3)*sin(pi*t)
            q=sin(14*a+t)+.43*sin(19*a-t*3)
            extra=5+q*3+12*exp(-((t-.815)/.116)**2)*(1+q*.44)
            return chest(a,z,extra+d)
        panel(shirt,54,30,FLAX)
        for u in (0,.021,.063):
            cord([shirt(u,i/31,1.4) for i in range(32)],3,LINEN if not u else FLAX)
        section(side+' plum front')
        def vest(u,t,d=0):
            a=.57+1.08*u+.12*t
            z=164+28*u+t*(121-21*u)+6*cos(4*u)*t**4
            return chest(s*a,z,12+3*sin(7*a+t)+d)
        panel(vest,27,25,PLUM)
        for u in (0,.09,.96):
            cord([vest(u,i/28,1) for i in range(29)],1.9,OCHRE if u!=.09 else EDGE)
        cord([vest(i/28,.97,2) for i in range(29)],2,SUN)
        def stitch(x,z,d):return vest(x/94,z/125,d)
        vine(stitch,23,104,11,-82,SUN)
        for z in (44,83):
            daisy(stitch,22,z,11)
        section(side+' work sleeve')
        sleeve=body([(177,10,12,s*95),(186,27,30,s*102),(212,33,39,s*111,0,1.7),
                      (249,37,43,s*120,0,2.2),(278,38,44,s*144,0,3.1),
                      (299,37,40,s*152,1,3.8),(318,28,31,s*157,3,2.4)],
                     FLAX,47,3,lambda a,z:cos(9*a+.019*z)+.61*sin(6*a-.08*z))
        for a in (s*.59,s*1.98):
            cord([sleeve(a,z,1.1) for z in range(201,305,2)],1.8,WAX)
            for i in range(13):
                cord([sleeve(a+.09*q,202+i*7+3*q,1.7) for q in (-1,1)],1.1,OCHRE)
        section(side+' rolled cuff')
        for j in range(3):
            def turn(u,v):
                a=tau*u
                t=292+12*j+21*v+6*cos(a+j)+5*sin(2*a)
                return sleeve(a,t,4+5*sin(pi*v)+j*2)
            panel(turn,52,7,FLAX if j!=1 else LINEN,True)
            cord([turn(i/52,.8) for i in range(52)],3,LINEN,7,True)
            if j==0:
                panel(lambda u,v:sleeve(tau*u,turn(u,0)[2],4-12*v),52,3,LINEN,True)
            if j==2:
                panel(lambda u,v:sleeve(tau*u,turn(u,1)[2],8-23*v),52,3,LINEN,True)
        section(side+' forearm')
        bare=body([(304,24,29,s*155,2),(324,26,30,s*157,2),(351,25,28,s*160,-1),
                   (396,20,23,s*167,-7),(430,16,19,s*174,-15),(459,18,20,s*175,-17)],skin)
        speckle(bare,330,431,68)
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


        section(side+' charcoal gathers')
        leg=body([(374,38,45,s*43),(421,47,54,s*50,0,1.2),(475,49,59,s*53,0,1.8),
                 (548,51,61,s*56,0,2.6),(644,48,57,s*59,-3,3.3),(693,48,55,s*60,-1,3),
                 (751,54,63,s*66,2,4.7),(779,54,63,s*66,1,5),(795,47,51,s*64,0,4),
                 (806,48,53,s*62,0,4),(824,38,42,s*55,0,3),(829,29,34,s*55,1),
                 (839,27,32,s*55,1),(852,27,33,s*55,0)],
                 lambda u,v:PANTS if v<.845 else DUSK,52,3,
                 lambda a,z:cos(8*a+.015*z)+.67*sin(5*a-.025*z)+.75*sin(3*a+z*.13)*exp(-((z-786)/75)**2))
        for i in range(41):
            for d in (-1,1):
                cord([leg(s*pi*.5+d*j*.062,446+i*9+3*j,1.2) for j in (-1,1)],.95,WHEAT)
        trim(leg,835,2,DUSK)
        section(side+' bare ankle')
        body([(838,22,25,s*55),(863,23,27,s*55),(888,28,39,s*56,-9)],skin)
        section(side+' maple clog')
        clog=body([(864,22,31,s*55,-4),(874,26,42,s*56,-11),(881,30,63,s*59,-28),
                   (891,33,75,s*62,-38),(904,34,76,s*62,-38),(924,33,75,s*62,-38),
                   (927,32,74,s*62,-38)],lambda u,v:WOOD if v<.81 else '4e2c1f',38,3)
        for z in (869,888,895,917,923):
            trim(clog,z,1.5,WAX if z in (895,917) else OCHRE,.8)
        for i in range(24):
            a=tau*i/24
            cord([clog(a+.02*sin(j+i),899+3*j,.9) for j in range(6)],.9,'9a5729')
    section('Seat')
    body([(342,79,60),(366,84,64),(416,96,66),(459,93,61),(482,53,43)],PANTS)
    section('Plum back')
    def back(x,z,d=0):
        a=pi+x/101
        return chest(a,z,13+d+2*sin(12*a+z*.04))
    panel(lambda u,v:back(314*u-157,167+29*abs(u-.5)+v*(124-32*abs(u-.5))),56,24,PLUM)
    for z in (282,288):
        cord([back(x,z-3*cos(x*.068),2) for x in range(-149,150,3)],1.9,SUN)
    for s in (-1,1):
        vine(back,s*66,274,15,-74,SUN)
        for z in (231,261):daisy(back,s*66,z,10)
        leaf(back,0,278,s*38,252,4,SUN)
        leaf(back,0,278,s*43,270,4,SUN)
    daisy(back,0,258,14)
    section('Lowered hood')
    def hood(a,v,d=0):
        q=sin(5*pi*v+1.3*sin(3*a))
        r=44+43*v+11*sin(pi*v)+q*4+d
        z=127+42*v+42*max(0,cos(a))+v*67*max(0,-cos(a))**4
        return r*sin(a),-r*cos(a),z-4*q-6*sin(4*a+v)
    def drop(u,v,d=0):return hood(.79+u*(tau-1.58),v,d)
    panel(drop,92,32,LINEN)
    for u in (0,1):
        cord([drop(u,i/28) for i in range(29)],4,FLAX)
    for v in (0,.41,.76,1):
        cord([drop(i/90,v) for i in range(91)],4.3,FLAX,7)
        cord([drop(i/90,v,4.4) for i in range(91)],1.5,OCHRE)
    panel(lambda u,v:drop(u,1,-v*26),90,3,LINEN)
    for i in range(-5,6):
        def appli(x,z,d):return hood(pi+i*.22+x/84,.86+z/140,d)
        daisy(appli,0,0,7)
    section('Double sash')
    sash=body([(331,75,60),(336,84,66),(355,90,69),(374,94,71),(379,89,67)],WOOD,46)
    for j in range(3):
        cord([sash(a,339+j*13+6*sin(4*a+j),2) for a in [tau*i/70 for i in range(70)]],5,WAX,7,True)
    # The four rounded leaves are fixed below the belt. Each has a separate hem.
    for s,side in [(-1,'Right'),(1,'Left')]:
        for rear,label in [(0,'front'),(1,'rear')]:
            section(side+' '+label+' apron')
            def hide(u,t,d=0):
                a=.024+.31*t**3+u*(1.49-.37*t**3)
                a=s*(pi-a if rear else a)
                r=84+32*(1-exp(-5*t))+8*t**3+3*sin(a*7+t*3)+d-3*rear
                z=363+t*(219+81*sin(u*pi)**.65-28*rear-12*cos(3*u))
                return r*sin(a),-(r*.78+3)*cos(a),z
            panel(hide,43,32,LEATHER)
            for u in (0,1):
                cord([hide(u,i/41) for i in range(42)],2.5,WAX)
                for j in range(26):
                    cord([hide(abs(u-.024),(j+t)/26,1) for t in (0,.62)],.94,WHEAT)
            for t in (1,.972):cord([hide(i/49,t,1) for i in range(50)],1.7,WAX if t==1 else WHEAT)
            def leather(x,z,d):return hide(x/169,z/266,d)
            vine(leather,44,243,21,-119,SUN)
            vine(leather,84,249,13,-73,WHEAT)
            for z in (147,199):daisy(leather,44,z,12)
        section('Tan bow')
        def loop(u,v):
            return s*(5+35*sin(pi*u)+4*v),-84-5*sin(2*pi*u)-19*sin(pi*u),365+41*sin(pi*u)+21*(v-.5)
        panel(loop,30,7,WHEAT)
        def end(u,t):
            return s*(4+11*t+22*(u-.5)+3*sin(4*t)),-86-19*t-7*sin(pi*t)+1.4*sin(5*u),370+t*(133+26*s+13*u)
        panel(end,10,26,WAX)
        for u in (0,1):
            cord([end(u,i/25) for i in range(26)],1.8,WHEAT)
            cord([loop(i/27,u) for i in range(28)],1.6,OCHRE)
    bead((0,-75,365),(14,17,15),WHEAT)
    cord([(x,-90,364+.02*x*x) for x in range(-11,12)],2,WAX)
