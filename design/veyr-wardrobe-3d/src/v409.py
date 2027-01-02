"""V409. Master of the Canal Pageant."""
from elf_men import *

BROCADE='b67727'
CITRUS='d59531'
VELVET='6b1227'
RUBY='861937'
GILT='e8b052'


def hat():
    section('Auburn curls')
    orb((0,5,852),(50,56,45),LOCKS[3],16,8)
    for s,side in SIDES:
        for i in range(5):
            pipe([(s*9,-45,864),(s*26,-52,868-i*4),(s*51,-27,848-i*2),(s*46,-2,839-i*3)],
                 [4,9,10,3],LOCKS[3] if i%2 else '713222',6)
    section('Ringlets')
    for j in range(-5,6):
        x=j*9
        pipe([(x*.8,35,862),(x,58,838),(x+8*cos(j*2.7),60,815+4*cos(j)),(x-11*sin(1.9*j),63+4*cos(j),789),
              (x+6*sin(3*j),63,774),(x-7*cos(j),66,761),(x-8,66,778)],
             [8,10,14,13,16,15,4],LOCKS[3] if j%2 else '753020',7)
    section('Yellow cap')
    def edge(i,a,x,y,z):
        r=4*cos(16*a+i*.4)
        return x+r*sin(a),y-r*cos(a),z+10+.29*x+.09*y
    shape([(851,43,53),(862,53,54),(876,75,74,-11),(893,69,67,-11),
           (899,47,45,-8),(904,27,22,-4),(908,11,11)],
          lambda i,j:BROCADE if not i or j%3==0 else LEMON,48,warp=edge)


def coat():
    rows=[(541,64,54),(559,67,55),(604,65,57),(643,77,64),(681,91,66),
          (708,97,62),(721,76,51),(738,43,38)]
    section('Jacket body')
    shape(rows,BROCADE,28)
    section('Crescent collar')
    shape([(714,42,45),(735,45,46),(752,42,43),(758,43,42)],
          lambda i,j:MOON if i==2 else BROCADE,24,
          warp=lambda i,a,x,y,z:(x,y,z-37*max(0,cos(a))**8))
    section('Gold seam')
    for i in range(8):
        z=573+17*i
        orb(on(rows,0,z,5),4,b.brass,6,3)
    for s,side in SIDES:
        section('Gold vines')
        for q in (-1,1):
            for z in (584,643):
                stem(rows,s,37,z,q>0,CREAM)
    press('Gold vines','Jacket body')
    section('Gold cords')
    for j in range(3):
        cord(lambda t:on(rows,-63+t*102,706-43*sin(pi*t)-j*14,7),12,2.4,b.brass)
    orb(on(rows,36,662,9),13,JADE,9,5)
    section('Pleated belt')
    shape([(511,96,78),(518,94,77),(546,74,63),(563,71,58),(570,70,57)],
          lambda i,j:GILT if not i or j%3==0 else BROCADE,36,
          warp=lambda i,a,x,y,z:(x,y,z+22*max(0,cos(a))**11),cap=False)


def mantle():
    section('Mantle mount')
    pipe([(-78,72,718),(-68,47,725),(-77,19,732),(-88,-28,728),(-83,-55,702)],14,VELVET,9)
    bloom((-80,-69,706),21,GILT,n=7)
    section('Mantle')
    def edge(t,u):
        # The folded outer return exposes the lining below the right arm.
        a=u*1.78
        spread=sin(min(1,t*3.1)*pi/2)
        r=61+20*t+15*cos(t*7+u*26)*spread
        x=-70-77*t-79*spread*sin(a)+31*spread*cos(a)-22*sin(a)
        y=69+53*spread+7*sin(t*9+u*23)-(1-cos(a))*r*(.17+.83*spread)
        z=718-t*(480-118*u)+13*t*sin(5*pi*u+3*t)+6*cos(9*u)
        return x,y,z
    sheet(edge,16,26,lambda i,j:VELVET if j<17 else RUBY if (i+j)%3 else '9e3b28')
    section('Mantle braid')
    cord(lambda u:edge(1,u),26,3,GILT)
    cord(lambda t:edge(t,1),16,2.4,GILT)
    section('Mantle lining')
    for j in range(8):
        t=.22+.09*j
        p=V(edge(t,.84))
        p.y-=3
        petal(p,8*(-1)**j,17,5,GILT)
        bloom(p,9,LEMON,n=5)


def build():
    start(3)
    hat()
    sleeves(3,BROCADE)
    coat()
    mantle()
    yoke(CREAM,554)
    rows=[(49,16,20,53),(66,16,20,53),(96,18,23,53),(139,28,30,54),
          (173,32,36,55),(198,30,34,54),(223,22,25,53),(243,21,24,52),
          (256,27,31,51),(268,31,35,51),(279,35,41,52),(295,46,54,54),
          (326,56,65,57),(375,65,79,63),(408,62,81,63),(445,58,77,61),
          (479,53,72,57),(504,49,66,49),(535,37,48,41)]
    for s,side in SIDES:
        section(side+' leg')
        def shade(i,j):
            if i<8:return CREAM
            if i<10:return GOLD
            return CITRUS if (j//3)%2 else CREAM
        def folds(i,a,x,y,z):
            f=5.1*sin(6*a+i*.3) if i>9 else 0
            return x+f*sin(a),y-f*cos(a),z+f*.42
        shape([(z,r,d,x*s) for z,r,d,x in rows],shade,36,warp=folds)
        shoes(3,s,side)
        section(side+' sleeve vines')
        for i in range(4):
            z=502+i*53
            x=s*(149-i*14)
            bloom((x,-62,z),11,CREAM,n=7)
            for q in (-1,1):petal((x,-67,z-22),q*13,14,4,GILT)
        press(side+' sleeve vines',side+' sleeve')
