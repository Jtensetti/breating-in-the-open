"""Crane Runway Inspector. Cross-cut oilskin over a sleeveless work top."""
from math import *
import form
import elf_women as e
from form import section, loft, ball, curve, box, mat
from fox_men import stripe, ellipse, patch, grid, SIDES, metres

ORANGE='e4651e'
RUSSET='9e351d'
OCHRE='ffab4a'
GRAPHITE='302832'
INK='201b21'
ELBOW='544038'
HIDE='432f29'
CLOTH='78675e'
SKIN='985435'
LOCK='7a2c1c'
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
    section('Rope bun')
    ball((0,40,883),(48,42,45),LOCK)
    for j in range(19):
        a=tau*j/19
        pts=[]
        for i in range(19):
            u=i/18*pi
            b=a+.84*u
            pts.append((52*sin(u)*sin(b),40-45*sin(u)*cos(b),883-45*cos(u)))
        stripe(pts,[6+2*sin(i*.7+j) for i in range(19)],[LOCK,'9d3721','57241c',EMBER][j%4],8)
    for s,side in SIDES:
        section('Swept locks')
        for q in range(8):
            curve([(s*(41-4*q),-24-2*q,809+6*q),(s*(43-2*q),-8,831+5*q),
                   (s*(38-2*q),28,849+4*q),(s*(27-q),48,866+4*q)],[4,6,6,3],
                  [LOCK,EMBER,'57241c'][q%3])
        section(side+' ear')
        ball((s*39,-2,803),(8,9,13),SKIN)
        ball((s*43,-7,797),(4,4,5),BRASS)
        section(side+' feelers')
        for j in range(3):
            pts=[(s*28,-11,860),(s*48,-23,877-j*7),(s*(76+j*5),-44,881-j*15),
                 (s*(98+j*7),-61,862-j*16),(s*(102+j*6),-71,841-j*16)]
            curve(pts,[2,1.42,1.05,.86,.63],EMBER,7,5)
            ball(pts[-1],(1.7,1.8,3),OCHRE)
        section('Smoke glasses')
        def g(a):
            x=22+18*sin(a)
            return s*x,-59+.009*x*x,816+10*cos(a)+.11*x
        frame=[g(tau*j/22) for j in range(22)]
        stripe(frame,1.85,METAL,6,True)
        ball((s*22,-54,818),(18,3,10),'48333b',18,8,(0,-.08*s,.34*s))
        stripe([g(pi*.5),(s*45,-25,821),(s*43,5,818),(s*41,10,810)],2,GRAPHITE)
        stripe([g(-pi*.5),(0,-58,819)],2,BRASS)
        stripe([(s*12,-60,819),(s*17,-59,824),(s*27,-56,825)],.73,'b3b0bb')


