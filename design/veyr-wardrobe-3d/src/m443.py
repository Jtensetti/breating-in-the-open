"""On the Canal Bridge. A high embroidered branch, knotted sash and tall wet boots."""
import form
from form import *
from fox_men import stripe, SIDES, grid, patch, ellipse, metres
from elf_children import upper, LINEN
from nave_child import head

COAT,SHADOW,EDGE='556847','374734','c5a664'
TIDE,CREAM,GOLD='235d59','f4da99','e4a22a'
LEATHER,SOLE,PANTS='3f4540','2f2525','75514b'


def lower(brass):
    section('Seat')
    loft([(345,74,54),(403,92,65),(462,87,68)],PANTS,28)
    for s,side in SIDES:
        section(side+' tucked breeches')
        loft([(158,30,30,s*54,0),(180,36,37,s*54,0),(191,43,43,s*55,0),
              (200,50,45,s*57,1),(213,51,48,s*57,3),(225,46,49,s*56,1),
              (242,50,50,s*55,-3),(269,48,53,s*55,-5),(333,50,57,s*54,-2),
              (410,44,55,s*49,0)],PANTS,32,8,.069,phase=.4*s)
        section(side+' tall boot')
        def foot(x,y,z):
            return s*(53+x-y*.13),y+.13*x,z
        levels=[(0,34,72,-37,SOLE),(8,37,75,-37,SOLE),(13,38,75,-37,'81603b'),
                (18,37,74,-37,LEATHER),(29,36,71,-34,LEATHER),(40,34,66,-31,LEATHER),
                (49,30,55,-23,LEATHER),(63,29,39,-7,LEATHER),(74,28,34,-1,LEATHER),
                (84,32,36,-2,LEATHER),(97,29,33,1,LEATHER),(138,33,36,1,LEATHER),
                (171,38,41,0,LEATHER),(182,41,43,0,LEATHER)]
        grid([[foot(rx*sin(i*tau/28),y-ry*cos(i*tau/28),z) for i in range(28)]
              for z,rx,ry,y,c in levels],lambda i,j:levels[i][-1])
        for z,rx,ry,y in [(15,38,76,-37),(175,40,43,0),(182,41,44,0)]:
            stripe([foot(rx*sin(a),y-ry*cos(a),z) for a in [tau*i/32 for i in range(32)]],2.2,EDGE,6,True)
        curve([foot(x,y,z) for x,y,z in [(35,-43,15),(30,-20,53),(31,0,84),(34,1,137),(40,0,179)]],2,'a07846')
        stripe([foot(x,42,z) for x,z in [(-9,181),(-9,156),(9,156),(9,181)]],4,brass,7)
        stripe([foot(36*sin(a),-36*cos(a),82+9*sin(a)) for a in [i*tau/32 for i in range(32)]],3,'856441',6,True)
        ball(foot(30,-19,89),5,brass)
        stripe([foot(x,-98+.019*x*x,34-.012*x*x) for x in range(-29,30,2)],2,EDGE)


