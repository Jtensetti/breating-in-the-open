"""First Voice of the Opera. Right shoulder pin and rust silk. Left wing sweeps."""
from bird_women import *

PIN=V((-68,-53,688))
CLOTH='Right copper silk'
SUN='Right sunburst pin'
SKIRT='Sea blue train'
DARK='10293c'
SKY='235379'
PEARL='f6e8df'
SEAM='ddad5b'


def jewel(p,r):
    x,y,z=p
    orb((x,y,z),(r,r*.68,r*1.25),b.brass,10,5)
    orb((x,y-.46*r,z),(.78*r,r*.59,r),RUBY,9,5)
    orb((x-.19*r,y-r,z+.32*r),r*.16,IVORY,6,3)


def hem(t,q,r=0):
    a=tau*q
    flare=max(0,(t-.49)/.51)
    z=552-(485-163*max(0,cos(a))**4+4*sin(11*a))*t
    w=67+14*sin(pi*min(1,t*3))+6*t+83*flare*flare
    d=65+12*sin(pi*min(1,t*3))+16*t+89*flare**2
    fold=4*sin(12*a+9*t)*(1+flare)
    return V(((w+fold+r)*sin(a),4-(d+fold+r)*cos(a)+23*flare,z))


def silk(t,u):
    # Every fold runs all the way to the same clasp.
    q=t**.61
    end=V((-88-31*u+8*cos(15*u),-97+12*sin(13*u+.37*t),420-208*u+21*sin(11*u)))
    bend=V((-19+42*(u-.5),-19,9*sin(2*pi*u)))*sin(pi*t)
    return PIN.lerp(end,t)+bend+V((-18*u,-18,max(0,14*u)))*(q-t)


def build():
    k=3
    rows=start(k)
    section('White wind crest')
    for s,side in SIDES:
        for i in range(12):
            a=i/11
            base=(s*(4+24*a),-34+29*a,865-16*a)
            end=(s*(37+53*a),113+41*sin(5*a),887-114*a+21*sin(a*22))
            feather(base,end,12,PEARL if i%2 else IVORY,'c8b7b1',(.5*s,-.62*a,a+.34),
                    (s*17,9,28*cos(6*a)))
            if i%3==0:
                pipe([base,(s*(28+27*a),25,891-45*a),(s*(47+29*a),88,867-56*a),end],
                     [6,8,7,.6],IVORY,6)
        section(side+' long drops')
        for j in (0,1):
            path=[(s*33,3+j*13,843),(s*41,8+j*17,824),(s*43,5+j*18,782-18*j)]
            pipe(path,2,b.brass,5)
            for i in range(3):orb((s*43,5+j*18,789+11*i-15*j),3.7,b.brass,6,3)
            jewel((s*43,5+j*18,776-18*j),5.2)
        section(side+' anklet')
        shape([(64,12,14,s*38,4),(70,13,16,s*38,4),(83,14,17,s*38,4),(85,12,15,s*38,4)],
              b.brass,12,cap=False)
        jewel((s*38,-12,75),8)
        jewel((s*52,5,75),6)
        section('White wind crest')
    section('Golden bodice scrolls')
    for back in (False,True):
        for s in (-1,1):
            def mark(h,x):
                return spot(rows,s*(pi-x if back else x),h,3.8)
            stroke([mark(h,.008) for h in range(541,691,9)],1.9,SEAM)
            for j in range(4):
                z=546+j*24
                stroke([mark(z+q,a) for a,q in ((.01,0),(.09,16),(.3,37),(.52,43),(.55,34),(.45,29))],
                       [1.4,1.8,2,2,2,.8],SEAM)
                stroke([mark(z+h,a) for a,h in ((.21,21),(.39,28),(.48,24))],[1,4,.34],GOLD)
            for z in (546,688):
                cord(lambda q:mark(z-10*cos(pi*q),1.57*q),11,2.1,SEAM)
    section(SKIRT)
    sheet(hem,18,40,lambda i,j:GOLD if i==17 or j in (0,39) else
          DARK if j%5==1 else SKY if (j+i//2)%7==0 else OCEAN)
    section('Spiral train trim')
    for s in (-1,1):
        for j in range(3):
            def point(t,u):
                a=(.027+j*.126+.084*sin(pi*t)+.18*t+u)
                return hem(t,s*a,7)
            stroke([point(i/22,0) for i in range(23)],1.95,SEAM,(s*.65,-1,0))
            for i in range(6):
                t=.124+.132*i
                dir=(-1)**i
                stroke([point(t,0),point(t-.04,dir*.018),point(t-.07,dir*.036)],[.6,6,.45],
                       GOLD,(s*.75,-1,0))
    section(CLOTH)
    sheet(lambda t,q:silk(.011+.989*t,q),22,16,
          lambda i,j:SEAM if i==21 or j in (0,15) else 'c86237' if j%4==0 else RUST)
    for j in range(7):
        a=.03+.94*j/6
        p=silk(1,a)
        pipe([p,p+V((0,3,-23-7*(j%3)))],1.6,GOLD,4)
        orb(p+V((0,3,-26-7*(j%3))),4,b.brass,6,4)
    for i in (0,1):
        cord(lambda t:silk(.018+.982*t,i),22,1.8,STRAW)
    section(SUN)
    orb(PIN+V((0,14,0)),(23,21,23),RUST,10,6)
    for j in range(14):
        a=tau*j/14
        end=PIN+V((sin(a),0,cos(a)))*(31+6*(j%2))
        pipe([PIN,end],[5.3,1.9],b.brass,5)
        orb(end,3.3,b.brass,6,4)
    jewel(PIN+V((0,-7,0)),17)
