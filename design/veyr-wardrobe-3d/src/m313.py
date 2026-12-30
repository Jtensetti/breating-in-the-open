"""313 · On Frosty Ground. Wingfolk of the Cloud Orchard in Skeld."""
from math import sin, cos, pi, tau
from form import section, loft, ball, curve, mat
from fox_men import stripe, grid, patch, SIDES, ellipse
from elf_children import upper, lower

RUST, HEM, RED = 'a34227','742d1d','a12e21'
SNOW, THREAD, CORD = 'ffe4b9','d39762','f0bb78'
HIDE, OAK, GOLD = '6b3b27','492820','bc8041'


def winter_legs(brass):
    lower(123,'615349',brass)
    for s,side in SIDES:
        section(side+' quilted knee')
        # Convex pad with curved diamond stitching, set tight to the knee.
        def point(x,z,offset=0):
            return (s*57+x,-74+.013*x*x+.007*z*z-offset,249+z)
        grid([[point(35*r*sin(a*tau/24),37*r*cos(a*tau/24)) for a in range(24)]
              for r in (.05,.45,.72,.95,1)],'bb772f',cap=False)
        ball((s*57,-52,249),(33,20,36),'9e5d24',14,8)
        stripe([point(34*sin(a*tau/32),36*cos(a*tau/32),1) for a in range(32)],2.3,HIDE,6,True)
        for k in range(22):
            stripe([point(32*sin(a*tau/22),34*cos(a*tau/22),2) for a in (k,k+.6)],.95,CORD)
        for d in (-1,1):
            for a in (-26,0,26):
                points=[point(x,d*x+a,1) for x in range(-33,34,2) if x*x+(d*x+a)**2<33**2]
                stripe(points,1.1,'75441e')
        section(side+' breech seam')
        curve([(s*x,y,z) for x,y,z in [(100,0,180),(106,0,197),(102,0,218),
              (110,0,241),(108,0,266),(108,0,291),(104,0,314),(101,0,345)]],2.2,HIDE)
        section(side+' ribbed gaiter')
        loft([(118,32,31,s*55,0),(154,36,39,s*55,0),(171,38,40,s*55,0),
              (184,37,42,s*55,0),(194,34,38,s*55,0)],'78604a',32,12,.06)
        for j in range(16):
            a=tau*j/16
            stripe([(s*55+w*sin(a),-d*cos(a),z) for w,d,z in [(36,39,145),(39,41,169),(36,41,191)]],
                   1.5,'a1835e')
        section(side+' fleece and lacing')
        for j in range(23):
            a=tau*j/23
            ball((s*55+35*sin(a),-39*cos(a),140+2*cos(5*a)),(10,9,13+2*sin(7*a)),
                 SNOW if j%3 else 'ecc89e',7,5)
        for z,dep in ((7,72),(17,74)):
            stripe([(s*(55+35*sin(a*tau/24)-.12*y),y+4*sin(a*tau/24),z)
                    for a in range(24) for y in [-38-dep*cos(a*tau/24)]],2.3,HIDE,5,True)
        curve([(s*(62+u),-77-7*cos(u*.048),31+6*cos(u*.048)) for u in range(-32,33,8)],2.3,GOLD)
        for k in (-1,1):
            def eye(d,j):
                return (s*59+d*14,-[39,33,30,31,34][j],59+14*j)
            for i in range(4):
                ball(eye(k,i),3.7,brass,8,4)
                stripe([eye(k,i),(s*59,eye(k,i)[1]-4,67+14*i),eye(-k,i+1)],2.5,'8e321e')
            curve([eye(k,4),(s*59,-40,119),(s*59+22*k,-46,97),(s*59+12*k,-45,91),
                   (s*59,-41,117),(s*59+10*k,-48,82)],2.2,'8e321e',6,3)


def skirt(brass):
    rows=[(323,121,94,0,0),(343,122,95,0,0),(371,120,94,0,0),(412,114,90,0,0),
          (471,112,86,0,0),(495,106,82,0,0),(518,89,74,0,0)]
    section('Split under hem')
    for s,side in SIDES:
        def hem(a,z,h=0):
            return ellipse(rows,s*a,z,h)
        patch([[hem(.16+j*(pi-.16)/30,z) for j in range(31)] for z,*_ in rows],HEM)
        for z in (327,351):
            stripe([hem(.16+j*(pi-.16)/42,z,1) for j in range(43)],1.8,THREAD)
        stripe([hem(.16+j*(pi-.16)/36,332+12*(j%2),1.8) for j in range(37)],1.75,CORD)
    for s,side in SIDES:
        section(side+' flaring coat panel')
        def panel(a,z,d=0):
            return ellipse(rows,s*a,z+4*cos(2*a),5+2*cos(8*a)+d)
        patch([[panel(.032+j*(pi-.032)/44,z) for j in range(45)] for z in
               (367,374,383,395,414,450,470,490,505,521,530)],RUST)
        for a in (.032,.773,pi):
            stripe([panel(a,z,1) for z in range(367,531,10)],2,HEM)
        for z,col in ((369,HEM),(378,THREAD),(386,HEM)):
            stripe([panel(.032+j*(pi-.032)/56,z,1) for j in range(57)],1.7,col)
        for j in range(37):
            stripe([panel(.05+(j+t)*(pi-.05)/37,380,2) for t in (0,.55)],1.2,SNOW)
        section(side+' side fasteners')
        for z in (432,478,526):
            patch([[panel(.59+j*.034,z+h,3) for j in range(12)] for h in (-7,0,7)],HIDE)
            stripe([panel(a,z+h,5) for a,h in ((.57,-7),(.57,7),(.73,7),(.73,-7))],2.4,brass,6,True)
            stripe([panel(a,z,7) for a in (.56,.61,.7,.8,.93)],[2,4,4,3,2],GOLD,6)
            ball(panel(.87,z,6),4,brass,8,4)
            for a in (.63,.87):
                stripe([panel(a,z,d) for d in (-4,2,6)],2.3,brass,6)


