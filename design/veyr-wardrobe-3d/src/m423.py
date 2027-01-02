"""423 · The First Riding Lesson. A split saddle coat in Dry Nave."""
from math import sin,cos,pi,tau
import form
from form import section,ball,loft,ring
from fox_men import grid,patch,ellipse,profile,stripe,SIDES,metres
from elf_children import upper,LINEN

MOSS,SHADOW,EDGE='626036','393924','a08036'
BRICK,RUST,ORANGE='8b301f','ac4027','c95732'
HIDE,UMBER,OAK='4f2c20','32201c','805034'
LEAF,LIGHT,GOLD='ce8d34','ffc65f','e2a247'


def lower():
    section('Seat lining')
    loft([(385,76,51),(423,96,72),(480,83,67)],'673621')
    for s,side in SIDES:
        section(side+' riding boot')
        def foot(x,y,z):
            return s*(55+x-y*.17),y+.17*x,z
        rows=[(0,32,71,-38),(8,36,73,-38),(14,37,74,-38),(20,36,74,-38),
              (30,34,72,-37),(38,32,65,-32),(46,30,57,-27),(57,28,44,-14),
              (73,26,30,0),(84,29,32,0),(97,26,29,0),(130,31,34,0),
              (138,34,36,0),(146,31,34,0)]
        grid([[foot(w*sin(j*tau/24),y-d*cos(j*tau/24),z) for j in range(24)]
              for z,w,d,y in rows],lambda i,j: UMBER if i in (0,2) else OAK if i in (1,11) else HIDE)
        for k in (-1,1):
            stripe([foot(k*x,y,z) for x,y,z in [(32,-44,23),(31,-29,41),(26,-13,70),(31,-11,135)]],1.7,OAK)
        stripe([foot(26*sin(tau*i/24),33*cos(tau*i/24),72) for i in range(24)],3,OAK,6,True)
        section(side+' breeches')
        loft([(133,24,27,s*55,0),(147,29,30,s*55,0),(166,32,33,s*55,0),(191,27,32,s*55,0)],
             '683321',36,12,.06)
        leg=[(162,30,32,55),(177,47,45,56),(193,50,48,57),(213,51,48,59),
             (227,47,46,60),(260,53,54,60),(310,54,57,59),(390,48,58,54),
             (447,42,55,47)]
        def cloth(a,z,h=0):
            w,d,x=profile(leg,z)
            r=h+1.6*sin(8*a+.03*z)+1.2*sin(4*a-.08*z)
            return s*(x+(w+r)*sin(a)),-(d+r)*cos(a),z
        grid([[cloth(i*tau/32,z) for i in range(32)] for z,*_ in leg],'81462c')
        section(side+' quilt stitching')
        for k in (-1,1):
            for i in range(8):
                stripe([cloth(i*tau/8+k*j*.089,176+7*j,1.3) for j in range(37)],.98,'b7733d',5)


def skirt():
    for s,side in SIDES:
        section(side+' riding skirt')
        def point(a,t,d=0):
            w=97+46*t+2*sin(9*a)*t+d
            h=78+29*t+2*sin(9*a)*t+d
            return s*w*sin(a),-h*cos(a),520-223*t+35*t**3*cos(a)**3*(1+cos(a))*.5
        def p(u,t,d=0):
            start=.034+.11*s*(1-t)+.64*t**2.5
            end=pi-.038-.18*t**1.7
            return point(start+u*(end-start),t,d)
        patch([[p(i/48,j/22) for i in range(49)] for j in range(23)],MOSS)
        for u in (0,1):
            stripe([p(u,j/30,1) for j in range(31)],2.8,SHADOW)
            stripe([p(.019+.962*u,j/30,1.8) for j in range(31)],1.35,EDGE)
        stripe([p(i/48,1) for i in range(49)],3,SHADOW)
        for j in range(42):
            stripe([p((j+i)/42,.967,1.4) for i in (.1,.72)],1.17,LEAF)
        section(side+' galloping foal')
        def motif(x,z,d=1.6):
            return point(pi-(.45+.008*x),.498-.0045*z,d)
        def line(path,width,c=GOLD):
            stripe([motif(x,y) for x,y in path],width,c,6)
        line([(-10,-2),(-15,8),(-22,8),(-27,4)],[3.1,2.4,1.8,1.1])
        line([(14,-1),(20,-7),(18,-14),(26,-17)],[3.7,2.5,1.8,1.3])
        line([(-21,14),(-15,18),(-11,9),(-7,1),(4,1),(13,1),(16,0)],
             [2.4,5,5,8,7.3,8.2,5.6])
        line([(-15,18),(-16,23)],[2.5,.4],LIGHT)
        line([(-15,18),(-6,18),(1,12),(7,13)],[2.7,2.8,1.8,.5],LEAF)
        line([(-7,1),(-14,-4),(-18,1),(-22,-7)],[3.6,2.9,1.8,1.3],LIGHT)
        line([(11,0),(13,-7),(8,-12),(12,-17)],[4.2,3.8,2,1.1],LIGHT)
        line([(14,4),(24,7),(30,-4),(35,-4)],[2.4,4,2.8,.5],LEAF)
        line([(-26,-21),(-11,-28),(0,-26),(15,-29),(31,-21)],1.3)
        for i in range(-2,3):
            x=i*9
            line([(x,-26),(x-4,-23),(x-7,-19)],[1,2.4,.4],LIGHT)
            line([(x,-26),(x+3,-29),(x+6,-33)],[1,2,.4],LEAF)


