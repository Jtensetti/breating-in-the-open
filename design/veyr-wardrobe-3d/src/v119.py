"""Free Fall. Matched hip ballast and a right knee linkage."""
from math import *
import form
import elf_women as e
from form import section, loft, ball, curve, box, mat
from fox_men import stripe, ellipse, patch, grid, SIDES, metres, ring

ORANGE='e4651e'
RUSSET='9e351d'
OCHRE='ffab4a'
GRAPHITE='302832'
INK='201b21'
ELBOW='544038'
HIDE='432f29'
CLOTH='78675e'
SKIN='ac5938'
LOCK='281b1a'
EMBER='bd4b2b'
METAL=mat('Weathered gunmetal','716966',.72,.44)
BRASS=mat('Latch pin','d58d4c',.66,.35)


def head():
    e.face(0)
    for name in list(form._parts):
        if name not in ('Nape','Cheeks and nose bridge','Brows and mouth','Combed hair'):
            del form._parts[name]
            continue
        p,f,c,_=form._parts[name]
        p[:]=[(x*.93,y*.95,765+(z-770)*.9) for x,y,z in p]
        c[:]=[LOCK if col==e.HAIR[0] else SKIN if col==e.SKIN[0] else col for col in c]
    locks=form._parts['Combed hair'][0]
    locks[:]=[(x,y*(.58+.42*min(1,max(0,(z-788)/36))) if y>0 else y,z) for x,y,z in locks]
    section('Swept locks')
    ball((0,43,861),(32,30,31),LOCK,19,10)
    for s,side in SIDES:
        section('Swept locks')
        for q in range(10):
            curve([(s*(41-4*q),-24-2*q,809+6*q),(s*(43-2.8*q),-8,831+5*q),
                   (s*(38-2.1*q),28,849+4*q),(s*(22-q),51,863+2*q)],[4,6,6,3],
                  [LOCK,'412729','57241c'][q%3])
        curve([(s*37,-21,840),(s*46,-27,812),(s*43,-19,796),(s*48,-23,765)],
              [2.4,1.9,1.1,.24],LOCK)
        section(side+' ear')
        ball((s*39,-2,803),(8,9,13),SKIN)
        stripe([(s*38,-7,809),(s*48,-4,815),(s*65,3,830)],[8,6,.34],SKIN)
        for q in range(3):ball((s*(43+3*q),-7,797+7*q),3.7-q*.5,BRASS)
        section(side+' feelers')
        for j in range(3):
            pts=[(s*25,-11,857),(s*42,-23,879-j*11),(s*(68+j*5),-44,884-j*24),
                 (s*(90-j*5),-61,871-j*28),(s*(97-j*17),-71,848-j*34)]
            curve(pts,[1.95,1.44,1.1,.89,.58],EMBER,7,5)
            ball(pts[-1],(1.7,1.8,3),OCHRE)
    section('Plait')
    def plait(a,t,d):
        return d*cos(a),57+39*sin(pi*t*.75)**.43+d*sin(a),875-408*t
    for i in range(3):
        path=[plait(t*56+i*tau/3,t,14-11*t) for t in (j/142 for j in range(143))]
        stripe(path,[15-11*j/142 for j in range(143)],[LOCK,'442823','251b20'][i],9)
    section('Rust ribbons')
    for t in [.038,.202,.452,.714,.924]:
        for j in range(3):
            stripe([plait(a,t+.014*cos(a)+j*.009,27-21*t)
                    for a in (k*tau/20 for k in range(20))],3,EMBER if j!=1 else RUSSET,7,True)
    for s in (-1,1):
        curve([(0,110,603),(s*11,117,565),(s*7,124,531),(s*15,120,520)],
              [5,4,3,1],EMBER)


