"""V319. Dawn Soloist. Independent side cascades with a short reveal beneath."""
from form import *
import form
from wing_cuts import face
import elf_women as adult
from fox_men import metres,ellipse,grid,patch,stripe,SIDES
from orchard_flight import wings

SKIN='8f4829'
RIM='cb864e'
GOLD='f8bc6d'
INDIGO='1d294f'
BLUE='344673'
GREEN='465229'
MILK='f7dcba'
ROSE='f68f76'


def bloom(f,x,y,r,tint):
    for i in range(6):
        a=tau*i/6
        stripe([f(x+t*r*sin(a),y+t*r*cos(a)) for t in (0,.25,.58,.84,1)],
               [.1*r,.16*r,.24*r,.2*r,.07*r],tint,7)
    ball(f(x,y),r*.28,GOLD,9,6)


def hair():
    face(SKIN,'602915')
    section('Cider curls')
    for j in range(87):
        a=j*2.4
        t=.16+sqrt((j+.3)/87)*(1.54-.68*cos(a))
        p=Vector((52*sin(a)*sin(t),15-53*cos(a)*sin(t),836+51*cos(t)))
        n=(p-Vector((0,15,836))).normalized()
        u=Vector((cos(a),sin(a),0))
        v=n.cross(u).normalized()
        ball(p,(14,14,13),'612615' if j%3 else '8e3d1c',10,7)
        stripe([p+12*n+9*sin(i*.58)*u+9*cos(i*.58)*v for i in range(12)],
               [1,2,2,3,3,3,3,3,3,2,2,.4],'b45927',6)
    for s,side in SIDES:
        section('Blossom wreath')
        for k in range(6):
            a=.21+k*.27
            def at(x,z):
                return s*((63+z)*sin(a)+x*cos(a)),-48+24*a,826+(65+z)*cos(a)-x*sin(a)
            bloom(at,0,0,15 if k%2==0 else 10,[MILK,ROSE,'a4abce'][k%3])
            stripe([at(0,-12),at(-7,-8),at(-15,2)],[1,5,1],GREEN)
        section(side+' temple spirals')
        stripe([(s*(54+7*sin(.67*j)),-8+6*cos(.67*j),829-j*2) for j in range(34)],
               [4.1-.1*j for j in range(34)],'7d2c19',6)


def bodice(rows):
    for s,side in SIDES:
        section(side+' indigo cup')
        def cup(t,u,d=0):
            a=s*(.038+.46*t+(1.33-.96*t**3)*u)
            return ellipse(rows,a,553+t*(183-32*sin(pi*u)*t),5+d+6*sin(pi*t)*sin(pi*u))
        patch([[cup(i/28,j/19) for j in range(20)] for i in range(29)],INDIGO)
        for u in (0,.12,.87,1):
            stripe([cup(i/28,u,1) for i in range(29)],1.5,RIM if u in (0,1) else BLUE)
        for k in range(24):
            ball(cup((k+.5)/24,.055,2),1.45,GOLD,6,4)
        section(side+' side laces')
        for i in range(5):
            for d in (-1,1):
                def lace(t):
                    a=s*(1.55+d*(t-.5)*(.6+i*.11))
                    return ellipse(rows,a,559+14*i+14*t,8+2*sin(t*pi))
                stripe([lace(j/10) for j in range(11)],1.45,GOLD)
                ball(lace(0),3,RIM,8,4)
        section(side+' neck band')
        stripe([cup(1,.3),(s*36,-19,742),(s*35,1,748),(s*36,26,743),
                ellipse(rows,pi-s*.52,733,6)],8.5,INDIGO,9)
    section('Embroidered back')
    def back(t,u,d=0):
        a=pi+u*(1.32-.57*t)
        return ellipse(rows,a,550+t*(193-9*u*u),6+d)
    patch([[back(i/30,j/20-1) for j in range(41)] for i in range(31)],INDIGO)
    for d in (-1,1):
        stripe([back(i/30,d,1) for i in range(31)],2,RIM)
        def sprig(t,u=0):
            return back(t,d*(.093+.07*sin(10*t)+u),1.8)
        stripe([sprig(i/40) for i in range(41)],1.5,GOLD)
        for k in range(11):
            a=.09+.078*k
            stripe([sprig(a+.027*i,.072*i*(-1)**k) for i in range(3)],[.8,3,.4],RIM)
    section('Pleat belt')
    loft([(527,75,64),(535,73,61),(548,70,59),(561,64,55)],INDIGO,40)
    for z in (535,554):
        stripe([ellipse(rows,j*tau/56,z,7) for j in range(56)],1.8,GOLD,6,True)
    for j in range(38):ball(ellipse(rows,tau*j/38,545,9),2.1,RIM,6,4)


