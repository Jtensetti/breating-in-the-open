"""623 · The First Riding Lesson. Child cut with a relieved rear hem."""
from math import sin,cos,pi,tau
from mathutils import Vector
from form import section,loft,ball,curve
from fox_men import Panels,grid,patch,ellipse,stripe,metres,SIDES

TEAL,SEA,EDGE='356263','477978','214243'
BISCUIT,WHEAT,GOLD='cea269','f7d8a2','f7b94b'
LEATHER,MOSS,THREAD='58402b','897042','c09b61'
WOOL='664436'
TALON,OCHRE,SCALE='2e2020','c8752a','eea64a'


def legs():
    # A single crotch bridge shared by both gathered thighs.
    shape=Panels()
    for z,w,d in [(362,109,66),(388,106,65),(423,96,59),(465,81,54)]:
        row=shape.loop((w*sin(i*tau/32),-d*cos(i*tau/32)-3,z) for i in range(32))
        if z==362:
            hip=row
        else:
            shape.join(prev,row,WOOL)
        prev=row
    shape.face(row,WOOL)
    crotch=shape.loop([(0,y,333+.009*y*y) for y in [49,34,19,0,-19,-34,-49]])
    for s,side in SIDES:
        prev=[hip[s*i] for i in range(17)]+crotch
        section(side+' trouser stitches')
        line=[]
        for z,x,w,d,y in [(345,53,52,62,-4),(307,60,55,59,-9),(281,64,59,61,-12),
                           (263,65,58,60,-11),(239,64,48,53,-7),(231,63,38,47,-5),
                           (219,63,42,45,-3),(211,63,35,38,-1),(206,63,36,37,0),
                           (194,64,29,30,1),(177,64,24,24,2)]:
            def at(a,h=0):
                ripple=3.8*sin(7*a+.027*z)+2.5*sin(5*a-.047*z)
                return (s*max(1.7,x+(w+h+ripple)*sin(a)),y-(d+h+ripple)*cos(a),
                        z+3.1*cos(4*a+.05*z)+.08*w*sin(a))
            row=shape.loop(at((i-4)*tau/24) for i in range(24))
            shape.join(prev,row,WOOL)
            prev=row
            line.append(Vector(at(0,1.2)))
        shape.face(row,WOOL)
        stripe(line,1.8,LEATHER)
        for p,q in zip(line,line[1:]):
            n=max(1,int((p.z-q.z)/7))
            for i in range(n):
                stripe([p.lerp(q,(i+t)/n)+Vector((0,-1.45,0)) for t in (.1,.71)],1.22,BISCUIT)
    section('Gathered riding breeches')
    shape.emit()


def feet():
    for s,side in SIDES:
        section(side+' scaled foot')
        def foot(x,y,z):
            return Vector((s*(66+x-.075*y),5+y+.075*x,z))
        loft([(10,15,20,s*66,4),(25,20,23,s*66,4),(45,16,17,s*66,6),
              (65,15,16,s*65,6),(90,18,19,s*65,6)],OCHRE,16)
        for z in range(37,76,8):
            ball(foot(0,-16,z),(12,4,5),SCALE,10,5)
        for i,(dx,dy) in enumerate([(0,-87),(40,-57),(-36,-58),(-3,48)]):
            def toe(t,z):
                return foot(dx*t,dy*t,z)
            axis=(toe(1,0)-toe(0,0)).normalized()
            tangent=axis.cross(Vector((0,0,1)))
            up=Vector((0,0,1))
            shape=[(0,26,15),(.22,19,13),(.44,14,12),(.63,11,11),(.86,10,10),(1,13,9)]
            # Keep a flat contact patch under the digital pads.
            grid([[toe(t,z)+r*(tangent*sin(j*tau/12)-up*cos(j*tau/12))
                   for j in range(12)] for t,z,r in shape],OCHRE)
            for k in range(2,9):
                t=k/9
                p=toe(t,10+16*(1-t)**2+2*t)
                r=14-4*t
                stripe([p+r*(tangent*cos(j*pi/8)+up*sin(j*pi/8)) for j in range(9)],
                       1.8,SCALE,5)
            q=toe(1,13)
            curve([q-4*axis,q+axis*4+up,q+axis*12-2*up,q+axis*17-6*up,
                   q+axis*20-12*up],[6,7,5.6,3,.5],TALON,8,steps=3)
        section(side+' wrapped shin')
        shin=[(69,18,19,s*65,6),(77,20,21,s*65,6),(103,18,20,s*64,7),
              (137,24,25,s*64,6),(167,28,30,s*64,3),(185,30,32,s*64,2),
              (195,32,34,s*64,0)]
        loft(shin,LEATHER,20)
        for z in [72,190]:
            stripe([ellipse(shin,tau*j/24,z,.5) for j in range(24)],3.8,MOSS,6,True)
        for d in (-1,1):
            def bind(t,v):
                return ellipse(shin,tau*(.29+d*1.52*t),80+t*102+v*6,1.7+d)
            patch([[bind(i/50,j) for j in (-1,0,1)] for i in range(51)],MOSS if d>0 else '766038')
            for j in (-1,1):
                stripe([bind(i/50,j) for i in range(51)],1.35,THREAD)