def uniform():
    body,seam=e.blouse(2,ORANGE,[1,1,1,.96,.96,1.08,.88,.95,.77,1,.94,1.03,.82,.86,.78,.85,.77,.71,.72])
    p,f,c,_=form._parts['Shoulders and continuous sleeves']
    for i,face in enumerate(f):
        if max(face)>=294:
            band=((max(face)-294)//16)%19
            c[i]=ORANGE if band<13 else GRAPHITE if band not in (15,16) else RUSSET
        else:
            x,y,z=[sum(p[v][k] for v in face)/len(face) for k in range(3)]
            c[i]=SKIN if z>690 or z<615 else GRAPHITE
    for i,(x,y,z) in enumerate(p[:294]):
        if y<0 and z>610:
            p[i]=(x,y-14*exp(-((abs(x)-26)/21)**2-((z-663)/27)**2),z)
    for s,side in SIDES:
        name=side+' hand'
        points,faces,cols,_=form._parts[name]
        for i,face in enumerate(faces):
            cols[i]=HIDE if min(points[j][2] for j in face)>402 else SKIN
        section(side+' sleeve keepers')
        for i in (4,13,16):
            stripe([seam(s,i,j,1) for j in range(16)],2.3,GRAPHITE,6,True)
        patch([[seam(s,i,j,2) for j in range(2,7)] for i in (4,5,6)],ELBOW)
        stripe([seam(s,i,2,1.7) for i in range(1,14)],1.35,RUSSET)
        section(side+' lapel')
        def lap(t,u):
            z=512+233*t
            a=.036+(.87*sin(pi*t*.75)**1.28 if t>0 else 0)
            a*=min(1,max(0,(z-557)/97))
            a=a+(pi-a)*u
            d=6+14*exp(-((z-664)/29)**2-((a-.7)/.42)**2)
            return ellipse(body,s*a,z,d+max(0,540-z)*.34)
        rows=[[lap(i/28,j/32) for j in range(33)] for i in range(29)]
        patch(rows,lambda i,j:GRAPHITE if j==0 else ORANGE if j!=31 else RUSSET)
        stripe([r[0] for r in rows],2,METAL)
        stripe([r[1] for r in rows],1.3,OCHRE)
        for j in [9,20,27]:
            stripe([r[j] for r in rows],1.25,RUSSET)
        section(side+' belt catches')
        for z in (551,592):
            stripe([ellipse(body,s*(.63+j*.119),z,9) for j in range(16)],6,HIDE,8)
            x,y,_=ellipse(body,s*1.03,z,14)
            box((x,y,z),(19,7,19),METAL,2,(0,0,s*.94))
            ball((x+4*s,y-3,z),(4,4,4),BRASS)
    section('Slider')
    box((0,-55,554),(13,9,17),METAL,2)
    box((0,-62,538),(8,6,21),METAL,2,(.2,0,0))
    section('Collar stand')
    def inner(t,a):
        w=47+9*t
        return w*sin(a),-(46+6*t)*cos(a),695+77*t-18*cos(a)
    patch([[inner(i/12,.71+(tau-1.42)*j/48) for j in range(49)] for i in range(13)],RUSSET)
    for k in range(3):
        section(['Lower storm collar','Middle storm collar','Upper storm collar'][k])
        def collar(t,u):
            a=.71+(tau-1.42)*u
            # The rear is cut high to accommodate two independent pivots per wing.
            w=48+(86-16*k)*t
            d=43+(50-7*k)*t
            z=727+14*k+(k*31-42)*t-19*cos(a)+8*max(0,-cos(a))
            return w*sin(a),-d*cos(a),z
        rings=[[collar(i/8,j/48) for j in range(49)] for i in range(9)]
        patch(rings,lambda i,j: RUSSET if i in (0,6) else ORANGE)
        for line in (rings[-1],[r[0] for r in rings],[r[-1] for r in rings]):
            stripe(line,2.25,ELBOW)
            stripe([(x,y,z+1.6) for x,y,z in line],1,OCHRE)


def lower():
    e.feet(2,CLOTH,GRAPHITE,ELBOW)
    legs=form._parts['Joined seat and folded trousers'][0]
    for i,(x,y,z) in enumerate(legs):
        if z<424: legs[i]=(x+copysign(19*min(1,(424-z)/128),x),y,z)
    for s,side in SIDES:
        del form._parts[side+' shoe']
        section(side+' runway boot')
        def foot(x,y,z):
            return s*(67+x-y*.17),y,z
        data=[(0,27,64,-32),(7,32,68,-32),(15,32,67,-32),(21,30,66,-31),
              (31,30,61,-27),(38,28,47,-15),(57,26,34,-8),(81,26,26,0),
              (103,26,26,0),(118,28,30,0),(132,30,31,0)]
        grid([[foot(w*sin(j*tau/20),y-d*cos(j*tau/20),z) for j in range(20)] for z,w,d,y in data],
             lambda i,j: INK if i<1 else '795235' if i in (1,9) else HIDE)
        for k in range(6):
            y=-81+k*18
            box(foot(0,y,5),(56 if k>0 else 47,11,10),INK,2,(0,0,s*.17))
        for z in [76,106]:
            stripe([foot(26*sin(tau*i/20),-28*cos(tau*i/20),z+5*sin(tau*i/20)) for i in range(20)],7,GRAPHITE,6,True)
            box(foot(21,-21,z+5),(18,8,17),METAL,3,(0,0,s*.81))
        for i in range(3):
            stripe([foot(-26,-55+15*i,22+i*6),foot(0,-65+15*i,35+9*i),
                    foot(27,-55+15*i,22+i*6)],5,GRAPHITE,7)
        stripe([foot(-9,27,119),foot(-8,34,148),foot(9,34,148),foot(9,28,119)],4,ELBOW)
        section(side+' knee cap')
        ball((s*67,-33,266),(27,12,39),ELBOW,10,6)
        stripe([(s*(67+25*sin(i*tau/8)),-39,266+34*cos(i*tau/8)) for i in range(8)],2,HIDE,6,True)
    section('Chart pouch')
    box((67,-68,396),(62,31,91),'caa789',6)
    box((67,-87,396),(47,7,85),'ddbda0',3)
    box((73,-95,396),(12,6,85),ELBOW,1)
    box((73,-98,385),(15,8,22),METAL,2)
    box((67,-92,427),(67,11,31),'efca9e',4,(0,-.08,0))
    for k in [-1,1]:
        ball((67+24*k,-98,418),3,BRASS)
    for z in (370,423):
        stripe([(54+43*sin(i*tau/24),-53*cos(i*tau/24),z-7*sin(i*tau/24))
                for i in range(24)],5,HIDE,7,True)


def train():
    section('Runway tail')
    def edge(a,t):
        u=(a-.16)/4.3
        drop=98+262*max(0,1-abs(u-.36)*3.05)+26*sin(u*pi)
        z=540-t*drop
        w=71+min((540-z)*.49,40)+29*t
        return -w*sin(a),-.81*w*cos(a)+6*t,z
    rows=[[edge(.16+4.3*i/56,j/28) for i in range(57)] for j in range(29)]
    patch(rows,lambda i,j: RUSSET if i in (3,24) else ORANGE if j%15 else 'c84e1a')
    for line in (rows[-1],[r[0] for r in rows],[r[-1] for r in rows]):
        stripe(line,2,HIDE)
    for j in (7,14,21,28,35,42):
        stripe([r[j] for r in rows],1.3,RUSSET)
    section('Right patch pocket')
    def flap(a,t):
        x,y,z=edge(a,t)
        return x*1.011,y*1.011,z
    for f in [0,.56]:
        rows=[[flap(.39+i*.071,.22+f+j*.018) for i in range(16)] for j in range(10)]
        patch(rows,lambda i,j:GRAPHITE if i==0 else ELBOW)
        for line in [rows[-1],rows[0],[r[0] for r in rows],[r[-1] for r in rows]]:
            stripe(line,2,HIDE)
        for i in (1,13):
            ball(rows[-2][i],3,BRASS)


def build():
    head()
    uniform()
    lower()
    train()
    from orchard_flight import wings
    wings('V103',42,49,672,1)
    metres(1.755)
