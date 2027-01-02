"""V403 · Merrowen silk. Elbow lace cascades outside a pair of firm blue bows."""
from form import *
import form
from wing_cuts import face
import elf_women as adult
from fox_men import metres,ellipse,grid,patch,stripe,SIDES
from orchard_flight import wings

SKIN='ae603d'
GOLD=mat('Filigree','d69949',.66,.35)
MILK='fff0cf'
NAVY='242a49'
SILK=mat('Marine taffeta','283761',.14,.33)
VIOLET=mat('Orchid satin','754263',.13,.37)
PEACH=mat('Apricot silk','e59165',.06,.39)


def portrait():
    face(SKIN,'916787')
    section('Lilac curls')
    for j in range(57):
        a=j*2.4
        t=.16+sqrt((j+.3)/57)*(1.5-.64*cos(a))
        p=Vector((49*sin(a)*sin(t),14-51*cos(a)*sin(t),835+51*cos(t)))
        n=(p-Vector((0,14,835))).normalized()
        u=Vector((cos(a),sin(a),0))
        v=n.cross(u).normalized()
        ball(p,(14,14,13),'794d67' if j%3 else 'a77a96',10,7)
        stripe([p+12*n+9*sin(i*.58)*u+9*cos(i*.58)*v for i in range(12)],
               [1,2,2,3,3,3,3,3,3,2,2,.4],'c294ad',6)
    section('Citrine collar')
    ring((0,0,752),34,33,3,GOLD)
    for i in range(-5,6):
        a=i*.26
        ball((34*sin(a),-34*cos(a),747),4,GOLD)
    for j in range(4):ball((0,-36-5*j,743-j*7),4,GOLD)
    ball((0,-53,718),(6,4,9),'cbb9ef')


def dress(rows):
    section('Apricot cowl')
    def edge(a,t):
        z=533+t*(144-11*cos(a)-23*(1-cos(a))/2)-8*sin(pi*t)*cos(a)
        return ellipse(rows,a,z,5+3*sin(a*5+t*4)*sin(pi*t))
    grid([[edge(j*tau/44,i/15) for j in range(44)] for i in range(16)],PEACH,cap=False)
    stripe([edge(j*tau/44,1) for j in range(44)],2.3,MILK,6,True)
    for s,side in SIDES:
        curve([edge(s*.92,1),(s*61,-41,703),(s*54,-20,733),(s*55,8,734),
               (s*54,28,711),edge(s*2.23,1)],3.7,PEACH)
        for z in (580,601,622):
            ball(ellipse(rows,s*1.04,z,6),4,GOLD)
    for z in (628,640,651):
        stripe([ellipse(rows,a,z+13*(a**2),7) for a in [i*.06 for i in range(-17,18)]],3,'ffc398')
    section('Apricot pleats')
    def skirt(a,t):
        f=cos(a*24)
        w=88+39*t+(2+5*t)*f
        return w*sin(a),-(w*.79)*cos(a),512-115*t+4*t*sin(6*a)
    grid([[skirt(tau*j/96,i/8) for j in range(96)] for i in range(9)],
         lambda i,j:'ffe1ad' if j%4==0 else PEACH if j%4!=2 else 'b96a50',cap=False)
    stripe([skirt(tau*j/96,1) for j in range(96)],2.4,GOLD,6,True)
    section('Violet hip wrap')
    def wrap(a,t):
        w=67+45*t+4*sin(8*a+11*t)
        return w*sin(a),-w*.83*cos(a),549-64*t-21*t*sin(a)
    grid([[wrap(tau*j/48,i/18) for j in range(48)] for i in range(19)],VIOLET,cap=False)
    for t in (0,.26,.45,.82,1):
        stripe([wrap(tau*j/48,t) for j in range(48)],1.8,GOLD if t in (0,1) else '975874',6,True)
    section('Bias train')
    def train(u,t):
        a=-.28-1.42*t+u*(.24+.44*t)
        w=91+58*sin(1.73*t**.47)+8*sin(9*u+4*t)
        return w*sin(a),-w*.81*cos(a),534-t*(331+50*u+14*cos(7*u))
    patch([[train(j/16-1,i/30) for j in range(33)] for i in range(31)],VIOLET)
    for d in (-1,1):
        stripe([train(d,i/30) for i in range(31)],1.8,GOLD)
    for i in range(5,30,4):
        for d in (-1,1):
            stripe([train(d*(.91-.06*j),(i+.44*j)/30) for j in range(5)],[1,2,3,2,.6],GOLD)
    section('Jewel pin')
    ball((-31,-85,515),(21,19,21),GOLD)
    for i in range(8):
        ball((-32+17*sin(i*pi/4),-102,515+17*cos(i*pi/4)),6,'ffddb1')
    ball((-31,-106,515),10,'8b5575')


