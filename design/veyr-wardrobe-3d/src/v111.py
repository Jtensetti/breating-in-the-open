"""The Air Surveyor. Left forearm protected by tarred leather, pale sleeve on the right."""
from math import *
import form
import elf_town as town
import elf_women as e
from form import section, loft, ball, curve, box, mat
from fox_men import stripe, ellipse, patch, grid, SIDES, metres, ring

AMBER='d85521'
RUST='9e351d'
OCHRE='f98439'
FELT='40363a'
INK='241d20'
BROWN='634433'
HIDE='432f29'
CLOTH='ead9bd'
EDGE='ad8a68'
HAIR='d4c8b7'
MILK='fff1de'
SKIN='ae6340'
METAL=mat('Aged steel','736c67',.71,.4)
BRASS=mat('Barometer case','cf833d',.7,.34)


def surveyor():
    town.head(0)
    town.arms(3,INK,INK)
    for name in list(form._parts):
        if any(tag in name for tag in ('ear','sleeve')):
            del form._parts[name]
            continue
        p,f,c,_=form._parts[name]
        u=town.b.unit
        for i,(x,y,z) in enumerate(p):
            x,y,z=x/u,y/u,z/u
            if 'hand' in name:
                p[i]=(x*.80,y,459+(z-454)*1.13)
                continue
            if name=='Brow cheek and chin' and abs(x)<15 and 802<z<845:
                # The bridge descends into a hooked, narrow nose.
                q=exp(-((z-817)/13)**2-(x/9)**2) if y<0 else 0
                y-=18*q
                z-=13*q
            if name=='Chin tuft':z=789-(789-z)*.37
            p[i]=(.78*x,.85*y,771+(z-770)*.91)
        c[:]=[SKIN if col in town.DYES else MILK if col==town.HAIR[0]
              else HAIR if col=='574137' else col for col in c]
    section('Crown knot')
    ball((0,49,877),(27,27,23),HAIR,14,9)
    for j in range(14):
        a=tau*j/14
        curve([(30*sin(t)*cos(a+t*.67),49+29*sin(t)*sin(a+t*.67),877-28*cos(t))
               for t in (0,.5,1,1.5,2,2.5,3)],4,[MILK,HAIR,'a5917e'][j%3],6,3)
        if j%2:
            curve([(18*cos(a),52,883),(43*cos(a),77,890+17*sin(a)),
                   (53*cos(a),91,882+25*sin(a)),(57*cos(a),98,850+23*sin(a))],
                   [2.4,1.8,1,.25],MILK)
    section('Nape hair')
    ball((0,24,847),(39,34,41),HAIR,17,9)
    for s,side in SIDES:
        section('Nape hair')
        for q in range(10):
            curve([(s*(40-q*2.7),-16-2.85*q,815+5.9*q),(s*(41-2*q),-3,837+5*q),
                   (s*(36-2*q),29,849+4*q),(s*(25-q),44,869+q)],[2.5,4,5,3],
                  [HAIR,MILK,'ac9a84'][q%3])
        section(side+' ear')
        ball((s*38,-2,808),(9,9,15),SKIN)
        stripe([(s*37,-7,811),(s*45,-6,820),(s*53,2,825)],[7,4,.5],SKIN)
        section(side+' feelers')
        for j in range(3):
            pts=[(s*19,-3,871),(s*38,-17,889-j*11),(s*(55+j*6),-34,893-j*22),
                 (s*(70+j*7),-49,884-j*24),(s*(78+j*8),-61,867-j*27)]
            curve(pts,[1.5,1.22,.91,.72,.44],BROWN,6,6)
            ball(pts[-1],(1.7,1.7,4),OCHRE)
    section('Pressure sight')
    stripe([(-8,-43,835),(-22,-45,842),(-37,-31,848),(-43,-3,839)],3,HIDE,8)
    stripe([(-24,-39,842),(-24,-52,843),(-24,-59,844)],[9,9,7],BRASS,16)
    ball((-24,-59,844),(7,3,7),'244446')
    ball((-27,-62,847),1.7,MILK)
    box((-24,-47,852),(7,6,6),METAL,1)


