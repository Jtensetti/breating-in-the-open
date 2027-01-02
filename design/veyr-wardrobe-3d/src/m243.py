"""243 · Off to the Ferry. Fitted in plate units before export in metres."""
from knyt_child import *


def sheet(rows,c):
    n=len(rows[0])
    mesh([xyz(p) for row in rows for p in row],
         [(k,k+1,k+n+1,k+n) for k in range(n*(len(rows)-1)) if k%n<n-1],c)


def build():
    head(243)
    sea,light,ink='507d97','81a4b1','335770'
    edge,thread,violet='b48655','efd49f','47446a'
    hide,trim,soil='794024','b07038','4d2b1d'
    oak,field,sole='d29544','504433','302826'
    brass=mat('Weathered brass','bd905c',.64,.35)
    silver=mat('Stamped brooch','ddd3b1',.58,.29)
    section('Seat')
    shape([(238,48,53),(283,100,81),(334,101,80),(377,77,59)],'9a5720',28,wr=.03)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' gathers')
        shape([(146,35,38,s*65,1),(163,37,42,s*65,1),(174,42,44,s*65,2),
               (186,49,53,s*66,0),(208,61,60,s*66,-3),(228,63,61,s*65,-6),
               (251,55,59,s*62,-3),(275,58,60,s*58,0),(317,53,61,s*52,0),
               (359,50,53,s*51,0)],'b9722f',40,.96,.073,9,s)
        section(side+' ferry boot')
        p=(s*65,0,0)
        e=(0,0,s*.14)
        def boot(x,y,z):return at(p,e,(x,y,z))
        shape([(2,44,77,0,-29),(7,46,80,0,-29),(16,46,80,0,-29),
               (21,43,78,0,-29)],sole,32,.72,p=p,e=e)
        for j in range(9):
            blk(boot(0,-95+j*16,4),(67 if j not in (0,8) else 55,9,8),sole,1.3,e)
        shape([(14,44,78,0,-29),(25,45,77,0,-29),(41,43,72,0,-26),
               (53,37,62,0,-17),(64,34,48,0,-6),(74,33,38),(91,32,34),
               (128,36,39),(152,39,42),(164,41,43)],field,32,.77,.013,p=p,e=e)
        for j in (-1,1):
            pipe([boot(j*x,y,z) for x,y,z in [(36,-72,20),(42,-48,42),(37,-33,54),
                 (36,-21,55),(36,0,36),(38,24,23)]],1.9,edge,6,3)
        shape([(133,40,44),(136,43,46),(155,44,46),(161,41,44)],'605437',32,.84,p=p,e=e)
        for z in (136,159):circle(boot(0,0,z),44,47,2.4,edge,e,32)
        buckle(boot(s*43,-20,146),24,21,3.8,brass,(0,0,s*1.25))
        section(side+' under sleeve')
        shape([(412,33,34,s*161,-21),(427,37,39,s*157,-19),(450,35,38,s*149,-16),
               (477,39,41,s*135,-9),(492,38,44,s*132,-5),(545,42,48,s*117,0),
               (578,36,39,s*99,0)],sea,30,wr=.027)
        circle((s*161,-21,418),35,37,2.4,light)
        circle((s*157,-20,429),36,39,1.2,edge)
        section(side+' cap sleeve')
        shape([(477,44,49,s*133,-6),(488,45,50,s*131,-4),(513,42,48,s*126,-2),
               (574,44,49,s*103,0),(606,34,38,s*85,0),(623,15,21,s*74,0)],sea,32,wr=.018)
        circle((s*133,-6,480),45,50,2.1,light)
        hand(s,side,169,-22,422)

    section('Tunic lining')
    shape([(304,101,84),(405,100,82),(462,85,80),(546,84,76),
           (590,93,76),(621,73,61),(650,48,50)],ink,36)
    section('Cream collar')
    for j in range(3):circle((0,0,628+8*j),56-3*j,61-4*j,7,thread)
    def coat(a,z,h=0):
        t=(632-z)/360
        r=2.7*sin(a*12+z*.007)+h
        return Vector(((84+63*t**1.25+r)*sin(a),-(71+51*t**1.2+r)*cos(a),z+2*cos(8*a)*t))
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' divided coat')
        def panel(u,v,h=0):
            z=632-v*360
            start=.012+max(0,v-.66)*.12
            end=pi-.188*min(1,max(0,(v-.70)*15))**.45
            return coat(s*(start+u*(end-start)),z,h)
        sheet([[panel(i/44,j/32) for i in range(45)] for j in range(33)],sea)
        for v in (.968,1):
            path=[panel(i/44,v,1.3) for i in range(45)]
            pipe(path,2.1,light)
            stitch(path,thread,1.12,8)
        for u in (0,1,.54):
            pipe([panel(u,j/40,2) for j in range(41)],2.2,ink)
        stitch([panel(.013,j/28,2.3) for j in range(29)],thread,.98,7)
    section('Ticket pocket')
    for z,depth,base in [(310,85,5),(365,30,12)]:
        def pocket(i,j):return coat(-.92+.57*i/12,z+depth*j/9,base+3*sin(j*pi/9))
        sheet([[pocket(i,j) for i in range(13)] for j in range(10)],sea)
        for i in (0,12):pipe([pocket(i,j) for j in range(10)],2.1,ink)
        pipe([pocket(i,0) for i in range(13)],2.2,light)
        stitch([pocket(i,1) for i in range(13)],thread,1.2,7)
    section('Three toggles')
    for z in (416,484,554):
        for s in (-1,1):
            patch=[coat(s*(.19+j*.065),z,6) for j in range(7)]
            band(patch,19,5,hide,trim,thread)
            p=coat(s*.27,z,12)
            q=coat(0,z,24)
            pipe([p+Vector((0,0,5)),q+Vector((0,0,5)),q+Vector((0,0,-5)),p-Vector((0,0,5))],2.65,trim)
        sph(coat(0,z,26),(21,7,7),oak,16,8,(0,-.42,0))
    section('Satchel strap')
    path=[(-60,8,635),(-63,-45,609),(-60,-65,580),(-52,-95,555),(-26,-130,508),
          (2,-142,470),(40,-132,417),(67,-114,396),(82,-122,374)]
    band(path,17,7,hide,trim,thread)
    band([(-60,8,635),(-55,67,595),(-33,84,559),(3,93,510),(53,92,445),
          (107,54,393),(133,0,370),(127,-71,368),(114,-105,367)],17,6,hide,trim,thread,(0,1,.25))
    section('Ferry bag')
    p=(99,-109,354)
    e=(0,-.11,.62)
    def bag(x,y,z):return at(p,e,(x,y,z))
    shape([(-50,30,13),(-46,38,18),(-33,39,22),(19,39,21),(32,34,20),(36,29,12)],hide,32,.32,p=p,e=e)
    for k in (-1,1):
        pipe([bag(k*36,-17,z) for z in range(-39,33,9)],2.1,trim)
    blk(bag(0,-19,16),(79,21,49),hide,8,e)
    path=[bag(x,-30,-7+.005*x*x) for x in range(-36,37,4)]
    pipe(path,1.9,trim)
    stitch([v+Vector((0,0,4)) for v in path],thread,.86,6)
    blk(bag(0,-28,-14),(13,8,28),soil,2,e)
    buckle(bag(0,-32,-20),18,15,2.3,brass,e)
    pipe([bag(0,-32,z) for z in range(-4,30,4)],1,thread)
    for s in (-1,1):
        for z in (6,15):
            sph(bag(6*s,-32,z),(6,2,2.6),thread,8,5,rot(e)@rot((0,-s*.59,0)))


    section('Violet shoulder cape')
    def cape(u,t,d=0):
        a=-pi*u+.29*(1-2*u)
        r=2.2*sin(12*a)+d
        k=sin(pi*u)
        return Vector(((96+93*t**.48+r)*sin(a),-(83+54*t+r)*cos(a),
                       624+20*k**2*(1-t)-110*t*(1-(1-k)**4)+8*cos(4*a)*t))
    sheet([[cape(i/60,j/12) for i in range(61)] for j in range(13)],violet)
    section('Vine border')
    for t in (1,.94):
        pipe([cape(i/60,t,1.3) for i in range(61)],1.8,thread)
    pipe([cape(i/128,.883+.043*sin(i*.36),2) for i in range(129)],1.5,thread)
    for i in range(4,125,5):
        a=cape(i/128,.883+.043*sin(i*.36),2)
        b=cape((i+3)/128,.752+.047*sin(i*.36),1.4)
        seg(a,(a+b)*.5,1.4,4.6,thread,7)
        seg((a+b)*.5,b,4.6,.6,thread,7)
    section('Folded hood')
    shape([(547,13,16,0,131),(567,50,32,0,119),(593,87,52,0,99),
           (628,108,62,0,72),(659,101,44,0,72),(675,84,33,0,67)],sea,40,wr=.03)
    for j in range(3):
        path=[((92+j*6)*sin(a/10),-(91+j*5)*cos(a/10),621+j*9-19*cos(a/10)+13*sin(2*a/10)**2)
              for a in range(-32,33)]
        pipe(path,14-j*2,[ink,sea,light][j],12)
    pipe([(0,141,550),(0,153,580),(0,140,624),(0,104,671)],2.3,ink,7,4)
    section('Bough brooch')
    sph((24,-104,608),(20,9,16),silver,20,10)
    surround((24,-111,608),17,13,2,brass)
    for j in range(6):
        a=tau*j/6
        pipe([(24,-114,608),(24+10*sin(a),-114,608+9*cos(a))],1.7,soil)
    section('Tail socket')
    pipe([(0,61,340),(0,94,340),(0,121,337),(0,143,332)],[19,19,17,16],'728330',16,3)
    section('Port spiral')
    spiral=[(0,136,334),(0,160,320),(0,185,305)]
    radii=[16,16,15]
    for i in range(72):
        t=i/71
        a=-pi*.63+tau*1.52*t
        r=53-47*t
        spiral.append((12+sin(a+.3)*r*.23,218+cos(a)*r,353+sin(a)*r))
        radii.append(15-9*t)
    spiral=[(-.88*(y-136),136+.55*(y-136),z) for x,y,z in spiral]
    pipe(spiral,radii,'859536',12)
    sph(spiral[-1],6.1,'9aa44b')

