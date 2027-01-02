"""Birdfolk men. Widened jacket and shorter neck, feather groups shared across the three cuts."""
from math import *
from mathutils import Vector as V
import form
import bear_men as b
from bear_men import shape, pipe, orb, on, section
from bear_dress import SIDES, sheet, petal, cord, bloom
from fox_men import Panels
from bird_women import box,spot,stroke,feather,TOES,STEP,UPPER,LOWER,NECK,GAZE,BILL

IDS=('V114','V314','V414')
HIP=(475,472,478)
KNEE=(267,258,245)
ANKLE=(109,115,98)
STANCE=(63,59,61)
EYE=(828,824,842)
WAIST=(548,544,557)
UNIT=tuple(h/(eye+39) for eye,h in zip(EYE,(1.98,1.94,1.99)))
GOLD='e2ab52'
STRAW='ffce73'
INK='1f1923'
INDIGO='212645'
CREAM='fff1d2'
IVORY='f8e6d3'
FLAX='ceb095'
RUST='9e4023'
COPPER='cc7440'
RUBY='ac1721'
PLUM='522942'
COAL='373139'
SLATE='564f57'
AUBURN='844121'
LEATHER='754b31'
CHAR='413035'
BLUE='1f5ab5'
FLIGHT=[
    ('202539','283967',BLUE,'377ed3','1c1c2b','373548'),
    ('34242a','513535','fff0d6','fac899','b65629','e48947'),
    ('1e1d24','2d343b','334147','4a5853','21313b','465557')]


def jacket(k):
    z=WAIST[k]
    return [(z+h,r,d,0,y) for h,r,d,y in [
        (-30,80,61,1),(-9,78,59,1),(3,72,56,1),(19,69,55,1),(41,69,56,1),
        (65,74,60,-2),(88,82,66,-6),(105,85,69,-6),(120,87,68,-5),
        (136,88,60,-1),(155,86,52,1),(166,57,44,0),(173,33,32,0)]]


def body(k):
    coat=jacket(k)
    color=('48393b','392628',INDIGO)[k]
    cover=FLIGHT[k][4]
    shell=Panels()
    loops=[]
    for i,(z,*_) in enumerate(coat):
        row=shell.loop(b.xyz(spot(coat,tau*j/24,z)) for j in range(24))
        if i:
            def dye(j):
                if k==1 and 2<j<21:return 'bb9d80'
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
                return b.xyz((s*(x+9+w*sin(a)),(116-h)*.065-d*cos(a),WAIST[k]+h+tilt*sin(a)))
            row=shell.loop(ring(tau*m/16) for m in range(16))
            shell.join(prev,row,('77594b',FLAX,GOLD)[k] if j==0 else cover)
            prev=row
        shell.face(row,cover)
    section(UPPER)
    shell.emit()
    return coat


def toes(k):
    scale=('553b32','94623d','40312f')[k]
    shade=('7e5948','c58b58','715349')[k]
    for s,side in SIDES:
        stance=STANCE[k]
        for j,(dx,y) in enumerate(STEP):
            section(side+' '+TOES[j])
            p=V((s*stance,4,21))
            v=V((s*dx,y,0))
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
    pants=('4c3938','5d6272','f6e5c7')[k]
    width=(89,98,93)[k]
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
        [(142,17,18),(174,19,21),(224,21,24),(255,22,25),(267,22,25),
         (282,24,28),(310,32,36),(355,38,44),(380,42,49),(405,42,53)],
        [(197,27,26),(205,36,37),(221,53,53),(246,58,62),(258,60,63),
         (271,59,63),(303,58,64),(334,56,62),(360,53,59),(390,48,57),(406,46,54)],
        [(163,22,25),(174,31,34),(190,46,50),(220,52,58),(233,54,60),
         (245,54,61),(258,54,61),(280,53,61),(330,51,60),(366,48,57),(406,45,54)]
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
            bag=k>0 and z>=profile[0][0]
            x=stance+(40-stance)*min(1,max(0,(z-knee)/(hip-knee)))
            y=4+9*exp(-((z-ankle)/32)**2)-11*exp(-((z-knee)/58)**2)
            def point(a):
                r=1+(.091 if bag else .015)*sin(6*a+z*.059)
                return b.xyz((s*max(1.5,x+w*r*sin(a)),y-d*r*cos(a),z))
            row=shell.loop(point(tau*(j-2)/16) for j in range(16))
            shell.join(prev,row,pants if bag else scale if i%2 else shade)
            prev=row
        shell.face(row,scale)
    section(LOWER)
    shell.emit()