def drops(s,side):
    section(side+' flounce')
    loft([(575,39,43,s*123,-5),(595,36,41,s*120,-2),(612,37,42,s*117,-1)],MILK,40,9,.057)
    section(side+' waterfall')
    # Stagger the scallops and leave an open strip spanned by individual picots.
    for i in range(4):
        def lace(u,t):
            w=(24+27*t)
            a=u*1.64
            f=5*sin(16*u+3*t+i)
            return s*(152+78*t**.71+(w+f)*cos(a)-12*i),19+i*12+(w+f)*1.12*sin(a),590-t*(188+84*i-54*abs(u)+9*sin(u*13))
        patch([[lace(j/18-1,k/18) for j in range(37)] for k in range(18)],MILK if i%2 else 'efcda3')
        for d in (-1,1):
            stripe([lace(d,j/18) for j in range(19)],1.7,MILK)
        for d in (.91,1):
            stripe([lace(j/36-1,d) for j in range(73)],1.85,MILK)
        for j in range(36):
            u=j/18-1
            stripe([lace(u,.94),lace(u+.026,1),lace(u+.055,.94)],1.25,MILK)
    section(side+' midnight bow')
    ball((s*143,-9,589),(28,36,22),SILK)
    for sign in (-1,1):
        def knot(t,u):
            return s*(139+57*t+u*7+9*sin(pi*t)),-15+sign*41*t+4*sin(6*u)-14*sin(pi*t),588+u*39*t**.64+21*t
        patch([[knot(i/16,j/8-1) for j in range(17)] for i in range(17)],SILK)
        stripe([knot(1,j/8-1) for j in range(17)],1.5,GOLD)
        def end(t,u):
            return s*(154+62*t+u*18),-38+sign*24*t+u*7+6*sin(8*t),588-(132+sign*26)*t+u*14*t
        patch([[end(i/16,j/8-1) for j in range(17)] for i in range(17)],NAVY)
        for d in (-1,1):stripe([end(i/16,d) for i in range(17)],1.4,GOLD)
    ball((s*146,-43,586),11,GOLD)


def build():
    portrait()
    rows,seam=adult.blouse(2,SKIN)
    p,f,c,sm=form._parts['Shoulders and continuous sleeves']
    c[:]=[SKIN]*len(c)
    # Pitch both forearms forwards to leave a corridor behind the hand for lace.
    for name in ['Shoulders and continuous sleeves','Left hand','Right hand']:
        vs=form._parts[name][0]
        for j,(x,y,z) in enumerate(vs):
            if name.startswith('Shoulders') and j<294:continue
            t=min(1,max(0,(580-z)/131))
            vs[j]=(x-copysign(t*9,x),y-58*t,z)
    adult.feet(3,SKIN,GOLD,'704021')
    for s,side in SIDES:
        c=form._parts[side+' hand'][2]
        c[:]=[SKIN]*len(c)
        section(side+' brocade ankle')
        loft([(58,22,25,s*46,2),(75,21,24,s*46,0),(95,24,28,s*46,3),
              (104,22,25,s*46,4),(118,26,30,s*46,4)],GOLD,20,7,.056)
        ring((s*46,4,117),26,30,2.4,'ffcd88')
        drops(s,side)
    dress(rows)
    wings('V403',31,43,704,1)
    metres(1.74)
