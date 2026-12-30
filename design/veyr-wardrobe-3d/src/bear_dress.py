"""Women's formal and winter dress from Rimewake. X positive on the wearer's left."""
from math import *
from mathutils import Vector
import bear_men as b
from bear_men import SIDES, orb, pipe, band, shape, skin, section, on, paw, xyz
import form

# Cold-store, winter fleece, wedding velvet, auction brocade.
CREAM='f9dfb4'
GOLD='e2aa4d'
FLAX='c79764'
INK='25171d'
RUBY='ad2930'
HENNA='954523'
SILK='fff0d3'
GRAPE='50243e'
LEAF='6c7136'
NAVY='24223b'
SIDES=((-1,'Right'),(1,'Left'))


def petal(p,dx,dz,w,c,back=False):
    x,y,z=p
    t=1 if back else -1
    v=Vector((-dz,0,dx)).normalized()*w
    mid=Vector(p)+Vector((.47*dx,t,.47*dz))
    verts=[p,mid+v,(x+dx,y,z+dz),mid-v,mid+Vector((0,t*2,0))]
    form.mesh([xyz(a) for a in verts],[(i,(i+1)%4,4) for i in range(4)],c)


def bloom(p,r,c,back=False,n=7):
    for j in range(n):
        a=tau*j/n
        petal(p,r*sin(a),r*cos(a),r*.26,c,back)
    x,y,z=p
    orb((x,y+(3 if back else -3),z),(r*.32,3,r*.32),GOLD,6,3)


def sheet(fn,m,n,dye):
    verts=[xyz(fn(i/m,j/n)) for i in range(m+1) for j in range(n+1)]
    faces=[];colors=[]
    for i in range(m):
        for j in range(n):
            k=i*(n+1)+j
            faces.append((k,k+1,k+n+2,k+n+1))
            colors.append(dye(i,j) if callable(dye) else dye)
    form.mesh(verts,faces,colors)


def cord(fn,n,w,dye):
    pipe([fn(j/n) for j in range(n+1)],w,dye,5)


def head(kind,colors,top,height,ear):
    b.scale(height,top)
    dark,light,shade,muzzle=colors
    b.portrait(dark,light,shade,muzzle,shade,INK,breadth=.97,snout=.93,ear_span=ear,brow=2,drop=2)
    for s,side in SIDES:
        section(side+' cheek locks')
        for k in range(5 if kind==1 else 7):
            a=s*(.57+(.415 if kind==1 else .291)*k)
            def lock(w,d,z):return (w*sin(a),-d*cos(a),z)
            pipe([lock(61,67,844),lock(72,79,813),lock(74,77,795),lock(77,80,759+12*cos(k*4))],
                 [4,10,9,.5],dark if k%2 else light,5)
    section('Throat')
    shape([(697,52,54),(722,62,70),(746,62,68),(770,68,70),(797,69,67)],dark,18)