def collar():
    section('Rib knit collar')
    loft([(699,32,33),(710,50,45),(735,48,46),(748,43,43),(752,38,37)],
         'd1a878',36,12,.04)
    for j in range(24):
        a=tau*j/24
        stripe([(w*sin(a),-d*cos(a),z) for w,d,z in ((48,44,713),(49,47,735),(42,42,749))],2.7,'edd1a5')
    section('Dropped hood')
    loft([(675,9,10,0,81),(684,39,32,0,81),(698,79,51,0,70),
          (719,97,58,0,66),(742,89,47,0,54),(751,66,34,0,47)],RUST,40,9,.03)
    for j in range(3):
        path=[((83+5*j)*sin(a*.1),9-(87+6*j)*cos(a*.1),
               698+11*j+42*sin(a*.05)**2+15*sin(a*.1)**2) for a in range(-31,32)]
        stripe(path,[15,10,3][j],[HEM,RUST,THREAD][j],10,True)
    stripe([(0,95,678),(0,123,705),(0,125,720),(0,104,741)],2.3,HEM)


def straps(rows):
    for s,side in SIDES:
        section(side+' shearling brace')
        def brace(a,d):
            centre=ellipse(rows,s*a,613+93*a,6)
            x,y,z=centre
            return (x+s*d*7,y-d*7*sin(a),z-d*7)
        patch([[brace(j*.073,d) for d in (-1,0,1)] for j in range(15)],GOLD)
        for d in (-1,1):
            stripe([brace(j*.073,d) for j in range(15)],1.8,CORD)
        curve([brace(.593,1),ellipse(rows,s*.83,627,6),ellipse(rows,s*1.08,568,5),
               ellipse(rows,s*1.14,535,3)],6,GOLD,8,4)
        curve([(0,73,568),(s*33,65,584),(s*67,46,600),(s*81,26,616),
               (s*95,-4,625),(s*78,-49,644),(s*57,-59,666)],7,GOLD)
        section(side+' cuff piping')
        for z in (479,491):
            stripe([(s*(141+37*sin(a*tau/20)),-11-39*cos(a*tau/20),z+9*sin(a*tau/20)) for a in range(20)],
                   1.8,THREAD,5,True)
    section('Coat placket and knots')
    for s in (-1,1):
        stripe([ellipse(rows,s*.046,z,2) for z in range(511,699,10)],1.8,HEM)
        curve([(0,-87,685),(s*25,-84,687),(s*20,-86,677),(0,-86,686),(s*11,-86,656)],
              3.2,CORD,6,4)
    for z in (615,684):
        ball((0,-69,z),(13,19,10),HEM,12,6)
        ball((0,-84,z),(10,8,10),SNOW,10,6)
        for k in (-1,1):
            stripe([(k*4,-85+7*sin(a*tau/12),z+10*cos(a*tau/12)) for a in range(12)],2,'b3733e',6,True)


def mittens():
    for s,side in SIDES:
        z=513-13*s
        x=s*24
        section(side+' keeper cord')
        for j in range(2):
            stripe([(x*t+2*cos(t*25+pi*j),-87-26*t+2*sin(t*25+pi*j),
                     615+(z+35-615)*t) for t in [a/24 for a in range(25)]],2.9,(SNOW,THREAD)[j],6)
        section(side+' snowflake mitten')
        loft([(z+h,w,d,x,-113) for h,w,d in [(-38,6,6),(-32,16,13),(-21,20,16),
              (1,19,17),(14,16,14),(19,16,14),(25,18,16),(34,18,16),(36,15,12)]],SNOW,18)
        ball((x+s*17,-111,z+2),(9,9,15),SNOW,9,5,(0,s*-.34,0))
        for h in (21,34):
            stripe([(x+18*sin(a*tau/20),-113-16*cos(a*tau/20),z+h) for a in range(20)],1.7,THREAD,5,True)
        stripe([(x+19*sin(a*tau/16),-113-17*cos(a*tau/16),z+24+a%2*7) for a in range(16)],1.45,RED,5,True)
        section(side+' winter star')
        def star(a,r,w=0):
            u,v=sin(a)*r+cos(a)*w,cos(a)*r-sin(a)*w
            return (x+u,-131+.025*u*u+.006*v*v,z-7+v)
        for a in range(6):
            t=tau*a/6
            stripe([star(t,r) for r in (0,5,10,14)],1.8,RED)
            stripe([star(t,10,-4),star(t,7),star(t,10,4)],1.25,RED)


def build():
    from orchard_child import portrait, wings
    skin=portrait(313)
    brass=mat('Brushed bronze','c28d50',.54,.36)
    winter_legs(brass)
    rows=upper(113,skin,RUST,HEM)
    skirt(brass)
    collar()
    straps(rows)
    mittens()
    wings(313,56,650)
