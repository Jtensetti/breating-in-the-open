"""The Ice Race. Fleece, embroidered crown and a continuous red knee line."""
from horn_snow import *


def cap():
    section('Ice cap')
    rings=[(835,51,60,0,9),(858,54,60,0,9),(884,47,51,0,10),
           (899,35,39,0,18),(928,23,26,0,38),(959,12,16,0,55),(981,4,5,0,71)]
    shape(rings,NAVY,22)
    section('Cap vine')
    for back in (False,True):
        vine(lambda x,z:on(rings,x*(1-.01*z),889+z,2,back),21,71,CREAM,CREAM)
    skin([[((57-10*t)*sin(a),6+4*t-(65-14*t)*cos(a),835+32*cos(a)-22*sin(a)**2+t*(49-32*cos(a)+22*sin(a)**2))
           for a in [tau*i/30 for i in range(30)]] for t in (0,.5,1)],
         NAVY,cap=False)
    section('Rolled fleece')
    def edge(a):
        return 58*sin(a),6-67*cos(a),835+32*cos(a)-22*sin(a)**2
    pts=[edge(tau*i/30) for i in range(30)]
    pipe(pts,14,CREAM,9,True)
    for i,(x,y,z) in enumerate(pts):
        orb((x,y,z+6*sin(2*i)),(15,14,16),CREAM,6,4)


def tails(s,side):
    section(side+' jacket tail')
    def at(t,u,lift=0):
        a=u*pi
        w=66+31*sin(1.38*t)+14*t+17*(1-exp(-t*9))
        d=53+33*sin(1.65*t)+2*(1-exp(-t*7))
        h=557-t*(47+163*sin(pi*u)**1.85+10*cos(pi*u))
        return s*(w+lift)*sin(a),-(d+lift)*cos(a),h
    sheet(at,10,16,lambda i,j:GOLD if i==9 else BLUE)
    pipe([at(1,i/16) for i in range(17)],2.3,CREAM,4)
    for i in (.18,.82):
        vine(lambda x,z:at(.96-.009*z,i+.0028*x,3),17,63,CREAM,CREAM)


def build():
    k=1
    portrait(k)
    cap()
    rows=body(k,lambda i,j:'a28a7f' if i<3 else BLUE)
    section('Cream collar')
    shape([(712,42,37),(724,39,36),(749,35,32),(752,35,32)],
          lambda i,j:CREAM if i==2 else BLUE,18,warp=lambda i,a,x,y,z:
          (x,y,z-15*max(0,cos(a))**4))
    section('Sloping clasp')
    path=[(-8,544),(4,565),(19,588),(32,612),(43,637),(48,657),(42,677),(10,699),(-28,719)]
    for j,dye in ((0,NAVY),(3,CREAM)):
        pipe([on(rows,x+j,z,2) for x,z in path],2.7 if not j else 1.65,dye)
    silver=form.mat('Ice silver','ccc0a7',.56,.36)
    for x,z in path[1:-1]:
        p=on(rows,x-5,z,4)
        orb(p,(6,6,6.3),silver,7,4)
    section('Pale branches')
    vine(lambda x,z:on(rows,29+x-.78*z,615+z,3),24,71,CREAM,CREAM)
    for s,side in SIDES:
        vine(lambda x,z:on(rows,s*(3+x+.35*z),563+z,3,True),19,119,CREAM,CREAM)
        tails(s,side)
        arm=arms(k,s,side,lambda i,j:CREAM if i==0 else BLUE,[1.13,1.08,1.06,1.08,1.18,1.1,
                   1.05,1.22,1.08,1.12,1,1.02,1.06,1.1,1,1])
        section(side+' cuff stem')
        for z0,h in ((477,79),(603,68)):
            def get(x,z):
                w,d,c,_=b.sample(arm,z+z0)
                return on(arm,c+s*(.41*w+x),z+z0,2.4)
            vine(get,14,h,CREAM,CREAM)
        leg,shoe=legs(k,s,side,'a18c7b',NAVY)
        section(side+' racing cord')
        # The lower point is at the top of the red binding on the boot.
        line=[(s*97,5,206),(s*97,5,210)]
        line.extend((x+s*(w+2.6),y,z) for z,w,d,x,y in leg if 229<=z<=437)
        pipe(line,3.8,RED,7)
        section(side+' boot thistle')
        def get(x,z):
            w,d,c,_=b.sample(shoe,z+68)
            return on(shoe,c+s*(.34*w+x),z+68,3)
        vine(get,17,84,CREAM,CREAM)
