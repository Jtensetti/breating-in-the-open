"""Four adult Birdfolk women. X positive on the wearer's left, Y towards the tail.
Body and wing articulation follow the Wind Reader naming and axis convention.
"""
from math import *
from mathutils import Vector as V
import form
import bear_men as b
from bear_men import shape, pipe, orb, on, section
from bear_dress import SIDES, sheet, petal, cord, bloom
from fox_men import Panels

IDS=('V106','V206','V306','V406')
TOES=('toe_inner','toe','toe_outer','hallux')
UPPER='Joined chest and wing roots'
LOWER='Joined legs and scaled ankles'
HIP=(469,396,473,477)
KNEE=(267,246,346,322)
ANKLE=(84,106,210,177)
STANCE=(78,53,43,38)
STEP=((-42,-39),(1,-70),(47,-37),(-4,49))
EYE=(828,738,818,846)
WAIST=(548,465,557,555)
UNIT=tuple(h/(eye+39) for eye,h in zip(EYE,(1.89,1.88,1.91,1.94)))
NECK='Throat and head'
GAZE='Brow and gaze'
BILL='Bill'
GOLD='e2ab52'
STRAW='ffce73'
INK='1f1923'
INDIGO='232337'
CREAM='fff1d2'
IVORY='f8e6d3'
FLAX='ceb095'
RUST='9e4023'
COPPER='cc7440'
RUBY='ac1721'
PLUM='522942'
OCEAN='103f54'
TEAL='2c7378'
CHALK='d2c1ae'
COAL='373139'
SLATE='564f57'
AUBURN='844121'
LEATHER='754b31'
FLIGHT=[
    (INK,COAL,SLATE,COPPER,INK,COAL),
    ('51332e','875237','317485','61abb5',AUBURN,COPPER),
    ('31292a','4c3b39',IVORY,'efc08e','766b6c','958885'),
    ('45383a','655854','eedacc',IVORY,IVORY,CREAM)]


def box(p,size,c,corner=0,rot=None):
    form.box(b.xyz(p),b.xyz(size),c,corner*b.unit,rot)


def spot(rows,a,z,h=0):
    w,d,x,y=(*b.sample(rows,z),0,0)[:4]
    return V((x+(w+h)*sin(a),y-(d+h)*cos(a),z))


def stroke(points,width,c,axis=(0,-1,0)):
    pts=list(map(V,points))
    cols=[]
    for i,p in enumerate(pts):
        tangent=pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]
        across=tangent.cross(V(axis)).normalized()
        r=width[i] if isinstance(width,list) else width
        cols.extend((b.xyz(p+r*across),b.xyz(p-r*across)))
    form.mesh(cols,[(k,k+1,k+3,k+2) for k in range(0,len(cols)-2,2)],c)


def feather(p,end,w,c,tip=None,axis=(1,0,0),bend=(0,0,0)):
    """Fold a coloured vane at the shaft, tapering to a copper or black tip."""
    p=V(p)
    v=V(end)-p
    across=V(axis).normalized()
    normal=across.cross(v).normalized()
    pts=[]
    for t,r in ((0,.22),(.26,.9),(.56,1),(.8,.71),(1,.028)):
        mid=p+t*v+V(bend)*sin(t*pi)
        pts.extend(b.xyz(q) for q in (mid-across*w*r,mid+normal*w*r*.38,mid+across*w*r))
    cells=[(i,i+1,i+4,i+3) for i in range(12) if i%3!=2]
    form.mesh(pts,cells,[c]*6+[tip or c]*2)


def jacket(k):
    z=WAIST[k]
    return [(z+h,r,d,0,y) for h,r,d,y in [
        (-30,70,56,1),(-9,69,55,1),(3,60,54,1),(19,54,48,1),(41,51,47,1),
        (65,59,54,-3),(88,72,65,-10),(105,76,70,-12),(120,77,66,-10),
        (136,77,56,-5),(155,72,47,0),(166,49,39,0),(173,30,30,0)]]


