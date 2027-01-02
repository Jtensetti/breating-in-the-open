"""The three early Elven studies share the Willowmere head, wrist and knee topology."""
from math import *
from mathutils import Vector as V
from bear_men import shape, on, pipe, band, orb, skin, section, xyz, buckle
from bear_dress import sheet, cord, petal, bloom, SIDES
from elf_men import press
from elf_river import TORSO
import elf_river as river
import bear_men as b
import form

# Ankle spread, shoulder centre, elbow, wrist, height of sash, crown, scale.
FIT=[river.FIT[0],(47,88,124,151,557,899,1.803),(43,87,117,147,560,899,1.818)]
LENGTH=[112,101,102]
SKIN=['844728','bd6944','a35a35']
DARK='241921'
BLACK='24212a'
GOLD='ddad58'
FLAX='f2cf8a'
CREAM='edd9b7'
MILK='fff0d6'
JADE='5d8966'
NAVY='242344'
RIVER='196767'
TEAL='123c40'
PALE='94a5a0'
INDIGO='252256'
RED='942e1d'
OCHRE='da8730'
ROSE='bb4932'


def start(k):
    # Reuse the neutral portrait, changing the ear span and hair pattern.
    river.start(0)
    old=b.unit
    b.scale(FIT[k][-1],FIT[k][-2])
    for name,(pts,faces,col,smooth) in form._parts.items():
        for i,c in enumerate(col):
            if c==river.SKIN[0]:col[i]=SKIN[k]
            if c==river.HAIR[0]:col[i]=DARK if k else CREAM
        for i,point in enumerate(pts):
            x,y,z=V(point)/old
            if 'ear' in name:x*=LENGTH[k]/LENGTH[0]
            if k==1 and name=='Cheeks and nose bridge':x*=1.044
            pts[i]=tuple(xyz((x,y,z)))
    if not k:return
    section('Parted waves')
    for s,side in SIDES:
        for i in range(5):
            pipe([(s*2,-45+7*i,868+5*i),(s*18,-48+7*i,875+5*i),
                  (s*42,-37+9*i,857+5*i),(s*48,-23+7*i,841+6*i),
                  (s*45,11+3*i,831+7*i),(s*34,42+3*i,816+8*i),(s*9,58,810+8*i)],
                 [4,7,9,7,8,7,6],DARK if i!=2 else '442826',5)
        pipe([(s*38,-39,851),(s*40,-39,826),(s*36,-39,804),(s*41,-35,785),
              (s*37,-34,767),(s*41,-29,751)],[4,3,2.4,1.8,1.1,.4],DARK,5)


def arms(k):
    river.arms(0)
    if not k:
        pts=form._parts['Left sleeve'][0]
        for j,p in enumerate(pts):
            x,y,z=V(p)/b.unit
            f=max(0,min(1,(590-z)/136))
            xx=122+47*f
            yy=-2-34*f
            if z<591:
                pts[j]=tuple(xyz((xx+.68*(x-xx),yy+.68*(y-yy),z)))
        return
    _,a,e,f=FIT[k][:4]
    for s,side in SIDES:
        for part in (' hand',' sleeve'):
            name=side+part
            pts,faces,col,_=form._parts[name]
            if part==' sleeve':
                # Both upper arms remain continuous below any separate textile layer.
                del form._parts[name]
                section(name)
                rows=[(448,12,15,f,-37),(458,12,16,f,-35),(474,14,17,f-2,-31),
                      (502,16,19,f-7,-22),(527,18,21,e+14,-16),(556,20,22,e+8,-9),
                      (573,18,21,e+4,-4),(590,19,21,e,-2),(606,19,23,e-3,-1),
                      (633,22,25,a+14,0),(661,24,28,a+10,1),(690,26,31,a,0),
                      (705,22,26,a-5,0),(717,11,15,a-15,0)]
                shape([(z,r,d,s*x,y) for z,r,d,x,y in rows],lambda i,j:NAVY if k==1 and i>=8 else SKIN[k],12)
            else:
                for i,point in enumerate(pts):
                    x,y,z=V(point)/b.unit
                    pts[i]=tuple(xyz((x+s*(f-169),y,z)))
                for i,poly in enumerate(faces):
                    col[i]=INDIGO if k==1 and max(pts[j][2]/b.unit for j in poly)<410 else SKIN[k]


def legs(k):
    river.legs(0 if not k else 2)
    for name in ['Waist yoke','Left leg','Right leg']:
        pts,faces,col,_=form._parts[name]
        for i,point in enumerate(pts):
            x,y,z=V(point)/b.unit
            if k and name!='Waist yoke':
                x+=copysign(52-FIT[k][0],-x)*max(0,min(1,(430-z)/268))
                if z<95:z-=max(0,95-z)*.37
            pts[i]=tuple(xyz((x,y,z)))
        for i,face in enumerate(faces):
            z=sum(pts[j][2]/b.unit for j in face)/len(face)
            if k:col[i]=(RED if k==1 else TEAL) if name=='Waist yoke' or z>407 else SKIN[k]
            else:col[i]=BLACK


