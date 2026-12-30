"""V323. The First Dance on Ice."""
from knyt_trade import *

CORAL='cc4931'
PINE='294430'
JADE='406045'
PORT='8e332b'
ROWS=[(436,113,99),(450,111,97),(467,104,96),(489,95,88),(511,88,84),
      (528,84,82),(554,88,89),(582,97,96),(611,105,98),(636,95,89),(651,71,68)]


def fleece():
    section('Jacket body')
    shape([(439,86,54),(512,74,63),(581,91,78),(626,85,72),(650,57,51)],
          lambda i,j:CREAM if j==0 else NAVY,18)
    # Shape the back panel around a real circular opening. The sixteen
    # boundary vertices are also the centres of the red and ivory piping.
    section('Waistcoat')
    n=32
    pts,faces=[],[]
    for i,(z,r,d) in enumerate(ROWS):
        for j in range(n):
            a=tau*j/n
            x,y,h=r*sin(a),-d*cos(a),z
            if max(abs(j-16),abs(i-3))==2:
                t=atan2(16-j,i-3)
                x=29*sin(t)
                h=489+29*cos(t)
                y=b.on(ROWS,x,h,0,True)[1]
            if j in (0,1,n-1):h-=34*max(0,(z-557)/94)
            pts.append((x,y,h))
            if i==0:continue
            if 1<i<=5 and 14<=j<18:continue
            k=(i-1)*n
            a,bj=k+j,k+(j+1)%n
            faces.append((a,bj,bj+n,a+n))
    form.mesh([b.xyz(p) for p in pts],faces,NAVY)
    section('Round trim')
    ring=[pts[i*n+j] for i in range(1,6) for j in range(14,19) if max(abs(j-16),abs(i-3))==2]
    ring.sort(key=lambda p:atan2(p[0],p[2]-489))
    pipe(ring,6,CORAL,7,True)
    pipe([(x,y+5,z) for x,y,z in ring],2.7,CREAM,5,True)
    section('Fleece')
    for s,side in SIDES:
        curve=[on(ROWS,x*s,z,6) for x,z in [(17,437),(4,480),(5,538),(14,576),
                                                (47,606),(69,632),(71,644)]]
        curve+=[(s*74,-21,648),(s*67,29,650),(s*41,61,650),(s*8,72,654)]
        pipe(curve,10,CREAM,7)
        for i,p in enumerate(curve):
            orb(p,12 if i%2 else 11,IVORY,7,3)
    pipe([(114*sin(a),-101*cos(a),438+3*sin(a*7)) for a in [tau*i/36 for i in range(36)]],
         8,CREAM,6,True)
    orb((0,72,654),11,CREAM,7,4)
    section('Shoulder wool')
    for s,side in SIDES:
        curve=[(s*(105+11*cos(a)),43*cos(a),585+53*sin(a)) for a in [tau*i/20 for i in range(20)]]
        pipe(curve,8,CREAM,6,True)
        for i,p in enumerate(curve):
            if i%2:orb(p,10,IVORY,7,3)
    section('Lacing')
    for s,side in SIDES:
        for i in range(3):
            z=486+i*16
            for q in (-1,1):
                pipe([on(ROWS,s*x,h,5) for x,h in [(57-q*9,z),(57+q*9,z+16)]],2,HONEY,4)
        reed((s*55,-95,575),19,CORAL)
    reed((0,100,612),21,CORAL,True)
    for i in range(6):
        petal((0,100,534+i*10),36*(-1)**i,23,6,HONEY,True)
    m.press('Lacing','Waistcoat')