def body(k):
    coat=jacket(k)
    color=('43383c',INDIGO,'183465',OCEAN)[k]
    cover=FLIGHT[k][4]
    shell=Panels()
    loops=[]
    for i,(z,*_) in enumerate(coat):
        row=shell.loop(b.xyz(spot(coat,tau*j/24,z)) for j in range(24))
        if i:
            def dye(j):
                if k==3 and i>9:return IVORY
                if k==0 and i<5:return '30272d'
                return color
            shell.join(loops[-1],row,dye,(4,5,6,7,16,17,18,19) if 7<=i<=10 else ())
        else:shell.face(reversed(row),color)
        loops.append(row)
    shell.face(row,color)
    opening=[(4,8),(4,9),(4,10),(5,10),(6,10),(7,10),(8,10),(8,9),
             (8,8),(8,7),(8,6),(7,6),(6,6),(5,6),(4,6),(4,7)]
    for s,side in SIDES:
        prev=[loops[i][s*j] for j,i in opening]
        for j,(h,x,w,d,tilt) in enumerate([(116,88,17,36,37),(100,96,23,37,29),(74,107,27,36,15),
            (47,119,25,32,12),(30,124,27,34,11),(20,128,26,34,9),(7,132,27,33,8),
            (-17,139,26,34,9),(-43,149,24,31,9),(-59,154,23,27,8),(-71,157,21,24,7),
            (-81,159,18,21,6),(-106,163,12,16,7),(-122,166,6,9,3)]):
            def ring(a):
                return b.xyz((s*(x+w*sin(a)),(116-h)*.065-d*cos(a),WAIST[k]+h+tilt*sin(a)))
            row=shell.loop(ring(tau*m/16) for m in range(16))
            shell.join(prev,row,('c79677' if k==2 else IVORY if k==3 else '935d31' if k==0 else GOLD) if j==0 else cover)
            prev=row
        shell.face(row,cover)
    section(UPPER)
    shell.emit()
    return coat


def toes(k):
    scale=('b46327','94623d','65402b','987254')[k]
    shade=('e49340','c58b58','915d43','b58764')[k]
    for s,side in SIDES:
        stance=STANCE[k]
        for j,(dx,y) in enumerate(STEP):
            section(side+' '+TOES[j])
            p=V((s*stance,4,21))
            v=V((s*dx*(.66 if k>=2 and j==0 else 1),y,0))
            path=[p+a*v+V((0,0,h)) for a,h in ((0,0),(.23,-4),(.42,-10),(.62,-11),
                                               (.74,-11),(.84,-8),(1,-11))]
            pipe(path,[10,9,8,7,8,7,5],scale,7)
            pipe([p+.84*v+V((0,0,-6)),p+v+V((0,0,-8)),p+1.09*v+V((0,0,-12)),
                  p+1.14*v+V((0,0,-20.56))],[5,5,3,.48],INK,6)
            for t in (.52,):
                pipe([p+t*v+V((0,0,-8)),p+(t+.034)*v+V((0,0,-8))],7.83,shade,5)
    return scale,shade


