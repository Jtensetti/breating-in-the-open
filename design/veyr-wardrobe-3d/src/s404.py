"""S404 · Judge of the Customs Court."""
from shadow_interim import *


def collar():
    section('Fluted frame')
    def edge(t,u):
        a=.79+u*(tau-1.58)
        h=120*abs(sin(a))**1.42+48
        d=42+12*t+24*sin(pi*t)-10*t**4
        fold=(3+3*t)*sin(26*pi*u)
        z=727+t*h
        return (d+fold)*sin(a),-(d+3+fold)*cos(a)+13,z
    sheet(edge,8,52,lambda i,j:LILAC if j%4==0 else PEARL if j%4==1 else SILVER)
    section('Stand')
    def pleat(t,u):
        a=.34+u*(tau-.68)
        r=44+23*t+4*sin(44*pi*u)
        return r*sin(a),-r*cos(a),731+48*t-25*cos(a)**6
    sheet(pleat,5,55,lambda i,j:LILAC if j%5==1 else PEARL)
    section('Throat star')
    for j in range(8):
        a=j*tau/8
        petal((0,-57,718),13*sin(a),14*cos(a),2.7,b.iron)


def double_breasted():
    section('Satin lapel')
    def front(t,u):
        x=60*(1-2*u)*(1-.18*t)
        z=555+149*t+22*(.5-u)*t
        return on(TORSO,x,z,5)
    sheet(front,12,16,lambda i,j:INK if j in (0,15) else BLACK)
    section('Fastenings')
    for s,side in SIDES:
        for i in range(6):
            z=492+36*i
            depth=108 if i==0 else 74 if i==1 else -on(TORSO,s*24,z,7)[1]
            orb((s*24,-depth,z),(9,5,9),b.iron,8,4)
            orb((s*24,-depth-3,z),(7,5,7),INK,7,3)
    section('Coat waist')
    shape([(483,101,87),(511,96,82),(532,81,69),(561,68,57),(581,64,55)],BLACK,22,cap=False)


def panels():
    for s,side in SIDES:
        section(side+' square tail')
        def hang(t,u):
            a=.21+.08*t+u*(pi-.29-.12*t)
            q=3*sin(a*8+t)
            x=96+25*t+q
            y=80+34*t+q
            return V((s*x*sin(a),-y*cos(a),511-385*t))
        sheet(hang,12,21,lambda i,j:INK if j in (0,20) else BLACK)
        section(side+' boughs')
        for q in (1,-1):
            twig([(s*(61+19*sin(.58*i)),q*120,132+27*i) for i in range(10)],
                 1.93,SILVER,PEARL,q>0)
            twig([(s*(63+9*i),q*120,179+19*i) for i in range(5)],1.5,SILVER,PEARL,q>0)
        press(side+' boughs',side+' square tail',3.3)
    section('Overlapping front')
    def flap(t,u):
        return 68-110*u*(1-.91*t),-103-27*t+31*(1-u)**1.5,512-200*t
    sheet(flap,9,10,lambda i,j:'393138' if j==0 else BLACK)


def sash():
    # The long edges carry two rows of pearls. The two faces belong to a
    # single folded sheet held above the left arm by the violet.
    def fold(t,u):
        a=(u-.5)*pi
        z=721-17*t-(128+335*t)*cos(a)**1.24
        x=79-(160+53*t)*cos(a)**1.83+29*t*sin(a)**6
        y=(61+57*cos(a)**.75+11*t)*sin(a)+6*sin(28*t+3*u)*sin(a)
        f=max(0,min(1,(704-z)/103))
        w=99+43*max(0,min(1,(598-z)/197))
        d=102+48*max(0,min(1,(566-z)/154))
        r=hypot(x/w,y/d)
        scale=1+f*max(0,1/r-1)
        return V((x*scale,y*scale,z))
    section('Iris sash')
    sheet(fold,12,38,lambda i,j:LILAC if i in (2,6,9) else SILVER)
    for name,t,count in [('Outside pearls',1,81),('Inner pearls',.900,78)]:
        section(name)
        for i in range(count+1):
            p=fold(t,i/count)
            p+=V((p.x,p.y,0)).normalized()*4
            orb(p,6.6 if t==1 else 5.7,PEARL,5,3)
    section('Silk weave')
    for u in (.159,.741):
        for j in range(10):
            t=.23+j*.055
            vv=u+.016*sin(j*.69)
            q=(-1 if j%2 else 1)
            p=fold(t,vv)
            f=V((p.x,p.y,0)).normalized()*4.6
            pts=[p,fold(t+.059,vv+.009*q),fold(t+.085,vv+.035*q),fold(t+.026,vv+.022*q)]
            form.mesh([xyz(p+f) for p in pts],[(0,1,2,3)],PEARL)
    section('Sash bridge')
    def cover(t,u):
        a=(u-.5)*pi
        w=34+14*t
        return 81+31*t+w*cos(a),(61+9*t)*sin(a),717+19*cos(a)-t*(14+146*cos(a)**.74)
    sheet(cover,6,20,SILVER)
    for i in range(29):orb(cover(1,i/28),6.2,PEARL,5,3)
    section('Violet clasp')
    orb((83,-61,710),(29,10,30),b.brass,11,5)
    orb((83,-69,710),(22,7,24),b.iron,10,4)
    orb((83,-74,710),(17,8,21),'8b80ae',8,4)
    for i in range(10):
        a=i*tau/10
        orb((83+24*sin(a),-71,710+24*cos(a)),4.6,PEARL,6,3)


def build():
    start(1)
    collar()
    double_breasted()
    panels()
    sash()
