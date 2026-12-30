"""V423. The Jeweller at the Races."""
from knyt_trade import *

LILAC='bb8dab'
HEATHER='9a6a8b'
GARNET='77345a'
BROCADE='e1c59f'
SILK='fcdfb6'


def stones(x,y,z,r):
    orb((x,y,z),(r,r*.61,r),b.brass,8,4)
    orb((x,y-r*.41,z),r*.63,GARNET,8,4)
    for i in range(7):
        a=tau*i/7
        orb((x+1.12*r*sin(a),y-r*.19,z+1.12*r*cos(a)),r*.3,IVORY,6,3)


def collar():
    section('Split collar')
    for s,side in SIDES:
        section('Split collar')
        def edge(t,u):
            a=.57+u*(2.55-.73*t)
            r=57+79*t*t+11*sin(t*pi)
            return s*r*sin(a),-r*cos(a)*.94,604+t*(86-44*cos(a))
        sheet(edge,6,14,lambda i,j:IVORY if i in (0,5) else LILAC if j<5 else BROCADE)
        cord(lambda t:edge(t,0),6,4,b.brass)
        cord(lambda u:edge(1,u),14,4,b.brass)
        pipe([(s*92,-41,665),(s*107,-17,685),(s*114,-13,704)],4,b.brass,6)
        section(side+' ear drop')
        x=s*114
        pipe([(x,-13,704),(x,-26,684)],2.3,b.brass)
        orb((x,-26,676),(8,8,11),b.brass,8,5)
        orb((x,-31,674),5,WHITE,6,3)
    section('Choker')
    for i in (-2,-1,1,2):
        orb((i*15,-77+i*i*3,628+4*i*i),11,b.brass,7,4)
        orb((i*15,-83+i*i*3,628+4*i*i),7,GARNET,7,4)
    stones(0,-86,628,20)


def hoop():
    section('Lavender bell')
    def edge(t,a):
        r=115+67*sin(t*pi*.52)+3*sin(36*a)
        d=160+55*sin(t*pi*.52)
        y=76-d*cos(a)
        return r*sin(a),y,416-93*t
    skin([[edge(t,tau*i/72) for i in range(72)] for t in (0,.18,.4,.7,1)],
         lambda i,j:LILAC if j%3 else HEATHER,cap=False)
    section('Rigid rim')
    for t in (0,1):
        pipe([edge(t,tau*i/40) for i in range(40)],3.3,GOLD,5,True)
    section('Folded silk')
    for j in (0,1):
        def edge(t,u):
            a=tau*u
            r=66+(70+4*j)*t+4*sin(7*a+j)
            arch=max(0,-cos(a))**4
            z=554-18*j-t*(135*(1-.96*arch)+(22*sin(a)*(-1)**j+9*sin(4*a+j))*(1-arch))
            d=r+35*t-74*arch*t
            return r*sin(a),-d*cos(a)+17*t,z
        sheet(edge,5,30,lambda i,k:IVORY if i in (0,4) else BROCADE if j else SILK)
        cord(lambda u:edge(1,u),30,2.4,HONEY)
    section('Rear lining')
    shape([(402,114,158,0,69),(419,110,152,0,64),(438,99,92,0,36)],
          LILAC,18,cap=False)
    shape([(412,92,58,0,-13),(441,92,58,0,-13),(501,81,58,0,-13)],BROCADE,16,cap=False)
    section('Front sash')
    def edge(t,u):
        bulge=sin(t*pi)
        x=-19-t*85+(u-.5)*(39+59*bulge)
        y=-101-104*sin(t*pi*.66)+19*t
        z=523-297*t+55*t*t*u
        return x,y+(9+5*t)*cos(5*pi*u+6*t),z
    sheet(edge,12,12,lambda i,j:IVORY if j%4 else BROCADE)
    for u in (0,1):
        cord(lambda t:edge(t,u),12,2.6,HONEY)
    section('Sash motif')
    for z in (319,399,457):
        bloom((-90+.27*(z-287),-189,z),18,HONEY,n=5)
    m.press('Sash motif','Front sash')


def platforms(s,side):
    section(side+' platform')
    x=49*s
    shape([(z,r,d,x,-18) for z,r,d in [(0,33,61),(7,34,64),(12,32,63),(57,32,63),(63,35,65),(70,35,65)]],
          lambda i,j:b.brass if i in (0,2,4) else 'ab6e2d',14,.74)
    orb((x,-81,35),12,b.brass,8,4)
    orb((x,-88,35),7,GARNET,8,4)
    # Twin scrolls embossed on both platform faces.
    for q in (-1,1):
        for d in (-1,1):
            pipe([(x+q*32,-20+d*(21+16*cos(a)),34+14*sin(a))
                  for a in [i*.59 for i in range(9)]],2.7,'f2c469',4)
    section(side+' leg jewels')
    for i in range(3):
        orb((s*(66+i*2),-32-i*2,216+17*i),7,b.brass,7,4)
        orb((s*(67+i*2),-38-i*2,216+17*i),4,GARNET,6,3)
    section(side+' shoe clasp')
    pipe([(x+s*25,-14,98),(x,-43,110),(x-s*21,-10,98)],6,b.brass,6)
    orb((x,-46,112),10,b.brass,7,4)
    orb((x,-53,113),6,GARNET,7,4)


def build():
    start(4)
    collar()
    tail(4)
    hoop()
    section('Jacket body')
    shape([(435,87,63),(488,69,68),(519,68,65),(545,78,79),
           (574,95,96),(598,94,93),(630,79,73),(649,60,55)],BROCADE,20)
    section('Shoulder wrap')
    for j in range(2):
        def edge(t,a):
            r=103+24*t+9*sin(pi*t)
            return r*sin(a),-(r-4)*cos(a),646-32*t+(41 if j else -41)*sin(a)-55*cos(a)-13*j
        skin([[edge(t,tau*i/32) for i in range(32)] for t in (0,.24,.64,1)],
             lambda i,j:SILK if i!=1 else IVORY,cap=False)
        pipe([edge(1,tau*i/32) for i in range(32)],3.2,HONEY,4,True)
    section('Belt')
    shape([(498,83,82),(505,85,83),(523,84,86),(532,83,82)],lambda i,j:b.brass if i!=1 else BROWN,18)
    stones(-12,-120,510,24)
    for s,side in SIDES:
        legs(4,s,side)
        platforms(s,side)
        section(side+' sleeve')
        shape([(437,17,19,s*159,-14),(469,21,24,177*s,-11),(493,25,30,157*s,-7),
               (522,29,33,134*s),(544,35,38,121*s),(586,42,45,103*s),
               (623,31,34,92*s),(638,16,19,83*s)],SILK,14)
        section(side+' cuff')
        shape([(433,24,28,197*s,-18),(440,24,29,194*s,-17),
               (466,27,32,177*s,-13),(473,28,33,173*s,-11)],
              lambda i,j:b.brass if i!=1 else 'a97032',12)
        orb((s*184,-46,454),9,b.brass,7,4)
        orb((s*184,-51,455),6,GARNET,7,4)
        hand(4,s,side)
