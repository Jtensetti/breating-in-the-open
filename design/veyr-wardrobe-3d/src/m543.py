"""Island Excursion. Quartering wind across a split mantle and a long fringed sash."""
from form import *
from fox_men import metres, stripe, patch, ellipse, SIDES
from elf_children import upper, lower
from crag_child import head


def build():
    skin=head(543)
    blue,ink,gold,red='364f75','22344d','ebbc68','a63625'
    bronze=mat('Hammered shell','ce853b',.63,.32)
    lower(113,'765039',bronze)
    body=upper(113,skin,blue,ink)
    section('Standing collar')
    loft([(699,54,49),(716,43,42),(738,41,39),(744,42,41)],blue)
    ring((0,0,740),42,40,2,gold)
    section('Knotted jacket')
    for z in [594,626,658,690]:
        pts=[ellipse(body,i*.055,z,4) for i in range(-6,7)]
        stripe(pts,3,gold)
        for i in [-1,1]:
            x,y,_=pts[0 if i<0 else -1]
            curve([(x,y,z),(x+i*6,y+2,z+5),(x+i*11,y+4,z),(x+i*6,y+2,z-6),(x,y,z)],2,gold)
        ball(ellipse(body,0,z,6),(7,5,8),bronze)
    for s,side in SIDES:
        section(side+' jacket skirt')
        def panel(t,f):
            a=s*(pi*t+.04+.18*(1-f)*(1-t))
            w=98+25*(1-f)+3*cos(6*a)
            return w*sin(a),-(w*.79+3*sin(a*7))*cos(a),396+147*f+15*cos(a)
        patch([[panel(k/32,i/10) for k in range(33)] for i in range(11)],blue)
        for f,r,c in [(0,4,ink),(.045,1.9,gold)]:
            stripe([panel(k/32,f) for k in range(33)],r,c)
        stripe([panel(0,k/10) for k in range(11)],2,gold)
        section(side+' boot welt')
        ring((s*50,0,209),39,41,5,'b48858')
        ring((s*50,0,201),39,41,3,'382720')
    section('Twisted sash')
    loft([(516,96,81),(540,98,82),(561,94,77),(572,88,75)],red)
    for i in range(6):
        stripe([(97*sin(a),-80*cos(a),523+7*i+8*sin(a*2+i*.4)) for a in [tau*j/48 for j in range(48)]],
               6,['92291f','c1472b','ac3524'][i%3],8,True)
    section('Fringed tails')
    ball((52,-75,545),(28,22,25),red,18,12,(0,.6,.4))
    for j in (0,1):
        def end(u,t):
            return 50+u*(13+10*t)+(34-54*j)*t,-88-23*sin(2*t)-12*j+3*sin(u*8),541-(230-37*j)*t+4*sin(u*3)
        patch([[end(k/8-1,i/32) for k in range(17)] for i in range(33)],
              lambda i,k:'e59960' if i in (27,29) else red)
        for k in range(16):
            p=Vector(end(k/8-1,1))
            stripe([p,p+Vector((1,0,-13)),p+Vector((3,2,-23-5*cos(k)))],[1.6,1.3,.8],red)
    # Walk from the short front edge over the back to the long outer corner.
    def mantle(u,t):
        a=.31+(tau-.62)*u
        a+=t**.63*(.98-1.92*u)
        reach=342-75*sin(a)+31*cos(a)
        z=732-t*reach-5*cos(a)
        flare=1-(1-min(1,t*5))**2
        w=38+flare*124+78*t
        d=37+76*flare+38*t
        fold=(4+14*t)*sin(9*a+2*t)*flare
        return Vector(((w+fold)*sin(a),-(d+fold)*cos(a)+16*t,z))
    section('Lift cape')
    patch([[mantle(i/72,j/32) for i in range(73)] for j in range(33)],
          lambda j,i:'cd791a' if j in (1,31) else 'eaa02a')
    for side in [0,1]:
        stripe([mantle(side,t/32) for t in range(33)],3,'fff0bf')
    stripe([mantle(i/72,1) for i in range(73)],3,'ffdc8c')
    section('Leaf binding')
    def edge(u,t):
        a=mantle(u,t)
        return a+Vector((a.x,a.y-18,0)).normalized()*2
    stripe([edge(i/144,.925) for i in range(145)],2,'fff2bc')
    for i in range(32):
        u=(i+.1)/32
        for sign in (-1,1):
            stripe([edge(u+k*.004,.925+sign*.012*k) for k in range(5)],[1,4,5,3,.4],'ffebad',6)
    section('Low shell clasp')
    curve([mantle(0,.09),(24,-79,688),(0,-86,679),(-30,-80,684),mantle(1,.1)],5,'f2b844')
    ball((-30,-82,685),(18,8,18),bronze)
    ball((-30,-89,685),(11,5,11),ink)
    ball((-30,-94,685),(7,3,7),'89c3b0')
    metres(1.235)
