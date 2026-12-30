"""832 · The coppersmith. Paired hides with fixed side closures and laced cuffs."""
from math import sin, cos, pi, tau
from form import section
import bear_men as b


def build():
    b.scale(2.121,900)
    fur,shade,light = '322b2d','1f1a1b','493834'
    brick,rust,gold = '95351d','702218','e6a739'
    leather,edge,copper = '533a2e','92613d','b57447'
    b.portrait(fur,light,shade,'a96732','342629','291f22',1.02,1.08,52,-3,beard=13)
    b.legs('756048','4d3225','875031','604131',127,97,'392719',guard=True)
    section('Forge jacket')
    jacket = [(508,110,93),(540,114,104),(558,131,110),(574,126,107),
              (620,133,114),(657,139,112),(705,146,101),(737,132,90),
              (750,111,92),(768,93,91),(789,88,89)]
    def notch(i,a,x,y,z):
        return x,y-(3 if i==8 else 0),z-max(0,cos(a))**5*max(0,z-714)
    b.shape(jacket,lambda i,j: rust if i in (0,8) else brick,28,warp=notch)
    section('Linen insert')
    b.panel([[(x,y,z) for x in (-w,0,w)] for z,w,y in [(543,5,-112),(602,5,-116),
             (651,6,-115),(704,8,-105),(732,27,-92),(767,53,-70)]],'dabc87',5)
    section('Three breast buckles')
    for z in [594,645,695]:
        b.band([b.on(jacket,x,z,7) for x in (-39,-24,0,24,39)],16,7,leather)
        b.buckle(b.on(jacket,0,z,15),26,18,3)
        for s in (-1,1):
            b.orb(b.on(jacket,s*32,z,11),(3,2,3),b.brass,6,4)
    section('Gilt branches and rear yoke')
    def sprig(points,rear):
        def at(x,z):
            return b.on(jacket,x,z,4,rear)
        b.pipe([at(x,z) for x,z in points],1.65,gold,5)
        for j,((x,z),(u,h)) in enumerate(zip(points,points[1:])):
            dx,dz=u-x,h-z
            for s in (-1,1):
                leaf = [(x,z),(x+.46*dx+s*dz*.33,z+.46*dz-s*dx*.33),
                        (x+.72*dx+s*dz*.45,z+.82*dz-s*dx*.45)]
                b.pipe([at(*p) for p in leaf],[.6,3.8,.4],gold,5)
    for s in (-1,1):
        sprig([(s*x,z) for x,z in [(43,557),(49,583),(48,612),(47,641),
                                     (51,669),(60,698),(72,717),(91,737)]],False)
        sprig([(s*x,z) for x,z in [(1,712),(22,723),(42,730),(65,733),(91,738)]],True)
    b.pipe([b.on(jacket,x,z,4,True) for x,z in [(-114,717),(-84,705),(-55,718),
            (-31,711),(0,703),(31,711),(55,718),(84,705),(114,717)]],2,gold)
    section('Hammer apron')
    # The centre hide is longer than the side returns. A curved panel leaves
    # clearance at the knee while the sleeves pass outside both upper edges.
    apron = [(264,120,128),(270,125,129),(327,129,129),(439,118,123),(513,100,109)]
    front = [[(w*sin(j*.158),-d*cos(j*.158),z+(j/8)**2*4) for j in range(-8,9)]
             for z,w,d in apron]
    b.panel(front,leather,6)
    b.pipe(front[0],2.2,edge)
    for s,side in b.SIDES:
        edge_index = 0 if s<0 else -1
        b.pipe([r[edge_index] for r in front],2.2,edge)
        b.orb(front[1][8+s*7],4,b.brass,7,5)
        section(side+'apron return')
        # A broad cut-out leaves the brush exposed all the way to its root.
        levels = [(326,161,116),(331,161,115),(379,154,107),(449,144,106),(511,113,99)]
        b.skirt(s,levels,[(.79,.35),(.79,.34),(.82,.31),(.84,.24),(.89,.18)],
                leather,'483329',edge)
        section(side+'apron closure')
        b.band([(s*143,51,433),(s*151,0,433),(s*138,-51,433),(s*117,-72,433),
                (s*88,-93,433)],17,5,'855132',out=(s,-.5,0))
        b.buckle((s*112,-84,433),28,20,3,s*.85)
    section('Soot black tail')
    b.orb((0,100,461),(28,35,35),fur,12,8)
    b.sash(['b16c34','e5aa4a','9f3921','c48633','775845','dab056'],73,526,120,120,190,34,'cc9140',111,.64)
    for s,side in b.SIDES:
        section(side+'forge sleeve')
        sleeve = [(453,36,40,187,-26),(460,36,40,187,-24),(489,36,40,189,-20),
                  (516,38,44,190,-16),(529,46,49,190,-12),(537,55,57,191,-10),
                  (552,54,55,189,-7),(577,46,52,185,0),(598,51,56,180,4),
                  (621,49,58,172,3),(652,48,57,158,0),(691,51,59,142,0),
                  (724,45,48,119,1),(742,29,30,101,0)]
        def fold(i,a,x,y,z):
            q = sin(6*a+i)*[0,0,1,1,1,3,3,4,3,3,2,0,0,0][i]
            return x+q*sin(a),y-q*cos(a),z+q+3*s*sin(a)
        b.shape([(z,w,d,s*(x+max(0,(560-z)*.12)),y) for z,w,d,x,y in sleeve],
                lambda i,j: rust if i in (0,3) else '95682e' if 6<=i<=10 and abs(j-7.5-s*4)<=2 else brick,16,warp=fold)
        section(side+'lacing')
        for side2 in (-1,1):
            cord=[]
            for j in range(6):
                x = 201-j*1.1+side2*(-1)**j*12
                z = 462+12*j
                cord.append((s*x,-64,z))
                b.orb((s*x,-63,z),(3,3,3),b.brass,6,4)
            b.pipe(cord,1.6,gold)
        section(side+'paw')
        b.paw(s,201,-26,451,fur,'1f191a',1.03)
