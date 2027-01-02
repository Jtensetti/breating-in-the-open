"""Shaft Doctor. Lift the wrap independently of the rinsable survey vest.
The Dry Nave male face follows the socket construction of 412.
"""
from form import *
import form
from m412 import body, point, bead, cord, panel, profile, U
from fox_men import stripe, ring, ellipse, patch, grid, SIDES, metres
import elf_town as town

MILK='fff5df'
BONE='eadcc6'
SEAM='b79c7c'
WELT='79614d'
HIDE='654a3a'
DARK='231d2b'
SKIN='32253c'
GLASS=mat('Rinsable turquoise','167783',.02,.29,.48)
FACET=mat('Turquoise double ply','286976',.04,.36,.66)
PIPING='5f9997'
STEEL=mat('Steel pulls','776456',.57,.4)


def portrait():
    """Mask shells meet along the bridge, with actual apertures over the iris beds."""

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
    dust(head,8,90,266)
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
        section('Red sweep')
        cord([mask(s*(.81-.38*t),66+22*t,1) for t in (0,.18,.32,.49,.63,.78,1)],
             [1.3,1.9,1.8,1.5,1.2,.9,.21],'ca341b',7,False,4)
        section('Azure sockets')
        panel(lambda u,v:eye(.16+.65*u,v,-3.48),23,9,mat('Obsidian','080b16',0,.25))
        bead(eye(.45,.5,-2.61),(2.62,2.1,3.33),mat('Cold enamel','0c899f',.17,.23),14,9)
        bead(eye(.45,.46,-1.21),1.45,'5ff5ff')
        bead(eye(.45-.03*s,.41,-.35),.73,'ecffff')
        section('Carved mask')
    cord([mask(0,z,d) for z,d in [(34,0),(41,1),(52,2),(60,3),(72,2),(94,.4),(102,0)]],
      [2,3,3.2,2.5,1.9,1,.4],edge,9,False,4)


    for pts,*_ in form._parts.values():
        pts[:]=[(x/U*1.17,y/U*1.26,901-(716-z/U)*1.24) for x,y,z in pts]

TOP=[(445,78,59,0,0),(483,79,63,0,1),(525,73,58,0,0),(570,68,55,0,0),
     (605,69,55,0,0),(646,78,59,0,0),(684,86,61,0,0),(708,94,58,0,0),
     (721,80,54,0,0),(738,54,44,0,1),(755,35,34,0,0)]


def limbs():
    town.b.scale(1.89,910)
    town.arms(3,SKIN,DARK)
    for s,side in SIDES:
        del form._parts[side+' sleeve']
        p,f,c,_=form._parts[side+' hand']
        p[:]=[(s*(136+(s*x/town.b.unit-159)*.79),y/town.b.unit*.85,
               444+(z/town.b.unit-454)*.99) for x,y,z in p]
        c[:]=['4d4953']*len(c)
        section(side+' upper arm')
        rows=[(524,18,21,s*121,-15),(554,21,23,s*118,-9),(567,20,23,s*116,-6),
              (591,18,20,s*115,-3),(630,22,26,s*109,-1),(652,23,26,s*104,0),
              (681,27,30,s*99,0),(705,25,29,s*93,0),(720,15,21,s*80,0)]
        loft(rows,SKIN,18)
        for i in range(53):
            z=563+(i+.3)*2.71
            ball(ellipse(rows,tau*i*.618,z,.28),.92 if i%4 else 1.3,'826974',5,4)
        section(side+' gauntlet')
        cuff=[(433,15,17,s*136,-31),(452,16,19,s*135,-29),(462,20,20,s*135,-28),
              (476,16,19,s*133,-25),(495,21,22,s*130,-21),(516,20,22,s*126,-17),
              (539,23,24,s*123,-12),(557,23,25,s*119,-9)]
        loft(cuff,'514c58',18,6,.037)
        for z in [440,469,552]:ring(cuff,z,2.7,'70636a')
        stripe([ellipse(cuff,s*1.92,z,1.6) for z,*_ in cuff],1.3,SEAM)
        section(side+' trouser')
        x=s*56
        loft([(59,21,21,x,0),(103,25,28,x,0),(168,29,33,x,0),(254,26,30,x,-3),
              (333,32,40,s*52,-3),(396,37,44,s*43,0),(467,35,45,s*38,0)],DARK,18)
        section(side+' wash boot')
        def foot(u,v,z):
            return s*(56+u-v*.13),v,z
        data=[(0,30,67,-33),(6,34,71,-33),(16,34,70,-33),(24,31,66,-31),
              (36,30,59,-27),(46,27,50,-19),(58,26,35,-7),(73,26,27,-1),
              (93,29,30,0),(106,29,32,1)]
        grid([[foot(w*sin(a*tau/20),y-d*cos(a*tau/20),z) for a in range(20)] for z,w,d,y in data],
             lambda i,j:WELT if i==0 else SEAM if i in (1,6) else BONE)
        for j in range(7):
            box(foot(0,-85+17*j,6),(55 if j else 43,13,12),SEAM,2,(0,0,s*.14))
        for z in (55,79):
            stripe([foot(26*sin(tau*j/20),-8-30*cos(tau*j/20),z+8*sin(tau*j/20))
                    for j in range(20)],6,HIDE,8,True)
            box(foot(19,-26,z+6),(16,8,17),STEEL,2,(0,0,s*.8))
        for z,y in [(34,-71),(42,-52)]:
            stripe([foot(-28,y,20),foot(-14,y,z),foot(0,y,z+4),foot(14,y,z),foot(28,y,20)],4,MILK)
        for j in range(-2,3):
            u=11*j
            stripe([foot(u,v+j*j*4,z) for v,z in ((-104,4),(-104,14),(-95,25),(-86,32),(-74,34))],3.7,WELT if j%2 else SEAM)
        for z in (21,39):
            stripe([foot(30*sin(t),-22+59*cos(t),z+8*abs(sin(t))) for t in (i*.12 for i in range(-14,15))],3.3,SEAM)
        box(foot(0,34,32),(20,10,39),HIDE,3)
        box(foot(0,39,35),(15,5,12),STEEL,1)
    section('Seat')
    loft([(386,68,50),(434,79,57),(474,72,56)],DARK)