def halter():
    body,seam=e.blouse(2,SKIN,[1,.97,.88,.79,.78,.8,.76,.75,.73,.86,.81,.81,.74,.66,.68,.71,.68,.67,.67])
    p,f,c,_=form._parts['Shoulders and continuous sleeves']
    c[:]=[SKIN]*len(c)
    def contour(x,y,z):
        if y<0:
            y+=exp(-((z-661)/16)**2)*7-6*exp(-((abs(x)-29)/24)**2-((z-674)/32)**2)
        return x,y,z
    p[:294]=[contour(*v) for v in p[:294]]
    for s,side in SIDES:
        p,f,c,_=form._parts[side+' hand']
        c[:]=[SKIN]*len(c)
        section(side+' halter')
        def line(t,u):
            z=609+134*t
            a=.036+.255*sin(t*pi)+.31*t*t
            b=1.46-.49*t+.3*cos(pi*t)
            return contour(*ellipse(body,s*(a+(b-a)*u),z,6))
        rows=[[line(i/29,j/22) for j in range(23)] for i in range(30)]
        patch(rows,lambda i,j: INK if j<2 or j>=20 else GRAPHITE)
        for path in (rows[0],[r[0] for r in rows],[r[-1] for r in rows],[r[13] for r in rows]):
            stripe(path,1.8,ELBOW)
        for j in (0,1):
            z=612+27*j
            stripe([ellipse(body,s*(.94+.14*i),z+sin(i*.18)*10,6)
                    for i in range(16)],5.4,HIDE,8)
            box(ellipse(body,s*1.04,z,9),(16,7,16),BRASS,2,(0,0,s*1.08))
            ball(ellipse(body,s*1.04,z,13),4,HIDE)
        stripe([line(1,.5),(s*21,-25,752),(s*24,-2,756),(s*24,23,752),(s*14,31,735)],
               9,GRAPHITE,8)
    section('Halter back')
    for s in (-1,1):
        stripe([ellipse(body,pi+s*(.14+.09*t),615+t*124,3)
                for t in (i/20 for i in range(21))],7,GRAPHITE,8)
    section('Orange ties')
    ball((0,-59,612),(9,9,10),ORANGE)
    for s in (-1,1):
        curve([(0,-60,612),(s*20,-63,608),(s*25,-65,596),(s*9,-66,597),(0,-61,610),
               (s*5,-62,594),(s*10,-61,555-10*s)],[4,3,2.4,2.5,3,2.5,1.8],ORANGE,7)
        ball((s*10,-61,555-10*s),(2.6,2.6,6),BRASS)


RED='912637'
FLAP='b04149'
IVORY='fff1de'
TAPE='d0b999'


