"""S202. The Saddler's Seal. Three independently suspended drops on either edge."""
from knyt_interim import *

ROWS=[(402,100,86),(442,92,81),(485,80,78),(527,92,89),
      (578,98,93),(600,91,85),(630,79,71),(649,61,57)]
DEEP='321c1b'
RUBY='a72b24'
DROP='365a85'


def fan_tip(s,j):
    a=1.31-j*.195
    return V((s*212*sin(a),44+41*cos(a),762+201*cos(a)))


def fan():
    section('Brim')
    shape([(778,92,95),(804,108,113),(831,104,108),(880,111,113),
           (889,116,117),(892,113,115)],lambda i,j:SCARLET if i<2 else DEEP,24)
    section('Saddler fan')
    def edge(u,v):
        a=(u-.5)*2.62
        return V(((98+114*v)*sin(a),44+41*cos(a)+6*cos(24*pi*u),
                  762+(88+113*v)*cos(a)))
    sheet(edge,48,5,lambda i,j:CLOUD if (i//4)%2 else DEEP)
    for i in range(13):
        cord(lambda v:edge(i/12,v),4,2.1,LEATHER)
        orb(edge(i/12,1),3.7,b.brass,5,3)
    cord(lambda u:edge(u,1),36,4,b.brass)
    section('Turban')
    for j in range(3):
        pipe([(104*sin(a),-109*cos(a),783+14*j+9*cos(a)) for a in [tau*i/28 for i in range(28)]],
             9,RUBY if j==0 else SCARLET,6,True)
    orb((0,112,786),(33,29,25),SCARLET,10,5)
    for s,side in SIDES:
        for i in range(3):
            section(side+' drop '+str(i))
            p=fan_tip(s,i)
            pipe([p+V((0,6,1)),p+V((0,-1,-34))],2,b.brass,5)
            orb(p+V((0,0,-13)),4,b.brass,6,3)
            orb(p+V((0,0,-42)),(9,8,15),DROP,8,5)
            orb(p+V((0,-6,-37)),3,'94d8ed',5,3)
        section(side+' ribbon')
        def strip(u,v):
            return V((s*(19+47*v)+38*(u-.5),133+31*v+6*sin(8*v+u),
                      782-340*v+22*(u-.5)*s*v))
        sheet(strip,4,15,lambda i,j:SCARLET if i in (0,2) else RUBY)
        for u in (0,1):cord(lambda v:strip(u,v),13,1.3,SATIN)
        sprout(strip(.5,.91)+V((0,4,0)),.72,s,True)


def horse(fn):
    p=fn(.5,.54)+V((0,-6,0))
    orb(p,(22,6,10),SATIN,8,4)
    for q in (-1,1):
        for j in (-1,1):
            pipe([p+V((q*12,0,1)),p+V((q*(16+4*j),0,-9)),p+V((q*(23+6*j),0,-14-6*j))],
                 [4.6,3,1.6],PEACH,4)
    pipe([p+V((11,0,2)),p+V((19,0,21)),p+V((27,-2,18))],[8,6,4],SATIN,6)
    petal(p+V((18,0,20)),-2,9,3,PEACH)
    pipe([p+V((-18,0,4)),p+V((-26,0,2)),p+V((-29,0,-8))],[4,4,1],PEACH,5)


def build():
    stage(2)
    fan()
    section('Jacket body')
    shape(ROWS,lambda i,j:WINE if j%5==1 else OXBLOOD,24)
    section('Riding collar')
    shape([(596,69,67),(625,65,58),(656,68,64),(660,68,65)],
          lambda i,j:OXBLOOD if i<2 else b.brass,18)
    section('Cross fastening')
    pipe([on(ROWS,-58+117*t*t,439+186*t,6) for t in [i/16 for i in range(17)]],3,SATIN,5)
    for t in (.16,.35,.55,.73,.85,.96):orb(on(ROWS,-58+117*t*t,439+186*t,9),6,b.brass,7,4)
    sprout(on(ROWS,25,507,8),1.25,1)
    section('Belt')
    shape([(435,96,87),(442,98,90),(465,96,90),(470,93,88)],
          lambda i,j:LEATHER if i==1 else b.brass,20)
    orb((0,-94,452),(31,12,25),b.brass,12,6)
    bloom((0,-108,451),19,CLOUD)
    for s,side in SIDES:
        section(side+' sleeve')
        shape([(403,22,25,s*193,-13),(416,28,30,s*188,-13),(423,30,31,s*185,-12),
               (471,28,32,s*168,-5),(494,26,29,s*154),(512,25,28,s*143),
               (526,33,36,s*138),(537,42,49,s*131),(562,57,59,s*126),
               (594,53,52,s*118),(620,45,46,s*106),(636,29,32,s*92),
               (642,11,11,s*88)],lambda i,j:b.brass if i==1 else WINE if j%6==0 else OXBLOOD,
              16)
        section(side+' sleeve trim')
        sprout((s*130,-58,542),1.25,s)
        sprout((s*177,-42,426),.83,-s)
        section(side+' leg embroidery')
        sprout((s*59,-64,192),1.12,-s)
        section(side+' coat point')
        def panel(u,v):
            a=s*(.11+v*.23+u*(2.42-.35*v))
            q=3*sin(7*a)*v
            return V(((95+47*v+q)*sin(a),-(88+38*v+q)*cos(a),
                      439-v*(117+25*cos(2*a)-22*abs(sin(a)))))
        sheet(panel,24,7,lambda i,j:OXBLOOD if i%5 else WINE)
        cord(lambda u:panel(u,1),24,2.8,SATIN)
        for u in (0,1):cord(lambda v:panel(u,v),6,2.7,SATIN)
        # One galloping brass horse on each front point.
        horse(lambda u,v: panel(u*.24,v))
