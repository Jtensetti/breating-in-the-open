"""Knytling women. Drawing coordinates follow m211, with the wearer's left on +X."""
from math import *
from mathutils import Vector as V, Euler
import bear_men as b
from bear_men import section, orb, pipe, skin, shape, mat, on, band
from bear_dress import SIDES, sheet, cord, bloom, petal
import knyt_men as m
import form

U=1.12/900
GREEN='778f36'
LIGHT='afb74f'
JAW='edca84'
CREAM='ffe7b9'
WHITE='fff1d2'
HONEY='db9a3a'
PEARL='ffe2a5'
BRONZE='9a6b3f'
BROWN='4c3021'
INK='241924'
RUST='a94026'
NAVY='233455'
BERRY='8b2828'

# Hip, shoulder, elbow, wrist, throat, head shift, head breadth, eye opening.
FIT={1:(444,(91,0,637),(140,0,536),(176,-16,416),613,26,.99,1),
     2:(411,(97,0,619),(142,3,511),(189,-13,421),599,15,.86,.98),
     3:(394,(106,0,594),(157,1,503),(201,-23,406),573,-6,.93,.87),
     4:(465,(100,0,686),(133,0,601),(164,-20,505),657,76,.93,.62)}
# Each vent has its own bearing. The customs-house tail leaves beside the tassel.
TAIL={1:(434,249,390,59,-38),2:(398,230,287,69,32),
      3:(414,238,399,58,-32),4:(501,230,477,59,-46)}


def sheer(parts,code):
    name,alpha=('cooling shell',.48) if code=='V102' else ('organza',.52)
    source=next(p for p in parts if p.name=='Left '+name)
    fabric=source.data.materials[0].copy()
    fabric.name='Orange rain skin' if code=='V102' else 'Ivory organza'
    node=fabric.node_tree.nodes.get('Principled BSDF')
    node.inputs['Alpha'].default_value=alpha
    fabric.diffuse_color=(1,.73,.32,alpha)
    fabric.surface_render_method='BLENDED'
    fabric.use_backface_culling=code=='V102'
    for p in parts:
        if p.name.endswith(name):p.data.materials[0]=fabric


def start(k):
    b.scale(1.12,900)
    _,_,_,_,neck,lift,w,h=FIT[k]
    green,bright,jaw={1:('4b6b32','919846','edbd65'),2:('669952','aeca78','f3cf95'),
                      3:('889038','b7b344','e2c289'),4:('4b712f','9caa4a','f5d399')}[k]
    section('Throat')
    shape([(neck-37,48,48),(neck,47,45),(neck+27,43,43),
           (651+lift,49,50),(669+lift,59,61),(698+lift,68,70)],
          lambda i,j:jaw if j<4 or j>11 else green,16)
    section('Skull')
    profile=[(651,25,-49,12),(660,48,-83,44),(680,84,-120,71),(696,100,-136,89),
             (708,105,-139,97),(718,105,-137,98),(731,102,-121,101),(750,96,-102,96),
             (779,87,-88,92),(802,76,-76,78),(821,56,-58,59),(836,34,-35,35),(840,7,-8,8)]
    def face(j,a,bump=0):
        i=min(11,int(j))
        z,r,lo,hi=[u+(v-u)*(j-i) for u,v in zip(profile[i],profile[i+1])]
        d=cos(a)
        y=lo*b.spow(d,.86) if d>0 else -hi*d
        z+=11*exp(-((j-4)/2.7)**2-((acos(cos(a))-.85)/.32)**2)
        return V(((r*w+bump)*b.spow(sin(a),.92),y-bump*d,z+lift))
    def dye(i,j):
        if cos(tau*(j+.5)/32)>-.1 and i<=4:return jaw if i<4 else 'd7b863'
        return green if (i+j*3)%7 else bright
    skin([[face(i,tau*j/32) for j in range(32)] for i in range(len(profile))],dye)
    section('Cheek scales')
    for j in range(5,11 if k in (1,4) else 7):
        for i in range(16):
            a=tau*(i+.48*(j%2))/16
            if j<8 and cos(a)>.42:continue
            u=face(j,a)
            orb(u,5+3*sin(a*7+j)**2,bright if (i+j)%3==0 else '526d39',5,3)
    if k in (1,4):
        for j in range(6):
            p=face(11.9-.94*j,pi,3)
            orb(p,11-j*.65,b.brass if k==1 else green,8,4)
        for s,side in SIDES:
            orb((s*34,1,833+lift),11,bright,8,4)
    section('Smile')
    pipe([face(4,i*.11,1.3) for i in range(-10,11)],
         [.3+1.9*cos(i*.15) for i in range(-10,11)],'623319',5)
    for s,side in SIDES:
        section('Smile')
        orb(face(6.11,s*.15,3),(7,6,7),bright,8,4)
        orb(face(6.04,s*.15,8),(3.8,3,4),BROWN,7,4)
        for i in range(5):
            orb(face(5.18+.15*sin(i*7),s*(.33+i*.15),1),3,bright,5,3)
        section(side+' eye')
        e=(0,0,s*.56)
        spin=Euler(e).to_matrix()
        def eye(x,y,z):
            return V((s*56*w,-88,746+lift))+spin@V((s*x,y,h*z))
        for dx,y,z,xr,yr,zr,c,n,steps in [
                (0,4,0,34,21,34,green,12,6),(0,-5,0,28,17,26,BROWN,12,6),
                (0,-11,0,24,16,22,'e7941b',12,6),(-2,-18,-2,18,11,16,'ffbf2c',10,5),
                (-5,-26,1,9,6,14,'271421',10,5),(-8,-31,7,3,2,4,'fff9da',6,3)]:
            orb(eye(dx,y,z),(xr,yr,zr*h),c,n,steps,e)
        pipe([eye(32*cos(a*pi/8),-10,32*sin(a*pi/8)) for a in range(9)],
             [1,5,7,8,8,8,7,5,1],bright,6)
        pipe([eye(28*cos(a*pi/8),-15,-24*sin(a*pi/8)) for a in range(9)],4,bright,5)
        pipe([eye(-23,-19,10),eye(-10,-19,22),eye(8,-18,24),
              eye(23,-17,16),eye(34,-17,8),eye(46,-17,14)],[1,2.7,3,4,3,.3],INK,5)


