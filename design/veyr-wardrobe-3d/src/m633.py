"""633 · The Harvest Dance. Two independently cut skirts clear the fan."""
from math import tau,pi,sin,cos,exp
from mathutils import Vector
from form import section, loft, ball
from fox_men import SIDES, grid, patch, ellipse, stripe, ring, sprig, metres, Panels
from rook_child import bird

OXBLOOD, MADDER, BRASS = '812325','9c302a','d49c4e'
OAT, LINEN, CREAM = 'ba905b','edc997','fff1cd'
BREECH, LICHEN, OLIVE = '846130','827731','655e24'
BRICK, PEACH, SKY = 'b35029','e59570','417293'


def legs():
    bag=Panels()
    for z,w,d in [(422,95,67),(458,88,64),(487,77,59),(523,71,55)]:
        row=bag.loop((w*sin(j*tau/24),-d*cos(j*tau/24),z) for j in range(24))
        if z==422:
            hip=row
        else:
            bag.join(prev,row,BREECH)
        prev=row
    bag.face(prev,BREECH)
    fork=bag.loop([(0,33,403),(0,-2,394),(0,-34,403)])
    for s,side in SIDES:
        prev=[hip[s*j] for j in range(13)]+fork
        for z,x,w,d in [(406,48,46,54),(343,52,49,56),(297,55,53,60),(253,57,54,60),
                        (220,59,56,60),(207,59,59,61),(190,59,53,58),(175,58,43,48),
                        (163,58,33,34),(146,58,29,30)]:
            def at(a):
                q=1+.069*sin(7*a+.036*z)+.045*sin(3*a-.047*z)
                return (s*max(2,x+w*q*sin(a)), -d*q*cos(a)-6*exp(-((z-247)/48)**2),
                        z+5*sin(4*a+z*.071))
            row=bag.loop(at((j-2)*tau/16) for j in range(16))
            bag.join(prev,row,BREECH)
            prev=row
        bag.face(row,BREECH)
        section(side+' rolled trouser cuff')
        loft([(137,33,35,s*58,4),(141,40,41,s*58,4),(161,42,45,s*58,3),
              (168,45,46,s*58,2),(171,42,43,s*58,2)],OAT,36,9,.049)
        section(side+' scaled shank')
        rows=[(10,12,16,58*s,2),(17,18,21,58*s,3),(29,15,16,58*s,4),
              (48,11,12,58*s,6),(90,10,12,58*s,8),(112,13,16,58*s,8),
              (123,17,19,58*s,6),(144,18,20,58*s,4),(156,15,15,58*s,4)]
        loft(rows,'a65238',16)
        for z in range(31,130,10):
            ring(rows,z,1.3,'763a2d',14)
            ball(ellipse(rows,0,z+4,0),(8.5,2.7,4.7),PEACH,8,4)
        section(side+' toes')
        for k,(dx,dy) in enumerate([(12,-84),(44,-43),(-36,-53),(-1,43)]):
            p=Vector((s*58,2,0))
            v=Vector((dx*s,dy,0))
            aim=v.normalized()
            axis=aim.cross(Vector((0,0,1)))
            def toe(t,z):
                return p+v*t+axis*sin(t*pi)*(3 if k!=2 else -3)+Vector((0,0,z))
            path=[toe(t,z) for t,z in [(0,23),(.26,18),(.43,12),(.63,9.6),(.78,11),(.93,12),(1,11)]]
            stripe(path,[12,11,9,9,8.5,7.5,6.6],'ad5635',9)
            for i in range(2,7):
                t=i/7
                centre=toe(t,10+12*(1-t)**3+1.6*t)
                stripe([centre+axis*(10-2*t)*cos(a*pi/6)+Vector((0,0,(10-2*t)*sin(a*pi/6)))
                        for a in range(7)],1.8,PEACH,5)
            section(side+' hooked claw '+str(k+1))
            end=path[-1]
            stripe([end+aim*d+Vector((0,0,h)) for d,h in [(-3,0),(3,2),(9,1),(14,-3),(16,-10.65)]],
                   [5.4,6,4.5,2.6,.32],'402727',8)
            section(side+' toes')
    section('Dance breeches')
    bag.emit()