def lower(kind,shoe,trim,heel,stance):
    # The dress conceals the inside of the hips. Support rings turn through knee and ankle.
    for s,side in SIDES:
        section(side+' stocking')
        shape([(62,39,42,s*stance),(94,45,46,s*stance),(131,48,54,s*stance),
               (173,52,55,s*stance),(212,55,57,s*(stance-3)),
               (241,51,59,s*(stance-6),-4),(266,51,58,s*(stance-8),-5),
               (286,54,61,s*(stance-10),-4),(341,55,61,s*65),(393,53,64,s*59),
               (468,51,66,s*56)],INK,12)
        section(side+' boot')
        top=[135,156,98,94][kind]
        def sole(i,a,x,y,z):
            return (x+s*max(0,-y-7)*.12,y,z)
        rows=[(0,49,89,-29),(9,52,94,-29),(17,52,94,-29),(23,52,93,-29),
              (33,50,91,-28),(45,47,83,-24),(54,45,70,-16),(62,43,59,-8),
              (68,42,51,-1),(76,43,50,0),(85,45,51,0),(top-5,49,55,0),(top,50,56,0)]
        shape([(z,w,d,s*stance,y) for z,w,d,y in rows],
              lambda i,j:heel if i==0 or (kind==0 and i<4) else trim if i in (1,11) else shoe,
              16,.81,sole)
        if kind==1:
            section(side+' fleece cuff')
            shape([(top-25,55,60,s*stance),(top-11,60,63,s*stance),(top,57,60,s*stance),
                   (top+3,52,56,s*stance)],CREAM,18,warp=lambda i,a,x,y,z:(x+3*cos(8*a),y,z+3*sin(7*a)))
            bloom((s*stance,-58,107),14,HENNA)
            pipe([(s*stance,-61,91),(s*(stance-9),-59,102),(s*(stance-21),-50,127)],1.9,NAVY)
        if kind==3:
            section(side+' slipper vine')
            for k in (-1,1):
                pipe([(s*(stance+12),-123,27),(s*(stance+12)+k*17,-114,39),
                      (s*(stance+9)+k*23,-99,47),(s*(stance+9)+k*11,-94,50)],2.3,GOLD)
        if kind==0:
            section(side+' platform guard')
            for z in (50,83):
                band([(s*stance-46,-40,z-13),(s*stance-28,-77,z-5),(s*stance,-90,z),
                      (s*stance+26,-75,z-3),(s*stance+47,-36,z-13)],14,3,heel)


def torso(kind,c,accent,fur):
    rows=[(488,128,100),(505,125,95),(530,112,94),(555,106,88),(586,107,94),
          (605,115,106),(628,125,121),(648,132,126),(670,133,117),
          (691,130,103),(711,120,87),(727,89,73),(739,63,61)]
    section('Fitted jacket')
    shape(rows,c,28)
    for s,side in SIDES:
        section(side+' sleeve')
        width=[1.06,1.22,1.04,1.02][kind]
        # Drawn from cuff to shoulder, with separate, continuous elbow and wrist rings.
        sleeve=[(464,35,36,190,-19),(472,37,37,189,-18),(489,38,40,188,-17),
                (503,43,44,187,-14),(518,49,50,185,-12),(541,51,54,182,-8),
                (564,47,51,179,-4),(579,45,50,174,-1),(593,48,53,170,0),
                (608,50,54,165,1),(633,53,57,155,2),(655,56,61,146,1),
                (676,54,60,134,0),(694,48,52,124,0),(712,36,42,114,0),(723,20,29,100,0)]
        def profile(i,a,x,y,z):
            ripple=(sin(a*7+i*.36)*3+sin(i*2.35)*3) if 2<i<12 else 0
            if kind==0 and i<8:
                # The rigid forearm shell ends below the elbow. Ease the lining
                # inside its lip even on the more steeply tilted inner loops.
                cx=s*sleeve[i][3]
                cy=sleeve[i][4]
                return cx+(x-cx)*.86,cy+(y-cy)*.86,z+s*(x-cx)*.08
            return x+ripple*sin(a),y-ripple*cos(a),z+s*(x-s*sleeve[i][3])*.20
        shape([(z,w*width,d*width,s*x,y) for z,w,d,x,y in sleeve],
              lambda i,j:accent if i in (0,2) else (('9c2926','2c2d4b','651b29','552b42')[kind] if i in (5,8,11) else c),
              18,warp=profile)
        section(side+' paw')
        paw(s,195 if kind==1 else 191,-20,462,fur,INK,.94)
    return rows


