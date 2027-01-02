"""V212. A split saddle coat for the winter road, with an upswept fur hat."""
from form import *
import form,shadow_interim as nave,elf_men as men
from fox_men import SIDES, grid, stripe, patch, ellipse, metres

COAT='872132'
RED='a43338'
OX='511421'
BRASS='d49b4c'
FLAX='f2c576'
EDGE='b16a3d'
DARK='31202a'
BOOT='572632'
WINE='52212b'
HIDE='643326'
FUR='42251e'
MINK='714835'
JADE='39b5af'
SKIN='352739'


def branch(at,scale=1,n=5):
    stripe([at(.09*sin(6*t),t) for t in [j/12 for j in range(13)]],1.7*scale,BRASS,5)
    for i in range(n):
        t=.015+.75*i/n
        s=-1 if i%2 else 1
        path=[at(s*u,t+v) for u,v in [(0,0),(.32,.08),(.67,.14),(.95,.14),(1,.19)]]
        stripe(path,[.85,1.3,3.8*scale,2.4,.15],BRASS,6)
        stripe([at(s*.31,t+.08),at(s*.35,t+.14),at(s*.55,t+.185)],
               [.7,2.6*scale,.18],FLAX,5)
    for s in (-1,1):
        stripe([at(0,.91),at(s*.27,.966),at(s*.31,1.01)],[1.2,3*scale,.24],FLAX,5)


def traveller():
    nave.portrait(1)
    men.sleeves(3,COAT)
    for name in list(form._parts):
        if name.endswith(' sleeve'):
            del form._parts[name]
            continue
        vs,_,cols,_=form._parts[name]
        vs[:]=[tuple(Vector(p)/nave.b.unit) for p in vs]
        if name.endswith(' hand'):
            cols[:]=[SKIN]*len(cols)
            vs[:]=[(x*.91,y,z+6) for x,y,z in vs]
        elif name!='Nape':
            vs[:]=[(x*1.14,y*.94,784+(z-770)*.78) for x,y,z in vs]
    section('Embroidered cap')
    loft([(855,49,59),(872,59,64),(891,54,60),(909,37,44),(921,19,23),(925,3,5)],COAT,24)
    for j in range(16):
        a=tau*j/16
        stripe([(x*sin(a),-y*cos(a),z) for x,y,z in [(60,65,872),(55,61,891),(38,45,909),
                (20,24,921),(3,5,925)]],1.6,BRASS,5)
    section('Fur brim')
    def edge(a):
        return 858+18*max(0,cos(a))**4-16*abs(sin(a))
    grid([[((56+16*cos(t))*sin(a),-(63+18*cos(t))*cos(a),edge(a)+21*sin(t))
           for t in [tau*i/14 for i in range(14)]] for a in [tau*j/48 for j in range(49)]],FUR,cap=False)
    for s,side in SIDES:
        section('Fur brim')
        path=[(s*x,y,z) for x,y,z in [(32,0,855),(65,0,844),(90,2,855),(105,3,876),(106,5,900),(95,7,919)]]
        curve(path,[28,39,33,23,11,1],FUR,12,4)
        section(side+' fur tips')
        for i in range(16):
            a=tau*i/16
            line=[(x+s*sin(a)*r*.34,y+cos(a)*r,z+sin(a)*r)
                  for (x,y,z),r in zip(path,[26,37,30,20,10,1])]
            curve(line,[4,7,5,4,2,.2],MINK if i%3==0 else HIDE,6,3)
        for j in range(16):
            a=s*(j+.45)*pi/16
            curve([(68*sin(a),-75*cos(a),edge(a)-13),(73*sin(a),-81*cos(a),edge(a)+1),
                   (75*sin(a+s*.13),-77*cos(a+s*.13),edge(a)+19)],
                  [3,5,.3],MINK if j%4 else FUR,6)
        section(side+' turquoise drops')
        def bead(t):
            return (s*(49+5*sin(pi*t)),-53-10*t,847-94*t)
        stripe([bead(i/12) for i in range(13)],1.9,BRASS,6)
        for j in range(14):
            ball(bead(j/13),(4.5,4.7,5.8) if j%2==0 else 3.6,JADE if not j%2 else BRASS,10,6)
        ball(bead(1.05),(4,4,8),FLAX)


def bodice():
    rows=[(535,64,48,0,0),(557,62,47,0,0),(578,57,46,0,0),
          (610,65,49,0,0),(650,81,56,0,0),(685,92,60,0,0),
          (717,101,57,0,0),(732,68,46,0,0),(746,42,37,0,0)]
    section('Crimson doublet')
    loft(rows,COAT,32)
    section('Raised collar')
    def cowl(t,u):
        a=.37+u*(tau-.74)
        r=39+13*t+2*cos(t*tau)
        return r*sin(a),-(r+4)*cos(a),728+44*t-(18-7*t)*cos(a)
    patch([[cowl(i/8,j/36) for j in range(37)] for i in range(9)],OX)
    for t in (0,.77,1):
        stripe([cowl(t,j/36) for j in range(37)],1.9,BRASS)
    for u in (0,1):
        stripe([cowl(i/8,u) for i in range(9)],2,BRASS)
    section('Diagonal closure')
    path=[(.46,754),(.23,737),(-.21,715),(-.55,691),(-.49,657),(-.38,622),(-.25,583),(-.04,547)]
    stripe([ellipse(rows,a,z,3) for a,z in path],4,OX,7)
    stripe([ellipse(rows,a,z,6) for a,z in path],2,BRASS,5)
    for a,z in path[3:-1]:
        ball(ellipse(rows,a,z,5),10,BRASS)
        ball(ellipse(rows,a,z,13),5,FLAX,10,6)
    section('Gold tree')
    stripe([ellipse(rows,pi,z,1) for z,*_ in rows],2,BRASS,5)
    for s,side in SIDES:
        for i in range(4):
            def twig(u,t):
                return ellipse(rows,pi+s*(.012+t*.94+.17*u),560+i*37+59*t+8*sin(pi*t),1.2)
            branch(twig,.94,4)
        section('Breast embroidery')
        branch(lambda u,t:ellipse(rows,s*(.63+.19*u)+.18*(1-t),562+t*139,1.4),1.1,7)
        section('Gold tree')
    section('Back tab')
    stripe([ellipse(rows,pi+u*.068,546+7*cos(u*.16),4) for u in range(-10,11)],10,OX,9)
    for s,side in SIDES:
        ball(ellipse(rows,pi+s*.5,550,12),6,BRASS)