def wrap():
    section('White wrap coat')
    loft(TOP,BONE,40,9,.036)
    for j in [0,1]:
        stripe([ellipse(TOP,.9-(z-490)*.008+j*.15,z,2) for z in range(492,734,6)],2,SEAM)
    # Independent fronts, central back and two gussets meet at four zipped edges.
    def fall(a,z,r=0):
        v=(483-z)/391
        d=2*sin(8*a+v*1.4)+4*v*cos(11*a-v)
        return ((83+42*v+d+r)*sin(a),-(66+28*v+d+r)*cos(a),z)
    for s,side in SIDES:
        section(side+' front skirt')
        def lap(t,u):
            a=s*(u*1.05-.23*(1-u))
            z=102+t*380+14*(1-t)*sin(a)
            x,y,z=fall(a,z,3 if s<0 else 0)
            return x,y,z
        patch([[lap(i/28,j/18) for j in range(19)] for i in range(29)],MILK if s<0 else BONE)
        stripe([lap(i/28,0) for i in range(29)],1.5,SEAM)
        stripe([lap(0,j/18) for j in range(19)],2.3,SEAM)
        section(side+' side gusset')
        patch([[fall(s*(1.07+j*.083),99+383*i/24) for j in range(13)] for i in range(25)],BONE)
        stripe([fall(s*(1.07+j*.083),99) for j in range(13)],2.4,SEAM)
        for j,a in enumerate((1.06,2.077)):
            section(side+(' back zip' if j else ' front zip'))
            stripe([fall(s*a,z) for z in range(99,484,4)],3.1,SEAM)
            stripe([fall(s*a,z,2.2) for z in range(99,271,4)],2.8,HIDE)
            for z in range(102,270,5):
                stripe([fall(s*(a+t*.022),z,4) for t in (-1,1)],1.25,STEEL)
            box(fall(s*a,270,4),(12,11,15),STEEL,2)
            ball(fall(s*a,259,10),(3,3,7),WELT)
    section('Rear skirt')
    patch([[fall(2.088+j*(tau-4.176)/24,99+383*i/24) for j in range(25)] for i in range(25)],MILK)
    stripe([fall(2.088+j*(tau-4.176)/24,99) for j in range(25)],2.3,SEAM)
    section('Pointed front overlap')
    def edge(t,u):
        a=-1.38+1.66*u
        start=256+143*u
        return fall(a,start+t*(482-start),7)
    flap=[[edge(i/14,j/16) for j in range(17)] for i in range(15)]
    patch(flap,MILK)
    stripe(flap[0],2.35,SEAM)
    stripe([r[-1] for r in flap],1.6,SEAM)
    ball(edge(.14,.96),5,STEEL)


