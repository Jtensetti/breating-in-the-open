"""V219. A pleated sun fan and a tied halter for the Cloud Orchard rider."""
from form import *
import form, elf_women as e
from fox_men import SIDES, grid, stripe, patch, ellipse, metres, sprig
from fox_womenswear import blossom
from mathutils.bvhtree import BVHTree

STRAW,LIGHT,HONEY='dca050','f6cc7d','a4612c'
TEAL,PINE,SILK='175158','173338','3b7c78'
GOLD,SKIN,HAIR='de9d45','b97247','261b17'
OAK,BROWN,STITCH,RED='6f4027','4d281d','bc7b42','9d3323'


def singer():
    e.face(2)
    for name in ['Left long ear','Right long ear','Cheek paint','Crown']:
        del form._parts[name]
    for name,(v,f,c,_) in form._parts.items():
        v[:]=[(x*.93,y,771+(z-771)*.93) for x,y,z in v]
        c[:]=[SKIN if col==e.SKIN[2] else HAIR if col==e.HAIR[2] else col for col in c]
    for s,side in SIDES:
        section(side+' ear')
        ball((s*39,0,809),(7,8,14),SKIN)
        ball((s*44,-3,810),(4,5,9),'964332')
        ball((s*43,-4,798),3.7,GOLD)
        stripe([(s*43+4*sin(tau*i/12),-5,790+8*cos(tau*i/12)) for i in range(12)],1.2,GOLD,6,True)
        section('Crop')
        for k in range(10):
            a=s*(.38+.25*k)
            def lock(d,z,r):
                return (r*sin(a+d),-1-1.19*r*cos(a+d),z)
            h=823+27*cos(a)+16*max(0,cos(a))**4
            curve([lock(-.44,870,31),lock(-.18,845,42),lock(0,h,45),lock(-.18,h-20,44)],
                  [6,10,7,.6],HAIR if k%3 else '422d23',7)
        for k in range(8):
            ball((s*(9+25*sin(k)),39+6*cos(k),799+12*cos(3*k)),(12,14,18),HAIR,9,6)
        section(side+' feelers')
        for j in (0,1):
            p=[(s*19,-34,858),(s*29,-48,883),(s*(47+8*j),-64,927-27*j),
               (s*(67+19*j),-78,945-39*j),(s*(82+32*j),-85,943-44*j)]
            curve(p,[1.7,1.3,1,.92,.6],BROWN,6)
            ball(p[-1],2.2,GOLD)


def bonnet():
    section('Woven brim')
    loft([(847,53,60),(865,54,60),(887,48,53),(898,34,40),(904,4,6)],STRAW,32)
    def brim(a,t,d=0):
        c=cos(a)
        return ((42+101*t)*sin(a),-(47+85*t)*c,863+t*(15*c-11-26*sin(a))+7*sin(t*pi)+d)
    patch([[brim(j*tau/80,i/18) for j in range(81)] for i in range(19)],
          lambda i,j:LIGHT if i%4==0 else STRAW if i%4!=3 else 'c88640')
    for t,col,r in [(0,HONEY,2),(.17,TEAL,3.8),(.23,TEAL,1),(.89,TEAL,2),(1,HONEY,3)]:
        stripe([brim(j*tau/80,t) for j in range(80)],r,col,7,True)
    for i in range(14):
        sprig(lambda x,t:brim(tau*(i+t)/14,.53+x*.19+.069*sin(6*t),1),TEAL,.95,4)
    for i in range(10):
        stripe([(w*sin(i*tau/10),-d*cos(i*tau/10),z) for w,d,z in [(55,61,862),(49,54,887),(35,41,898),(4,6,904)]],1.7,TEAL,6)
    # The front view wins the conflict about the side of the folded brim.
    section('Left straw fan')
    def fold(j,t):
        a=-.69+2.18*j/24
        r=(15+t*(99+10*cos(3*a)+5*cos(j*pi)))
        return 58+r*cos(a),-20+35*t+r*.34*sin(a)+t*11*cos(pi*j),857+r*sin(a)
    patch([[fold(j,t/13) for j in range(25)] for t in range(14)],
          lambda i,j:LIGHT if i==12 else STRAW if j%2 else 'b87434')
    for j in range(25):
        stripe([fold(j,i/13) for i in range(14)],1.8 if j%2 else 1.2,LIGHT if j%2 else HONEY,6)
    for t in [1,.93,.84]:
        stripe([fold(j,t) for j in range(25)],1.3,LIGHT,6)
    ball((64,-23,856),(14,10,14),TEAL)
    blossom((64,-32,856),GOLD,LIGHT,16)


