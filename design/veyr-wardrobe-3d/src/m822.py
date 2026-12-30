"""822 · Herd watchman. Two quilted coat skirts open fore and aft below the sash."""
from math import sin, cos, pi, tau
from form import section
import bear_men as b


def build():
    b.scale(2.139,913)
    fur, light, shadow = '75432c','995a38','412a20'
    navy, dark, red, plum, cream = '30334a','222130','ac3927','702f40','f1c89b'
    gold = 'd7833b'
    b.portrait(fur,light,shadow,'bf875e','62321f','2b1d1b',1.04,1.02,58,1,44,5)
    b.legs('4b3b34','52352b','774732','50352b',137,99,'30221a',skirt=True)
    section('Quilted shoulders and body')
    body = [(456,114,97),(488,110,97),(515,114,105),(540,120,112),(567,126,116),
            (591,136,119),(617,146,117),(640,155,113),(665,158,105),(691,145,93),
            (713,115,77),(727,89,71)]
    def quilt(i,a,x,y,z):
        q = (i+round(36*a/tau))%2*5
        return x+q*sin(a), y-q*cos(a),z
    b.shape(body, navy,36,warp=quilt)
    section('Red loop closures')
    b.pipe([b.on(body,x,z,9) for x,z in [(-84,510),(-78,544),(-67,571),
            (-48,600),(-22,628),(13,645),(53,657)]],6,red,6)
    for x,z in [(-82,523),(-66,574),(-37,619),(23,648)]:
        b.pipe([b.on(body,x+u,z+h,12) for u,h in [(-8,3),(3,2),(22,-7),(32,-4),(35,1),(24,2),(4,1)]],4,red,5)
        b.orb(b.on(body,x+29,z-2,15),(10,6,10),b.brass,8,5)
        b.orb(b.on(body,x-6,z+3,15),(6,4,6),red,8,4)
    section('Split undercoat')
    for sg in (-1,1):
        b.panel([[(x,sg*y,z) for x in (-34,0,34)]
                 for y,z in [(137,150),(125,236),(102,397),(91,458)]],dark,-sg*3)
    for s,side in b.SIDES:
        section(side+'quilted saddle skirt')
        levels = [(134+27*i,188-5.7*i-max(0,i-9)*4,157-4.1*i-max(0,i-9)*2) for i in range(13)]
        gaps = [(.15*(1-i/12)+.01, .16*(1-i/12)+.01) for i in range(13)]
        b.skirt(s,levels,gaps,navy,'321e2d',red,22,True)
        section(side+'stitched moons')
        for sg in (-1,1):
            # Sweep a crescent with a sharper outer horn and a broad belly.
            def silk(x,z):
                w=188-5.7*(z-134)/27
                d=157-4.1*(z-134)/27
                return (s*x,sg*(d*(1-(x/w)**2)**.5+8),z)
            b.pipe([silk(61+26*cos(a),254+27*sin(a))
                    for a in [1.01+.43*i for i in range(11)]],
                   [.6,2,4,6,8,8,7,5,4,2,.6],gold,6)
            b.pipe([silk(x,z) for x,z in [(36,154),(45,175),(69,192),(99,206)]],
                   [2,2,1.7,.3],gold,5)
            for x,z,h in [(46,177,1),(63,188,-1),(81,198,1)]:
                b.pipe([silk(x,z),silk(x+7,z+h*10),silk(x+17,z+h*14)],[1,4,.2],gold,5)
    section('Round saddle tail')
    b.orb((0,124,403),(23,33,28),fur,12,8)
    b.sash([plum,'80364b','632536','873e53'],62,482,125,125,194,39,'733247',116,1)
    section('Rolled fleece collar')
    def roll(i,a,x,y,z):
        # The opening at the throat is lower than the rear edge.
        d = 72*max(0,cos(a))**4
        t = 3*sin(16*a+1.6*i)
        return x+t*sin(a), y-t*cos(a), z-d+t
    b.shape([(707,111,113),(718,135,125),(730,133,122),(752,111,99),
             (766,93,83),(758,79,73),(739,76,71),(709,84,86)],
            cream,40,warp=roll,cap=False)
    for j in range(31):
        a = tau*j/31
        b.orb(roll(2,a,122*sin(a),-111*cos(a),735),(17,16,15+2*sin(a*8)),cream,7,4)
    section('Night cap')
    b.shape([(839,53,64),(844,56,66),(850,54,65),(856,51,61),(872,48,57,0,4),
             (878,47,56,0,8),(889,42,49,0,13),(903,30,38,0,21),(910,18,24,0,28),
             (913,7,12,0,36)],lambda i,j: red if i in (2,4) else navy,20)
    for j in range(10):
        a = tau*j/10
        b.pipe([(52*sin(a+u),-63*cos(a+u)+1,864+v)
                for u,v in [(-.16,0),(0,7),(.16,0),(0,-7)]],1.7,gold,4,True)
    section('Cap cord and tassel')
    b.pipe([(0,23,909),(0,47,906),(0,66,896),(0,82,866)],5,red,6)
    b.orb((0,82,866),(7,8,11),red)
    b.shape([(797,14,12,0,95),(804,15,12,0,94),(836,10,9,0,88),
             (859,5,5,0,82)],lambda i,j: red if j%2 else '882c22',12)
    for s,side in b.SIDES:
        section(side+'watch sleeve')
        sleeve = [(408,39,42,186,-23),(424,43,47,187,-20),(444,44,47,188,-15),
                  (471,46,48,189,-7),(498,49,52,190,-3),(518,50,53,188,0),
                  (542,49,55,183,0),(565,48,55,176,0),(592,49,57,170,1),
                  (624,53,62,157,1),(653,52,60,144,0),(678,48,53,130,0),
                  (696,33,38,116,0),(705,20,20,102,0)]
        def fold(i,a,x,y,z):
            q = (i+round(16*a/tau))%2*4
            return x+q*sin(a),y-q*cos(a),z+8*s*sin(a)
        b.shape([(z,w,d,s*(x+max(0,(575-z)*.08)),y) for z,w,d,x,y in sleeve],
                lambda i,j: cream if i==0 else plum if 4<=i<=9 and abs((j-7.5-s*4))<=2 else navy,16,warp=fold)
        section(side+'cuff straps')
        for z in [445,471]:
            b.shape([(z+dz,49,54,s*198,-12) for dz in (-8,8)],dark,14,cap=False)
            b.orb((s*221,-60,z),(10,5,10),b.brass,8,5,(0,0,s*.48))
        section(side+'paw')
        b.paw(s,200,-23,410,fur,'2b1d1b')