def pleats():
    section('Pleats')
    def edge(t,a):
        r=91+68*t+9*cos(32*a)
        return (r*sin(a),-(r-6)*cos(a),461-168*t+11*t*cos(a+pi))
    skin([[edge(t,tau*i/96) for i in range(96)] for t in (0,.18,.41,.69,.95,1)],
         lambda i,j:JADE if j%3 or i==4 else PINE,cap=False)
    section('Apron')
    def front(t,u):
        x=(2*u-1)*(73+17*t)
        r=109+60*t
        z=442-t*(116+26*cos(2*pi*u)**4)
        return (x,-sqrt(r*r-x*x)-6,z)
    sheet(front,5,16,lambda i,j:CORAL if j in (0,15) else CREAM)
    cord(lambda u:front(1,u),24,4.7,IVORY)
    section('Lovebirds')
    reed((0,-140,398),16,CORAL)
    for s in (-1,1):
        orb((s*44,-145,373),(17,6,10),CORAL,8,4,(0,s*.36,0))
        orb((s*30,-145,386),9,CORAL,7,4)
        orb((s*28,-146,388),2.5,BROWN,5,3)
        petal((s*52,-140,376),s*17,23,7,CORAL)
        petal((s*18,-145,388),s*7,-3,3,BROWN)
        petal((s*7,-157,342),s*45,16,8,JADE)
    m.press('Lovebirds','Apron')
    for x,u in [(-1,0),(0,.5),(1,1)]:
        section('Apron tassel '+str(x))
        p=V(front(1,u))
        pipe([p,p+V((0,-5,-11)),p+V((0,-12,-29))],[3,4,8],RUST,7)


def skates(s,side):
    section(side+' blade')
    x=68*s
    steel=mat('Skate iron','a59a80',.69,.29)
    band([(x,47,5),(x,22,5),(x,-41,5),(x+s*8,-100,5)],10,8,steel,(1,0,0))
    pipe([(x+s*8,-95,6),(x+s*11,-114,7),(x+s*12,-122,16),
          (x+s*12,-121,29),(x+s*12,-113,36),(x+s*12,-105,34),(x+s*12,-103,26)],
         [5,6,5,5,4,4,2],steel,8)
    for y in (22,-57):
        shape([(7,8,17,x,y),(16,7,9,x,y),(28,7,8,x,y),(41,12,16,x,y)],steel,8)
    section(side+' flowers')
    shape([(137,31,40,x),(143,34,41,x),(150,31,38,x)],CREAM,16,
          warp=lambda i,a,x,y,z:(x,y,z+2*sin(8*a)),cap=False)
    bloom((x,-49,84),17,CORAL,n=7)
    bloom((x,40,107),18,CORAL,True,n=7)
    m.press(side+' flowers',side+' shoe')
    section(side+' laces')
    shape([(135,36,43,x),(145,36,44,x),(152,34,41,x)],CREAM,18,
          warp=lambda i,a,x,y,z:(x+3*cos(a*7),y,z+3*sin(a*7)),cap=False)
    for i in range(4):
        for q in (-1,1):
            pipe([(x-14*q,-42,93+i*9),(x+14*q,-42,102+i*9)],2.3,HONEY,4)


def build():
    start(3)
    section('Crown spray')
    for q in (-1,1):
        for s in (-1,1):
            for i in range(3):
                petal((s*4,q*82,787+16*i),s*(49-i*8),18,7,TEAL,q==1)
    m.press('Crown spray','Skull')
    section('Crown spray')
    for s in (-1,1):
        for i in range(3):
            petal((s*4,99,741+17*i),s*35,14,7,TEAL,True)
    m.press('Crown spray','Skull')
    section('Skater scales')
    for s,side in SIDES:
        for i in range(19):
            a=s*(.38+.084*i)
            z=728+30*sin(i*1.23)**2
            orb((96*sin(a),-88*cos(a),z),4 if i%2 else 3,'684424',5,3)
    fleece()
    pleats()
    tail(3)
    for s,side in SIDES:
        legs(3,s,side)
        skates(s,side)
        section(side+' sleeve')
        shape([(443,21,24,170*s,-13),(470,28,30,165*s,-10),(488,41,43,159*s,-7),
               (517,51,55,151*s,-3),(541,48,54,143*s),(564,41,45,128*s),
               (606,35,38,109*s),(633,22,29,93*s)],lambda i,j:CORAL if j%3 else 'b3402b',18,
              warp=lambda i,a,x,y,z:(x+3*cos(a*6),y+3*sin(a*6),z))
        section(side+' cuff')
        shape([(438,27,29,173*s,-13),(445,28,32,170*s,-13),(465,31,36,166*s,-9),
               (475,32,38,164*s,-9)],lambda i,j:CREAM if i!=1 else CORAL if j%2 else TEAL,14)
        section(side+' sleeve spray')
        bloom((146*s,-72,542),17,IVORY,n=6)
        m.press(side+' sleeve spray',side+' sleeve')
        hand(3,s,side)