def barred(start,tip,width,axis,bend,bands,offset=0):
    """Continuous folded vane with transverse bars in the same colour grid."""
    a,d=V(start),V(tip)-V(start)
    across=V(axis).normalized()
    normal=across.cross(d).normalized()
    verts=[]
    for i in range(len(bands)+1):
        t=i/len(bands)
        v=a+d*t+V(bend)*sin(t*pi)
        r=width*(.03+.97*sin(pi*(.085+.915*t))**.61)
        for side in (-1,0,1):
            p=v+side*r*across+normal*(1-abs(side))*r*.35
            p.z+=r*abs(side)*.46+offset*sin(t*pi)
            verts.append(b.xyz(p))
    form.mesh(verts,[(i,i+1,i+4,i+3) for i in range(len(verts)-3) if i%3!=2],
              [c for c in bands for _ in range(2)])


def wings(k):
    z=WAIST[k]
    dark,base,vanes,tip,coat,warm=FLIGHT[k]
    for s,side in SIDES:
        section(side+' coverts')
        for j in range(3):
            for i in range(6):
                a=i/5
                x=91+29*a+j*13
                y=-23+a*47
                feather((s*x,y*.74,z+142-j*30-7*a),(s*(x+35+12*a),y*1.56,z+54-j*33-19*a),
                        16,coat if (j+i)%2==0 else warm,base if k==1 else vanes if j==2 else warm,
                        (.7*s,1,0),(s*11,-6,7))
        for j in range(3):
            for i in range(5):
                x=90+19*j+i*8
                y=27+8*cos(.65*i)+4*j
                feather((s*x,y*.72,z+132-41*j-7*i),(s*(x+30),y+9,z+25-61*j-9*i),
                        17,coat if j==0 else warm if j==1 else vanes,base if j==2 else None,
                        (s*1,-.28,0),(s*4,11,0))
        for i in range(5):
            section(side+' fan '+str(i))
            a=i/4
            x=175+41*a
            y=-37+75*a
            for j in range(2):
                start=(s*(145+14*a+10*j),y*.56,z-6-j*12)
                end=(s*(x+5*j),y+9*j,z-210-67*a+10*j+7*sin(13*a))
                axis=(s*.86,1,0)
                bow=(s*(13+5*a),1,0)
                if k==1:
                    barred(start,end,22,axis,bow,[tip,base,vanes,dark,tip,base,dark],5*i)
                    barred((s*(118+27*a+12*j),y*.65,z+73-j*31),
                           (s*(x-3+9*j),y+5*j,z-64-46*a-j*17),19,axis,bow,
                           [warm,base,tip,dark,vanes],3*i)
                else:
                    feather(start,end,22,base if j else dark,dark,axis,bow)
                    feather((s*(118+27*a+12*j),y*.65,z+73-j*31),
                            (s*(x-3+9*j),y+5*j,z-64-46*a-j*17),
                            19,vanes if j else base,tip if j else vanes,axis,(s*9,0,0))
    for j in (-1,0,1):
        section('Tail fan '+str(j))
        for i in range(4):
            a=j+(i-1.5)*.24
            for layer in range(3):
                y=(126,145,183)[k]+layer*7
                start=(a*20,66+layer,z-6)
                end=(a*(49,59,69)[k],y,z-(344,360,485)[k]+layer*(74,73,93)[k]+48*abs(a))
                if k==1:
                    barred(start,end,20,(1,0,0),(a*4,12,7),
                           [warm,dark,tip,dark,vanes,base,tip,dark,vanes,base][:10-layer*2])
                else:
                    feather(start,end,20,((dark,base,dark),(base,dark,vanes),(base,dark,vanes))[k][layer],(tip if k==0 else base),
                            (1,0,0),(4*a,13,8))


