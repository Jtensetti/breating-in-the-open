"""V413 · The Wine Importer at the Baths. Separate fan, opal pin and ivory pleats."""
from math import sin,cos,tau,pi,sqrt
from horn_men import (b,form,SIDES,SKIN,LINEN,shape,skin,pipe,orb,
                      section,portrait,limbs,hand,body,leg,shoe,patch,leaf)

RED='8a1f18'
FAN='ae3820'
GILT='d89240'
CLOTH='f3d9b2'
OPAL='91d9d6'


def drape(profile):
    section('Ivory folds')
    def at(t,u):
        # The armholes descend sharply. The collar and both fronts sit high.
        a=.57+(tau-1.14)*u
        notch=abs(sin(a))**5
        top=767-211*notch
        base=460-113*max(0,-cos(a-.56))**2-16*sin(3*a)
        z=base+(top-base)*t
        d=12+3*sin(9*tau*u+2.6*t)+6*sin(6*pi*t+3*a)
        d+=max(0,(560-z)/92)*10
        x,y,z=profile(a,z,d)
        lift=max(0,min(1,(564-z)/47))
        x+=lift*((152+4*sin(5*tau*u+4*t))*sin(a)-x)
        y+=lift*(-22-(142+5*sin(6*pi*t+3*a))*cos(a)-y)
        return x,y,z
    grid=[[at(i/12,j/48) for j in range(49)] for i in range(13)]
    patch(grid,lambda i,j:GILT if not i or j in (0,47) else CLOTH)
    section('Ivory edging')
    pipe(grid[-1],3.7,GILT,5)
    section('Long right fall')
    def panel(t,u):
        a=-.42-u*(.84+.13*(1-t))
        edge=178+104*abs(.48-u)+43*u
        z=edge+(748-140*u*u-edge)*t
        depth=24+7*sin(7*pi*u+t*4)+19*max(0,1-t)
        x,y,z=profile(a,z,depth)
        lift=max(0,min(1,(546-z)/49))
        x+=lift*((157+6*sin(6*pi*u+3*t))*sin(a)-x)
        y+=lift*(-23-(149+6*sin(6*pi*u+4*t))*cos(a)-y)
        return x,y-6,z
    rows=[[panel(i/13,j/16) for j in range(17)] for i in range(14)]
    patch(rows,lambda i,j:GILT if j in (0,15) or not i else CLOTH)


def pin(gold):
    section('Shoulder fan')
    def panel(t,u):
        a=pi*u
        pleat=8*t*cos(20*a)
        x=-74-(139+pleat)*t
        y=-(88+pleat)*cos(a)
        z=743-(134-20*cos(a))*t+12*sin(pi*t)+(34+68*t+pleat)*sin(a)
        return x,y,z
    patch([[panel(t/7,j/40) for j in range(41)] for t in range(8)],
          lambda i,j:GILT if i==6 else FAN if j%4 in (0,3) else '8d271a')
    for j in range(10):
        u=(j+.52)/10
        leaf(panel(.65,u),panel(.86,u),5,GILT,(-1,-cos(u*pi),sin(u*pi)))
    section('Sunburst clasp')
    x,y,z=-76,-96,744
    for j in range(18):
        a=tau*j/18
        r=42-8*(j%2)
        leaf((x+15*sin(a),y,z+15*cos(a)),(x+r*sin(a),y,z+r*cos(a)),4.8,gold)
    orb((x,y,z),(25,11,29),gold,15,7)
    orb((x,y-6,z),(19,10,23),OPAL,15,7)
    orb((x-5,y-15,z+7),(6,2,9),'fff2d6',7,4)
    section('Rear gathering')
    orb((x,90,z),(16,7,20),gold,10,5)


def wrap():
    section('Velvet wrap')
    def drape(i,j):
        t=i/9
        a=j*tau/32
        fold=6*sin(8*pi*t+.6*cos(3*a))
        r=143+fold*(.5+.5*t)
        d=125+4*t+fold
        z=337+36*sin(a+.52)+t*(167-26*sin(a+.52))+6*cos(2*a)
        return r*sin(a),-d*cos(a)-22,z
    patch([[drape(i,j) for j in range(32)] for i in range(10)],
          lambda i,j:GILT if i==0 else RED if i%3 else '6f1614',True,True)
    section('Velvet knot')
    orb((93,-134,495),(26,16,24),RED,10,6)
    for j in range(3):
        pipe([(84+j*9,-141,476),(81+j*9,-151,492),(92+j*9,-142,514)],4.4,'682019',6)
    section('Velvet ends')
    for k in range(2):
        def at(t,u):
            frill=7*sin(t*4+u*5)
            return (95+(13-13*t+15*k)*u+27*k*(1-t),
                    -146+19*k+frill,495-(1-t)*(179+91*k+23*u))
        patch([[at(i/8,j/5-1) for j in range(11)] for i in range(9)],
              lambda i,j:GILT if not i or j in (0,9) else RED)


def build():
    portrait(3)
    gold=form.mat('Hammered gold','eaa937',.71,.32)
    rows=[(442,112,89,0,-12),(471,118,101,0,-26),(504,125,113,0,-27),
          (547,131,129,0,-31),(572,129,123,0,-31),(606,122,104,0,-22),
          (644,115,91,0,-15),(672,116,88,0,-8),(700,122,78,0,-5),
          (725,109,66,0,-2),(746,87,56,0,1),(765,63,46,0,4),(780,42,38,0,7)]
    profile=body(3,rows)
    section('Navel and chest hair')
    orb((0,-161,549),(6,3,7),'884023',8,5)
    for s,side in SIDES:
        for i in range(8):
            pipe([profile(s*(.055*t+i*.047),645+8*t+2*i+6*sin(2*t+i),.8)
                  for t in range(5)],[.2,1.3,1.7,1.3,.3],'663822',4)
    wrap()
    drape(profile)
    pin(gold)
    section('Trouser seat')
    shape([(313,62,55),(365,109,70),(424,113,72),(475,108,78)],'e4bd8c',18)
    for s,side in SIDES:
        limbs(3,s,side)
        hand(3,s,side)
        leg(s,side,[(52,24,27,73,0),(68,27,31,73,0),(78,27,32,73,0),
                     (94,51,60,74,1),(114,66,67,75,1),(157,71,81,76,0),
                     (195,73,82,76,-2),(221,71,83,76,-7),(245,66,78,74,-6),
                     (263,66,75,73,-3),(292,59,63,65,-1),(345,56,60,62,0),
                     (381,60,71,62,0),(435,57,65,58,0)],
            lambda i,j:'c59662' if i<2 else CLOTH,1.7)
        shoe(s,side,73,'681f16','39211a',GILT,3)
        section(side+' slipper settings')
        x=s*92
        orb((x,-65,38),(14,19,9),gold,9,4)
        orb((x,-65,43),(9,14,6),OPAL,8,4)
        for k in (-1,1):
            leaf((x,-92,30),(x+k*20,-69,33),4,GILT,(0,-.8,1))