def lower(k):
    scale,shade=toes(k)
    shell=Panels()
    hip,knee,ankle,stance=HIP[k],KNEE[k],ANKLE[k],STANCE[k]
    pants=(CHALK,'794634',COAL,'ac8769')[k]
    width=(107,86,62,66)[k]
    inner=hip-65
    prev=None
    for z,w,d in [(hip-44,width,64),(hip-22,width*.98,66),(hip+8,width*.9,61),
                  (hip+26,width*.82,52),(WAIST[k]-11,55,46)]:
        row=shell.loop(b.xyz((w*sin(tau*j/24),3-d*cos(tau*j/24),z)) for j in range(24))
        if prev is None:hem=row
        else:shell.join(prev,row,pants)
        prev=row
    shell.face(row,pants)
    inseam=shell.loop(map(b.xyz,[(0,40,inner+4),(0,0,inner),(0,-38,inner+4)]))
    profile=[
        [(153,23,25),(169,29,30),(182,31,33),(197,57,51),(215,73,71),(246,75,79),
         (259,79,80),(267,74,78),(283,70,73),(306,67,70),(324,64,69),(336,62,69),(345,61,68),
         (376,58,66),(388,56,63),(398,54,60)],
        [(100,15,17),(107,24,27),(114,26,28),(125,32,33),(156,44,51),(188,43,54),
         (220,44,53),(237,43,48),(246,42,49),(258,44,51),(287,45,54),(315,42,52),(329,40,49)],
        [(236,14,15),(268,16,17),(304,17,19),(332,19,21),(346,19,22),(360,20,23),(386,23,25),(405,26,32)],
        [(212,14,15),(252,15,17),(293,18,19),(313,19,22),(322,20,23),(332,22,25),(368,24,30),(406,28,33)]
    ][k]
    for s,side in SIDES:
        prev=[hem[s*j] for j in range(13)]+inseam
        rows=[(10,11,14),(21,17,19),(32,13,16),(40,11,13)]
        rows+=[(h,10+1.5*cos(h*.064),12+1.5*cos(h*.064)) for h in range(50,ankle-17,9)]
        rows+=[(ankle-14,12,15),(ankle-5,15,17),(ankle+3,16,18),(ankle+13,13,16)]
        rows=[r for r in rows if r[0]<profile[0][0]]+profile
        rows.sort()
        for i in reversed(range(len(rows))):
            z,w,d=rows[i]
            bag=k<2 and z>=profile[0][0]
            x=stance+(40-stance)*min(1,max(0,(z-knee)/(hip-knee)))
            if k==0:x+=3*sin(pi*max(0.,min(1.,(z-175)/200)))
            y=4+9*exp(-((z-ankle)/32)**2)-11*exp(-((z-knee)/58)**2)
            def point(a):
                r=1+(.091 if bag else .015)*sin(6*a+z*.059)
                return b.xyz((s*max(1.5,x+w*r*sin(a)),y-d*r*cos(a),z))
            row=shell.loop(point(tau*(j-2)/16) for j in range(16))
            shell.join(prev,row,LEATHER if k==0 and z in (324,376) else pants if bag else scale if i%2 else shade)
            prev=row
        shell.face(row,scale)
    section(LOWER)
    shell.emit()


def wings(k):
    z=WAIST[k]
    dark,base,vanes,tip,coat,warm=FLIGHT[k]
    for s,side in SIDES:
        section(side+' coverts')
        for j in range(3):
            for i in range(6):
                a=i/5
                x=84+32*a+j*13
                y=-23+a*47
                feather((s*x,y*.74,z+142-j*30-7*a),(s*(x+34+13*a),y*1.56,z+54-j*33-19*a),
                        16,coat if (j+i)%2==0 else warm,tip if j==0 and k<2 else warm,
                        (.7*s,1,0),(s*11,-6,7))
        # Broad dorsal layers close the folded wing all the way to the wrist.
        for j in range(3):
            for i in range(5):
                x=84+19*j+i*8
                y=27+8*cos(.65*i)+4*j
                feather((s*x,y*.72,z+132-41*j-7*i),(s*(x+30),y+9,z+25-61*j-9*i),
                        17,coat if j==0 else warm if j==1 else vanes,base if j==2 else None,
                        (s*1,-.28,0),(s*4,11,0))
        for i in range(5):
            section(side+' fan '+str(i))
            a=i/4
            x=157+54*a+(15 if k==2 else 0)
            y=-37+75*a
            for j in range(2):
                feather((s*(132+14*a+10*j),y*.55,z-6-j*12),
                        (s*(x+7*j),y+9*j,z-206-64*a+12*j+7*sin(13*a)),
                        22,base if j else dark,tip if k==0 else base,
                        (s*.89,1,0),(s*(13+5*a),1,0))
                feather((s*(111+27*a+12*j),y*.65,z+73-j*31),
                        (s*(x-3+9*j),y+5*j,z-64-46*a-j*17),
                        18,vanes if j else coat,tip if j else vanes,(s*.75,1,0),(s*9,0,0))
    tail_depth=(104,101,176,112)[k]
    length=(291,309,253,314)[k]
    for j in (-1,0,1):
        section('Tail fan '+str(j))
        for i in range(4):
            a=j+(i-1.5)*.24
            for layer in range(3):
                y=tail_depth+(1 if k==2 else 2)+layer*(4 if k==2 else 10)
                feather((a*21,57+layer*7,z-4),(a*52,y,z-length+layer*(41 if k==2 else 54)+36*abs(a)),
                        19,((base,base,dark),(AUBURN,'905533',COPPER),(dark,CREAM,IVORY),
                            (IVORY,CHALK,CREAM))[k][layer],(COPPER,TEAL,None,None)[k],
                        (1,0,0),(4*a,14 if k!=2 else 12,8))