def build():
    skin=head(443)
    brass=mat('Weathered canal brass','b18240',.64,.36)
    lower(brass)
    rows=upper(113,skin,COAT,EDGE)
    torso='Joined shoulders sleeves wrists and palms'
    vs,_,colours,_=form._parts[torso]
    colours[:]=[skin if c==LINEN else c for c in colours]
    for i,(x,y,z) in enumerate(vs):
        if abs(x)>105 and 425<z<522:
            cx=copysign(150,x)
            vs[i]=(cx+(x-cx)*.63,-16+(y+16)*.63,z)
    for s,side in SIDES:
        section(side+' open sleeve')
        loft([(448,40,42,s*147,-15),(459,42,43,s*146,-14),(493,39,42,s*139,-11),
              (537,36,39,s*134,-5),(565,32,36,s*127,-2),(610,31,34,s*115,0)],COAT,32,7,.035)
        for z in (453,463):ring((s*147,-15,z),41,44,1.8,EDGE)
        section(side+' crescent')
        stripe([(s*(155+9*sin(a)),-42,397-9*cos(a)) for a in [-2.1+i*.21 for i in range(21)]],
               [.55+2.6*sin(i*pi/20) for i in range(21)],CREAM,7)
    def skirt(a,t,d=0):
        r=d+t*3.1*sin(10*a+2*t)
        return ((92+38*t+r)*sin(a),-(81+23*t+r)*cos(a),541-237*t+5*t*cos(7*a))
    for s,side in SIDES:
        section(side+' lapped panel')
        def panel(u,v,d=0):
            a=.21+s*u*(pi+.04)
            x,y,z=skirt(a,v,d+(2.6 if s==-1 else 0))
            return x,y,z+v*(5*s+9*(1-cos(u*pi)))
        patch([[panel(i/44,j/20) for i in range(45)] for j in range(21)],COAT)
        for t in (.952,.991):
            stripe([panel(i/44,t,1.5) for i in range(45)],1.9,EDGE)
        stripe([panel(.004,j/24,2) for j in range(25)],2,SHADOW)
        stripe([panel(.024,j/24,2) for j in range(25)],1.5,EDGE)
    section('Offset facing')
    stripe([ellipse(rows,.21,z,3) for z in range(515,668,7)],4,SHADOW)
    section('Horn toggles')
    for z in [391,438,485,558,590,622,650]:
        def catch(a,d):
            return Vector(skirt(a,(541-z)/237,d+2.5)) if z<535 else Vector(ellipse(rows,a,z,d))
        for k in (-1,1):
            stripe([catch(.21+k*.23,4),catch(.21+k*.15,8),catch(.21,9)],5,'925534',8)
            ball(catch(.21+k*.21,8),3,brass)
        p=catch(.21,11)
        stripe([p+Vector((k,k*.21,0)) for k in (-19,-15,0,15,19)],[4,6,5,6,4],'d5974f',10)
        for x in (-7,7):stripe([p+Vector((x,-4,-7)),p+Vector((x,-5,7))],1.7,CREAM)
    section('Cross wound sash')
    for j in range(4):
        stripe([((96+3*sin(a*3))*sin(a),-(84+2*cos(3*a))*cos(a),511+9*j+(11-j*8)*sin(a+.3))
                for a in [i*tau/56 for i in range(56)]],10,['b58d61','dbb986'][j%2],9,True)
    section('Pier knot')
    ball((-61,-77,516),(25,23,21),'be966b')
    for k in range(2):
        def strip(u,t):
            return (-59-(22 if k else -18)*t+15*u,-88-36*t+5*k+2*sin(6*u),514-(226-47*k)*t+6*u)
        patch([[strip(i/5-1,j/30) for i in range(11)] for j in range(31)],'c7a375' if k else 'dfb987')
        for t in (.9,.97):stripe([strip(i/5-1,t) for i in range(11)],2,CREAM)
        for i in range(11):
            p=Vector(strip(i/5-1,1))
            stripe([p,p+Vector((i-4,2,-14-i%4*3))],1.45,'d8b27f',5)
    section('Canal collar')
    for j in range(4):
        curve([((74+j*4)*sin(a),-(66+j*5)*cos(a),685+10*j-14*cos(a)+6*sin(3*a+.5*j))
              for a in [i*tau/36 for i in range(36)]],13,GOLD if j else 'b87122',9,2,True)
    loft([(633,12,16,0,83),(652,49,26,0,76),(681,81,35,0,63),(712,85,32,0,60)],GOLD,32,6,.05)
    section('Oiled half cape')
    def cape(u,t,d=0):
        a=-.13-u*3.03
        k=sin(u*pi)
        return ((84+94*t**.56+d)*sin(a),-(85+33*t+d)*cos(a),704+24*k-14*cos(a)-t*(69+51*k+11*cos(a)))
    patch([[cape(i/60,j/18) for i in range(61)] for j in range(19)],TIDE)
    stripe([cape(i/64,1,1) for i in range(65)],3,CREAM)
    section('Pale branch')
    stripe([cape(i/96,.86+.044*sin(i*.36),2) for i in range(97)],2.3,CREAM)
    for i in range(1,93,4):
        stripe([cape(i/96,.86+.044*sin(i*.36),2),cape((i+2)/96,.75,2),cape((i+3)/96,.63,1)],
               [1,5,1],CREAM,8)
    section('River pin')
    ball((-17,-85,683),(17,11,17),brass)
    ball((-17,-94,683),(11,6,11),'557674')
    metres(1.295)