BODY=[(552,60,54,0,0),(560,62,55,0,0),(578,62,55,0,0),(602,65,57,0,0),
      (632,73,61,0,0),(661,80,64,0,0),(681,87,64,0,0),(703,92,58,0,0),
      (716,87,54,0,0),(729,62,43,0,0),(739,39,35,0,0)]


def jacket():
    section('Storm jacket')
    loft(BODY,AMBER,40,9,.022)
    for z,col in ((555,HIDE),(562,RUST),(646,RUST)):
        ring(BODY,z,2,col,32)
    for s,side in SIDES:
        for i in range(3):
            stripe([ellipse(BODY,s*j*.087,581+43*i+21*sin(j*.135+s+i),2) for j in range(23)],1.35,RUST)
        section(side+' side fasteners')
        for z in ([571,596] if s<0 else [576,602,627]):
            stripe([ellipse(BODY,s*(.50+j*.052),z,4) for j in range(13)],6,HIDE,7)
            x,y,_=ellipse(BODY,s*.74,z,7)
            box((x,y,z),(14,7,17),METAL,2,(0,0,s*.83))
            ball((x+3*s,y-3,z),3,BRASS)
        section('Storm jacket')
        stripe([ellipse(BODY,s*2.52,z,2) for z,*_ in BODY],1.7,OCHRE)
    section('Diagonal closure')
    stripe([ellipse(BODY,.68-.004*(z-559),z,3) for z in range(558,734,5)],2,HIDE)
    section('Folded bib')
    def edge(t,u):
        return ellipse(BODY,(-1.06+.24*t)+(1.63-.93*t)*u,717-31*u-67*t*(1-u),7)
    folds=[[edge(t/11,u/16) for u in range(17)] for t in range(12)]
    patch([line[:-1] for line in folds],CLOTH)
    for line in (folds[0],folds[-1],[r[0] for r in folds]):
        stripe(line,2.3,BROWN)
    for t,u in [(.15,.13),(.85,.08),(.2,.8)]:ball(edge(t,u),3,BRASS)
    stripe([edge(.4,.68),edge(.4,.90),edge(.4,1)],6,HIDE)
    ball(edge(.4,.88),(6,3,7),BRASS)
    section('Vented collar')
    def collar(t,a):
        return (40+12*t)*sin(a),-(38+18*t)*cos(a),712+58*t+10*t*(1-cos(a))
    patch([[collar(t/8,.066+(tau-.132)*j/48) for j in range(49)] for t in range(9)],
          lambda i,j:EDGE if i in (0,7) else CLOTH)
    for t,c in [(0,RUST),(.93,MILK),(1,HIDE)]:
        stripe([collar(t,.066+(tau-.132)*i/48) for i in range(49)],2.3,c)
    for s,side in SIDES:
        stripe([collar(t/8,s*.066) for t in range(9)],2.3,METAL)
        section(side+' vents')
        for j in range(5):
            a=s*(1.16+j*.176)
            stripe([collar(t,a) for t in (.39,.60,.77)],3.15,INK,8)
            ball(collar(.82,a),1.9,BRASS)
        section('Vented collar')