def vest():
    section('Linen undershirt')
    loft([(419,86,59),(482,86,61),(543,77,59),(609,84,66),
          (667,92,62),(693,87,56),(710,54,46),(723,43,43)],BISCUIT,32)
    section('Feather socket')
    ball((0,56,431),(42,23,19),'8f4528',18,10)
    rows=[(341,137,104,0,0),(374,130,100,0,0),(427,119,94,0,0),
          (485,106,85,0,0),(522,94,79,0,0),(551,88,73,0,0),
          (591,92,75,0,-2),(629,94,74,0,-2),(671,99,68,0,0),
          (687,99,63,0,0),(698,88,58,0,0),(711,58,49,0,0),(717,43,44,0,0)]
    def cut(s,u,t,h=0,under=False):
        # The back rises above the feather socket. The front opening turns
        # sharply at the bottom knot, letting the two laps diverge.
        edge=.40-.84*min(1,t/.56)+.055*t
        a=(1-u)*(s*edge+(.10 if under else .014)+max(0,t-.65)**2*1.3)+u*pi
        notch=124*max(0,1-(pi-a)/.71)**.46
        hem=358+13*sin(3*a+.18)+notch-(19 if under else 0)
        z=717-(717-hem)*t
        p=ellipse(rows,a,z,h+2.3*sin(7*a+t*3)*t-(11 if under else 0))
        return s*p[0],p[1],z
    for s,side in SIDES:
        # Keep each edge of the linen undertunic above the tail as well.
        section(side+' linen fall')
        patch([[cut(s,j/40,.45+.55*i/14,under=True) for j in range(41)] for i in range(15)],BISCUIT)
        section(side+' notched vest')
        patch([[cut(s,j/44,i/28) for j in range(45)] for i in range(29)],
              lambda i,j: EDGE if i==27 or j==0 else TEAL)
        stripe([cut(s,0,i/36,1) for i in range(37)],3.6,BISCUIT)
        stripe([cut(s,j/64,1,.6) for j in range(65)],2.3,BISCUIT)
        for i in range(36):
            stripe([cut(s,(i+t)/36,.963,1.7) for t in (.1,.68)],1.18,GOLD)
        section(side+' golden sprig')
        def sprig(x,z,h=1.5):
            return ellipse(rows,pi-s*x,z,h)
        for k in range(2):
            def stem(t):
                return .24+.34*t+.25*k,537-67*t-21*k
            stripe([sprig(*stem(j/8)) for j in range(9)],1.85,GOLD)
            for j in range(4):
                x,z=stem(.16+j*.235)
                for d in (-1,1):
                    stripe([sprig(x,z),sprig(x+.078*d-.018,z+8,2),
                            sprig(x+.12*d-.03,z+16,2)],[1,3.8,.4],GOLD)
        section(side+' armhole piping')
        stripe([(s*(86+14*cos(a)),47*sin(a),628+59*cos(a))
                for a in [tau*i/32 for i in range(32)]],3.5,BISCUIT,6,True)
    section('Dorsal seam')
    stripe([ellipse(rows,pi,z,0) for z in range(482,716,8)],2.1,EDGE)
    for z in range(486,713,12):
        stripe([ellipse(rows,pi,t,1.9) for t in (z,z+6)],1.2,BISCUIT)
    section('Bound collar')
    def collar(a,t):
        w=72-19*t
        return (w*sin(a),-w*cos(a),687+46*t-(10+10*t)*max(0,cos(a))**4)
    grid([[collar(j*tau/36,t) for j in range(36)] for t in (0,.5,.9,1)],SEA,cap=False)
    for t in (.12,.93):
        stripe([collar(j*tau/36,t) for j in range(36)],2.7,BISCUIT,6,True)
    for index,t in enumerate((.165,.371,.574)):
        section(('Upper','Middle','Lower')[index]+' linen knot')
        x,y,z=cut(1,0,t,2)
        def cord(u,v,w):
            return (x+u,y-v+.0049*u*u+.28*u*x/40,z+w-.26*u)
        for d in (-1,1):
            stripe([cord(d*u,v,w) for u,v,w in [(0,4,3),(15,5,4),(24,3,3),(26,0,0),
                    (24,0,-3),(15,5,-4),(0,5,-3)]],3.8,WHEAT,7)
            stripe([cord(d*19,4,6),cord(d*20,6,0),cord(d*19,3,-6)],2.8,BISCUIT)
        ball(cord(0,8,0),(10,9,10),BISCUIT,11,8)
        for j in (-1,1):
            stripe([cord(j*3+9*sin(a),8+9*cos(a),9*sin(a+.60))
                    for a in [tau*k/16 for k in range(16)]],3.2,WHEAT,7,True)


def build():
    from rook_child import bird
    bird(623)
    legs()
    feet()
    vest()
    metres(1.17)