def jacket():
    section('Gathered shirt')
    shirt=[(512,77,58),(550,77,61),(596,77,65),(648,84,66),(680,89,61),
           (694,82,56),(707,61,46),(720,46,43),(730,51,48)]
    loft(shirt,LINEN,48,16,.035)
    for s,side in SIDES:
        section(side+' linen armhole')
        loft([(570,13,26,s*84,0),(595,29,37,s*84,0),(626,34,41,s*87,0),
              (660,32,42,s*86,0),(679,26,38,s*82,0),(693,12,24,s*76,0)],LINEN,32,8,.059)
    section('Split flowered waistcoat')
    rows=[(551,98,79),(564,94,77),(594,86,74),(621,88,74),(655,90,73),
          (686,96,66),(700,85,59),(712,67,54)]
    rows=[(z,w,d,0,0) for z,w,d in rows]
    def border(z):
        return .238+.49*max(0,(z-638)/74)**1.16
    def seam(z,u):
        return ellipse(rows,border(z)+(tau-2*border(z))*u,z)
    heights=[551,560,574,594,615,631,644,655,669,686,700,712]
    cloth=[[seam(z,j/56) for j in range(57)] for z in heights]
    patch(cloth,lambda i,j:OXBLOOD if j in (0,55) or i==0 else MADDER)
    for line in (cloth[0],cloth[-1],[r[0] for r in cloth],[r[-1] for r in cloth]):
        stripe(line,2.5,BRASS)
    for s,_ in SIDES:
        stripe([ellipse(rows,s*(border(z)+.055),z,1) for z in heights],1.2,'ecb564')
    section('Buttoned collar')
    for s,_ in SIDES:
        stripe([(0,-70,650),(s*22,-63,683),(s*40,-48,708),(s*43,-29,728)],3.3,CREAM,6)
    for z in (568,595,623,654):
        ball(ellipse([(z,w,d,0,0) for z,w,d in shirt],0,z,2),5.7,'995632',8,5)
    section('Wild rose stitches')
    def flower(a,z,size):
        for j in range(6):
            b=tau*j/6
            stripe([ellipse(rows,a+.186*size*r*cos(b),z+17*size*r*sin(b),2+r)
                    for r in (0,.4,.76,1)],[1.7,4.5*size,5.1*size,1.4],CREAM if j%2 else 'f2bd99',6)
        ball(ellipse(rows,a,z,5),4.8,BRASS,8,5)
    for s,_ in SIDES:
        for a,z in [(.57,618),(.82,660)]:
            flower(s*a,z,1 if z==618 else .81)
        sprig(lambda u,t:ellipse(rows,s*(.42+.2*t+.111*u),568+36*t,2),BRASS,1.32,4)
        sprig(lambda u,t:ellipse(rows,pi+s*(.06+.71*t+.14*u),570+124*t,2),'c0af4a',1.45,7)
        flower(pi+s*.37,621,1.11)
    flower(pi-.79,673,.85)


def tiers():
    # Build the lower layer as two halves connected behind the tail opening.
    # Lift the outer layer at the centre front to expose both woven returns.
    palette=['a94121','c96132','f0bb71','f2ce91','a9512d',SKY,'ecc276','b44025']
    for top in (False,True):
        section('Raised overskirt' if top else 'Split dance skirt')
        def pt(j,t):
            a=tau*j/160
            if not top:
                a+=.36*t*t*max(0,1-min(a,tau-a)/1.44)*(1 if j<80 else -1)
            high=exp(-((a-pi)/.78)**6)
            low=(304+100*max(0,cos(a))**5 if top else 251+19*max(0,cos(a))**3)
            low+=((463 if top else 451)-low)*high
            z=512+(low-512)*t
            drop=512-z
            ripple=(1.8+.018*drop)*cos(20*a+.002*drop)
            w=(101 if top else 90)+drop*.245+ripple
            d=(82 if top else 71)+drop*.204+ripple
            return w*sin(a),-d*cos(a),z+2.6*t*sin(12*a)
        n=160 if top else 161
        cloth=[[pt(j,i/15) for j in range(n)] for i in range(16)]
        grid(cloth,lambda i,j:palette[(j+(0 if top else 2))%8],closed=top,cap=False)
        stripe(cloth[-1],1.6,OXBLOOD,5,top)
        if not top:
            for j in (0,-1):
                stripe([r[j] for r in cloth],1.5,BRASS)


def sash():
    section('Pleated olive sash')
    rows=[(494,108,88),(504,107,88),(518,102,84),(537,99,81),(548,99,81),(554,93,76)]
    loft(rows,OLIVE,36)
    for i in range(5):
        stripe([ellipse([(z,w,d,0,0) for z,w,d in rows],a,500+11*i+5*sin(2*a+.41*i),1)
                for a in [j*tau/40 for j in range(40)]],5,LICHEN,6,True)
    section('Two fringed falls')
    ball((62,-77,518),(21,19,22),LICHEN,11,6)
    for k in (0,1):
        def pt(u,t):
            return 62+(25+18*k)*t+u*(13+10*t),-83-33*t-k*10+3*cos(6*u+t),517-(196-49*k)*t+8*u
        rows=[[pt(j/4,i/12) for j in range(-4,5)] for i in range(13)]
        patch(rows,lambda i,j:BRASS if i==11 else OLIVE if j in (0,4,7) else LICHEN)
        for x,y,z in rows[-1]:
            stripe([(x,y,z),(x+1,y-2,z-10)],1.5,BRASS)


def build():
    bird(633)
    legs()
    jacket()
    tiers()
    sash()
    metres(1.15)
