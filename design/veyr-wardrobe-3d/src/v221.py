"""V221. A portable workshop under a double-pinned tent ridge."""
from form import *
import form,shadow_interim as nave,elf_men as men
from fox_men import SIDES, grid, stripe, patch, ellipse, metres, sprig, Panels
from fox_womenswear import blossom
from mathutils.bvhtree import BVHTree

RED,CLARET,HEM='69202e','461524','963039'
BRASS,THREAD,IVORY='c8904b','bd8255','ead0a4'
SKIN,INK,BLUE='362940','28212d','364254'
HIDE,TAN,OAK='4b291f','884929','37221e'
RUSSET,SEAM='82332a','622320'


def maker():
    nave.portrait(0)
    men.sleeves(3,IVORY)
    for name in list(form._parts):
        if name.endswith(' sleeve'):
            del form._parts[name]
            continue
        vs,_,cols,_=form._parts[name]
        vs[:]=[tuple(Vector(p)/nave.b.unit) for p in vs]
        if name.endswith(' hand'):
            cols[:]=[SKIN]*len(cols)
            vs[:]=[(x*.93,y,z+6) for x,y,z in vs]
        elif name!='Nape':
            vs[:]=[(x*1.05,y*.95,778+(z-765)*.86) for x,y,z in vs]


def shelter():
    section('Market hood')
    # Both eaves fall outside the ears. Ridge climbs to the front centre.
    def tent(t,a):
        c=cos(a)
        r=1-.53*t**1.5+.035*sin(8*a+3*t)*sin(t*pi)
        x=172*r*sin(a)
        y=15-111*r*c+17*t
        z=758+137*t+152*max(0,c)**6*(1-t)+16*sin(3*a)**2*(1-t)
        z+=11*sin(5*a)**2*t*(1-t)
        return x,y,z
    grid([[tent(i/20,tau*j/72) for j in range(72)] for i in range(21)],RED,cap=False)
    for t in (0,.055,.35):
        stripe([tent(t,j*tau/72) for j in range(72)],4 if not t else 1.6,HEM if t==0 else THREAD,7,True)
    section('Canvas peak')
    loft([(891,74,63,0,29),(899,76,58,0,24),(910,58,50,0,14),(926,40,40,0,3),
          (961,22,25,5,0),(989,11,16,16,-7),(996,4,5,26,-15)],RED,44,7,.13)
    for s,side in SIDES:
        section('Market hood')
        sprig(lambda u,t:tent(.19+.11*u,s*(.42+.96*t)),THREAD,1.18,7)
        stripe([tent(0,s*i*.018) for i in range(42)],5,HEM)
        curve([(s*9,-94,905),(s*20,-69,908),(s*11,-38,926),(s*12,-21,953),(19,-14,990)],
              [6,10,6,3,.6],RED,8)
        section('Inner folds')
        curve([(0,-76,903),(s*47,-62,876),(s*74,-21,833),(s*87,-19,800),
               (s*54,-18,774),(s*40,-14,745)],[11,8,11,13,12,16],CLARET,10)
        curve([(s*164,27,794),(s*151,47,770),(s*92,73,763),(s*47,49,746)],
              [12,16,19,17],CLARET)
    section('Ridge pins')
    for i in (0,1):
        z=923+28*i
        y=-31+8*i
        stripe([(-69,y,z+3),(69,y,z-3)],4.4,HIDE,10)
        for s in (-1,1):
            ball((s*64,y,z-3*s),(5,7,7),BRASS)
            ball((s*70,y,z-3*s),3,THREAD)
    section('Neck wrap')
    loft([(714,84,53),(730,90,58),(746,73,60),(760,62,54),(773,53,49)],RED,32,5,.05)
    for i in range(4):
        def fold(a,d=0):
            r=90-i*9+d
            return r*sin(a),-(66-i*4+d)*cos(a),721+i*13+11*sin(2*a+i*.93)
        stripe([fold(j*tau/48) for j in range(48)],10,HEM if i==1 else RED,8,True)
        stripe([fold(j*tau/48,10) for j in range(48)],1.8,THREAD,6,True)