def face(k):
    z=EYE[k]
    waist=WAIST[k]
    scale=(1.16,1.08,1.19)[k]
    dye=('242332','cc6527','1c2f35')[k]
    plumage=('242332',IVORY,'203236')[k]
    section(NECK)
    rows=[(waist+144,29,30,0,-1),(waist+166,32,31,0,1),(waist+184,29,30,0,1),
          (waist+201,29,30,0,3),(z-68,29,32,0,4),(z-46,30,35,0,4),(z-33,29,35,0,-2)]
    rows+=[(z+h,w*scale,d*scale,0,y) for h,w,d,y in
           [(-21,37,42,-5),(-8,39,44,-6),(3,39,45,-6),(15,37,42,-4),
            (25,34,37,-3),(34,27,28,-1),(40,16,19,1),(42,6,9,3)]]
    shape(rows,lambda i,j:dye if i>8 or i>5 and min(j,21-j)>6 else
          (dye,IVORY,GOLD)[k] if i>5 and min(j,21-j)<5 else plumage,22)
    section('Nape feathers')
    for s,side in SIDES:
        for i in range(7):
            a=s*(.25+.41*i)
            feather(spot(rows,a,z-11),spot(rows,a,z-54+8*cos(i),7),
                    10,(COAL,IVORY,GOLD)[k] if i<3 else dye,
                    None,(cos(a),sin(a),0),(.9*sin(a),-6*cos(a),0))
            feather(spot(rows,a,z-53),spot(rows,a,z-102+4*sin(3*i),5),8,
                    plumage if i%2 else ('353646','ffddb5','37454c')[k],
                    None,(cos(a),sin(a),0),(4*sin(a),-4*cos(a),2))
    section(BILL)
    beak=[[(38,19,-9,16),(50,20,-11,19),(63,17,-14,17),(80,14,-20,15),
           (99,10,-29,11),(111,6,-39,8),(117,1,-57,1)],
          [(31,16,-7,14),(48,16,-9,14),(66,12,-11,10),(85,10,-14,8),
           (104,8,-20,6),(117,7,-27,4),(130,5,-36,3),(141,3,-49,2),(149,.5,-64,.5)],
          [(39,17,-5,13),(55,16,-5,14),(74,12,-4,9),(107,9,-3,8),
           (124,8,2,8),(136,8,2,9),(143,5,-4,8),(145,3,-13,6),(144,1,-23,.4)]][k]
    bills=(COAL,'614238','b69e89')
    b.skin([[(w*sin(tau*j/14),-y,z+h+d*cos(tau*j/14)) for j in range(14)]
             for y,w,h,d in beak],lambda i,j:INK if j in (3,10) else
             ('534035','593b30','d2852b')[k] if j in (4,5,6,7,8,9) else bills[k])
    for s,side in SIDES:
        section(BILL)
        orb((s*8,-56,z+(4,1,6)[k]),(2,5,1.8),INK,7,4,(.2,0,0))
        section(GAZE)
        x=24*scale
        y=-4-35*scale
        for dx,dy,dz,r,c,n,m in [(0,1,1,12,RUST if k==1 else '412d25',10,6),
                (.3,-4,.3,10,INK,9,5),(1,-7,0,7.8,('ffb31e','f88c27','24bcda')[k],10,5),
                (1,-10,0,5,'17111e',8,5),(.1,-14,3,1.8,CREAM,6,4)]:
            orb((s*(x+dx),y+dy*.69,z+dz),(r,r*.61,r),c,n,m,(0,0,s*.48))
        pipe([(s*9,y-6,z+6),(s*(x-3),y-3,z+11),(s*(x+9),y+4,z+17),
              (s*(x+15),y+17,z+16)],[2.5,5,4,.9],GOLD if k==2 else dye,6)
        for i in range(3):
            feather((s*(x-8+i*5),y-5+i,z+8+i*2),
                    (s*(x+22+i*6),y+15+i*8,z+15+i*3),4,
                    (SLATE,'fbc093',GOLD)[k],None,(.33*s,0,1),(0,-5,2))


