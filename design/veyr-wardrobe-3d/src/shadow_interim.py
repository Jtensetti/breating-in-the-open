"""Shadowfolk studies for the bell vault and customs court."""
from math import *
from mathutils import Vector as V
from bear_men import shape, on, pipe, band, orb, skin, section, xyz, buckle
from bear_dress import sheet, cord, petal, bloom, SIDES
from elf_men import press
from elf_river import TORSO
import elf_summer as summer
import bear_men as b
import form

# ankle, shoulder, elbow, wrist, waist, crown, scale
FIT=[(43,88,124,151,557,916,1.732),(44,88,124,151,553,912,1.755)]
SKIN='30283e'
SHADOW='191624'
BONE='efcca3'
RIDGE='ffe9c3'
SHELL='f4e3cf'
GRAIN='aa7553'
EMBER='e27d33'
COPPER='b55022'
RUSSET='9d3226'
OCHRE='da8730'
GOLD='ddad58'
BARK='2a201e'
PIN='765337'
RED='892719'
NAVY='282334'
BLACK='241f2b'
INK='16121f'
SILVER='dfd2c2'
LILAC='9e8d92'
PEARL='fff0de'


def dots(pos,r,dye):
    x,y,z=pos
    points=[(x+r,y,z),(x-r,y,z),(x,y+r,z),(x,y-r,z),(x,y,z+r),(x,y,z-r)]
    faces=[]
    for i,j in ((0,2),(2,1),(1,3),(3,0)):
        faces.extend([(i,j,4),(j,i,5)])
    form.mesh([xyz(p) for p in points],faces,dye)


def portrait(k):
    b.scale(FIT[k][-1],FIT[k][-2])
    section('Nape')
    shape([(697,33,33),(737,28,30),(764,26,28),(786,29,30),(809,31,34)],SKIN,14)
    section('Night crown')
    orb((0,5,832),(39 if not k else 35,47,63),SKIN,16,10)
    section('Freckles')
    for i in range(59):
        a=i*2.399
        t=acos(1-2*(i+.5)/59)
        dots((((39 if not k else 35)+.6)*sin(a)*sin(t),5-48*cos(a)*sin(t),832+63*cos(t)),
             1.1 if i%7 else 2,GOLD if i%3 else LILAC)
    for s,side in SIDES:
        section(side+' small ear')
        orb((s*39,0,821),(9,9,16),SKIN,8,5,(.23,.29*s,0))
        orb((s*42,-6,820),(4,5,9),SHADOW,7,4,(.2,.26*s,0))
        pipe([(s*38,-7,832),(s*45,-6,836),(s*49,-5,826),(s*46,-6,816),
              (s*42,-7,815)],[1,2.4,2.5,2,.75],'59435b')
    section('Face lining')
    f=.88 if k else 1
    rows=[(765,4,4,0,-36),(771,14,9,0,-35),(789,23,14,0,-35),
          (814,32,18,0,-33),(835,36,21,0,-32),(857,34,21,0,-30),
          (877,29,17,0,-25),(890,13,9,0,-23),(892,4,4,0,-22)]
    shape([(z,w*f,d,x,y) for z,w,d,x,y in rows],SHADOW,16)
    section('Porcelain')
    smile=[(z+4*k,(w-.9)*f,d,x,y-6) for z,w,d,x,y in rows]
    shape(smile,SHELL if k else BONE,24)
    section('Brow ridges')
    for i in range(3):
        cord(lambda t:on(smile,(t-.5)*(62-8*i)*f,844+13*i+9*sin(pi*t),2),13,2.4,RIDGE)
    pipe([on(smile,0,z,2) for z in range(785,851,8)],[.8,1.4,2,2.5,3.8,3.4,3,2,.7],RIDGE)
    for s,side in SIDES:
        section(side+' lens')
        if k:
            def eye(t,u):
                x=s*(5+23*u)
                z=826+8*u+(t-.5)*12*sin(pi*(.01+.98*u))**.61
                return on(smile,x,z,2.6)
            sheet(eye,4,11,'120e19')
            for i in (0,1):cord(lambda u:eye(i,u),10,1.35,RIDGE)
        else:
            orb(on(smile,16*s,828,1.4),(8.2,4.2,8.2),'100d17',10,5,(0,0,.25*s))
            for i in range(3):
                z=785+i*12
                petal(on(smile,s*4,z,2),s*10,13,2,GRAIN)
        orb(on(smile,16*s,829,5.6),(2.7,1.9,3),'21d0ef',7,4)
        orb(on(smile,16*s-1,830,7.2),1,MILK,5,3)


