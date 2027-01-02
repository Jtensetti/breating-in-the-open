"""V211 · At the Finish Line. Silver curls, a short jerkin and saddle reinforcement."""
from form import *
import form
import elf_men as e
from fox_men import SIDES, grid, stripe, patch, ellipse, metres, sprig, Panels
from fox_womenswear import blossom
from mathutils.bvhtree import BVHTree

BLUE='213774'
OCHRE='cb8432'
GOLD='f8bf56'
IVORY='fff8e4'
LINEN='e4cba7'
SKIN='98512b'
LIVER='65311f'
SILVER='d1bdaf'
HIDE='834725'
WALNUT='392323'


def runner():
    e.start(1)
    e.sleeves(3,SKIN)
    # Convert the adult portrait and hand sections to drawing coordinates.
    for name in list(form._parts):
        if 'ear' in name:
            del form._parts[name]
            continue
        v,_,c,_=form._parts[name]
        v[:]=[(x/e.b.unit,y/e.b.unit,z/e.b.unit) for x,y,z in v]
        if 'sleeve' in name:
            v[:]=[(x+copysign(8*max(0,min(1,(z-575)/75)),x),y,z+7*max(0,(z-643)/75)) for x,y,z in v]
        if name=='Nape' or 'hand' in name or 'sleeve' in name:
            c[:]=[SKIN]*len(c)
        else:
            c[:]=[SILVER if 'moustache' in name or v0=='574137' else SKIN if v0==e.SKIN[1] else v0 for v0 in c]
    for s,side in SIDES:
        section(side+' ear')
        ball((s*43,-2,821),(9,9,16),SKIN)
        ball((s*48,-6,820),(4,6,10),LIVER)
        section(side+' feelers')
        for d in (0,1):
            p=[(s*27,-37,862),(s*45,-63,887-d*7),(s*74,-72,902-d*13),
               (s*94,-69,898-d*25),(s*106,-64,883-d*28)]
            curve(p,[1.6,1.3,1,.95,.5],HIDE,6)
            ball(p[-1],1.7,'cf7a32')
        section(side+' gold pinion')
        for j in range(3):
            stripe([(s*33,-33,847),(s*46,-19,853+4*j),(s*53,11+j*8,871+6*j)],
                   [3,6,.1],GOLD if j==1 else OCHRE,6)
    section('Silver curls')
    def scalp(a,t):
        b=(1.61-.59*cos(a))*t
        return (48*sin(a)*sin(b),5-56*cos(a)*sin(b),837+58*cos(b))
    grid([[scalp(j*tau/32,.04+.96*i/12) for j in range(32)] for i in range(13)],
         'ad9e98',cap=False)
    for i in range(108):
        a=i*2.4
        b=.1+(1.54-.68*cos(a)+.11*sin(5*a))*sqrt((i+.5)/108)
        p=Vector((46*sin(a)*sin(b),5-56*cos(a)*sin(b),837+55*cos(b)))
        r=10+2*sin(17*i)
        ball(p,(r,r,r*1.14),SILVER if i%4 else 'aa9790',9,5)
        front=(p-Vector((0,5,837))).normalized()
        u=Vector((cos(a),sin(a),0))
        v=front.cross(u).normalized()
        stripe([p+front*r*.74+r*.79*(u*sin(t*.71)+v*cos(t*.71)) for t in range(9)],
               [.6,1.2,2,2,2,2,1.5,1,.3],'f7e6d6',5)


def jerkin():
    rows=[(501,65,48,0,0),(544,67,48,0,1),(573,69,49,0,1),
          (603,75,56,0,0),(623,84,59,0,-1),(651,93,64,0,-4),
          (674,96,65,0,-5),(695,97,61,0,-4),(714,86,54,0,-1),
          (728,64,44,0,0),(741,38,36,0,0)]
    section('Chest and waist')
    def at(a,z,d=0):
        x,y,h=ellipse(rows,a,z,d)
        y-=6*max(0,cos(a))*sin(3*a)**2*exp(-((z-660)/30)**2)
        return x,y,h
    def muscle(a,h):
        x,y,z=at(a,h)
        # Obliques and paired rectus columns taper towards the navel.
        curve=4.4*exp(-((abs(x)-19)/18)**2)*sum(exp(-((z-q)/14)**2) for q in (562,593,624))
        chest=5.1*exp(-((abs(x)-35)/24)**2-((z-669)/22)**2)
        return x,y-(curve+chest)*max(cos(a),0),z
    grid([[muscle(j*tau/48,501+6*i) for j in range(48)] for i in range(41)],SKIN)
    ball((0,-49,561),(3,2,4),LIVER)
    section('Cropped vest')
    def cut(t,u,d=0):
        a=.49+.10*t+u*(tau-.98-.20*t)
        z=573+166*t+30*cos(a)*(1-t)**3-3*cos(4*a)
        return at(a,z,8+d)
    patch([[cut(i/24,j/64) for j in range(65)] for i in range(25)],BLUE)
    for t in [0,.03,1]:
        stripe([cut(t,j/64) for j in range(65)],2 if t!=.03 else 1,GOLD)
    for u in [0,1]:
        stripe([cut(i/24,u) for i in range(25)],2.3,GOLD)
        s=1-2*u
        section(('Left' if not u else 'Right')+' chest spray')
        def front(x,t):return cut(t,u+s*(.054+.043*x),1.2)
        sprig(lambda x,t:front(x,.135+.68*t),GOLD,1.2,7)
        for t in (.39,.68):
            blossom(front(0,t),'ee6c22',GOLD,12,s*.84)
        section('Orange tree')
        sprig(lambda x,t:cut(.085+.71*t,.5+s*(.034+.025*x),1),GOLD,1,6)
        blossom(cut(.51,.5+s*.032,1),'f17123',GOLD,12,pi)
        section(('Left' if not u else 'Right')+' side bindings')
        for z in [555,577,599]:
            strap=[at(s*(.87+.09*j),z,8) for j in range(18)]
            stripe(strap,5,HIDE,8)
            stripe([at(s*(1.12+r),z+h,13) for r,h in [(-.12,-6),(.12,-6),(.12,6),(-.12,6)]],2,GOLD,5,True)
            stripe([at(s*1.12,z-5,13),at(s*1.12,z+5,13)],1.8,GOLD)
        section('Cropped vest')
    section('Upturned collar')
    def rim(t,u):
        a=.61+u*(tau-1.22)
        return ((43+14*t)*sin(a),-(40+8*t)*cos(a),731+33*t+6*cos(a))
    patch([[rim(i/6,j/32) for j in range(33)] for i in range(7)],BLUE)
    stripe([rim(1,j/32) for j in range(33)],2.3,GOLD)


