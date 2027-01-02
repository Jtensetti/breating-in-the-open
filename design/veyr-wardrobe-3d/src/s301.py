"""S301 · The Blue Dyer's Midsummer Night."""
from elf_summer import *


def braid():
    section('Braided hair')
    for j in range(3):
        points=[]
        radius=[]
        for i in range(20):
            t=i/19
            a=i*1.22+j*tau/3
            points.append(((13-8*t)*sin(a),59+29*t+(10-6*t)*cos(a),827-122*t))
            radius.append(16-9*t)
        pipe(points,radius,'442c26' if not j else DARK,6)
    section('Plait knot')
    orb((0,91,702),(12,10,12),GOLD,8,4)
    pipe([(0,90,702),(0,93,668)],4,GOLD)
    orb((0,93,669),10,JADE,8,5)
    section('Silk brush')
    for j in range(4):
        x=j*5-7.5
        pipe([(x*.45,93,664),(x,95,651),(x*1.44,99,622),(x*1.48,101,614+6*sin(j))],
             [2,3,2,.56],OCHRE if j%2 else FLAX)


def stole():
    section('Striped sash')
    rows=[(488,107,99),(492,109,101),(502,108,100),(516,103,95),(529,99,87),
          (540,82,73),(554,71,63),(563,68,61),(578,68,59),(590,67,60),
          (599,67,61),(608,68,61),(618,69,62),(623,71,62)]
    bands=[RED,RED,CREAM,FLAX,RED,OCHRE,FLAX,RED,GOLD,CREAM,RED,RED,ROSE]
    shape(rows,lambda i,j:bands[i],26,warp=lambda i,a,x,y,z:
          (x+sin(7*a+.86*i),y+cos(6*a+.86*i),z+2*sin(3*a+.76*i)))
    section('Rosette')
    def pleat(t,u):
        a=tau*u
        d=6+45*t+4*t*cos(a*9)
        return (58+d*sin(a),-108-15*sin(11*a+.5*t)*t-6*sin(pi*t),517+d*cos(a)*1.13)
    sheet(pleat,5,55,lambda i,j:[RED,ROSE,OCHRE,CREAM,RED][j%5])
    orb((58,-123,517),(14,10,14),OCHRE,10,5)
    orb((58,-130,517),8,RED,8,4)
    section('Sash tails')
    for j,h in enumerate((154,221,262)):
        def strip(t,u):
            return 54+(u-.5)*(45-j*6)+(8+j*16)*t,-97-13*t-4*sin(5*t+j)-6*cos(9*u)-6*(2-j),501-h*t
        sheet(strip,8,7,lambda a,b:[OCHRE,RED,RED,FLAX,CREAM,ROSE,RED][b])
        for i in range(6):
            x,y,z=strip(1,(i+.5)/6)
            pipe([(x,y,z),(x+i*.48,y+3,z-19)],1.9,FLAX if i%2 else OCHRE,4)


def sleeves():
    for s,side in SIDES:
        section(side+' bell')
        def fold(t,u):
            a=u*tau
            q=max(0,(t-.36)/.64)
            x=73+28*sin(min(1,t/.21)*pi/2)+37*t+44*q
            r=20+13*sin(min(1,t/.18)*pi/2)+27*q**1.55+5*q*sin(6*a+t*3)
            z=718-279*t-13*q*q*cos(a*3+1.7)
            y=-34*t*t
            return V((s*(x+r*sin(a)),y-r*1.15*cos(a),z))
        def shades(i,j):
            if i in (4,6,16):return FLAX
            if i in (5,17):return RED if j%3==0 else CREAM
            if i==18:return GOLD
            return NAVY if i<4 else RIVER
        sheet(fold,19,24,shades)
        section(side+' flowers')
        def spray(t,u):
            p=fold(t,u)
            radial=V((s*sin(tau*u),-cos(tau*u),0)).normalized()
            return p+radial*3
        def flower(t,u,n=6):
            p=spray(t,u)
            for i in range(n):
                a=tau*i/n
                def pos(r,q):return xyz(spray(t+.077*r*cos(q),u+.068*r*sin(q)))
                form.mesh([xyz(p),pos(.57,a+.46),pos(1,a),pos(.57,a-.46)],[(0,1,2,3)],CREAM)
            orb(p,5,ROSE,6,3)
        for a in (0,.25,.5):
            flower(.65+.13*sin(9*a),a)
            path=[spray(.41+j*.052,a-.075+.024*sin(j*.64)) for j in range(10)]
            pipe(path,1.4,GOLD,4)
            for j in range(2,9):
                t=.41+j*.052
                u=a-.075+.024*sin(j*.64)
                q=1 if j%2 else -1
                form.mesh([xyz(spray(t,u)),xyz(spray(t-.06,u+.018*q)),xyz(spray(t-.09,u+.054*q)),
                           xyz(spray(t-.04,u+.036*q))],[(0,1,2,3)],GOLD)
    section('Gold braid')
    for s,side in SIDES:
        for i in range(7):
            x=s*(23+i*4)
            z=627+i*13
            petal((x,-74,z),s*(12 if i%2 else 18),9,4,FLAX)
    press('Gold braid','Bodice')


def build():
    start(1)
    braid()
    arms(1)
    bodice(1,NAVY,584)
    legs(1)
    skirt(1)
    stole()
    sleeves()
    slippers(1)
