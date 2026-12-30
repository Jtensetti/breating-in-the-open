"""The Standard Bearer. The crescent crowns a tall, tiered turquoise cap."""
from bird_women import *

NAVY='22243d'
WINE='704139'
SEA='166d76'
AMBER='eca74a'
GILT='d09345'


def flower(fn,base,span,step,hue):
    pts=[fn(base+span*j/7,step*j/7) for j in range(8)]
    stroke(pts,1.9,hue)
    for i in range(1,7):
        a,bend=base+span*i/7,.18*(-1)**i
        stroke([fn(a,step*i/7),fn(a+bend*.6,step*i/7+8),fn(a+bend,step*i/7+18)],
               [1,5,.3],hue)


def build():
    k=1
    rows=start(k)
    section('Turquoise crown')
    crown=[(747,43,48,0,-1),(753,44,47,0,1),(772,45,46,0,3),(776,45,46,0,4),
           (781,41,43,0,5),(804,44,45,0,12),(809,48,48,0,14),(814,47,47,0,15),
           (820,31,34,0,16),(836,31,32,0,20),(840,36,36,0,21),(846,35,35,0,22),
           (854,13,16,0,24),(864,5,7,0,25)]
    shape(crown,lambda i,j:SEA if i in (1,8,11) else ('17192a' if j%3 else WINE) if i==4
          else GILT if i%2==0 else TEAL,28,
          warp=lambda i,a,x,y,z:(x,y,z+16*max(0,cos(a))**4*max(0,1-i*.25)))
    for i in range(12):
        a=tau*i/12
        stroke([spot(crown,a+t,781+h,2) for t,h in
               [(-.22,0),(-.21,11),(-.13,18),(0,23),(.13,18),(.21,11),(.22,0)]],1.3,STRAW,(sin(a),-cos(a),0))
        for z in (770,829):
            pts=[spot(crown,a+ang,z+h,2.4) for ang,h in ((0,-5),(.16,0),(0,7),(-.16,0))]
            form.mesh([b.xyz(p) for p in pts],[(0,1,2),(0,2,3)],STRAW)
    # A narrow post seats the metal finial inside the cap, even at full tilt.
    pipe([(0,25,858),(0,25,875)],3.3,b.brass,8)
    section('Crescent')
    orb((0,25,871),6,b.brass,8,5)
    pipe([(24*sin(a*pi/12),25,902-24*cos(a*pi/12)) for a in range(-7,8)],
         [.75+4.4*cos(a*pi/14) for a in range(-7,8)],b.brass,7)
    for s,side in SIDES:
        section(side+' ruby drop')
        pipe([(s*44,-8,758),(s*46,-10,734),(s*46,-13,709)],2,b.brass,6)
        orb((s*45,-13,752),(7,7,10),b.brass,7,5)
        for z in (740,727,710):orb((s*46,-13,z),4,b.brass,6,4)
        shape([(679,1,1,s*46,-13),(681,5,6,s*46,-13),(690,7,7,s*46,-13),
               (698,5,5,s*46,-13),(707,1,1,s*46,-13)],RUBY,9)
        section(side+' raised shoulder')
        def dome(t,q):
            a=pi*(q-.5)*.97
            x=66+62*t
            return s*x,(-52+7*t)*sin(a),549+77*cos(a)+5*sin(pi*t)+14*t-17*t**4
        sheet(dome,9,16,lambda i,j:GOLD if i in (0,8) or j in (0,15) else NAVY)
        for t in (0,1):cord(lambda q:dome(t,q),12,2.1,GILT)
        for j in range(3):
            q=.22+j*.23
            stroke([V(dome(u,q+.09*sin(pi*u)))+V((0,0,3)) for u in (.11,.28,.52,.79,.92)],
                   [.5,2.2,3,2,.5],AMBER,(0,0,1))
        section(side+' standing collar')
        def collar(t,u):
            a=s*(.38+2.77*u)
            return (38+11*t)*sin(a),-(38+10*t)*cos(a),594+55*t+8*u
        sheet(collar,6,12,lambda i,j:GOLD if j==0 or i in (0,5) else NAVY)
        cord(lambda u:collar(1,u),12,1.9,GILT)
    section('Signal yellow')
    def panel(t,u):
        return spot(rows,(2*u-1)*(.51+.12*t),492+106*t,5)
    sheet(panel,14,9,lambda i,j:GILT if i in (0,13) or j in (0,8) else AMBER)
    flower(lambda a,h:spot(rows,a,498+h,7),0,.015,68,SEA)
    for s in (-1,1):
        flower(lambda a,h:spot(rows,a,509+h,7),0,s*.33,39,WINE)
        for t in (0,1):orb(panel(t,int(s>0)),6,b.brass,8,5)
    section('Night jacket')
    shape([(449,33,11,0,57),(456,38,18,0,59),(466,37,18,0,58),
           (471,32,12,0,54)],lambda i,j:GOLD if i==0 else NAVY,18,.73)
    for x in (-30,30):orb((x,72,461),5,b.brass,7,4)
    for s in (-1,1):
        flower(lambda a,h:spot(rows,pi+a,504+h,3),0,s*.62,73,GILT)
        for h in (457,480):
            orb(on(rows,s*32,h,4),7,b.brass,7,4)
            pipe([on(rows,s*x,h,5) for x in (0,15,32)],2.3,b.brass,5)
        section(('Left' if s>0 else 'Right')+' jacket vent')
        def vent(t,u):
            a=s*(.02+.11*t*t+u*(pi-.49-.39*t))
            return (64+46*t)*sin(a),-(58+44*t)*cos(a),455-83*t+12*t*sin(2*a+.5)
        sheet(vent,8,16,lambda i,j:GILT if i==7 or j in (0,15) else NAVY)
        for a in (.27,.72):cord(lambda t:vent(t,a),6,1.5,GILT)
        section(('Left' if s>0 else 'Right')+' riding skirt')
        def drape(t,u,extra=0):
            a=s*(.14+.19*t+.032*t*t+u*(pi-.61-.52*t))
            r=(77+101*t+5*t*cos(9*a)+extra)
            h=410-285*t+37*t*t*cos(2*a)
            return r*sin(a),-(.78*r+6)*cos(a),h
        sheet(drape,14,21,lambda i,j:GILT if i==13 or j in (0,20) else ('1e5b54' if j%4 else '224d49'))
        for u in (.14,.59):
            def bud(t,x):return drape(t,u+x,4)
            pts=[bud(t/12,.05*cos(.68*t)) for t in range(3,12)]
            stroke(pts,2.3,GOLD,(s*.75,-.3,0))
            for j in range(4):
                t=.43+.119*j
                x=.05*cos(.68*12*t)
                sign=(-1)**j
                stroke([bud(t,x),bud(t-.038,x+.055*sign),bud(t-.12,x+.081*sign)],
                       [.8,6,.47],GOLD if j%2 else COPPER,(s*.75,-.5,0))
        section('Night jacket')
