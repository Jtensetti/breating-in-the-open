"""The Theatre Owner. Dark suit, wrapped ochre sash and a double train."""
from horn_snow import *

OCHRE='c29112'
INK='22171c'


def train(s,side):
    section(side+' copper flounces')
    # One wavy support sheet. Scalloped overfalls sit outside its folds.
    def fall(t,u,lift=0):
        a=u*pi*.735-.67
        r=(16+37*t)*sin(2*pi*u+7*t)
        hem=46+86*max(0,u-.55)**1.5
        z=557-(557-hem)*t
        x=35+65*min(1,4*t)+40*t+(24+35*t+r*.35)*cos(a)+lift*cos(a)
        y=36+66*sin(t*pi*.8)+(39+33*t+r*.4)*sin(a)+lift*sin(a)
        return s*x,y,z+6*sin(9*t+2*u)
    sheet(fall,14,14,'91421e')
    section(side+' copper tiers')
    for j in range(5):
        def tier(t,u):
            u0=tau*u
            d=j*.184+.014+t*(.185+.044*sin(u0+.87*j)-.014*j/4)
            x,y,z=fall(d,u,(t**1.5)*(31+13*sin(3*u0+1.79*j)))
            return x,y,z+9*sin(2*u0)*t
        sheet(tier,6,17,lambda i,j:'c46b32' if i==5 else COPPER)
        pipe([tier(1,i/17) for i in range(18)],2.3,'db7a35',4)
    section(side+' silk loop')
    def golden(t,u):
        a=pi*.17+1.8*u
        x=45+42*sin(1.75*t)+19*sin(a)
        y=22+59*sin(1.88*t)+45*cos(a)
        return s*x,y,553-153*t*(.85+.21*sin(a))
    sheet(golden,7,9,lambda i,j:'d8ad20' if j==3 else OCHRE)


def flower():
    section('Brass rose')
    p=V((-55,-46,539))
    n=V((-.56,-.83,0))
    u=V((.83,-.56,0))
    for j in range(12):
        def turn(t,v):
            a=2.4*j+1.88*(v-.5)
            r=(9+1.75*j)*(1-.5*t)
            return p+(sin(a)*u+V((0,0,cos(a))))*r+n*(18-j+9*t+6*sin(pi*v))
        sheet(turn,3,5,lambda i,h:b.brass if i==2 else ROSE)
    orb(p+n*26,(8,7,8),b.brass,9,5)


def build():
    k=3
    portrait(k)
    def shade(i,j):
        n=min(j,31-j)
        return SKIN[k] if i>5 and n<4 else INK
    rows=body(k,shade)
    section('Velvet lapels')
    for s,side in SIDES:
        path=[(2,578),(10,597),(16,618),(22,634),(28,650),(33,665),(38,682),(41,702),(38,712),(32,719),(25,725)]
        pipe([on(rows,s*x,z,3) for x,z in path],3.7,'38222a',6)
    section('Waist wrap')
    for s,side in SIDES:
        shape([(536,80,62),(543,80,61),(559,70,56),(565,69,55)],
              lambda i,j:'ebbc30' if i==2 else OCHRE,30,
              warp=lambda i,a,x,y,z:(x+3*s*sin(a),y+3*s*cos(a),z+s*21*sin(a)),cap=False)
    flower()
    for s,side in SIDES:
        arms(k,s,side,SKIN[k],[1.04,1.05,1.08,1.11,1.12,1.07,1.03,
                            1,1,1.15,1.23,1.19,1.21,1.19,1.12,1])
        leg,shoe=legs(k,s,side,INK,'322121')
        section(side+' boot buttons')
        for z in range(49,219,23):
            w,d,x,y=b.sample(shoe,z)
            orb((x+s*.61*w,y-.88*d,z),4.3,b.brass,6,4)
        train(s,side)
