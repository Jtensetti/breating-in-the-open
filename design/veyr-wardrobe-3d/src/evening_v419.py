"""Last Guest. The spiral follows the wearer's right leg through a slit wrap."""
from wing_evening import *


def build():
    code='V419'
    skin='945235'
    rows=halter(code,skin,'e2b87d',CLARET,614,skin,skin,brass())
    liner(CLARET,405)
    curls(('eac583','efc98a','c5894f'),5)
    fasteners(rows,3,CLARET,593,24)
    section('Heart knot')
    ball((0,-61,617),11,CLARET,8,4)
    ball((0,-69,617),7,brass(),7,4)
    for s,side in SIDES:
        section('Heart knot')
        stripe([ellipse(rows,s*a,z,5) for a,z in
                [(0,617),(.42,611),(.74,607),(1.05,597),(1.5,586),(2,585)]],5,CLARET,5)
        section('Gilt leaves')
        for j in range(5):
            leaf((s*(30+5*j),-31-3*j,743-10*j),(s*16,2,-5),MILK,1.3)
        section('Pendant')
        ball((s*47,-5,791),(4,5,9),MILK,6,4)
        stripe([(s*48,-6,810),(s*47,-5,791)],1.9,brass(),4)
        section(side+' cuff')
        for z,r in ((466,4),(475,7),(491,4)):
            stripe([(s*176+17*sin(a),-19+19*cos(a),z) for a in
                    [i*tau/10 for i in range(10)]],r,brass() if z>467 else MILK,4,True)
        section(side+' shoe')
        for y,h in ((-68,25),(-40,38)):
            stripe([(s*(54-y*.15+26*sin(a)),y+4*sin(2*a),h*cos(a)+6)
                    for a in [j*.35 for j in range(-4,5)]],4,brass(),4)
        ring_at(s*54,0,61,23,24,3.8,brass())
    section('Necklace')
    for radius,z in ((35,749),(40,742)):
        stripe([(radius*sin(a),-41*cos(a),z-13*cos(a)) for a in
                [j*tau/14 for j in range(14)]],2.7,brass(),4,True)
    ball((0,-48,718),(6,5,10),MILK,7,5)
    section('Leg spiral')
    # The coiled cord follows the radii of the shin and thigh rings.
    sizes=[(64,21,24,54),(95,22,25,54),(143,28,34,54),(181,33,38,54),
           (212,34,38,54),(243,29,34,54),(259,29,34,54),(274,30,34,54),
           (289,31,37,54),(309,34,40,54),(352,42,49,51),(380,46,54,49),
           (399,48,61,46)]
    path=[]
    for j in range(81):
        t=j/80
        z=70+t*328
        w,d,x=profile(sizes,z)
        a=5.1*t*tau-.37
        path.append((-max(3,x-w*sin(a)),-6*cos((z-274)*.023)-d*cos(a),z))
    stripe(path,2.1,GOLD,4)
    for p in path[::2]:ball(p,4.6,MILK,4,3)
    section('Coral wrap')
    def edge(v,t):
        a=-.68+.54*ease(t*3)+(tau-1.12*ease(t*3))*v
        fold=(6*sin(8*a+11*t)+4*cos(19*a-5*t))*ease(t*5)
        w=81+66*t**.48+fold
        d=69+68*t**.53+fold
        height=533+14*cos(a+.8)
        return w*sin(a),-d*cos(a),height*(1-t)+(59+31*cos(a)-22*sin(3*a)+9*cos(9*a))*t
    ts=(0,.056,.12,.17,.23,.30,.39,.45,.54,.59,.65,.74,.84,.91,.97,.99,1)
    patch([[edge(j/38,t) for j in range(39)] for t in ts],
          lambda i,j:'a83e32' if i in (3,7,12) else 'f69a63' if i==14 or j in (0,37)
                           else 'd25840' if j%5==1 else CORAL)
    for k in (0,1):
        for j in range(6):
            t=.27+j*.117
            leaf(edge(k,t),((1-2*k)*9,-3,-19),GOLD,1.35)
        for j in range(1,4):
            path=[V(edge(k+(1-2*k)*v,j*.075+.049*sin(v*9))) for v in
                  (0,.04,.08,.12,.16,.20,.24,.28,.32)]
            stripe(path,4,'ef8057',5)
    section('Hip clasp')
    petals((-52,-63,522),22,brass(),False,7)
    for j in range(4):ball((-56,-71-j*4,514-10*j),4,MILK,6,3)
    finish(code)
