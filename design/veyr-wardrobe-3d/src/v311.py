"""V311. Hearthbound holiday dress after the hop harvest, in portrait units."""
from elf_men import *
from orchard_flight import wings

SILVER='d9c9b5'
HAZE='9d8772'
PINE='263d32'
RUSSET='963321'
MARIGOLD='dc8e27'
MILLET='f9d99b'
PATCH='d5ae79'


def face():
    start(3)
    section('Brushed silver')
    orb((0,6,857),(47,53,43),HAZE,18,9)
    orb((0,43,830),(44,32,55),SILVER,16,8)
    for s,side in SIDES:
        del form._parts[side+' long ear']
        del form._parts[side+' ear rim']
        section(side+' ear')
        orb((s*42,-5,817),(9,9,16),SKIN[3])
        orb((s*47,-11,819),(4,4,9),'964c32')
        section('Brushed silver')
        for i in range(9):
            x=s*(4+i*4.8)
            pipe([(x,-45+i*2,866-i*2.7),(x+s*8,-29,887-i*4),
                  (x+s*12,6,898-i*5),(s*44,33,867-i*3),(s*22,57,839)],
                 [4,8,7.5,8,5],SILVER if i%3 else HAZE,8)
        for i in range(5):
            pipe([(s*20,60,834),(s*(27+i*2),52,815),(s*(37+i*3),47,800),
                  (s*(35+4*i),44,779),(s*31,38,765+i*3),(s*24,34,769+i*3)],
                 [8,12,11,10,5,1],SILVER if i%2 else HAZE,7)
        colors=form._parts[side+' moustache'][2]
        colors[:]=[SILVER]*len(colors)
        section(side+' feelers')
        for j in range(2):
            def arc(t):
                return s*(30+64*t-9*j*t),-20-17*t,858+130*t*(1-t)-j*t*17
            cord(arc,16,1.35-j*.3,HAZE)
            orb(arc(1),(1.6,1.4,3.8),b.brass,7,5)
    section('Hop clasp')
    shape([(812,32,13,0,66),(818,36,14,0,66),(838,36,14,0,66),(843,32,13,0,66)],WALNUT)
    for x in (-19,0,19):bloom((x,78,827),10,FLAX,True,6)


def tie():
    section('Saffron shirt')
    def edge(t,u):
        a=(.027+.21*t*t)+(tau-.054-.42*t*t)*u
        low=601+92*max(0,cos(a))**4-39*cos(a)
        z=low+t*(742-low)
        w,d=b.sample(TORSO,z)
        extra=6+3*sin(7*a+4*t)
        return (w+extra)*sin(a),-(d+extra+5*max(0,cos(a)))*cos(a),z
    sheet(edge,16,52,MARIGOLD)
    for u in (0,1):
        cord(lambda t:edge(t,u),16,2.4,FLAX)
    cord(lambda u:edge(0,u),52,2.5,GOLD)
    section('Plaited knot')
    orb((0,-76,654),(13,14,15),LEMON)
    for s,side in SIDES:
        section('Plaited knot')
        pipe([(0,-87,644),(s*9,-88,656),(s*6,-80,668)],4,GOLD)
        def end(t,u):
            return s*(6+t*23+sin(pi*t)*5+(u-.5)*17),-79+14*t+3*sin(u*7),653-t*(69+s*7+u*12)
        sheet(end,9,6,lambda i,j:MARIGOLD if j in (0,5) else FLAX)
        section(side+' frog knots')
        for z in [574,599]:
            pipe([on(TORSO,s*x,z,3) for x in (42,49,56,60)],3,WINE)
            orb(on(TORSO,s*48,z,4),5,b.brass)


def bell(s,side):
    section(side+' arm')
    shape([(445,15,16,s*158,-35),(477,16,18,s*155,-30),(518,20,22,s*148,-20),
           (590,20,22,s*131,-7),(658,22,25,s*104,0),(703,18,23,s*90,0)],SKIN[3])
    section(side+' hop bell')
    shape([(714,28,39,s*86,0),(722,25,32,s*84,0),(725,13,16,s*79,0)],PINE,20)
    def edge(t,a):
        r=28+24*t+5*t*sin(6*a+t*3)
        return s*(86+93*t+r*sin(a)), -18*t-(r+11)*cos(a),718-265*t+41*t*cos(a)-11*t*sin(a)
    skin([[edge(t/24,j*tau/40) for j in range(40)] for t in range(25)],
         lambda i,j:PATCH if i in (0,23) else PINE,cap=False)
    for t in (0,.94,1):
        cord(lambda u:edge(t,tau*u),40,2,GOLD)
    section(side+' hop embroidery')
    for bias in (0,pi):
        def at(t,u):
            q=bias+u+.14*sin(16*t)
            return V(edge(t,q))+V((s*2*sin(q),-2*cos(q),0))
        cord(lambda u:at(.08+.81*u,0),30,2,FLAX)
        for i in range(7):
            t=.11+.103*i
            d=(-1)**i
            pipe([at(t+.01*j,d*.15*j) for j in range(5)],[1,4,5,3,.6],PATCH,6)
            if i%2:
                for j in range(7):
                    a=tau*j/7
                    pipe([at(t+.05*f*sin(a),.31*f*cos(a)) for f in (0,.33,.74,1)],
                         [1,3.9,4.2,.6],MILLET if i==3 else 'c44e31',6)
                orb(at(t,0),4,GOLD,8,4)