def shirt():
    rows=[(528,74,54,0,0),(555,74,55,0,0),(573,92,70,0,0),(594,91,67,0,-1),
          (648,95,71,0,-5),(698,98,63,0,-2),(719,96,54,0,0),(739,63,45,0,0)]
    section('Gathered shirt')
    def at(a,z,d=0):
        return ellipse(rows,a,z,d+2.6*sin(26*a+.77*sin(z*.024)))
    grid([[at(j*tau/104,z) for j in range(104)] for z in range(528,740,7)],IVORY)
    for s,side in SIDES:
        section(side+' brace')
        for q in (0,1):
            def brace(u,t,d=0):
                z=525+209*t
                a=.64+.15*t+.11*u
                return ellipse(rows,s*(pi-a if q else a),z,6+d)
            patch([[brace(j/4-1,i/30) for j in range(9)] for i in range(31)],HIDE)
            for u in (-1,1):
                stripe([brace(u,i/30) for i in range(31)],1.5,THREAD,6)
            sprig(lambda u,t:brace(.68*u,.58+.34*t,1),BRASS,.87,6)
            stripe([brace(u,t,3) for u,t in [(-1.1,.37),(1.1,.37),(1.1,.46),(-1.1,.46)]],2.8,BRASS,6,True)
            for t in [.015,.075,.41]:
                ball(brace(0,t,2),5,BRASS)
        section(side+' full sleeve')
        p=[(454,19,21,s*147,-35),(489,22,24,s*145,-31),(499,38,38,s*145,-26),
           (528,43,47,s*144,-17),(547,42,45,s*140,-11),(589,38,43,s*127,-5),
           (640,37,42,s*114,1),(690,36,39,s*99,1),(711,32,34,s*93,0),(726,20,20,s*88,1)]
        grid([[ellipse(p,tau*j/48,z,(3 if z>490 else .6)*sin(tau*j/4+z*.035+s))
               for j in range(48)] for z in range(454,727,6)],IVORY)
        section(side+' cuff')
        for z in (458,469,482):
            stripe([ellipse(p,j*tau/26,z,1) for j in range(26)],3,'cfac80',6,True)
        ball(ellipse(p,s*1.57,468,4),5,BRASS)


def toolroll():
    section('Wound roll')
    def end(x,a,d=0):
        return x,113+(36+d)*sin(a),507-(36+d)*cos(a)
    grid([[end(x,j*tau/36) for j in range(36)] for x in (-97,-93,0,93,97)],HIDE)
    for s,side in SIDES:
        section(side+' wound end')
        stripe([end(s*97,i*.15,-35+i*.235) for i in range(146)],2.9,TAN,6)
        for x in [89,92]:
            stripe([end(s*x,i*tau/36) for i in range(36)],2,THREAD,6,True)
        section(side+' harness')
        for x in [55,64]:
            stripe([end(s*x,i*tau/36,2) for i in range(36)],6,TAN,7,True)
        stripe([(s*59,53,550),(s*59,60,534),(s*59,83,505)],8,HIDE,8)
        stripe([end(s*x,a,8) for x,a in [(49,1.1),(69,1.1),(69,1.52),(49,1.52)]],2.5,BRASS,6,True)
        for k in range(4):
            curve([(s*59,127,481),(s*61,131,459),(s*(49+7*k),128+6*sin(2*k),436+3*k)],
                  [4,2,3],TAN,6)
        ball((s*60,130,461),(9,9,6),BRASS)
        section('Tool flower')
        sprig(lambda u,t:end(s*(3+43*t),pi/2+.59*u,1),THREAD,1,6)
    blossom((0,151,507),THREAD,BRASS,20)