def closures(rows):
    section('Swept placket')
    def edge(t,d):
        return ellipse(rows,.73-.83*t,699-179*t,3+d)
    stripe([edge(i/32,0) for i in range(33)],5,SHADOW,8)
    stripe([edge(i/32,4) for i in range(33)],1.5,EDGE)
    for i,name in enumerate(('First','Second','Third','Fourth')):
        section(name+' horn button')
        t=.236+i*.211
        x,y,z=edge(t,8)
        stripe([edge(t,-8),edge(t,8)],4,HIDE,8)
        ball((x,y,z),(16,8,16),'65351e',18,8)
        ball((x,y-4,z),(14.6,7,14.6),'e1a355',18,9)
        form.ellipse((x,y-10,z),11.7,11.7,1.65,LIGHT,21)
        for k in (-1,1):
            for j in (-1,1):
                ball((x+4*j,y-11,z+k*4),2.1,UMBER,7,5)
            stripe([(x-4,y-12,z-4*k),(x+4,y-12,z+4*k)],1.25,HIDE)
    for s,side in SIDES:
        section(side+' cuff braid')
        def stitch(a,z):
            return s*(157+39*sin(a)),-10-41*cos(a),z+8*sin(a)
        for i in range(12):
            for k in (-1,1):
                stripe([stitch((i+.5+t*.34)*tau/12,489+7*k*t) for t in [-1,0,1]],1.35,GOLD)
        for z in (477,501):
            stripe([stitch(i*tau/32,z) for i in range(32)],2.35,EDGE,6,True)
        section(side+' glove binding')
        ring((s*169,-16,436),21,22,3,OAK)


def cowl():
    section('Riding cowl')
    def shawl(a,t,h=0):
        k=max(0,-cos(a))
        return ((54+52*t+h)*sin(a),-(52+26*t+h)*cos(a)+17*k,
                738-t*(42+57*k**6)-15*(1-t)*max(0,cos(a))**4+9*sin(2*a+.5)*sin(pi*t)-11*(sin(a)**2)*t)
    grid([[shawl(tau*j/36,i/8) for j in range(36)] for i in range(9)],RUST,cap=False)
    for t,c,r in [(.21,BRICK,13),(.44,RUST,10),(.72,BRICK,12),(.94,RUST,8)]:
        stripe([shawl(tau*j/48,t,2) for j in range(48)],r,c,10,True)
    stripe([shawl(pi,i/25,14) for i in range(26)],1.65,LEAF)


def build():
    from nave_child import head
    head(423)
    lower()
    rows=upper(113,HIDE,MOSS,SHADOW)
    _,_,colours,_=form._parts['Joined shoulders sleeves wrists and palms']
    colours[:]=[HIDE if c==LINEN else c for c in colours]
    for key in ('Joined shoulders sleeves wrists and palms','Right fingers','Left fingers'):
        v=form._parts[key][0]
        v[:]=[(x+(1 if x>0 else -1)*max(0,min(1,(abs(x)-95)/12))*max(0,min(1,(635-z)/115))*18,y,z) for x,y,z in v]
    skirt()
    closures(rows)
    cowl()
    metres(1.265)