def hands(k,s,side):
    x,y,z=FIT[k][3]
    m.hand(s,side,x,y,z)
    if k in (1,2):
        pts,faces,cols,_=form._parts[side+' hand']
        for j,c in enumerate(cols):
            if c==m.LEAF:cols[j]='478d4d' if k==2 else '67792c'


def tail_path(k):
    root,y,z,r,side=TAIL[k]
    pts=[V((0,75,root)),V((0,105,root-4)),V((side*.1,130,root-12))]
    radii=[25,23,20]
    sign=-1 if k==2 else 1
    a0=1.98 if k==2 else -2.85
    for i in range(37):
        a=a0+sign*i*.27
        q=r*exp(-.051*i)
        pts.append(V((side*(.66+.34*min(i/7,1))-.45*q*cos(a),y+q*cos(a),z+q*sin(a))))
        radii.append(16.2*exp(-.043*i))
    return pts,radii


def tail(k):
    pts,radii=tail_path(k)
    section('Grasping tail')
    pipe(pts,radii,'538749' if k==2 else GREEN,9)
    section('Tail scutes')
    for j in range(2,27,3):
        u=(pts[j+1]-pts[j-1]).normalized()
        n=u.cross(V((.91,.43,0))).normalized()
        orb(pts[j]+n*(radii[j]*.93),radii[j]*.28,LIGHT,5,3)
    orb(pts[-1],radii[-1],LIGHT,6,3)


def shoes(k,s,side):
    x=s*{1:70,2:58,3:81,4:55}[k]
    section(side+' shoe')
    c={1:'44312c',2:'955426',3:'812d2d',4:'36441d'}[k]
    raised=74 if k==4 else 0
    rows=[(0,42,73,-25),(6,46,76,-26),(11,45,76,-26),(26,45,71,-23),
          (36,43,67,-19),(47,36,47,-9),(57,32,39,-4),(68,31,34,0)]
    shape([(z+raised,w,d,x,y) for z,w,d,y in rows],
          lambda i,j:BROWN if i==0 else HONEY if i==1 and k!=1 else c,16,.86,
          warp=lambda i,a,x,y,z:(x-s*min(0,y)*.16,y,z))
    if k==4:
        section(side+' platform')
        for d,y in ((39,-57),(18,28)):
            shape([(0,33,d,x,y),(8,37,d+1,x,y),(59,40,d+2,x,y),(75,43,d+6,x,y)],
                  lambda i,j:b.brass if i in (0,2) else BRONZE,10,.65)
        bloom((x,-101,37),24,CREAM,n=6)
        for i in (-1,0,1):
            orb((x+15*s+i*16,-88,100),(9,14,12),JAW,7,4)
    if k==3:
        section(side+' shoe flower')
        bloom((x+s*8,-83,33),17,HONEY,n=6)
        m.press(side+' shoe flower',side+' shoe')


def reed(p,r,c,back=False):
    x,y,z=p
    d=1 if back else -1
    pipe([(x,y,z-r*1.6),(x,y+d*2,z-r*.75),(x,y,z)],1.9,HONEY,4)
    for i in (-1,1):
        petal((x,y,z-r*(1+.18*i)),i*r*.76,r*.45,r*.16,HONEY,back)
    bloom(p,r,c,back,n=6)


def pinwheel(p,r,c,border=4):
    x,y,z=p
    pipe([(x+r*sin(a),y,z+r*cos(a)) for a in [tau*i/18 for i in range(18)]],
         border,c,6,True)