def skirt():
    section('Orchard pleats')
    def pleat(a,t):
        r=72+35*t+11*sin(pi*t)+(3+t*4)*cos(34*a)
        return r*sin(a),-(r*.807)*cos(a),540-154*t+t*(4*sin(11*a)+3*cos(6*a))
    grid([[pleat(tau*j/136,i/16) for j in range(136)] for i in range(17)],
         lambda i,j:'747338' if j%4==0 else GREEN if j%4!=2 else '2b341a',cap=False)
    stripe([pleat(tau*j/136,1) for j in range(136)],1.6,RIM,5,True)
    for s,side in SIDES:
        section(side+' cascade')
        def fall(u,t):
            a=.53+u*1.98+.33*t*(1-2*u)+.2*sin(3*pi*t)
            r=72+58*(1-exp(-t*10))+4*sin(17*u+8*t)+9*t*cos(5*pi*t+3*u)
            z=541-t*(193+101*sin(pi*u)+47*u+46*sin(4*pi*u))
            return s*r*sin(a),-r*.78*cos(a),z
        patch([[fall(j/45,i/44) for j in range(46)] for i in range(45)],
              lambda i,j:'f0b78c' if j in (0,44) or i==43 else MILK)
        for u in (0,1):
            stripe([fall(u,i/44) for i in range(45)],1.6,ROSE)
        for t in (.968,1):
            stripe([fall(i/45,t) for i in range(46)],1.4,ROSE)
    for b,label in ((0,'Front'),(pi,'Rear')):
        section(label+' blossom point')
        def bib(u,t,d=0):
            a=b+u*(1.21-.57*t)
            r=72+(59+21*abs(u))*(1-exp(-t*5.2))-10*t**4+d
            return r*sin(a),-r*.79*cos(a),543-t*(171-89*abs(u)**.72-24*abs(u)+13*cos(3*u)-25*b/pi)
        patch([[bib(j/28-1,i/25) for j in range(57)] for i in range(26)],BLUE)
        for k in (0,.027,.063):
            stripe([bib(i/30-1,1-k,1) for i in range(61)],1.7,ROSE if not k else GOLD)
            for s,_ in SIDES:
                stripe([bib(s*(1-k),i/24,1) for i in range(25)],1.6,ROSE if not k else GOLD)
        def field(x,y):
            u=x/131
            return bib(u,(543-y)/(543-bib(u,1)[2]),2.3)
        stripe([field(0,z) for z in range(400,532,4)],1.6,GOLD)
        for i in range(7):
            s=(-1)**i
            z=409+i*14
            stripe([field(s*7*k,z+5*k) for k in range(4)],[1,5,4,.7],GOLD,6)
        for x,z,r in [(0,505,20),(35,476,10),(-35,476,10),(0,432,8)]:
            bloom(field,x,z,r,ROSE)
        for s,_ in SIDES:
            stripe([bib(s*(.55+.05*sin(.4*i)),.12+.03*i,2) for i in range(25)],1.5,GOLD)
            for i in range(7):
                stripe([bib(s*(.55+.074*k*(-1)**i),.24+.086*i+.03*k,2) for k in range(3)],[1,3,.6],ROSE)


def build():
    hair()
    rows,seam=adult.blouse(2,SKIN)
    c=form._parts['Shoulders and continuous sleeves'][2]
    c[:]=[SKIN]*len(c)
    adult.feet(2,SKIN,MILK,ROSE)
    for s,side in SIDES:
        c=form._parts[side+' hand'][2]
        c[:]=[SKIN]*len(c)
        section(side+' satin tapes')
        for d in (-1,1):
            def tape(t,u):
                a=t*tau*d
                return s*(48+20*sin(a)),-23*cos(a)+2,45+t*57+u*9
            patch([[tape(i/40,u) for u in (0,1)] for i in range(41)],MILK)
            stripe([tape(i/40,0) for i in range(41)],1.2,ROSE)
        loft([(95,21,24,48*s,3),(105,21,24,48*s,3)],MILK,24)
    bodice(rows)
    skirt()
    wings('V319',32,49,697,1)
    metres(1.686)