def saddle():
    pants=Panels()
    for z,w,d in [(422,99,75),(452,98,74),(489,90,69),(520,82,64),(553,79,61)]:
        row=pants.loop((w*sin(tau*j/24),3-d*cos(tau*j/24),z) for j in range(24))
        if z==422:hip=row
        else:pants.join(prev,row,RUSSET)
        prev=row
    pants.face(row,RUSSET)
    inseam=pants.loop([(0,41,401),(0,0,396),(0,-38,403)])
    for s,side in SIDES:
        prev=[hip[s*j] for j in range(13)]+inseam
        legs=[(400,45,57,47,3),(378,50,59,49,0),(345,50,55,52,-3),
              (310,39,47,57,-5),(288,32,41,57,-8),(277,33,40,57,-7),(265,30,37,58,-6),
              (257,34,41,58,-5),(246,31,34,58,-4),(239,32,36,58,-4),(224,28,30,58,-1),(207,26,29,58,0)]
        for z,w,d,x,y in legs:
            def at(j):
                a=tau*(j-2)/16
                q=1+.025*sin(4*a+.1*z)
                return s*max(2,x+w*sin(a)*q),y-d*cos(a)*q,z+min(4,(410-z)*.12)*sin(2*a+.13*z+s)
            row=pants.loop(at(j) for j in range(16))
            pants.join(prev,row,RUSSET)
            prev=row
        pants.face(row,RUSSET)
    section('Breeches')
    pants.emit()
    v,f,*_=form._parts['Breeches']
    tree=BVHTree.FromPolygons(v,f)

    section('Waistband')
    rows=[(509,88,68,0,3),(540,82,64,0,3),(555,81,62,0,3)]
    loft(rows,SEAM,28)
    for z in [510,532,554]:
        stripe([ellipse(rows,j*tau/32,z,1) for j in range(32)],2.4,HIDE,6,True)
    for z in [517,536,548]:
        ball(ellipse(rows,0,z,3),5,BRASS)
    for s,side in SIDES:
        section(side+' trouser spray')
        def petal(u,t):
            z=245+t*265
            x=s*(59+11*u+16*sin(t*pi))
            hit=tree.ray_cast(Vector((x,-130,z)),Vector((0,1,0)))[0]
            return x,hit.y-1,z
        sprig(lambda u,t:petal(u,.16+.81*t),THREAD,1.25,12)
        for t in (.018,.089):
            ball(petal(.91,t),7,BRASS)


def boots():
    for s,side in SIDES:
        section(side+' riding boot')
        def shoe(x,y,z):
            return s*(58+x-.16*y),y+.16*x,z
        rows=[(0,25,66,-36),(7,29,69,-37),(13,30,70,-37),(25,29,65,-33),
              (32,26,53,-23),(43,24,39,-12),(56,22,29,-5),(68,23,26,0),(75,25,28,0),
              (85,23,26,0),(96,26,30,0),(105,24,28,0),(129,30,33,0),(165,35,38,0),
              (203,38,44,0),(223,39,46,0),(230,40,46,0)]
        def foot(z,w,d,cy,a):
            y=cy-d*cos(a)
            if z<=32:z+=16*min(1,max(0,(y+48)/40))
            if z>=223:z+=12*abs(sin(a))
            return shoe(w*sin(a),y,z)
        grid([[foot(*r,j*tau/24) for j in range(24)] for r in rows],
             lambda i,j:OAK if i<2 or i==15 else BLUE)
        loft([(0,20,20,s*57,9),(6,21,21,s*57,9),(23,23,23,s*57,9)],OAK,14)

        section(side+' turned cuff')
        def cuff(a,t):
            return shoe((43-3*t)*sin(a),-(49-4*t)*cos(a),176+52*t+11*cos(a))
        grid([[cuff(j*tau/32,t) for j in range(32)] for t in [0,.5,1]],BLUE)
        for t in [0,1]:
            stripe([cuff(j*tau/32,t) for j in range(32)],2.5,BRASS,6,True)
        sprig(lambda u,t:cuff(-.94+2.4*t,.49+.24*u),THREAD,1,8)
        section(side+' boot fern')
        def fern(x,t):
            a=.47*x+.17*sin(5*t)
            return shoe((25+11*t)*sin(a),-(28+13*t)*cos(a),83+101*t)
        sprig(fern,THREAD,1.2,6)
        for i in range(3):
            stripe([shoe(26*sin(tau*j/22),-30*cos(tau*j/22),53+11*i+5*cos(tau*j/22)) for j in range(22)],4.5,BLUE,8,True)


def build():
    maker()
    shelter()
    shirt()
    saddle()
    boots()
    toolroll()
    metres(1.86)
