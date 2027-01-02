"""V316 · The Master Pleater. One fan with matching dark selvedges."""
from math import sin,cos,tau,pi,sqrt
from form import section
import bear_men as b
from bear_tailoring import patch,sleeve,tail,shoot,leaf,flower


def kilt():
    # The green and dark cuts share both edge loops in the rest pose.
    # Preserve their common skin weights when folding the inner ridges.
    for green,n in ((False,52),(True,20)):
        section('Left green fan' if green else 'Dark pleated skirt')
        def fold(i,j):
            t=i/8
            f=j/n
            a=.036+.65*t
            c=1.27-.47*t
            theta=a+f*(c-a) if green else c+f*(a+tau-c)
            ridge=(7-3*t)*(1 if j%2==0 else -1)
            w=186-54*t+ridge
            d=147-45*t+ridge
            return w*sin(theta),-d*cos(theta),127+401*t+5*sin(5*theta)*(1-t)
        rows=[[fold(i,j) for j in range(n+1)] for i in range(9)]
        palette=('a7bc39','436014') if green else ('332422','251a19')
        patch(rows,lambda i,j:palette[j%2],False)


def apron():
    section('Diagonal bird apron')
    cream,red,sage='f3ce9b','a1361f','667030'
    def at(u,v,lift=0):
        x=-106+182*u+21*v
        z=316+145*u*u+(508-316-145*u*u)*v
        w=193-61*(z-127)/401
        d=154-52*(z-127)/401
        return x,-d*sqrt(1-(x/w)**2)-11-lift,z
    rows=[[at(i/16,v) for i in range(17)] for v in (0,.05,.11,.44,.69,.8,.88,1)]
    b.panel(rows,lambda i,j:red if i in (1,5) else cream,3)
    section('Apron fringe')
    for j in range(16):
        x,y,z=at((j+.5)/16,0)
        b.pipe([(x,y,z),(x-2,y-2,z-12),(x-5,y-6,z-36+5*sin(j))],[2.5,4,2],cream,4)
    section('Embroidered birds')
    for s,u,v in ((1,.24,.46),(-1,.54,.48)):
        x,y,z=at(u,v,6)
        b.orb((x,y,z),(17,6,12),red,8,4,(0,-s*.7,0))
        b.orb((x+10*s,y,z+16),8,red,7,4)
        b.pipe([(x-6*s,y,z-4),(x-23*s,y+1,z-19)],[8,1],red,5)
        b.pipe([(x+14*s,y,z+16),(x+24*s,y,z+14)],[4,.3],'985a21',4)
        b.orb((x+11*s,y-7,z+17),2,'1e1413',6,3)
    for j in range(9):
        u=(j+1)/11
        leaf(at(u,.18,4),at(u+.07,.29,5),4,sage)


def build():
    b.scale(2.16,900)
    fur,light='302320','665952'
    navy,blue,cream='202448','333867','f6d69d'
    yellow,sage,red='d79628','8c8a39','c5421d'
    b.portrait(fur,light,'211b1a','bf9d7c','42312b','241617',1.13,1.12,57,-2,beard=26)
    b.legs('2e211d','302623','503329','342622',118,82,'1f1411',skirt=True)
    kilt()
    apron()
    tail(114,493,fur,light)
    section('Embroidered short jacket')
    body=[(500,151,121),(507,151,122),(552,141,115),(600,140,111),(649,143,118),
          (694,150,123),(727,152,115),(757,133,98),(778,93,84)]
    b.shape(body,lambda i,j:blue if i==0 else '17151a' if j in (0,27) else navy,28)
    section('Open collar')
    b.shape([(709,82,85),(778,94,96),(787,92,95),(797,87,91),(795,81,85)],
            lambda i,j:navy if i<2 else yellow,24,warp=lambda i,a,x,y,z:(x,y,z-91*max(0,cos(a))**4),cap=False)
    for z in (528,589,648,707):
        section('Ties '+str(z))
        def tie(x,u,k=6):
            return b.on(body,x,z+u,k-5)
        for s,side in b.SIDES:
            b.orb(tie(33*s,0),(11,8,10),cream,7,4)
            b.pipe([tie(s*x,u,k) for x,u,k in [(36,0,9),(20,-1,12),(0,0,15),(13,5,21),
                (25,1,25),(22,-7,26),(8,-3,19),(5,-24,23),(11,-48,32)]],3.7,cream,5)
        b.orb(tie(0,0,20),7,cream,8,4)
    section('Yoke embroidery')
    flower((0,104,746),21,cream,red,8,True)
    for s,side in b.SIDES:
        shoot(lambda x,z:b.on(body,s*(66+x+.16*z),582+z,9),142,26,sage,red,yellow,7)
        flower(b.on(body,83*s,659,11),19,cream,red)
        shoot(lambda x,z:b.on(body,s*z,698+x+.18*z,4,True),108,24,sage,red,yellow,6,True)
        sleeve(s,side,[(466,40,44,201,-22),(477,40,43,201,-22),(500,43,48,199,-19),
                        (539,49,58,197,-9),(562,51,61,193,-6),(582,50,59,189,-4),(603,48,56,183,-3),
                        (657,45,60,165,1),(711,46,61,151,2),(743,37,48,132,2),(761,19,25,114,2)],
               navy,fur,'c38a46',yellow)
        section(side+'sleeve embroidery')
        def arm(x,z):
            return s*(201+x-.26*z),-73+.06*z,521+z
        shoot(arm,153,25,sage,red,yellow,7)
        flower(arm(-13,82),17,cream,red)
        shoot(lambda x,z:(s*(247-.28*z),x-14,539+z),149,26,sage,red,yellow,7)
        for z in (485,504):
            b.shape([(z-2,45,51,s*201,-20),(z+2,46,52,s*201,-20)],blue,16,cap=False)
        section(side+'yellow gusset')
        b.orb((s*131,-38,627),(17,21,54),yellow,9,5)
