"""613. A stair climber's patched breeches, quilted mantle and clip braces."""
from math import sin, cos, pi, tau, exp
from mathutils import Vector
from form import section, loft, ball, box, mat
from fox_men import SIDES, grid, stripe, patch, ellipse, metres, Panels
from rook_child import bird

OXIDE, WINE, CORD = 'aa3621', '701d19', 'e59e61'
BLUE, PIPING, TAN = '405479', '26314d', 'c99b65'
HIDE, SCALE, LIGHT = '54352a', '885437', 'ac7045'
BRASS = mat('Brushed brass','dca152',.64,.42)


def feet(s,side):
    section(side+' shank')
    loft([(12,13,16,s*70,0),(22,18,22,s*70,0),(47,14,15,s*70,4),
          (76,16,19,s*70,9),(104,21,24,s*70,13),(119,19,21,s*70,13)],SCALE,14)
    for i in range(7):
        z=33+10*i
        stripe([(s*(70+15*sin(a)),.125*z-17*cos(a)-1,z-2*cos(a)) for a in
                [-1.4,-1,-.5,0,.5,1,1.4]],2.6,LIGHT,5)
    for j,(dx,y) in enumerate([(-42,-65),(3,-86),(53,-57),(-6,55)]):
        section(side+' '+('inner toe','middle toe','outer toe','hallux')[j])
        def at(t,z):
            return Vector((s*(70+t*dx),t*y,z))
        data=[(0,21,12),(.26,13,12),(.39,10,9),(.55,10,10),
              (.67,9,8),(.83,10,10),(.97,12,8)]
        stripe([at(t,z) for t,z,r in data],[r for t,z,r in data],SCALE,10)
        for t,z,r in data[2:-1]:
            stripe([at(t,z+1),at(t+.036,z+1)],r+.7,LIGHT,8)
        stripe([at(.86,13),at(.98,14),at(1.09,12),at(1.17,8),at(1.22,.55)],
               [6,7,5,3,.4],'322525',8)


def breeches():
    # Creases point towards the hock, leaving a broad convex knee.
    pants=Panels()
    for z,w,d in [(411,101,74),(433,103,76),(458,100,75),(481,94,71),(504,78,64)]:
        line=pants.loop((w*sin(tau*j/24),-d*cos(tau*j/24),z) for j in range(24))
        if z==411:
            hips=line
        else:
            pants.join(prev,line,TAN)
        prev=line
    pants.face(line,TAN)
    fork=pants.loop([(0,38,399),(0,0,391),(0,-38,398)])
    for s,side in SIDES:
        prev=[hips[s*j] for j in range(13)]+fork
        rows=[]
        for z,x,w,d,y in [(396,51,48,62,0),(369,54,51,63,-3),(338,56,52,59,-6),
             (302,62,55,61,-10),(275,64,55,59,-12),(260,65,56,60,-14),
             (240,68,57,59,-17),(211,70,58,60,-13),(195,70,61,60,-8),
             (177,70,60,58,0),(165,70,56,55,7),(157,70,59,57,9),
             (141,70,49,47,11),(138,70,36,36,12),(124,70,28,30,13)]:
            def at(a):
                q=1+.046*cos(a*7-z*.034+s)+.044*sin(4*a+z*.06)
                return (s*max(2,x+w*q*sin(a)),y-d*q*cos(a),z+sin(3*a+z*.035)*3)
            rows.append([at(tau*(j-3)/16) for j in range(16)])
            line=pants.loop(rows[-1])
            pants.join(prev,line,TAN)
            prev=line
        pants.face(line,TAN)
        section(side+' knee patch')
        panel=[]
        for i,row in enumerate(rows[4:9]):
            line=[]
            for j,(x,y,z) in enumerate(row[:7]):
                if i in (0,4) and j in (0,6):
                    x,y,z=Vector((x,y,z)).lerp(Vector(rows[5 if not i else 7][1 if not j else 5]),.48)
                line.append((x,y-4-4*sin(pi*i/4)*sin(pi*j/6),z))
            panel.append(line)
        patch(panel,HIDE)
        edge=panel[0]+[r[-1] for r in panel[1:-1]]+panel[-1][::-1]+[r[0] for r in panel[-2:0:-1]]
        stripe(edge,2.4,'794d33',6,True)
        for i,p in enumerate(edge):
            a=Vector(p)+Vector((0,-2,0))
            b=Vector(edge[i-1])+Vector((0,-2,0))
            stripe([a.lerp(b,.23),a.lerp(b,.75)],1.2,CORD)
        stripe([row[7] for row in rows[1:-1]],1.8,'9c7345')
        section(side+' ribbed cuff')
        loft([(100,30,32,s*70,13),(106,37,37,s*70,13),(129,39,39,s*70,13),
              (139,35,36,s*70,13),(142,29,30,s*70,13)],'615252',32,16,.049,pi/2)
        feet(s,side)
    section('Seat and gathered legs')
    pants.emit()


