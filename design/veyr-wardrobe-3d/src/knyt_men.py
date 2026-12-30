"""Compact Knytling men. Same drawing units and smiling jaw construction as V110."""
from math import *
from mathutils import Vector as V, Euler
import bear_men as b
from bear_men import section, orb, pipe, skin, shape, mat, on, band
from bear_dress import SIDES, sheet, cord, bloom, petal
import form

U=1.16/865
LEAF='829135'
LIGHT='afad41'
JAW='f4d395'
MOSS='626d26'
BONE='ffe4b9'
PALE='e7bb80'
WINE='752a26'
INK='331923'
ROSE='c76058'
TOBACCO='8e4928'
BRICK='a54728'
FLAX='e5ae5d'
DARK='47281c'


def start():
    b.scale(1.16,865)


def wave(i,a,x,y,z):
    return x+3.4*cos(7*a+i*.45), y+3*sin(6*a-i*.71),z+1.9*sin(a*4+i)


def head(k):
    # The fan neck of the rider, round caster and narrow-eyed clerk
    # differ in breadth, height and position of the eyelids.
    section('Throat')
    shape([(575,66,65),(611,74,71),(645,67,68),(671,66,71),(695,79,79)],MOSS,16)
    if k==2:
        section('Throat fan')
        shape([(584,12,10,0,-103),(593,40,22,0,-100),(622,66,35,0,-85),
               (651,58,43,0,-62),(680,58,47,0,-55),(703,65,57,0,-50)],
              lambda i,j:'d89e4a' if j%3==1 else 'f2c56a',24,warp=wave)
    profile=[(651,32,-62,21),(657,54,-87,48),(670,78,-115,75),(690,96,-134,87),
             (708,105,-142,95),(715,107,-144,99),(722,107,-142,101),(733,105,-131,102),
             (749,100,-108,103),(769,96,-94,99),(791,92,-87,95),(817,80,-77,83),
             (840,55,-53,57),(849,33,-29,33),(854,7,-6,8)]
    width={2:.87,3:1.13,4:.98}[k]
    lift={2:20,3:0,4:6}[k]
    def face(j,a,h=0):
        i=min(13,int(j))
        z,w,lo,hi=[x+(j-i)*(y-x) for x,y in zip(profile[i],profile[i+1])]
        d=cos(a)
        y=lo*b.spow(d,.86) if d>0 else -hi*d
        z+=11*exp(-((j-5)/2.8)**2-((acos(cos(a))-.85)/.32)**2)
        return V(((w*width+h)*b.spow(sin(a),.92),y-h*d,z+lift))
    def dye(i,j):
        if cos(tau*(j+.5)/32)>-.12 and i<6:
            return JAW if i<5 else 'debe68'
        return (LEAF,LEAF,'78842d',LEAF,'79842b')[(i*43+j*7)%5]
    section('Scaly skull')
    skin([[face(i,tau*j/32) for j in range(32)] for i in range(len(profile))],dye)
    section('Crown and scales')
    for j in range(8,14 if k==3 else 11):
        for i in range(16 if j<12 else 10):
            a=tau*(i+.33*(j%2))/(16 if j<12 else 10)
            if j<11 and cos(a)>.31:continue
            u=face(j,a)
            r=5+4*sin(11*a+j)**2
            orb(u,r,('4c4023' if (i+j)%3 and k!=2 else LIGHT),6,3)
    if k==3:
        for i in range(-4,5):
            a=i*.32
            orb((101*sin(a),0,757+97*cos(a)),10,LIGHT,7,4)
    for i in range(3):
        orb(face(9.3+i*.69,0),6+i,LIGHT,6,3)
    section('Smile')
    pipe([face(5,i*.11,1.3) for i in range(-10,11)],
         [.3+1.9*cos(i*.15) for i in range(-10,11)],'623319',5)
    for s,side in SIDES:
        orb(face(7.25,s*.16,3),(7,6,7),LIGHT,8,4)
        orb(face(7.14,s*.16,8),(3.8,3,4),DARK,7,4)
        for i in range(5):
            orb(face(6.42+.18*sin(i*7),s*(.33+i*.15),1),3,LIGHT,5,3)
        section(side+' eye')
        e=(0,0,s*.54)
        spin=Euler(e).to_matrix()
        h={2:.91,3:1.07,4:.54}[k]
        def eye(x,y,z):
            return V((s*57*width,-92,751+lift))+spin@V((s*x,y,h*z))
        for dx,y,z,xr,yr,zr,c,n,m in [
                (0,4,0,34,21,34,MOSS,12,6),(0,-5,0,28,17,26,DARK,12,6),
                (0,-11,0,24,16,22,'e7941b',12,6),(-2,-18,-2,18,11,16,'ffbf2c',10,5),
                (-5,-26,1,9,6,14,'271421',10,5),(-8,-31,7,3,2,4,'fff9da',6,3)]:
            orb(eye(dx,y,z),(xr,yr,zr*h),c,n,m,e)
        pipe([eye(32*cos(a*pi/8),-10,32*sin(a*pi/8)) for a in range(9)],
             [1,5,7,8,8,8,7,5,1],LIGHT,6)
        pipe([eye(28*cos(a*pi/8),-15,-24*sin(a*pi/8)) for a in range(9)],4,LIGHT,5)
        section('Smile')


