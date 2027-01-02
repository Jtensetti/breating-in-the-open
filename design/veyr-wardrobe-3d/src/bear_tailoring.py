"""Trim, cut plates and sleeves for the second group of men from Rimewake."""
from math import sin, cos, tau, pi
from mathutils import Vector as V, Euler
import form
from form import section
import bear_men as b


def patch(rows, dye, smooth=True, closed=False):
    width=len(rows[0])
    faces=[]
    colors=[]
    for i in range(len(rows)-1):
        for j in range(width if closed else width-1):
            a=width*i+j
            c=width*i+(j+1)%width
            faces.append((a,c,c+width,a+width))
            colors.append(dye(i,j) if callable(dye) else dye)
    form.mesh([b.xyz(p) for row in rows for p in row],faces,colors,smooth)


def plate(rim,normal,depth,dome,dye,side=None):
    """Raise a shallow faceted plate with a continuous returned edge."""
    ring=list(map(V,rim))
    n=V(normal).normalized()
    m=len(ring)
    center=sum(ring,V())/m
    v=ring+[p-n*depth for p in ring]+[center+n*dome]
    faces=[(i,(i+1)%m,2*m) for i in range(m)]
    faces.extend((i,(i+1)%m,m+(i+1)%m,m+i) for i in range(m))
    faces.append(tuple(range(m,2*m)))
    tones=[dye[i%len(dye)] if isinstance(dye,tuple) else dye for i in range(m)]
    form.mesh([b.xyz(p) for p in v],faces,tones+[side or tones[0]]*(m+1),False)


def leaf(a,z,width,dye,out=(0,-1,0)):
    a,z=V(a),V(z)
    axis=V(out).normalized()
    mid=a.lerp(z,.48)
    wing=axis.cross(z-a).normalized()*width
    v=[a,mid+wing,z,mid-wing,mid+axis*width*.63]
    form.mesh([b.xyz(p) for p in v],[(i,(i+1)%4,4) for i in range(4)],dye)


def flower(p,r,dye,heart,n=6,rear=False):
    x,y,z=p
    k=1 if rear else -1
    for i in range(n):
        a=tau*i/n
        leaf((x,y,z),(x+r*sin(a),y+k*2,z+r*cos(a)),r*.27,dye,(0,k,0))
    b.orb((x,y+k*2,z),(r*.29,3,r*.29),heart,6,3)


def shoot(point,h,w,stem,petal,heart,leaves=4,reverse=False):
    """Sewn branch with a tapering stem and a flower, mapped to a fitted surface."""
    def cp(u,v):
        return point(w*u,h*v)
    b.pipe([cp(u,v) for u,v in [(0,0),(.23,.27),(-.19,.62),(0,1)]],[2.5,2,1.9,1],stem,4)
    for i in range(leaves):
        v=.08+.64*i/max(1,leaves-1)
        s=1 if i%2 else -1
        leaf(cp(.15*sin(v*tau),v),cp(s*.84,v+.21),min(6,w*.23),stem,(0,1 if reverse else -1,0))
    flower(cp(0,.97),min(13,w*.53),petal,heart,6,reverse)


def sleeve(s,side,rows,cloth,pelt,claws,trim=None,hand_size=1):
    """One skin from upper sleeve to cuff with supporting rings through the elbow."""
    section(side+'full sleeve')
    def fold(i,a,x,y,z):
        wave=sin(a*5+i*.62)*2.1+sin(a*3-i*.83)
        return x+wave*sin(a),y-wave*cos(a),z+wave*1.6
    b.shape([(z,w,d,s*x,y) for z,w,d,x,y in rows],
            lambda i,j:trim if trim and i==0 else cloth,16,warp=fold)
    section(side+'paw')
    z,_,_,x,y=rows[0]
    b.paw(s,x,y,z+1,pelt,claws,hand_size)


def tail(y,z,fur,tip):
    section('Short brush')
    b.orb((0,y,z),(23,34,26),fur,11,6)
    for i in range(8):
        a=tau*i/8
        b.pipe([(14*cos(a),y+14,z+12*sin(a)),(15*cos(a),y+22,z+12*sin(a)-6),
                (10*cos(a),y+15,z+12*sin(a)-18)],[4,6,.45],tip if i%3==0 else fur,4)


def tilt_head(angle):
    """Raise the muzzle about the nape while keeping the neckline fitted."""
    pivot=b.xyz((0,5,770))
    for name in ('Nape and cheek ruff','Muzzle and lips','Nose','Eyes and brows','Left round ear','Right round ear'):
        vertices=form._parts[name][0]
        for i,v in enumerate(vertices):
            weight=max(0,min(1,(v[2]/b.unit-743)/49))
            vertices[i]=tuple(pivot+Euler((weight*angle,0,0)).to_matrix()@(V(v)-pivot))