coat=[(352,134,108,0,0),(410,125,94,0,0),(444,116,88,0,0),(488,97,77,0,0),
      (503,97,76,0,0),(547,98,78,0,0),(608,101,80,0,0),(655,107,79,0,0),
      (680,110,72,0,0),(694,102,62,0,0),(708,68,52,0,0),(715,50,45,0,0)]


def quilt():
    # Each padded diamond rises from the two diagonal seam families.
    section('Lined torso')
    loft([(449,98,72),(491,87,68),(580,89,69),(645,93,69),
          (675,98,62),(695,85,56),(710,49,43)],'e5c4a0',24)
    section('Quilted mantle')
    for rear in [False,True]:
        def pt(u,v):
            z=352+363*v
            gap=.59*max(0,(459-z)/107)
            arm=.63*max(0,min(1,(z-508)/65,(705-z)/43))**.48
            a=u*(pi/2-arm)
            a-=gap*.20*(1 if u>0 else -1)*max(0,(abs(u)-.56)/.44)
            if rear:
                a=pi-a
                z+=116*max(0,1-v*2.25)*exp(-13*u**6)
            puff=abs(sin(pi*(4*u+7*v))*sin(pi*(4*u-7*v)))
            return ellipse(coat,a,z,5*puff)
        rows=[[pt(j/16,i/28) for j in range(-16,17)] for i in range(29)]
        patch(rows,OXIDE)
        for k in (-1,1):
            for l in range(-3,11):
                path=[rows[i][16+k*(4*l-i)] for i in range(29) if -16<=4*l-i<=16]
                if len(path)>1:
                    stripe([(x*1.024,y*1.024,z) for x,y,z in path],1.7,WINE,5)
        stripe(rows[0],5.5,WINE)
        stripe([(x*1.04,y*1.04,z) for x,y,z in rows[0]],2,CORD)
        stripe([pt(j/16,.028) for j in range(-16,17)],1.65,CORD)
        for i in (0,32):
            stripe([r[i] for r in rows[:10]],3.5,WINE)
            stripe([r[i] for r in rows[12:]],6,HIDE)
            stripe([(r[i][0]*1.05,r[i][1]*1.05,r[i][2]) for r in rows[12:]],2.3,CORD)
    section('Stand collar')
    loft([(690,46,48),(704,51,49),(716,55,51),(727,53,50)],OXIDE,22,6,.03)
    for z,r,c in [(707,3,WINE),(726,4,CORD)]:
        stripe([(54*sin(tau*i/22),-51*cos(tau*i/22),z) for i in range(22)],r,c,6,True)
    section('Waist binding')
    loft([(484,103,82),(489,107,85),(500,106,84),(505,103,82)],WINE,28)
    stripe([ellipse(coat,tau*i/32,495,8) for i in range(32)],5.4,OXIDE,7,True)


def braces():
    section('Blue braces')
    def strap(path):
        cloth=[[(x+k*w,y,z) for k in (-1,0,1)] for x,y,z,w in path]
        patch(cloth,BLUE)
        for j in (0,-1):
            stripe([r[j] for r in cloth],2.3,PIPING)
    for s,side in SIDES:
        path=[(40,-79,489),(41,-81,507),(42,-81,548),(44,-82,580),(45,-82,620),
              (49,-81,650),(54,-74,678),(61,-58,697),(67,-39,706),(69,-17,710),
              (69,9,710),(68,36,707),(61,56,699),(49,72,680),(30,83,651),(0,89,610)]
        strap([(s*x,y,z,10) for x,y,z in path])
        x=s*44
        stripe([(x+k,-88,582+d) for k,d in [(-12,-9),(12,-9),(12,9),(-12,9)]],3,BRASS,6,True)
        stripe([(x-12,-90,582),(x+12,-90,582)],2.3,BRASS)
        ball((s*40,-82,495),(10,5,11),HIDE,9,5)
        ball((s*40,-87,495),(6,3,7),BRASS,8,5)
    strap([(0,89,619,11),(0,88,578,11),(0,87,489,11)])
    box((0,91,610),(31,8,31),HIDE,3,(0,pi/4,0))
    for k in (-1,1):
        stripe([(-10,96,610-10*k),(10,96,610+10*k)],1.6,CORD)
    box((0,89,494),(33,8,9),BRASS,3)


def build():
    bird(613)
    breeches()
    quilt()
    braces()
    metres(1.12)
