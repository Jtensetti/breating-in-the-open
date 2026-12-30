"""823 · A small riding coat with red horses over the hind vents."""
from math import sin,cos,tau,pi,sqrt
from form import section
import bear_cubs as c


def build():
    c.b.scale(1.308,917)
    fur,light,shade='8c5024','af6b38','4e2a17'
    green,trim,lining,insert='273820','3c4d2a','142817','98753d'
    red,rust,flax='8e3322','622416','d0a151'
    c.head(fur,light,shade,'dfac72','6f381b','bd8855',80,.96,13)
    section('Cloth riding cap')
    cap=[(835,68,79,0,6),(842,72,81,0,7),(850,74,85,0,10),(866,73,82,0,11),
         (884,65,68,0,16),(899,49,51,0,19),(908,31,34,0,21),(913,12,16,0,21)]
    def tilt(i,a,x,y,z):
        return x,y,z-.19*y
    c.shape(cap,lambda i,k:rust if i==0 else red,24,warp=tilt)
    c.orb((0,21,914),(10,9,7),rust,10,5)
    for k in range(8):
        a=tau*k/8
        c.pipe([tilt(i,a,(w+2)*sin(a),-(d+2)*cos(a)+y,z+1) for i,(z,w,d,x,y)
                in enumerate(cap[1:])],1.6,'713024',4)
    section('Short peak')
    rows=[]
    for j in range(5):
        row=[]
        for i in range(-10,11):
            a=1.09*i/10
            row.append(((80+3*j)*sin(a),-(80+9*j)*cos(a),864+7*cos(a)-4*j-22*sin(a)**2))
        rows.append(row)
    c.skin([r+[(x,y,z-6) for x,y,z in reversed(r)] for r in rows],red)
    c.pipe(rows[-1],2.7,'a35137')
    section('Coat body')
    body=[(451,106,94),(494,115,98),(534,114,105),(592,126,117),(634,132,110),
          (667,143,96),(689,141,94),(703,116,88),(718,83,81)]
    c.shape(body,green,28)
    c.pipe([c.on(body,0,z,4) for z in (474,521,555,590,636,670,695)],2.7,trim)
    c.pipe([c.on(body,0,z,4,True) for z in (474,521,555,590,636,670,695)],2.6,trim)
    section('Linen collar')
    c.panel([[(x,y+x*x/160,z) for x in (-w,-w/2,0,w/2,w)] for z,w,y in
             [(655,13,-104),(678,30,-106),(696,47,-101),(713,55,-93),(730,51,-85)]],
             'e5c592',9)
    c.disc(0,-110,681,8)
    section('Folded lapels')
    def fold(i,a,x,y,z):
        return x,y,z-27*max(0,cos(a))**4-(25 if i==0 else 0)*max(0,1-abs(abs(sin(a))-.64)/.22)
    c.shape([(691,115,109),(696,115,109),(709,107,105),(727,97,96),(740,89,85),(737,76,80)],
            lambda i,j:trim if i in (0,3) else green,32,warp=fold,cap=False)
    for z in [495,563,635]:
        section('Oak toggle '+str(z))
        c.toggle(-7,c.on(body,0,z,27 if z==495 else 22)[1],z,.31,'b06d2d','805026',81)
    section('Dark coat underlap')
    for sgn in (-1,1):
        c.panel([[(x,y*sgn,z) for x in (-44,0,44)] for y,z in
                 [(136,237),(128,325),(110,437),(96,485)]],lining,-sgn*3)
    section('Short tawny tail')
    c.orb((0,134,355),(22,32,28),light,12,7)
    levels=[(232,188,153),(239,187,152),(270,180,146),(335,164,136),
            (397,149,123),(456,132,111),(493,118,101)]
    for s,side in c.SIDES:
        section(side+'riding skirt')
        c.b.skirt(s,levels,[(.10,.28),(.09,.27),(.06,.24),(.025,.205),(.01,.185),(.01,.03),(.01,.01)],
                  green,lining,trim,cut=18)
        section(side+'red horse')
        def stitch(u,z,r=6):
            return c.on(levels,s*u,z,r,True)
        def draw(path,width,color):
            c.pipe([stitch(*p) for p in path],width,color,5)
        draw([(104,322),(93,321),(79,319),(63,320),(57,333),(55,345),(47,342),(42,337)],
             [4,10,9,11,8,7,5,4],'b73e24')
        draw([(58,337),(60,353),(55,347)], [4,1,1],red)
        for k in range(4):
            draw([(59,344-4*k),(65,347-4*k),(67,341-4*k)],[3,2,.4],red)
        draw([(100,324),(109,322),(114,313),(118,309),(123,310)],[3,4,4,3,.4],red)
        for points in [[(95,317),(103,304),(100,292)],[(89,316),(93,307),(84,298)],
                       [(64,316),(53,305),(57,298)],[(65,318),(53,321),(45,312)]]:
            draw(points,[4.4,2.9,1.5],'ad3620')
        c.orb(stitch(51,345,12),2.1,lining,6,4)
        draw([(38,251),(60,267),(92,268),(117,279),(127,296)],1.9,flax)
        for x,z,d in [(45,257,-1),(63,266,1),(82,268,-1),(98,271,1),(115,278,-1)]:
            draw([(x,z),(x+3,z+7*d),(x+13,z+11*d)],[.7,4,.6],flax)
        c.leg(s,side,'d3ac75',88,175,.93,True)
        c.boot(s,side,89,175,'793d25','452c1c','88492a','773a20',.94)
        c.sleeves(s,side,[(415,44,47,208,-17),(420,48,51,207,-16),(438,48,52,207,-14),
             (455,47,53,206,-12),(480,48,53,201,-7),(523,52,58,189,-2),
             (548,51,61,181,-1),(568,50,59,173,0),(602,55,59,160,1),
             (640,54,60,145,2),(668,46,54,131,0),(685,29,44,108,0)],
             green,trim,7,.6,insert)
        section(side+'cuff strap')
        c.shape([(z,52,55,s*208,-15) for z in (438,461)],green,16,cap=False)
        c.disc(s*226,-68,448,11)
        section(side+'paw')
        c.paw(s,208,-17,426,fur,size=.95)
    section('Riding pocket')
    c.patch_pocket(-91,-111,422,76,107,34,green,trim)
    c.panel([[(-91+u*w,y,z) for u in (-1,-.72,0,.72,1)]
             for z,w,y in [(383,27,-149),(390,37,-151),(418,42,-149),(424,42,-124)]],trim,6)
    c.disc(-91,-152,395,9)
    c.sash('774329','502b1e','955435',87,503,120,110,156)