def hand(s,side,x,y,z):
    section(side+' hand')
    def at(i,j,h):return s*(x+i),y+j,z+h
    shape([(z+h,w,d,*at(i,0,h)[:2]) for h,w,d,i in [
        (-51,10,21,2),(-39,18,26,3),(-25,20,25,2),(-10,18,21,1),(8,17,20,0),(18,17,19,0)]],LEAF,10)
    for i,h in zip((-1,0,1),(-79,-86,-74)):
        end=at(-4,i*22,h)
        pipe([at(5,14*i,-34),at(10,18*i,-55),at(5,21*i,h+8),end],[10,9,8,6],LEAF,7)
        orb(end,7,LIGHT,7,4)
        orb(at(18,i*12,-34),4,LIGHT,6,3)
    tip=at(-22,-29,-56)
    pipe([at(-4,-12,-15),at(-15,-22,-29),at(-23,-26,-43),tip],[11,10,9,7],LEAF,7)
    orb(tip,8,LIGHT,7,4)


def tail_path(k):
    y,z,r,offset={2:(209,330,58,-15),3:(239,272,66,-33),4:(228,344,67,41)}[k]
    pts=[V((0,81,368)),V((0,115,365)),V((offset*.23,139,356))]
    radii=[25,23,20]
    # The caster curls from above. The other tails curl up from below.
    sign=-1 if k==3 else 1
    a0=1.99 if k==3 else -2.72
    for i in range(37):
        a=a0+sign*i*.27
        q=r*exp(-.051*i)
        pts.append(V((offset*(.63+.37*min(i/7,1))+.48*q*cos(a),y+q*cos(a),z+q*sin(a))))
        radii.append(16.2*exp(-.043*i))
    return pts,radii


def tail(k):
    pts,radii=tail_path(k)
    section('Grasping tail')
    pipe(pts,radii,LEAF,9)
    section('Tail scutes')
    for j in range(1,29,2):
        u=(pts[j+1]-pts[j-1]).normalized()
        n=u.cross(V((.91,-.45,0))).normalized()
        orb(pts[j]+n*(radii[j]*.93),radii[j]*.26,LIGHT,5,3)
    orb(pts[-1],radii[-1],LIGHT,6,3)
    if k==4:
        section('Tail cuff')
        for d,r,c in ((0,20,b.brass),(5,21,FLAX),(14,20,b.brass)):
            p=pts[2]+(pts[3]-pts[2]).normalized()*d
            pipe([p,p+(pts[3]-pts[2]).normalized()*5],r,c,10)


def jacket(rows,dye,trim,rise,split=0,side=0):
    # Fold the edge back up inside before the outer jacket. Both faces of
    # the rear vent remain visible above the tail in a saddle pose.
    section('Jacket body')
    def lift(a):
        return rise*max(-cos(a),0)**13+split*max(cos(a),0)**15+side*sin(a)**6
    lower,w,d,x,y=rows[0]
    def warp(i,a,x,y,z):
        return x,y,z+lift(a)*max(0,1-(z-lower)/133)
    inside=[(lower+142,w*.72,d*.72,x,y),(lower+3,w-7,d-7,x,y)]
    if split==39:
        inside=[(lower+142,65,57,x,y),(370,103,91,x,y),inside[-1]]
    shape(inside+rows,lambda i,j:trim if i==len(inside)-1 else dye,32,warp=warp)
    section('Coat braid')
    pipe([(x+w*sin(a),y-d*cos(a),lower+1+lift(a)) for a in [tau*i/32 for i in range(32)]],
         3,trim,5,True)


