"""323 · Along the Herding Path. Cut to open around a saddle."""
from math import sin, cos, tau, pi
import form
from form import section, loft, ball, curve, mat
from fox_men import grid, patch, ellipse, stripe, SIDES
from elf_children import upper, lower

CORAL, WELT, CLAY, PEACH = 'be5440','843629','a84134','dc8158'
BUFF, CREAM, LEAF, BARK = 'd3a66e','f7dfb0','edc385','623920'


def sun_hat():
    section('Felt hat')
    def edge(a,t):
        x=(69+40*t)*sin(a)
        y=5-(76+39*t)*cos(a)
        z=863+24*cos(a)-t*(25-6*cos(a)+4*cos(2*a)+4*sin(3*a))
        return x,y,z
    rings=[[edge(tau*i/48,t/7) for i in range(48)] for t in range(8)]
    grid(rings,BUFF,cap=False)
    stripe(rings[-1],3.4,LEAF,7,True)
    stripe(rings[-2],1.2,BARK,5,True)
    for k in (3,4):
        stripe(rings[k],.8,LEAF,5,True)
    grid([[(w*sin(a),5-d*cos(a),z+v*cos(a)+2*sin(4*a)) for a in [tau*i/48 for i in range(48)]]
          for w,d,z,v in [(71,78,859,24),(74,79,870,24),(72,76,886,21),
                          (69,73,907,16),(55,59,921,13),(32,34,929,6),(1,1,928,1)]],BUFF,cap=False)
    ball((0,5,928),(3,3,2.4),BUFF,8,5)
    section('Hat band and trailing ribbons')
    grid([[(w*sin(a),4-d*cos(a),z+24*cos(a)) for a in [tau*i/48 for i in range(48)]]
          for w,d,z in [(75,80,862),(76,81,865),(75,81,877),(74,80,880)]],
         lambda i,j:CLAY if i==1 else PEACH,cap=False)
    ball((0,91,836),(15,12,12),CLAY)
    for s,side in SIDES:
        def ribbon(t,u):
            return s*(9+14*t+10*u),96+min(34,124*t)+3*cos(pi*u)+4*sin(t*6),838-t*(101+9*s)+4*u*t+13*sin(min(t*10,pi))
        patch([[ribbon(i/12,j/4-1) for j in range(9)] for i in range(13)],
              lambda i,j:PEACH if j in (0,7) else CORAL)
        section(side+' chin tie')
        curve([(s*72,-19,873),(s*62,-20,819),(s*49,-41,787),(s*25,-48,757),
               (0,-48,741)],3.8,LEAF,7)
        curve([(0,-49,741),(s*20,-55,745),(s*29,-58,733),(s*14,-57,731),
               (0,-52,741),(s*9,-59,724),(s*13,-63,701-s*6)],3.6,LEAF,7)
        section('Hat band and trailing ribbons')
    ball((0,-54,741),7,BUFF)


def divided_skirts():
    section('Linen undershirt')
    loft([(386,109,88),(390,110,88),(424,108,84),(464,105,82),(495,96,79)],CREAM,36,14,.019)
    for s,side in SIDES:
        section(side+' saddle skirt')
        def flared(a,t,h=0):
            r=1.5*t*cos(14*a+.4*s)+h
            w=102+30*t+r+5*sin(pi*t)
            d=82+22*t+r+4*sin(pi*t)
            return (s*w*sin(a),-d*cos(a),520-(206-38*cos(a)-10*sin(3*a))*t)
        def panel(u,t,h=0):
            start=.20*t-.41*s*(1-t)
            end=pi-.28*t**2
            return flared(start+u*(end-start),t,h)
        patch([[panel(i/48,j/20) for i in range(49)] for j in range(21)],CORAL)
        for t in (.957,1):
            stripe([panel(i/48,t,1) for i in range(49)],2 if t==1 else 1,WELT if t==1 else PEACH)
        for u in (0,1):
            stripe([panel(u,j/24,1) for j in range(25)],2.5,WELT)
            stripe([panel(.017+.966*u,j/24,1) for j in range(25)],1.2,PEACH)
        section(side+' meadow embroidery')
        def leaf(u,t):
            return panel(1-u,t,2.1)
        stripe([leaf(.094+.018*sin(j*.36),.90-j*.025) for j in range(24)],1.3,LEAF)
        for i in range(6):
            t=.88-i*.091
            for b in (-1,1):
                u=.094+.018*sin((.9-t)*14.4)
                size=1-i*.061 if b==1 else .66
                tip=u+.075*b*size
                stripe([leaf(u,t),leaf((u+tip)*.5,t-.051),leaf(tip,t-.13*size)],
                       [1.4,5*size,.45],LEAF,6)
        for b in range(3):
            stripe([leaf(.10+.05*b,.91-.026*b),leaf(.135+.05*b,.885-.026*b),leaf(.17+.05*b,.89-.026*b)],
                   [.6,4,.3],CREAM)


def closures(rows,bronze):
    section('High collar')
    loft([(697,63,59),(718,48,46),(729,44,40),(748,43,38),(751,42,37)],CORAL)
    for z in (733,747):
        stripe([(44*sin(a*tau/32),-40*cos(a*tau/32),z) for a in range(32)],2,PEACH,6,True)
    section('Diagonal binding')
    def seam(t,h=0):
        return ellipse(rows,.83-1.6*t+.36*t**3,713-193*t,3+h+max(0,t-.86)*28)
    stripe([seam(j/32) for j in range(33)],5,WELT,7)
    stripe([seam(j/32,4) for j in range(33)],1.8,PEACH,5)
    section('Domed buttons')
    for t in (.07,.235,.405,.57,.74,.92):
        ball(seam(t,5),(8,6,8),BARK,10,6)
        ball(seam(t,9),(6.8,4,6.8),bronze,12,7)
        ball(seam(t,12),2.6,LEAF,8,4)
    for s,side in SIDES:
        section(side+' waist straps')
        for z in (541,573):
            def strap(a,k,h):
                return ellipse(rows,s*a,z+k,3+h)
            patch([[strap(.69+i/12*1.35,k,0) for i in range(13)] for k in (-6,0,6)],BARK)
            for k in (-6,6):
                stripe([strap(.69+i/12*1.35,k,0) for i in range(13)],1.3,BUFF)
            stripe([strap(a,k,3) for a,k in [(.78,-8),(.96,-8),(.96,8),(.78,8)]],2.7,bronze,6,True)
            for a in (1.13,1.96):
                ball(strap(a,0,-1),4.6,bronze,9,5)


def build():
    from orchard_child import portrait, wings
    skin=portrait(323)
    bronze=mat('Weathered stirrup brass','c38844',.56,.36)
    lower(143,'36354b',bronze)
    # Extend the boot shafts without shifting the seat or flattening the toes.
    for name in ('Joined seat and gathered legs','Right boot and bindings','Left boot and bindings'):
        v=form._parts[name][0]
        v[:]=[(x,y,z+30*max(0,min((z-80)/85,1,(315-z)/150))) for x,y,z in v]
    rows=upper(113,skin,CORAL,CLAY)
    for name in ('Joined shoulders sleeves wrists and palms','Right fingers','Left fingers'):
        v=form._parts[name][0]
        v[:]=[(x+(1 if x>0 else -1)*max(0,min(1,(abs(x)-104)/17))*max(0,min(1,(600-z)/130))*8,y,z) for x,y,z in v]
    divided_skirts()
    closures(rows,bronze)
    sun_hat()
    wings(323,56,656)