def skirt(kind,c,dark,trim,hem,radius,depth,tail_z,tail_dye):
    # Separate darts on both sides of the rear slit leave the tail room to lift.
    for s,side in SIDES:
        section(side+' dress panel')
        def point(t,u,extra=0):
            a=u*(pi-(.16+.075*t if kind==1 else 0))
            fit=sin(t*pi*.5)**.77
            w=115+(radius-115)*fit
            d=99+(depth-99)*fit
            flare=(.95+5*t)*cos(20*a) if kind in (2,3) else 2*sin(12*a+t)
            if kind==0:flare+=4.2*cos(t*tau*7)
            w+=extra+flare
            d+=extra+flare
            z=534-(534-hem)*t
            if kind in (0,1):z+=min(t*6,(1-t)*7,1)*abs(sin(a))*42
            if kind==1:z-=9*t*cos(a)
            return s*w*sin(a),-d*cos(a),z
        def dye(i,j):
            if kind in (0,1):return dark if i%4==3 else c
            if kind==2 and i in (9,11):return trim
            return dark if j%2 else c
        m,n=(28,16) if kind==0 else (15,21) if kind==1 else (12,40)
        sheet(point,m,n,dye)
        section(side+' dress piping')
        if kind in (0,1):
            for i in range(1,7):
                cord(lambda u:point(i/7,u,1),14,1.6,dark)
            cord(lambda t:point(t,1,1),12,2.4,trim)
        cord(lambda u:point(1,u,1),n,2,trim)
        if kind==0:
            cord(lambda t:point(t,0,2),18,4,INK)
            for u in (.21,.68):
                cord(lambda t:point(.09+.79*t,u+.05*t,3),17,4,INK)
            for u in (.18,.82):
                section(side+' hem plate')
                sheet(lambda t,v:point(.807+.186*t,u+.116*(v-.5),7),4,4,
                      lambda i,j:CREAM if (i+j)%3 else 'd1b097')
                cord(lambda t:point(.848+.105*t,u+.038,11),5,4,INK)
                section('Amber strips')
                cord(lambda t:point(.852+.10*t,u+.039,14),5,2.4,'ffba45')
            section(side+' foil insert')
            sheet(lambda t,v:point(.12+.54*t,.21+.028*t+.067*v*sin(.26+t*pi*.81),6),7,3,
                  lambda i,j:('93557b','678898','594577','b16257')[(i+2*j)%4])
        if kind==1:
            section(side+' riding braid')
            for edge in (0,.97):
                sheet(lambda t,u:point(t,edge+.028*u,4),33,2,
                      lambda i,j:(CREAM,RUBY,CREAM,'476188')[(i+j)%4])
            sheet(lambda t,u:point(.935+.064*t,u,4),2,44,
                  lambda i,j:(CREAM,RUBY,CREAM,'476188')[(i+j)%4])
            for i in range(4):
                t=.23+i*.18
                p=point(t,.901,7)
                bloom(p,14,'ea7134',True,6)
            cord(lambda t:point(.13+.78*t,.89+.031*sin(t*tau*3),6),20,2.3,FLAX)
        if kind==2:
            section(side+' hem flowers')
            for j in range(12):
                u=(j+.5)/12
                bloom(point(.84,u,7),12,RUBY,u>.5,6)
    section('Short tail')
    if kind==1:
        section('Vent lining')
        sheet(lambda t,v:((2*v-1)*(24+26*t),91+55*sin(t*pi/2),521-338*t),8,5,NAVY)
        section('Short tail')
    anchor=[128,131,117,129][kind]
    orb((0,anchor,tail_z),(22,31,26),tail_dye,13,7)
    for k in range(5):
        a=tau*k/5
        pipe([(12*sin(a),anchor+17,tail_z+14*cos(a)),(14*sin(a),anchor+22,tail_z+11*cos(a)),
              (12*sin(a),anchor+21,tail_z-26+4*cos(a))],[5,7,.6],tail_dye,5)


def clearance(width):
    # Shift the relaxed forearms outwards, keeping the top of each sleeve seated.
    for sign,side in SIDES:
        for name in (' sleeve',' paw',' forearm plate',' riding cuff',' sleeve bloom'):
            key=side+name
            if key not in form._parts:continue
            verts=form._parts[key][0]
            for i,(x,y,z) in enumerate(verts):
                t=max(0,min(1,(670-z/b.unit)/150))
                verts[i]=(x+sign*t*t*(3-2*t)*width*b.unit,y,z)