def breeches(k):
    colour={2:BONE,3:ROSE,4:'792622'}[k]
    section('Seat')
    shape([(299,19,29),(319,50,59),(340,77,81),(361,92,89),(390,91,88),(427,84,83),(456,78,71)],colour,16)
    for s,side in SIDES:
        x=68*s
        section(side+' leg')
        def dye(i,j):
            if k==3:
                return LEAF if i<3 else '9c463c' if j%4<2 else BONE
            if k==4:
                return BONE if i<4 else WINE if i<=6 else colour
            return colour if i>=2 else TOBACCO
        profile={
            2:[(140,32,35),(171,34,39),(183,32,37),(194,37,42),(207,45,46),(224,62,69),
               (242,66,77),(275,62,76),(329,60,74),(375,56,69),(409,50,59)],
            3:[(104,32,33),(131,34,35),(146,37,41),(165,35,38),(171,46,57),(185,51,60),
               (194,48,54),(205,64,78),(223,72,93),(253,72,94),(295,66,92),(336,66,86),
               (372,62,80),(406,58,74)],
            4:[(40,25,30),(74,27,32),(111,32,33),(138,34,38),(151,33,40),(156,40,43),
               (173,43,45),(186,46,48),(194,55,60),(226,67,81),(267,67,78),(321,62,75),
               (369,59,68),(406,53,60)]}[k]
        def folds(i,a,u,v,h):
            f=max(0,min(1,(h-175)/24))
            g=max(0,min(1,(h-(275 if k==4 else 315))/82))
            width={2:.24,3:.17,4:.20}[k]
            return ((u+f*(3.3*sin(7*a+i*.76)+s*(6 if k==3 else 2)))*(1-width*g),
                    (v+f*4*cos(6*a+i*.42))*(1-.18*g),h+f*3*sin(4*a+i))
        shape([(z,w,d,x,-3 if 135<z<230 else 0) for z,w,d in profile],
              dye,24 if k==3 else 16,warp=folds)
        section(side+' shoe')
        def toe(i,a,u,v,z):
            rise=max(0,-v-89) if k==2 else 0
            return u+s*max(0,-v)*(.32 if k==2 else .2),v,z+rise*rise*.012
        shape([(z,w,d,x,y) for z,w,d,y in [
                (0,41,75,-26),(8,44,77,-26),(15,44,77,-26),(19,44,75,-26),
                (30,43,73,-25),(39,40,67,-22),(49,34,55,-13),(61,30,37,-3),(75,30,32,0)]],
              lambda i,j:DARK if i==0 else TOBACCO if i==1 else [TOBACCO,WINE,'36252a'][k-2],16,.86,toe)
        if k==2:
            section(side+' curled toe')
            pipe([(x+s*28,-70,24),(x+s*34,-97,24),(x+s*39,-116,30),
                  (x+s*44,-126,42),(x+s*48,-126,55)],[23,20,14,9,3],TOBACCO,9)
        elif k==4:
            section(side+' shoe buckle')
            b.buckle((x+s*10,-60,47),46,21,3.8,s*.14)
            for i in range(3):
                orb((x+s*(35+3*i),-19,161+i*16),7,b.brass,8,4)


def sprig(p,r,c,back=False):
    x,y,z=p
    d=1 if back else -1
    pipe([(x,y,z-r*1.5),(x,y+d*2,z-r*.75),(x,y,z)],1.9,FLAX,4)
    for i in (-1,1):
        petal((x,y,z-r*(1+.18*i)),i*r*.76,r*.45,r*.16,FLAX,back)
    bloom(p,r,c,back,n=6)


def press(name,target):
    """Drape each stitch on the curved base before the UV pass."""
    from mathutils.bvhtree import BVHTree
    verts,faces,_,_=form._parts[target]
    tree=BVHTree.FromPolygons([V(p)/U for p in verts],faces)
    points=form._parts[name][0]
    for i,point in enumerate(points):
        x,y,z=V(point)/U
        s=-1 if y<0 else 1
        hit=tree.ray_cast(V((x,s*220,z)),V((0,-s,0)))[0]
        if hit is None:continue
        relief=2.1+1.4*atan(s*(y-hit.y)*.17)
        points[i]=tuple(U*V((x,hit.y+s*relief,z)))