MILK='fff0db'

def body(k):
    dress=BLACK if k else BARK
    section('Dress body')
    shape(TORSO,dress,24)
    # Both wear close-cut sleeves over the same arm proportions.
    summer.arms(1)
    for s,side in SIDES:
        name=side+' sleeve'
        pts,faces,col,_=form._parts[name]
        for j,c in enumerate(col):col[j]=dress
        for j,p in enumerate(pts):
            x,y,z=V(p)/b.unit
            f=max(0,min(1,(553-z)/72))
            pts[j]=tuple(xyz((x+(5*f+6)*sin(tau*j/12),y-(4*f+3)*cos(tau*j/12),z)))
        name=side+' hand'
        pts,faces,col,_=form._parts[name]
        for j,c in enumerate(col):col[j]=SKIN
        for j,p in enumerate(pts):
            x,y,z=V(p)/b.unit
            pts[j]=tuple(xyz((x,y,460+(z-460)*1.13)))
        section(side+' crescent')
        for q in (-1,1):
            sheet(lambda t,u:(s*(154+(9+3*u)*sin(t*4.8-.6)),
                   -39+q*(14+u),406+(9+3*u)*cos(t*4.8-.6)),12,1,PEARL)
        for j in range(4):
            dots((s*(147+j*5),-53,425+7*sin(j*6.28/4)),1.44,GOLD)
    if k:
        for name in ('Right sleeve','Right hand','Right crescent'):
            pts=form._parts[name][0]
            for i,p in enumerate(pts):
                x,y,z=V(p)/b.unit
                f=max(0,min(1,(702-z)/127))
                pts[i]=tuple(xyz((x-29*f,y,z)))
    summer.legs(2)
    for name in ('Left leg','Right leg','Waist yoke'):
        pts,faces,col,_=form._parts[name]
        for i,p in enumerate(pts):
            x,y,z=V(p)/b.unit
            x+=copysign((FIT[k][0]-43)*max(0,min(1,(430-z)/268)),x)
            pts[i]=tuple(xyz((x,y,z)))
        for j,c in enumerate(col):col[j]=INK if k else SKIN
    if k:
        for s,side in SIDES:
            del form._parts[side+' leg']
            section(side+' leg')
            rows=[(62,27,34),(68,27,34),(79,26,34),(128,27,36),(197,30,38),
                  (245,28,34),(259,28,35),(271,28,36),(284,28,35),(310,31,37),
                  (373,38,47),(411,42,52),(451,43,56),(490,39,48)]
            shape([(h,r,d,s*(44-5*max(0,1-abs(h-270)/172)),-5*exp(-((h-270)/48)**2))
                   for h,r,d in rows],BLACK,12,.76)


def shoes(k):
    for s,side in SIDES:
        x=FIT[k][0]*s
        section(side+' shoe')
        def warp(i,a,x,y,z):
            c=FIT[k][0]*s
            if y<-47 and not k:
                f=min(1.,-(y+47)/64)
                x=c+(x-c)*(1-.73*f)+s*f*22
            if k and y>-21 and z<21:z+=18*(1-z/21)*min(1,(y+21)/20)
            return x,y,z
        sole=[(0,28,71,x,-34),(5,30,74,x,-35),(9,30,73,x,-35),(13,30,72,x,-35),
              (19,29,70,x,-33),(29,27,51,x,-15),(38,21,34,x,-4),(47,18,24,x)]
        if k:sole.extend([(67,21,27,x),(83,23,26,x)])
        lacquer=form.mat('Blacked silver','443e43',.49,.33)
        shape(sole,lambda i,j: INK if i==0 else GRAIN if i==1 else lacquer if k else RED,16,.68,warp=warp)
        if k:
            section(side+' heel')
            shape([(0,23,23,x,11),(22,24,24,x,11)],INK,12,.5)
        else:
            section(side+' shoe leaves')
            for i in range(4):
                xx=x+5*i*s
                p=(xx,-41-i*13,37-i*3)
                for q in (-1,1):
                    pipe([p,(xx+q*12,-51-i*13,27-i*2)],1.9,GOLD,4)


def twig(stem,radius,colour,tip,back=False):
    points=[V(p) for p in stem]
    pipe(points,radius,colour,4)
    for i,p in enumerate(points[:-1]):
        petal(p,(-1 if i%2 else 1)*7*radius,10*radius,2.4*radius,colour,back)
    x,y,z=points[-1]
    for q in (-1,0,1):petal((x,y,z),q*6*radius,12*radius,2.2*radius,tip,back)


def start(k):
    portrait(k)
    body(k)
    shoes(k)
