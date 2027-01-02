"""The Chimney Sweep on His Way Home. A double-faced skirt over full breeches."""
from bird_men import *

RED='b63623'
MADDER='892e25'
ROSE='de8062'
YARN='e8b880'
LEAF='515939'
TAN='bea288'


def build():
    k=1
    rows=start(k)
    section('Flowered waistcoat')
    for s,side in SIDES:
        def edge(t,u,r=0):
            return spot(rows,s*(.42+.32*t*t+u*.82),556+145*t+5*u,3+r)
        sheet(edge,8,7,lambda i,j:FLAX if j in (0,6) else TAN)
        cord(lambda t:edge(t,0),8,2,RUST)
        stroke([edge(t,.37+.11*sin(t*9),2.3) for t in (0,.18,.32,.5,.66,.82,.97)],1.9,LEAF)
        for i in range(5):
            p=edge(.13+i*.11,.39,3)
            petal(p,(-1)**i*s*13,14,4,LEAF)
        for q in (.65,.86):bloom(edge(q,.36,5),13,RED)
        for j in range(5):
            h=565+21*j
            pipe([on(rows,s*(14-i*7),h+4*i,2) for i in range(5)],1.8,COPPER,4)
            orb(on(rows,s*14,h,2),3,b.brass,6,3)
    section('Soot and back flowers')
    def back(x,h):return on(rows,x,h,3,True)
    stroke([back(0,h) for h in range(583,711,15)],1.9,LEAF,(0,1,0))
    for s,side in SIDES:
        for i in range(3):
            h=594+i*27
            stroke([back(s*x,h+dh) for x,dh in [(0,0),(13,22),(30,31)]],1.7,LEAF,(0,1,0))
            petal(back(s*12,h+20),s*3,15,4,LEAF,True)
            bloom(back(s*33,h+32),11,RED,True,6)
    bloom(back(0,682),19,RED,True,7)
    section('Woven sash')
    shape([(524,89,76),(531,88,75),(538,86,74),(545,84,71),(553,82,69),(561,79,67)],
          lambda i,j:RED if i in (0,4) else YARN if (j+i)%2 else MADDER,32,cap=False)
    for s,side in SIDES:
        section(side+' checked lining')
        def lining(t,u):return corner(k,s,t,u)
        sheet(lining,19,15,lambda i,j:((MADDER,RED),('cf5e42','f6b982'))[i%2][j%2])
        section(side+' coat corner')
        def drape(t,u):
            q=u+.16*(1-u)*t*t
            amt=t*(.39+.42*u+.09*sin(pi*u))
            return corner(k,s,amt,q,4+10*t*t+3*t*sin(16*u))
        sheet(drape,12,12,lambda i,j:'a6866c' if i in (4,8) else TAN if j else YARN)
        cord(lambda u:drape(1,u),12,2.4,'dbb99b')
        for q in (.1,.86):
            p=drape(.16,q)
            orb(p,8,MADDER,7,4)
            orb(p+V((s*4,0,3)),5,b.brass,6,3)
        section(side+' gaiter')
        shape([(74,14,18,s*59,5),(81,19,20,s*59,8),(89,17,19,s*59,8),
               (119,21,24,s*59,13),(163,25,29,s*59,5),(188,29,30,s*59,1),(203,34,32,s*59,-1)],
              lambda i,j:'342426' if i in (0,5) else '56382e',12)
        for i in range(5):
            p=(s*59,-13-i*1.9,93+i*16)
            for dx in (-9,9):petal(p,dx,13,1.8,YARN)
    section('Back tuck')
    def tuck(t,u):
        return V(((u-.5)*(127+12*t),75+85*t+8*sin(2*t)-19*(u-.5)**2,
                  544-t*(64+26*abs(u-.5))))
    sheet(tuck,9,13,lambda i,j:'725143' if 2<=i<=5 and abs(j-6)<(i%3)+1 else TAN)
    section('Floral apron')
    def cloth(t,q,extra=0):
        v=q*2-1
        z=533-t*(210+33*cos(v*3.1)*t*t)
        return V((v*(30+33*t),-77-50*(1-(1-t)**4)+6*v*v-extra,z))
    sheet(cloth,12,13,lambda i,j:RED if j in (0,12) or i==11 else 'f0c699')
    stroke([cloth(j/10,.5,4) for j in range(1,10)],1.8,LEAF)
    for s,side in SIDES:
        for j in range(4):
            q=.52+.108*j
            stroke([cloth(q,.5,4),cloth(q-.09,.5+s*.146,4),cloth(q-.104,.5+s*.294,4)],
                   [.8,4.2,.7],LEAF)
        bloom(cloth(.505,.5+s*.285,4),14,RED)
    for q in (.266,.408):bloom(cloth(q,.5,4),16,RED)
    for j in range(3):
        section('Apron tassel '+str(j))
        p=cloth(1,.5*j)
        orb(p,5,b.brass,6,3)
        pipe([p,p+V((0,-2,-10)),p+V((0,-4,-30))],[3,4,8],RED,7)