def sleeves(s,side):
    section(side+' fitted sleeve')
    p=[(452,22,23,s*144,-37),(466,20,22,s*143,-34),(485,18,20,s*141,-30),
       (523,23,26,s*134,-19),(548,26,27,s*128,-13),(566,25,25,s*124,-7),
       (578,23,23,s*117,-4),(603,25,25,s*108,0),(630,24,30,s*100,0),
       (660,24,34,s*96,0),(685,24,35,s*94,0),(715,20,23,s*92,0),(720,12,12,s*85,0)]
    loft(p,COAT,22,5,.045)
    section(side+' sleeve braid')
    for a in (0,1.55):
        for j in range(2):
            branch(lambda u,t:ellipse(p,s*(a+.53*u),463+j*109+t*103,1.3),.82,5)
    for z in [455,471]:
        stripe([ellipse(p,j*tau/20,z,1) for j in range(20)],1.9,BRASS,5,True)
    section(side+' shoulder')
    def slope(a,t):
        x=60+55*t
        return s*x, (51-14*t)*sin(a), 694-5*t+(40-7*t)*cos(a)
    grid([[slope(j*tau/24,i/8) for j in range(24)] for i in range(9)],RED)
    stripe([slope(j*tau/24,1) for j in range(24)],2,BRASS,5,True)


def leg(s,side):
    section(side+' breeches')
    loft([(190,24,28,s*58,0),(222,33,34,s*56,0),(243,36,37,s*55,-5),
          (265,33,40,s*54,-7),(276,40,44,s*53,-8),(286,38,43,s*52,-8),
          (336,44,52,s*49,-2),(401,44,55,s*46,0),(457,41,54,s*42,0)],DARK,20,7,.045)
    section(side+' trail boot')
    def at(a,z,w,d,x,y):
        q=y-d*cos(a)
        h=z+min(1,max(0,(q+57)/42))*max(0,24-z*.5)
        return s*(x+w*sin(a)-.17*q),q,h
    p=[(0,25,59,58,-33),(6,26,61,58,-33),(12,26,62,58,-33),
       (24,27,56,58,-28),(35,24,47,58,-19),(44,22,30,58,-6),
       (57,21,26,58,0),(79,23,27,58,0),(109,22,28,58,0),
       (155,30,35,57,0),(193,35,38,56,1),(213,36,39,55,1)]
    grid([[at(j*tau/20,*r) for j in range(20)] for r in p],lambda i,j:OX if i<2 else BOOT)
    loft([(0,17,19,s*56,11),(6,18,20,s*56,11),(28,22,22,s*56,11)],DARK,14)
    section(side+' leg wraps')
    for j in range(8):
        def wrap(t):
            a=t*tau
            z=59+18*j+21*t
            return at(a,z,23+1.94*j,27+1.84*j,58-j*.4,0)
        stripe([wrap(i/24) for i in range(25)],6,HIDE if j%2==1 else WINE,7)
        stripe([tuple(Vector(wrap(i/24))+Vector((0,0,5))) for i in range(25)],1.4,EDGE,5)


def skirts(s,side):
    section(side+' saddle skirt')
    rows=[(82,162,165,0,50),(140,168,158,0,36),(213,145,141,0,24),
          (332,115,113,0,9),(405,104,97,0,0),(468,95,84,0,0),
          (515,79,67,0,0),(549,62,52,0,0)]
    def cut(t,u,d=0):
        front=.05+.47*t**1.12
        rear=pi-.05-.23*t**.9
        a=s*(front+u*(rear-front))
        z=549-t*(349+97*sin(u*pi)+53*u+25*u*u+8*sin(3*pi*u))
        return ellipse(rows,a,z,2.4*sin(10*a+2*t)+d)
    patch([[cut(i/36,j/40) for j in range(41)] for i in range(37)],
          lambda i,j:EDGE if j in (0,39) or i==35 else RED if j in (1,38) or i==34 else COAT)
    for u in (0,.05,.95,1):
        stripe([cut(i/36,u) for i in range(37)],1.8,BRASS,6)
    for t in (1,.95):
        stripe([cut(t,j/40) for j in range(41)],2,BRASS)
    section(side+' gold scrolls')
    for start,sign in [(.1,1),(.90,-1)]:
        def edge(x,t):
            return cut(.95-.87*t,start+sign*(.09+.025*sin(9*t)+.087*x),1.25)
        branch(edge,1.35,12)
        for k in range(4):
            def sprig(x,t):
                return cut(.91-.188*k-.14*t,start+sign*(.11+.18*t+.032*x),1.3)
            branch(sprig,.91,4)


def build():
    traveller()
    bodice()
    section('Seat')
    loft([(398,75,53),(440,84,63),(496,72,56),(547,62,46)],DARK,22)
    for s,side in SIDES:
        sleeves(s,side)
        skirts(s,side)
        leg(s,side)
    metres(1.86)
