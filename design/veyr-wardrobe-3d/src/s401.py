"""S401 · The Pearl Merchant's Summer Ball."""
from elf_summer import *


def bun():
    section('Nape knot')
    orb((0,66,817),(31,26,34),DARK,10,6)
    for i in range(6):
        a=i*tau/6
        pipe([(29*sin(a),62,818+30*cos(a)),(24*sin(a+.7),78,818+24*cos(a+.7)),
              (13*sin(a+1.6),86,818+13*cos(a+1.6)),(3*sin(a),89,818+4*cos(a))],
             [8,11,8,2],DARK if i%2 else '432c23',5)
    section('Bun pins')
    for s,side in SIDES:
        pipe([(0,67,811),(s*58,68,841)],[2.5,4],MILK,6)


def jewels():
    section('Gold chain')
    pts=[on(TORSO,2*sin(i),733-i*12,4,True) for i in range(15)]
    pipe(pts,1.7,b.brass,5)
    for i,p in enumerate(pts[:-1]):
        petal(p,(-11 if i%2 else 11),14,3,b.brass,True)
    press('Gold chain','Bodice')
    section('Moon clasp')
    orb((72,-56,713),(24,9,25),b.brass,11,5)
    orb((72,-63,713),(17,8,18),'135667',11,5)
    for j in range(11):
        a=tau*j/11
        orb((72+21*sin(a),-63,713+22*cos(a)),4.3,MILK,6,3)


def mantle():
    # One continuous hanging sheet passes around the wearer's right hip.
    # Its ends return to either side of the jewelled left shoulder.
    def fold(t,u):
        a=(u-.5)*pi
        z=721-26*t-(185+247*t)*cos(a)**1.17
        x=72-(158+32*t)*cos(a)**1.77+48*t*sin(a)**6
        d=53+56*(cos(a)**.74)+17*t
        y=d*sin(a)+7*sin(23*t+u*5)*sin(a)
        # Ease the mantle over the skirt's widest fold without burying
        # the pearl fringe inside the dark silk.
        f=max(0,min(1,(627-z)/104))
        width=106+19*max(0,min(1,(534-z)/131))
        depth=105+31*max(0,min(1,(534-z)/112))
        r=hypot(x/width,y/depth)
        scale=1+f*max(0,1/r-1)
        return V((x*scale,y*scale,z))
    section('Jewel mantle')
    sheet(fold,12,39,lambda i,j:'b8b7a5' if i in (1,5,9) else PALE)
    section('Mantle pearls')
    for t,count in ((0,55),(1,86)):
        for i in range(count+1):
            p=fold(t,i/count)
            p.z+=(2 if not t else -2)
            orb(p,6.1 if t else 5.2,MILK,5,3)
    section('Mantle vines')
    for u in (.21,.72):
        for i in range(11):
            a=u+i*.011
            t=.36+.041*i
            p=fold(t,a)
            h=V((0,3 if u>.5 else -3,0))
            verts=[p,fold(t+.028,a+.021),fold(t+.08,a+.036),fold(t+.05,a+.011)]
            form.mesh([xyz(p+h) for p in verts],[(0,1,2,3)],FLAX)
    section('Shoulder fall')
    def cover(t,u):
        a=(u-.5)*pi
        return (76+27*t+(39+15*t)*cos(a), (52+8*t)*sin(a),716+11*cos(a)-t*(14+133*cos(a)**.8))
    sheet(cover,6,18,PALE)
    for i in range(25):orb(cover(1,i/24),5.7,MILK,5,3)


def strand():
    section('Gathered belt')
    shape([(496,96,88),(502,98,90),(517,97,91),(528,96,89),(541,89,82),
           (552,75,68),(566,63,54)],lambda i,j: '2b5157' if i in (0,3) else TEAL,20,
           warp=lambda i,a,x,y,z:(x,y,z+6*sin(3*a+.58*i)))
    pipe([(76,-45,535),(83,-74,535),(84,-95,529)],3,b.brass,5)
    section('Long pearls')
    def point(t):
        return V((84+42*t+13*sin(3*t),-95-24*sin(pi*t)+8*t,529-464*t))
    for j in range(35):
        p=point(j/34)
        orb(p,5.9 if j%5 else 7.1,MILK,6,3)
    section('String')
    cord(point,27,1.8,b.brass)


def build():
    start(2)
    arms(2)
    legs(2)
    bodice(2,TEAL,548,True)
    drop=skirt(2)
    section('Slit piping')
    for u in (0,1):
        pipe([drop(i/16,u) for i in range(17)],2.2,GOLD,4)
    slippers(2)
    bun()
    mantle()
    strand()
    jewels()