def gaiters(s,side):
    section(side+' russet breeches')
    rows=[(201,26,29,53),(226,26,32,53),(239,34,36,53),(253,37,43,52),
          (261,34,39,52),(287,33,40,52),(332,38,47,50),(396,41,58,47),
          (435,40,61,44),(483,36,55,40),(510,32,43,36)]
    shape([(z,r,d,x*s) for z,r,d,x in rows],RUSSET,28,
          warp=lambda i,a,x,y,z:(x+2*sin(7*a+i),y+3*cos(6*a),z+sin(5*a+i)*4))
    for i in range(15):
        z=245+i*10
        x=68*s
        pipe([on([(a,c,d,s*f) for a,c,d,f in rows],x,k,2) for k in (z,z+5)],1.2,PATCH)
    section(side+' calf bindings')
    r=[(50,20,23),(74,20,22),(111,22,25),(151,28,32),(179,30,35),(199,31,34),(209,28,32)]
    shape([(z,w,d,s*53,1) for z,w,d in r],PATCH,18)
    for d in (-1,1):
        def wrap(t,u):
            z=59+t*138+u*12
            w,h=b.sample(r,z)
            a=t*tau*d*3.1
            return s*(53+(w+2+d)*sin(a)),1-(h+2+d)*cos(a),z
        sheet(wrap,85,2,MILLET if d==1 else 'c49360')
    section(side+' field shoe')
    shape([(z,w,h,s*53,y) for z,w,h,y in [(0,28,63,-29),(7,30,66,-29),(13,29,66,-29),
        (24,27,59,-25),(39,25,42,-14),(51,22,30,-3),(64,22,27,0)]],
        lambda i,j:WALNUT if i==0 else '84462b',20)
    pipe([(s*(53+x),-59,32-.022*x*x) for x in range(-24,25,4)],3,'a96339')


def apron():
    section('Braided sash')
    shape([(494,83,70),(511,84,69),(523,79,67),(551,70,56),(559,69,55)],PINE,32)
    for d in (-1,1):
        cord(lambda t:(81*sin(t*tau),-67*cos(t*tau),525+17*sin(4*t*tau+d*1.1)),90,4,FLAX)
    for j in range(8):
        section('Hop panels')
        def panel(t,u):
            a=j*pi/4+(u-.5)*(.91-.78*t**5)
            r=79+37*sin(1.7*t)+5*sin(pi*u)+4*(j%2)
            return r*sin(a),-(r*.81+5)*cos(a),510-t*(176-85*abs(sin(j*pi/4))+11*cos(pi*(u-.5)))
        sheet(panel,14,10,lambda i,k:GOLD if k in (0,9) else MILLET if j%2==0 else PATCH)
        for d in (0,1):cord(lambda t:panel(t,d),15,1.8,WALNUT)
        section('Hop sprays')
        cord(lambda t:panel(.05+.76*t,.5),16,2,PINE)
        for k in range(6):
            t=.22+k*.089
            for d in (-1,1):
                pipe([panel(t-.02*i,.5+d*i*.057) for i in range(5)],[1,3,4,3,.5],RUSSET if k<3 else MOSS)
    section('Right purse tie')
    pipe([(-57,-56,517),(-76,-78,468),(-89,-81,407),(-91,-77,363)],4,WINE,7)
    section('Right drawstring purse')
    shape([(295,10,11,-91,-73),(300,21,19,-91,-73),(319,25,22,-91,-75),
           (349,15,14,-91,-76),(357,10,12,-91,-76),(369,16,16,-91,-76)],RED,24)
    bloom((-91,-97,317),11,GOLD,n=6)
    for s,side in SIDES:pipe([(-91,-90,359),(-91+19*s,-98,370),(-91+24*s,-95,358),(-91,-90,359)],2.5,FLAX)


def build():
    face()
    sleeves(3,GREEN)
    section('Bare midriff')
    shape(TORSO,SKIN[3],32)
    for s,side in SIDES:
        del form._parts[side+' sleeve']
        bell(s,side)
        gaiters(s,side)
    yoke(RUSSET,532)
    tie()
    apron()
    wings('V311',35*b.unit,58*b.unit,691*b.unit,b.unit)