def sleeves():
    for s,side in SIDES:
        section(side+' flight sleeve')
        pale=s<0
        tone=CLOTH if pale else FELT
        rows=[(457,15,17,128,-36),(465,18,19,128,-35),(481,17,18,127,-33),
              (503,19,22,125,-29),(516,23,25,123,-26),(526,21,24,121,-23),
              (541,26,26,119,-16),(557,23,23,117,-9),(567,27,26,115,-6),
              (579,22,24,113,-4),(594,27,29,111,-2),(621,26,29,106,0),
              (654,27,33,98,0),(682,29,36,90,0),(698,23,30,85,0),(710,15,20,78,0)]
        def sleeve(a,z,bias=0):
            x,y,z=ellipse(rows,a,z,bias)
            return s*x,y,z
        grid([[sleeve(j*tau/24,z,1.9*sin(6*j*tau/24+.054*z)) for j in range(24)]
              for z,*_ in rows],tone)
        for z in [462,479,496]:
            stripe([sleeve(j*tau/20,z,2) for j in range(20)],3,EDGE if pale else HIDE,6,True)
            box(sleeve(1.19,z,3),(8,12,10),METAL,1)
        if not pale:
            section('Left chart pouch')
            for z in (594,632):
                stripe([sleeve(j*tau/20,z,1) for j in range(-1,12)],6,HIDE,8)
            for y in (-16,13):
                box((136,y,614),(32,30,69),'72604a',4,(0,-.17,0))
                box((150,y,614),(9,9,65),HIDE,1,(0,-.17,0))
                box((148,y,638),(12,32,20),BROWN,2,(0,-.17,0))
                ball((154,y,633),3.7,BRASS)
            section('Left forearm plate')
            box((142,-32,523),(9,34,52),RUST,4,(.46,-.13,0))
            for z in [508,538]:
                ball((147,-31+(z-523)*.4,z),3,BRASS)
        else:
            section('Right bell cuff')
            loft([(566,34,35,-115,-5),(577,33,33,-114,-4),(606,25,29,-107,-2)],CLOTH,24,6,.06)
            stripe([sleeve(i*tau/20,566,8) for i in range(20)],2,EDGE,6,True)
        section(side+' jacket cap')
        rows=[(618,35,39,106,0),(627,35,39,105,0),(657,32,40,98,0),
              (685,32,39,87,0),(705,28,34,81,0),(717,16,24,70,0)]
        grid([[sleeve(j*tau/20,z) for j in range(20)] for z,*_ in rows],
             lambda i,j: RUST if not i or j in (2,7) else AMBER)
        for z in (620,633):stripe([sleeve(i*tau/20,z,1) for i in range(20)],1.9,RUST,6,True)


def legs():
    e.feet(2,FELT,CLOTH,EDGE)
    p=form._parts['Joined seat and folded trousers'][0]
    for i,(x,y,z) in enumerate(p):
        q=max(0,min(1,(z-395)/90))
        p[i]=(x*(.79-.09*q)+copysign(max(0,min(11,(390-z)*.08)),x),y*(.83+.08*q),z*1.065)
    for s,side in SIDES:
        del form._parts[side+' shoe']
        section(side+' gaiter boot')
        def foot(x,y,z):
            return s*(49+x-y*.17),y,z
        data=[(0,25,55,-27),(7,31,61,-27),(15,30,60,-27),(23,29,58,-26),
              (29,27,53,-23),(35,25,42,-14),(51,23,32,-6),(65,24,26,0),
              (79,24,25,0),(90,25,26,0),(106,24,25,0)]
        grid([[foot(w*sin(j*tau/20),y-d*cos(j*tau/20),z) for j in range(20)] for z,w,d,y in data],
             lambda i,j: INK if i<1 else '795235' if i in (1,9) else CLOTH)
        for k in range(6):
            box(foot(0,-71+k*16,5),(51 if k>0 else 44,9,10),INK,2,(0,0,s*.17))
        for z in [63,86,101]:
            stripe([foot(24*sin(tau*i/20),-26*cos(tau*i/20),z+5*sin(tau*i/20)) for i in range(20)],5,
                   EDGE if z!=86 else RUST,7,True)
            box(foot(19,-17,z+5),(16,7,15),METAL,2,(0,0,s*.81))
        for i in range(3):
            stripe([foot(-26,-55+15*i,22+i*6),foot(0,-65+15*i,35+9*i),
                    foot(27,-55+15*i,22+i*6)],4,EDGE,7)
        section(side+' knee guard')
        ball((s*48,-30,286),(21,10,35),HIDE,10,6)
        for z,w,d,x in ([(428,39,51,39)] if s<0 else [(221,26,32,49),(326,26,34,45)]):
            section(side+' leg straps')
            stripe([(s*(x+w*sin(a*tau/24)),-4-d*cos(a*tau/24),z) for a in range(24)],5.8,'925232',8,True)
            centre=(s*(x+w*.61),-4-d*.79,z)
            ball(centre,(12,10,13),BRASS,16,6)
            ball((centre[0]+s*4,centre[1]-4,z),(9,9,10),HIDE)


def build():
    surveyor()
    jacket()
    sleeves()
    legs()
    from orchard_flight import wings
    wings('V111',38,58,681,1)
    metres(1.84)