def saddle():
    pants=Panels()
    for z,w,d in [(422,95,71),(452,92,70),(489,82,63),(520,74,57),(542,70,53)]:
        row=pants.loop((w*sin(tau*j/24),3-d*cos(tau*j/24),z) for j in range(24))
        if z==422:hip=row
        else:pants.join(prev,row,LINEN)
        prev=row
    pants.face(row,LINEN)
    inseam=pants.loop([(0,41,401),(0,0,396),(0,-38,403)])
    for s,side in SIDES:
        prev=[hip[s*j] for j in range(13)]+inseam
        legs=[(400,45,57,47,3),(378,47,56,49,0),(345,45,53,52,-3),
              (310,39,47,57,-5),(288,32,41,61,-8),(277,33,40,63,-7),(265,30,37,64,-6),
              (257,34,41,66,-5),(246,31,34,66,-4),(239,32,36,66,-4),(224,28,30,66,-1),(207,26,29,66,0)]
        for z,w,d,x,y in legs:
            def at(j):
                a=tau*(j-2)/16
                q=1+.025*sin(4*a+.1*z)
                return s*max(2,x+w*sin(a)*q),y-d*cos(a)*q,z+min(4,(410-z)*.12)*sin(2*a+.13*z+s)
            row=pants.loop(at(j) for j in range(16))
            pants.join(prev,row,LINEN)
            prev=row
        pants.face(row,LINEN)
    section('Breeches')
    pants.emit()
    v,f,*_=form._parts['Breeches']
    tree=BVHTree.FromPolygons(v,f)
    def seat(u,t):
        x=u*(70+11*sin(pi*t))
        z=406+30*u*u+t*(83-57*u*u)
        hit=tree.ray_cast(Vector((x,130,z)),Vector((0,-1,0)))[0]
        return x,hit.y+1.6,z
    section('Seat patch')
    patch([[seat(j/20-1,i/16) for j in range(41)] for i in range(17)],IVORY)
    for t in (0,1):
        stripe([seat(j/20-1,t) for j in range(41)],2,OCHRE)
    for u in (-1,1):
        stripe([seat(u,i/16) for i in range(17)],2,OCHRE)
    section('Button fly')
    for z in (479,495,511,527):
        ball((0,-60+(z-479)*.168,z),(5,5,5),HIDE)
    for s,side in SIDES:
        section(side+' breech embroidery')
        def flower(u,t):
            z=342+188*t
            x=s*(76-28*t+10*u+6*sin(5*t))
            hit=tree.ray_cast(Vector((x,-130,z)),Vector((0,1,0)))[0]
            return x,hit.y-1,z
        sprig(flower,OCHRE,1.2,9)
        for t in (.32,.48,.72):blossom(flower(0,t),'508298',GOLD,8)


def boots():
    for s,side in SIDES:
        section(side+' riding boot')
        def shoe(x,y,z):
            return s*(66+x-.16*y),y+.16*x,z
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
             lambda i,j:WALNUT if i<2 or i==15 else HIDE)
        loft([(0,20,20,s*65,9),(6,21,21,s*65,9),(23,23,23,s*65,9)],WALNUT,14)
        section(side+' spur')
        stripe([shoe(26*sin(tau*j/22),-30*cos(tau*j/22),61+6*cos(tau*j/22)) for j in range(22)],5,LIVER,8,True)
        stripe([shoe(26,y,z) for y,z in [(-12,55),(-12,68),(9,68),(9,55)]],2,GOLD,5,True)
        stripe([shoe(0,20,55),shoe(0,48,58),shoe(0,60,62)],4,OCHRE)
        for j in range(10):
            a=tau*j/10
            stripe([shoe(0,60,62),shoe(0,60+13*sin(a),62+13*cos(a))],[3.1,.6],GOLD)
        section(side+' boot fern')
        def fern(x,t):
            a=1.19+.45*x+.25*sin(5*t)
            return shoe((29+12*t)*sin(a),-(34+14*t)*cos(a),127+103*t)
        sprig(fern,OCHRE,1.3,8)


def build():
    runner()
    jerkin()
    saddle()
    boots()
    from orchard_flight import wings
    wings('V211',46,60,691,1)
    metres(1.84)