def hood():
    section('Rolled hood')
    def edge(a,t):
        w=47+19*sin(pi*t)+8*t
        return w*sin(a),-(w+9)*cos(a),704+66*t-14*cos(a)+6*sin(a*2)
    grid([[edge(j*tau/44,i/12) for j in range(44)] for i in range(13)],
         lambda i,j:BONE if i<9 else MILK,cap=False)
    for t in (0,.74,1):
        stripe([edge(j*tau/44,t) for j in range(44)],3,SEAM if t==1 else MILK,6,True)
    section('Hood point')
    def back(t,u):
        return u*(70+13*sin(pi*t)),49+39*t-26*u*u,754-(106-35*abs(u))*t
    patch([[back(i/12,j/10-1) for j in range(21)] for i in range(13)],BONE)
    for t in (0,.45,.83,1):
        stripe([back(t,j/10-1) for j in range(21)],4,MILK)
    for x in (-1,1):
        stripe([back(t/10,x) for t in range(11)],2,SEAM)
        ball(back(.88,x*.9),4,STEEL)
    section('Snap placket')
    def flap(t,u):
        a=-.54+1.66*u
        return (61+18*t)*sin(a),-(81+9*t)*cos(a),735-19*u-t*(69-44*u)
    patch([[flap(i/12,j/12) for j in range(13)] for i in range(13)],MILK)
    for t in (0,1):
        stripe([flap(t,j/12) for j in range(13)],2,SEAM)
    for i in (.12,.45,.79):
        ball(flap(i,.07),4,STEEL)
    stripe([flap(.36,.6),flap(.36,.96)],5,HIDE,8)
    box(flap(.36,.76),(12,14,18),STEEL,2,(0,0,.68))


def waistcoat():
    for s,side in SIDES:
        bottom=466 if s<0 else 489
        def at(a,z,d=0):
            return ellipse(TOP,s*a,z,9+d)
        section(side+' turquoise waistcoat')
        for q in (0,1):
            def surface(u,t):
                z=bottom+(717-bottom)*t
                dart=.68*max(0,sin(pi*min(1,max(0,(z-576)/152))))**.4
                a=(.39+.09*sin(t*pi))*(1-u)+(pi/2-dart)*u if not q else (pi/2+dart)*(1-u)+pi*u
                return at(a,z)
            rows=[[surface(i/16,j/30) for i in range(17)] for j in range(31)]
            patch(rows,lambda i,j:FACET if i in (0,28,29) or j in (0,15) else GLASS)
            for path in [rows[0],rows[-1],[r[0] for r in rows],[r[-1] for r in rows]]:
                stripe(path,2.4,PIPING)
        section(side+' turquoise shoulder')
        def shoulder(u,t):
            return s*(51+u*56),-52+108*t,696+38*sin(pi*t)-13*u
        patch([[shoulder(i/10,j/20) for i in range(11)] for j in range(21)],FACET)
        for u in (0,1):
            stripe([shoulder(u,j/20) for j in range(21)],2.8,PIPING)
        section(side+' turquoise pockets')
        for base,h in [(bottom+18,66),(bottom+104,67)]:
            def patchpoint(u,t):
                return at(.52+.62*u,base+t*h,2+9*(sin(pi*u)*sin(pi*t))**.45)
            data=[[patchpoint(i/12,j/11) for i in range(13)] for j in range(12)]
            patch(data,FACET)
            for path in [data[0],data[-1],[r[0] for r in data],[r[-1] for r in data]]:
                stripe(path,2.3,PIPING)
            panelrows=[[at(.49+u*.054,base+h-17+22*t/4+5*abs(u/6-1),12) for u in range(13)] for t in range(5)]
            patch(panelrows,GLASS)
            stripe(panelrows[0],2.65,SEAM)
            ball(panelrows[1][6],4,STEEL)
    section('Rinse seams')
    for j in (0,1):
        stripe([ellipse(TOP,pi+i*.064,539+74*j+(i*2.7)*(1-2*j),11)
                for i in range(-19,20)],3.3,PIPING)
        x,y,z=ellipse(TOP,pi+(.7 if j else -.7),493,10)
        box((x,y,z),(14,11,45),HIDE,2)
        box((x,y+5,z+9),(21,8,17),STEEL,2)
    section('Right swab bag')
    box((-59,-61,512),(55,23,71),'847154',5,(0,-.08,-.36))
    box((-64,-73,535),(59,12,25),'b29b76',3,(0,-.08,-.36))
    ball((-65,-79,532),4,STEEL)
    stripe([(-80,-55,513),(-98,-54,458),(-90,-63,444),(-83,-69,465),(-80,-61,501)],3,'963926')
    box((-54,-62,459),(14,9,47),HIDE,2)


def build():
    portrait()
    limbs()
    wrap()
    hood()
    waistcoat()
    metres(1.89)