def rider():
    torso,_=e.blouse(2,SKIN,[1,.94,.87,.82,.79,.78,.75,.73,.68,.68,.67,.67,.62,.56,.52,.49,.59,.65,.64])
    for key in ['Shoulders and continuous sleeves','Right hand','Left hand']:
        vs,f,c,_=form._parts[key]
        c[:]=[SKIN]*len(c)
        vs[:]=[(x*.91 if abs(x)>97 else x*.97,y,z) for x,y,z in vs]
    section('Halter back')
    def back(x,t,d=0):
        a=pi-x*(.85-.12*t+.22*sin(t*pi))
        return ellipse(torso,a,596+151*t+6*x*x,6+d)
    patch([[back(j/18-1,i/24) for j in range(37)] for i in range(25)],TEAL)
    for t in (0,1):
        stripe([back(j/18-1,t) for j in range(37)],2,GOLD,6)
    sprig(lambda x,t:back(x*.45,.055+.88*t,1),GOLD,1.35,8)
    for s,side in SIDES:
        section(side+' halter')
        def panel(u,t,d=0):
            a=.21-.15*(1-t)**4+.17*t**3+u*(.24+.84*sin(t*pi)**.7+.36*t)
            z=558+t*191+34*u*(1-t)**2
            return ellipse(torso,a*s,z,6+1.6*sin(14*u+1.9*t)+d)
        patch([[panel(j/20,i/36) for j in range(21)] for i in range(37)],
              lambda i,j:SILK if j in (1,18) else TEAL)
        for u in [0,1]:
            stripe([panel(u,i/36) for i in range(37)],1.75,GOLD)
        for k in [0,1]:
            sprig(lambda x,t:panel(.5+.32*x,.15+.34*t+.39*k,1.3),GOLD,1,6)
        stripe([back(s,i/24) for i in range(25)],2,GOLD)
        patch([[ellipse(torso,s*(.36+2.08*j/20),732+18*i/5,6) for j in range(21)] for i in range(6)],TEAL)
        stripe([ellipse(torso,s*(.36+2.08*j/20),750,6) for j in range(21)],1.6,GOLD,6)
        section(side+' gold ties')
        for z in (600,625,650):
            stripe([ellipse(torso,s*(1.15+j*.068),z,5) for j in range(21)],3.8,BROWN,7)
            for k in (1.38,1.65,1.92):
                ball(ellipse(torso,s*k,z,7),(4.5,4,5),GOLD,10,6)
        section('Waist knot')
        def tail(u,t):
            return s*(5+14*t+8*sin(6*t)+u*(9+4*sin(5*t))),-61-23*sin(2*t)-4*u*u+2*sin(4*u),561-t*(92-16*s+10*u)
        patch([[tail(j/6-1,i/24) for j in range(13)] for i in range(25)],TEAL)
        for u in [-1,1]:
            stripe([tail(u,i/24) for i in range(25)],1.4,GOLD,6)
        stripe([(s*x,y,z) for x,y,z in [(0,-63,558),(13,-66,567),(18,-64,575),(6,-63,574),(0,-61,561)]],5,TEAL,8)
    ball((0,-61,559),(13,14,12),PINE)
    for k in [-1,0,1]:
        stripe([(x,-62-13*cos(x/9),560+4*k+x*.45) for x in range(-10,11,2)],2.5,SILK,6)


def riding():
    e.feet(1,OAK,RED,BROWN)
    v,f,*_=form._parts['Joined seat and folded trousers']
    v[:]=[(x*(1+.07*exp(-((z-339)/80)**2)),y*(1+.09*exp(-((z-350)/70)**2)),z-19*max(0,(z-470)/68)) for x,y,z in v]
    tree=BVHTree.FromPolygons(v,f)
    section('Tack belt')
    rows=[(492,85,66,0,3),(514,79,63,0,3),(523,73,60,0,3)]
    def belt(a,t):
        return ellipse(rows,a,492+26*t-4*cos(a),1.5)
    grid([[belt(j*tau/48,t) for j in range(48)] for t in (0,.5,1)],BROWN)
    for t in [0,1]:
        stripe([belt(j*tau/48,t) for j in range(48)],1.8,STITCH,6,True)
    stripe([(-16,-65,489),(16,-65,489),(16,-65,512),(-16,-65,512)],2.7,GOLD,6,True)
    for s,side in SIDES:
        section(side+' pocket flaps')
        for sign in (-1,1):
            def flap(x,t,d=0):
                p=Vector((s*(51+24*x+3*t),sign*134,427+14*x*x+42*t-6*x))
                hit=tree.ray_cast(p,Vector((0,-sign,0)))[0]
                return p.x,hit.y+sign*(2+d),p.z
            patch([[flap(j/9-1,i/9) for j in range(19)] for i in range(10)],PINE)
            for t in (0,1):
                stripe([flap(j/9-1,t) for j in range(19)],1.6,STITCH)
            for x in [-1,1]:
                stripe([flap(x,i/9) for i in range(10)],1.6,STITCH)
            sprig(lambda x,t:flap(x*.69,.1+t*.79,1),GOLD,1,4)
        section(side+' riding seams')
        def seam(z,y,d=0):
            p=tree.ray_cast(Vector((140*s,y,z)),Vector((-s,0,0)))[0]
            return p.x+s*d,y,z
        for y in [0,4]:
            stripe([seam(z,y-7*sin((z-200)/91),.9) for z in range(214,502,3)],1.2,STITCH,5)
        for k in range(4):
            def crease(u):
                x=s*(56+24*u)
                z=239+17*k+5*sin(u*3+k)
                p=tree.ray_cast(Vector((x,-88,z)),Vector((0,1,0)))[0]
                return x,p.y,z
            stripe([crease(j/8-.88) for j in range(15)],[.15+3*sin(j*pi/14) for j in range(15)],OAK,7)
        section(side+' boot vine')
        def stand(a,z):
            t=(z-82)/118
            r=27+11*t
            y=t*6-(r+4)*cos(a)
            return s*(56+r*sin(a)-y*.15),y,z
        sprig(lambda x,t:stand(.26+.41*x+.22*sin(5*t),95+100*t),GOLD,1.23,7)
        blossom(stand(.32,160),'e18740',GOLD,9,.29*s)
        stripe([stand(a,207+15*abs(sin(a))) for a in [tau*i/36 for i in range(36)]],1.7,STITCH,6,True)
        stripe([stand(1.47,90+116*j/18) for j in range(19)],1.9,BROWN)
        for z in (65,78,87):
            stripe([stand(a,z+4*sin(2*a)) for a in [tau*i/30 for i in range(30)]],3,RED,7,True)


def build():
    singer()
    bonnet()
    rider()
    riding()
    from orchard_flight import wings
    wings('V219',34,51,688,1)
    metres(1.75)