def shorts():
    e.feet(2,IVORY,GRAPHITE,ELBOW)
    p,f,c,_=form._parts['Joined seat and folded trousers']
    for i,(x,y,z) in enumerate(p):
        t=max(0,min(1,(407-z)/145))
        p[i]=x+copysign(21*t,x),y,z
    for i,face in enumerate(f):
        h=sum(p[j][2] for j in face)/len(face)
        c[i]=SKIN if h<351 else IVORY
    section('Waist facing')
    waist=[(419,96,72,0,3),(450,94,72,0,3),(475,87,68,0,3),
           (495,82,64,0,3),(520,74,60,0,3),(538,65,56,0,3)]
    for z in (526,537):ring(waist,z,2,TAPE,32)
    stripe([ellipse(waist,0,z,1) for z in range(420,539,6)],1.5,TAPE)
    ball((0,-55,530),5,BRASS)
    for s,side in SIDES:
        del form._parts[side+' shoe']
        section(side+' pouch')
        def at(x,y,z):return s*x,y,z
        box(at(82,-25,462),(44,68,73),RED,9,(.03,-.29*s,-.69*s))
        box(at(93,-39,466),(33,68,68),FLAP,7,(.03,-.29*s,-.69*s))
        box(at(98,-43,464),(26,60,61),RED,6,(.03,-.29*s,-.69*s))
        def hardware(y,z):
            return form._place([(13.5*s,y,z)],at(98,-43,464),(.03,-.29*s,-.69*s))[0]
        loop=[hardware(y,z) for y,z in [(-24,24),(24,24),(24,-24),(-24,-24)]]
        stripe(loop,2.7,HIDE,7,True)
        stripe([loop[0],loop[2]],3,ELBOW)
        ball(hardware(0,0),5,BRASS)
        for z in (479,507):
            stripe([ellipse(waist,s*(.55+i*.075),z+15*i/22,5) for i in range(23)],7,RED,7)
            box(ellipse(waist,s*.67,z+2,9),(19,7,15),METAL,2,(0,0,s*.71))
            ball(ellipse(waist,s*.67,z+2,13),4,BRASS)
        section(side+' thigh straps')
        for z,w,d,x in ([(353,39,45,56),(330,36,41,59),(283,29,33,66)] if s<0
                        else [(353,39,45,56),(307,32,38,62),(267,27,32,69)]):
            stripe([at(x+w*sin(a),-5-d*cos(a),z+s*6*sin(a)) for a in (j*tau/22 for j in range(22))],
                   4 if z==353 else 7,TAPE if z==353 else HIDE,8,True)
            if z!=353:box(at(x+w*.68,-d*.79,z),(18,8,15),METAL,2,(0,0,s*.77))
        if s>0:
            box((66,-42,287),(37,12,38),TAPE,4)
        else:
            section('Right knee brace')
            for path in [[(101,-24,436),(105,-16,341),(96,-18,285),(92,-8,244)],
                         [(92,-8,244),(94,12,309),(99,15,377),(98,-24,413)],
                         [(96,14,304),(104,-17,344)],[(94,-15,277),(99,17,332)]]:
                stripe([at(*q) for q in path],7,ELBOW,8)
                stripe([at(x+5,y,z) for x,y,z in path],2.6,METAL,6)
            for x,y,z in [(101,-24,430),(105,-16,340),(92,-8,244),(96,14,304)]:
                ball(at(x+3,y,z),(6,12,12),HIDE)
                ball(at(x+8,y,z),5,BRASS)
        section(side+' gaiter')
        rows=[(65,20,24,s*69,2),(81,22,25,s*69,1),(102,19,22,s*69,0),
              (112,22,24,s*69,0),(127,21,24,s*69,0),(141,23,28,s*69,0),(148,24,29,s*69,0)]
        loft(rows,TAPE,18,6,.04)
        for z in (91,109,118,144):ring(rows,z,2.9,IVORY)
        section(side+' jump shoe')
        def foot(x,y,z):
            return at(69+x-y*.17,y,z)
        data=[(0,27,64,-32),(7,32,68,-32),(15,32,67,-32),(21,30,66,-31),
              (31,30,61,-27),(38,28,47,-15),(57,26,34,-8),(81,26,26,0)]
        grid([[foot(w*sin(j*tau/20),y-d*cos(j*tau/20),z) for j in range(20)] for z,w,d,y in data],
             lambda i,j: INK if i<1 else '795235' if i in (1,3) else RED if j in (5,6,7,12,13,14) else HIDE)
        for k in range(6):
            y=-81+k*18
            box(foot(0,y,5),(56 if k>0 else 47,11,10),INK,2,(0,0,s*.17))
        for i in range(4):
            stripe([foot(-21,-63+11*i,29+i*6),foot(0,-62+11*i,39+10*i),
                    foot(22,-49+11*i,32+i*8)],3.3,ORANGE,7)
        stripe([foot(-9,25,68),foot(-8,37,96),foot(9,37,96),foot(9,26,68)],4,RED)
        box(foot(0,25,49),(39,10,26),RED,3)


def build():
    head()
    halter()
    shorts()
    from orchard_flight import wings
    wings('V119',38,43,688,1)
    metres(1.75)