def face(k):
    z=EYE[k]
    waist=WAIST[k]
    scale=(1.16,.97,1,.95)[k]
    dye=(COAL,AUBURN,'332830',CREAM)[k]
    plumage=(CREAM,TEAL,'92807d',IVORY)[k]
    section(NECK)
    rows=[(waist+144,29,30,0,-1),(waist+166,32,31,0,1),(waist+184,29,30,0,1),
          (waist+202,24,25,0,3),(z-68,22,25,0,4),(z-46,23,26,0,4),(z-33,29,35,0,-2)]
    rows+=[(z+h,w*scale,d*scale,0,y) for h,w,d,y in
           [(-21,37,42,-5),(-8,39,44,-6),(3,39,45,-6),(15,37,42,-4),
            (25,34,37,-3),(34,27,28,-1),(40,16,19,1),(42,6,9,3)]]
    shape(rows,lambda i,j:dye if i>8 or i>5 and min(j,21-j)>6 else
          IVORY if i>5 and min(j,21-j)<5 else plumage,22)
    section('Nape feathers')
    for s,side in SIDES:
        for i in range(7):
            a=s*(.25+.41*i)
            feather(spot(rows,a,z-11),spot(rows,a,z-54+8*cos(i),7),
                    10,IVORY if i<4 and k!=2 else RUBY if k==2 and i in (3,4) else dye,
                    None,(cos(a),sin(a),0),(.9*sin(a),-6*cos(a),0))
            feather(spot(rows,a,z-53),spot(rows,a,z-102+4*sin(3*i),5),8,
                    plumage if i%2 else (CHALK,'295064','b59d94',CREAM)[k],
                    None,(cos(a),sin(a),0),(4*sin(a),-4*cos(a),2))
    section(BILL)
    beak=[[(38,19,-9,16),(50,19,-11,19),(59,16,-14,17),(72,13,-21,14),
           (79,9,-27,11),(82,5,-36,8),(80,1,-45,1)],
          [(31,16,-7,14),(48,15,-9,13),(66,12,-11,10),(80,8,-14,7),
           (91,5,-19,5),(100,2,-25,3),(104,.5,-32,.5)],
          [(31,17,-8,16),(45,17,-13,15),(60,14,-16,11),(77,10,-21,8),
           (92,7,-28,6),(100,4,-35,4),(105,.3,-45,.5)],
          [(29,14,-6,9),(45,12,-7,8),(62,10,-8,7),(86,8,-9,6),
           (107,6,-11,5),(126,4,-17,3),(135,.3,-23,.4)]][k]
    bills=(COAL,'ac876c','79635a',INK)
    b.skin([[(w*sin(tau*j/14),-y,z+h+d*cos(tau*j/14)) for j in range(14)]
             for y,w,h,d in beak],lambda i,j:INK if j in (3,10) else
             (GOLD if i<2 and k!=2 else '4b3330') if j in (4,5,6,7,8,9) else bills[k])
    for s,side in SIDES:
        section(BILL)
        orb((s*9,-59,z+(1 if k!=3 else -4)),(2,5,1.8),INK,7,4,(.2,0,0))
        section(GAZE)
        x=24*scale
        y=-4-35*scale
        for dx,dy,dz,r,c,n,m in [(0,1,1,12,RUST if k==3 else '412d25',10,6),
                (.3,-4,.3,10,INK,9,5),(1,-7,0,7.8,'e79731',10,5),
                (1,-10,0,5,'17111e',8,5),(.1,-14,3,1.8,CREAM,6,4)]:
            orb((s*(x+dx),y+dy*.69,z+dz),(r,r*.61,r),c,n,m,(0,0,s*.48))
        pipe([(s*9,y-6,z+6),(s*(x-3),y-3,z+11),(s*(x+9),y+4,z+17),
              (s*(x+15),y+17,z+16)],[2.5,5,4,.9],IVORY if k==3 else dye,6)
        for i in range(3):
            feather((s*(x-8+i*5),y-5+i,z+8+i*2),
                    (s*(x+22+i*6),y+15+i*8,z+15+i*3),4,
                    (COPPER,AUBURN,COAL,CREAM)[k],None,(.33*s,0,1),(0,-5,2))


def start(k):
    b.scale(UNIT[k],1)
    face(k)
    lower(k)
    wings(k)
    return body(k)