def crest(k):
    z=EYE[k]
    section('Swept crest')
    for i in (-1,0,1):
        feather((i*9,-37,z+22),(i*24,137-29*abs(i),z+(56,42,29)[k]-21*abs(i)),
                17,('2c2e43','ec8b37','f0eadc')[k],(BLUE,INK,CREAM)[k],(1,0,0),(0,0,23))
    for s,side in SIDES:
        for i in range(13):
            h=i/12
            for j in range(2):
                start=(s*(4+32*h),-34+38*h+j*15,z+24-35*h)
                end=(s*(11+(49,43,57)[k]*h),(98,117,128)[k]+24*sin(pi*h)-49*h+j*16,
                     z+(65,46,26)[k]-(100,62,80)[k]*h+13*sin(23*h+j)+4*j)
                color=[(INK,'25273a',SLATE),('e1823d','ff9442','b94d1f'),(IVORY,'fdfbf5','eee2db')][k]
                feather(start,end,10+4*j,color[(i+j)%3],
                        (BLUE if j and 2<i<8 else COAL,INK,CREAM)[k],
                        (s*(1-h),-.4*h,h),(s*12,6,(24,16,24)[k]))


def collar(k):
    z=WAIST[k]
    section('Shield collar')
    for s,side in SIDES:
        def point(t,u,delta=0):
            a=s*(pi*u+(.12+t*.3)*(1-u))
            h=z+136+21*u+t*((30,27,19)[k]+(71,61,44)[k]*sin(2.34*u))
            w=45+(42,37,17)[k]*t-2*delta
            d=73-24*u+13*t-delta
            return V((w*sin(a),-(d-12*(1-t))*cos(a),h))
        outer=('574445','b99a81',INDIGO)[k]
        inner=('722c67','ddbc99','30304b')[k]
        sheet(point,6,12,outer)
        sheet(lambda t,q:point(t,q,2),6,12,inner)
        cord(lambda q:point(1,q,1),12,2.6,('a17a65',RUST,GOLD)[k])
        cord(lambda q:point(q,0,1),6,2.6,('a17a65',RUST,GOLD)[k])


def corner(k,s,t,u,pad=0):
    """Side half of a split robe, from front edge (u = 0) to back vent (u = 1)."""
    z=WAIST[k]
    a=(.135,.51,.22)[k]+t*(.33,.18,.19)[k]
    edge=(2.65,2.61,2.54)[k]-(.23,.37,.27)[k]*t
    angle=a+(edge-a)*u
    depth=(370,296,465)[k]+(21,62,50)[k]*sin(3.1*u)-((45,105,171)[k]*(1-u)**3)
    h=z-3-t*depth+t**3*(18,31,21)[k]*sin(2*pi*u+.53)
    v=(1-t)**3
    r=2.8*sin(u*22+3*t)*t+pad
    w=(81*v+(1-v)*(121,145,143)[k]+(23,8,36)[k]*t*t+r)
    d=(68*v+(1-v)*(104,137,126)[k]+16*t+r)
    return V((s*w*sin(angle),-d*cos(angle),h))


def start(k):
    b.scale(UNIT[k],1)
    face(k)
    crest(k)
    lower(k)
    wings(k)
    rows=body(k)
    collar(k)
    return rows