def bodice(k,dyed,base,open_back=False):
    section('Bodice')
    def edge(z):
        f=(z-base)/(727-base)
        return (.035+.67*max(0,min(.99,f))**.81 if z<=710 else 1.2)
    # Position a full column at each border of the front V. On the merchant
    # the back opening extends as far as the shoulder seam.
    def ring(z,w,d,x,y,j):
        q=j%16
        a=edge(z) if z>base else .04
        c=(1.34 if k==2 else .82)*min(1,max(.04,(z-557)/113))
        if z>710:c=1.48
        if not open_back:c=.43
        if q<4:t=q*a/4
        elif q<12:t=a+(pi-c-a)*(q-4)/8
        else:t=pi-c+(q-12)*c/4
        if j==16:t=pi
        if j>16:t=tau-ring_angles[32-j]
        else:ring_angles.append(t)
        return (x+w*sin(t),y-d*cos(t),z)
    rows=[]
    for row in TORSO:
        z,w,d,x,y=(*row,0,0)[:5]
        ring_angles=[]
        rows.append([ring(z,w,d,x,y,j) for j in range(32)])
    def colour(i,j):
        z=TORSO[i][0]
        if z>=base and (j<4 or j>=28):return SKIN[k]
        if open_back and z>=548 and 12<=j<20:return SKIN[k]
        if z>=716:return SKIN[k]
        if j in (4,27) and z>=base:return '34343c' if not k else NAVY if k==1 else TEAL
        return dyed
    skin(rows,colour)
    section('Facing')
    for j in (4,28):
        pipe([(x,y-2,z) for ring in rows for x,y,z in [ring[j]] if base<=z<=716],2.2,b.iron if not k else GOLD,5)
    if k:
        section('Necklace')
        for s,side in SIDES:
            for j in (0,1):
                pipe([(s*17,29,739),(s*(33+j*4),8,746),(s*(32+j),-22,738),
                      (s*27,-42,721+j*7),(s*11,-57,702+j*12),(0,-58,699+j*12)],2.3,b.brass,5)
        orb((0,-61,697),(10,7,10),b.brass,8,4)
        orb((0,-66,697),(8,5,8),JADE,8,4)


def skirt(k):
    section('Slit skirt')
    def fall(t,u):
        # The exposed leg on the viewer's right is the wearer's left.
        near=.87+.23*t
        far=.32-.37*sqrt(t)
        a=near+(tau+far-near)*u
        q=min(1.,t/.34)
        r=(2+4*q)*sin(14*a-3*t)+(2+3*t)*cos(9*a+3*t)
        w=87+18*sin(pi*min(t,.5))+r+(32*t**3 if k==2 else 4*t)
        d=76+22*sin(min(t,.54)*pi)+r+(33*t**2 if k==2 else 0)
        z=540-t*((447 if k==1 else 492)+6*sin(8*a))
        return V((w*sin(a),-d*cos(a)+6*t,z))
    def dye(i,j):
        if k==1:return FLAX if i in (12,14) or j in (0,39) else RED
        return '285259' if j%6==0 else TEAL
    sheet(fall,16,40,dye)
    section('Skirt sprigs')
    for j in (.14,.47,.69,.89):
        size=6 if k==1 else 5
        for i in range(size):
            t=.80-i*.043
            a=j+.014*sin(3*t*pi)
            p=fall(t,a)
            r=V((p.x,p.y,0)).normalized()
            v=V((-r.y,r.x,0))
            stem=fall(t-.043,j+.014*sin(3*(t-.043)*pi))-p
            x=p+r*3
            # Press both sides of each gilt leaf into a fold.
            to=v*(14 if i%2 else -14)+V((0,0,19))
            verts=[x,x+stem,x+to,x+to*.54+v*4,x+to*.54-v*4,x+stem+v*1.6,x+v*1.6]
            form.mesh([xyz(p) for p in verts],[(0,1,5,6),(0,3,2,4)],GOLD if k==2 else FLAX)
    return fall


def slippers(k):
    for s,side in SIDES:
        x=FIT[k][0]*s
        section(side+' shoe')
        def warp(i,a,x,y,z):
            if k==2 and y<-65:
                x=s*FIT[k][0]+(x-s*FIT[k][0])*(1-.66*min(1,-(y+65)/43))
            return x,y,z
        sole=[(0,29,64,x,-26),(5,30,67,x,-27),(9,30,67,x,-27),
              (12,30,66,x,-27),(23,29,62,x,-27),(35,25,42,x,-12),
              (46,18,31,x,-2),(54,17,23,x,0)]
        shape(sole,lambda i,j:FLAX if i==0 else 'a57745' if i<=2 else
              SKIN[k] if k==1 else CREAM,14,.62,warp=warp)
        section(side+' laces')
        if k==1:
            for i in range(5):orb((x+s*(22-i*10),-80-9*sin(pi*i/4),17),(5.4,11,8),SKIN[k],7,4)
            from mathutils.bvhtree import BVHTree
            points,faces,*_=form._parts[side+' shoe']
            foot=BVHTree.FromPolygons([V(p)/b.unit for p in points],faces)
            for q in (-1,1):
                knots=[]
                for i in range(-9,10):
                    u=i/9
                    p=foot.ray_cast(V((x+q*28*u,-61+11*u,77)),V((0,0,-1)))[0]
                    if p is None:continue
                    p.z+=2
                    knots.append(p)
                knots=[(x-q*22,-72,9)]+knots+[(x+q*29,-50,9)]
                pipe(knots,3.8,FLAX,5)
                pipe([(x+q*30,-18,11),(x+q*24,-26,38),(x-q*10,-27,55),(x-q*19,6,63)],4.2,FLAX,6)
            shape([(59,21,24,x),(67,20,22,x)],FLAX,14,cap=False)
        else:
            for q in (-1,1):
                for i in range(3):
                    pipe([(x,-88+11*i,27+3*i),(x+q*14,-69+12*i,29+3*i),
                          (x+q*26,-58+9*i,20+3*i)],1.9,MILK,4)
