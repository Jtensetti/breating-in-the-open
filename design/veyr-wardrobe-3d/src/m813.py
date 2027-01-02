"""813 · On the way to the sledging hill."""
from math import sin,cos,tau,pi,sqrt
from form import section
import bear_cubs as c


def build():
    c.b.scale(1.326,894)
    yellow,ochre,edge='e7a524','bb6d17','ffd476'
    leather,hide='53352b','754431'
    web,blue,check='aa3121','30446a','8a98ab'
    brown='653a25'
    c.head(brown,'7c492a','422419','d5a361','613522','d7a564',74,1.04)
    section('Quilted suit')
    coat=[(324,79,71),(354,124,91),(410,139,112),(449,138,116),(478,131,112),
          (494,132,110),(513,128,111),(536,141,118),(563,138,118),(606,141,115),
          (648,151,108),(681,140,96),(703,114,82),(712,76,70)]
    def quilt(i,a,x,y,z):
        q=(sin(8*a+i)+sin(11*a+i*.68))*2
        return x+q*sin(a),y-q*cos(a),z+q
    c.shape(coat,lambda i,k:ochre if i in (4,6) else yellow,28,warp=quilt)
    section('Toggle placket')
    c.band([c.on(coat,10,z,4) for z in (370,410,461,505,545,586,640,675)],17,5,ochre)
    for z in (425,517,602):
        section('Wood toggle '+str(z))
        c.toggle(10,c.on(coat,10,z,20)[1],z,.24,'99552c','5a2916',77)
    for s,side in c.SIDES:
        section(side+'brace')
        c.band([c.on(coat,s*x,z,5) for x,z in [(82,475),(85,511),(87,555),(90,600),(97,640),(108,677)]]+
               [(s*114,-40,689),(s*115,0,696),(s*114,42,688)]+
               [c.on(coat,s*x,z,5,True) for x,z in [(103,676),(78,651),(50,625),(22,603),(5,591)]],37,8,web)
        c.disc(*c.on(coat,s*84,501,11),16)
        section(side+'elbow gusset')
        c.panel([[(s*x,y,z) for x,y in row] for z,row in [
            (522,[(106,-56),(134,-64),(157,-53)]),(556,[(104,-68),(135,-74),(157,-60)]),
            (605,[(111,-68),(132,-70),(146,-56)]),(637,[(117,-59),(129,-61),(139,-53)])]],hide,6)
        c.sleeves(s,side,[(424,41,43,196,-18),(432,45,46,196,-16),(449,49,49,196,-13),
                  (465,49,52,194,-11),(484,58,60,193,-8),(506,61,64,188,-3),
                  (528,56,62,182,-2),(546,54,58,176,2),(567,61,63,169,3),
                  (599,61,67,156,3),(638,61,68,142,0),(669,51,59,126,0),
                  (691,30,44,109,0),(699,15,23,96,0)],yellow,ochre,7,1.1,hide)
        section(side+'cuff')
        c.shape([(z,52,55,s*196,-14) for z in (438,459)],yellow,16,cap=False)
        c.disc(s*211,-68,448,14)
        section(side+'paw')
        c.paw(s,196,-18,428,brown,size=1.02)
        c.leg(s,side,yellow,96,130,.91)
        section(side+'knee reinforcement')
        def pad(j,z,w):
            u=j/6
            return s*(95+w*sin(1.02*u)),-4-86*cos(1.02*u),z+4*u - max(0,z-255)*.08
        rows=[[pad(j,z,w) for j in range(-6,7)] for z,w in
              [(197,54),(202,65),(215,76),(243,80),(267,80),(288,77),(299,68),(303,52)]]
        c.panel(rows,leather,22)
        rim=rows[0]+[r[-1] for r in rows[1:-1]]+rows[-1][::-1]+[r[0] for r in rows[-2:0:-1]]
        c.pipe(rim,2.4,hide,5,True)
        for i in range(0,len(rim)-1,2):
            c.pipe([(x,y-3,z) for x,y,z in rim[i:i+2]],1.2,edge,4)
        c.boot(s,side,97,128,'33415a','36251d','a47346','38415a')
        section(side+'boot loop')
        c.band([(s*98,37,71),(s*99,70,100),(s*102,84,119),(s*107,86,125),
                (s*110,75,129),(s*115,61,121),(s*116,39,104)],20,5,web,out=(0,1,0))
    section('Rear brace')
    c.band([c.on(coat,0,z,3,True) for z in (480,505,550,589)],40,8,web)
    c.panel([[(x,y,z) for x in (-w,0,w)] for z,w,y in
             [(564,22,129),(587,34,130),(605,30,129),(620,5,126)]],hide,-20)
    c.disc(0,119,493,16,True)
    section('Seat reinforcement')
    for s,side in c.SIDES:
        rows=[]
        for z,w,h in [(273,128,87),(280,142,90),(315,145,91),(356,138,98),
                      (386,122,111),(408,96,116),(425,59,121),(429,41,120)]:
            row=[]
            for j in range(11):
                u=j/10
                y=h+1*min(1,(429-z)/45)+6*sin(pi*u)-18*u**4-20*max(0,(331-z)/58)*(1-u)**6
                row.append((s*u*w,y,z-22*(1-u)**2*max(0,(z-395)/34)))
            rows.append(row)
        c.panel(rows,leather,-32)
        c.pipe(rows[0]+[r[-1] for r in rows[1:]]+rows[-1][-2::-1],2.7,hide)
        for i in range(0,10,2):
            c.pipe([(x,y+3,z+5) for x,y,z in rows[0][i:i+2]],1.35,edge,4)
    section('Sled tail')
    c.orb((0,128,449),(26,32,22),brown,14,8)
    section('Knitted scarf')
    c.shape([(690,109,91),(706,118,111),(746,117,112),(758,97,96)],blue,28,cap=False)
    for i in (-1,1):
        def fold(k,a,x,y,z):
            return x,y,z-32*max(0,cos(a))**4+i*12*sin(2*a+.13)
        c.shape([(728+(i*19)+dz,w,d,0,0) for dz,w,d in
                 [(-25,110,110),(-15,129,121),(-2,137,129),(13,134,126),(24,121,114),(28,97,100)]],
                lambda k,j: '455f84' if k in (0,3) else blue,28,warp=fold,cap=False)
    for s,side in c.SIDES:
        section(side+'scarf end')
        rows=[]
        for z,w,y in [(581,33,134),(590,34,134),(616,34,134),(621,34,134),
                      (629,34,134),(633,34,134),(658,33,130),(692,31,116),(713,27,106)]:
            x=(74+(692-z)*.18)
            rows.append([(s*(x+w*u/4),-y+9*(u/4)+4*sin(2*u)-cos(u*pi/4),z+5*u/4) for u in range(-4,5)])
        c.panel(rows,lambda k,j: check if k in (2,4) else blue if j%3 else '3b5277',8)
        for x,y,z in rows[0]:
            c.pipe([(x,y,z+1),(x+s*3,y-1,z-13),(x+s*6,y+1,z-24+3*sin(x))],[3.6,3.8,1.5],blue,5)
