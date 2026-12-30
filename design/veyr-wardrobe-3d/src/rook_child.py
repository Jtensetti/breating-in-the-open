"""Rookery Stair fledglings. Wing-arms, a movable barred fan and four bill profiles."""
from form import *
from fox_men import stripe, grid, SIDES

def vane(p,q,w,c,tip,axis,bend,bars=False):
    a=Vector(p)
    v=Vector(q)-a
    across=Vector(axis).normalized()
    n=across.cross(v).normalized()
    rings=[]
    for i in range(10):
        t=i/9
        r=w*(.045+sin(pi*t)**.63)*(1.12-.25*t)
        b=a+v*t+Vector(bend)*sin(t*pi)
        rings.append([b+across*r*cos(j*tau/6)+n*r*.32*sin(j*tau/6) for j in range(6)])
    grid(rings,lambda i,j:tip if i==8 or bars and i in (3,6) else c)

def bird(code):
    k=(code-613)//10
    dark,mid,down,light,bill=[
        ('473737','897671','cbbdb1','fff1d2','493636'),
        ('4b2522','ad4b25','df9145','ffe1a3','422824'),
        ('342d36','536078','bf6035','ffe2b8','49312b'),
        ('532b20','8a492b','d9975c','ffdb97','854635')][k]
    section('Throat')
    loft([(659,40,41),(702,41,43),(730,38,38),(772,51,53),(795,56,56)],light,24,8,.04)
    section('Cheeks')
    w=[75,69,71,68][k]
    rings=[(743,28,37),(752,49,53),(774,w,66),(798,w+2,71),(823,w,70),
          (847,w-6,64),(860,52,54),(874,28,32),(877,8,11)]
    grid([[(x*sin(a*tau/32),-y*cos(a*tau/32),z) for a in range(32)] for z,x,y in rings],lambda i,j:light if i<2 else down if i<5 else mid)
    for s,side in SIDES:
        section('Cheeks')
        for i in range(12):
            a=s*(.73+i*.19)
            vane((.81*w*sin(a),-55*cos(a),825+6*sin(3*i)),
                 ((w+9)*sin(a),-77*cos(a)+6,766+8*cos(i*4)),14,
                 down if i%3 else light,light,(cos(a),sin(a),0),(14*sin(a),-15*cos(a),-5))
        section(side+' eye')
        def eye(x,d,z):return (s*(39+.88*x+.48*d),-61+.48*x-.88*d,818+z)
        rot=(0,0,s*.49)
        for d,r,c in [(0,22,dark),(2,17,light),(5,14,'f5a733'),(8,10,'211921')]:
            ball(eye(0,d,0),(r,r*.48,r*1.05),c,16,9,rot)
        ball(eye(-3*s,13,4),3.1,'ffffff',9,5)
        for j in range(3):
            vane(eye(-17,5,14+j*3),eye(37,-4,24-j*4),6,mid if j else dark,down,(0,0,1),(3*s,0,4))
    section('Swept crest')
    for layer in range(3):
        for j in range(-4,5):
            x=j*10
            a=abs(j)
            vane((x,-50+layer*31,831+9*layer-3*a),
                 (x*1.42+12*sin(j*4),[74,101,87,56][k]-5*a+11*layer,
                  [912,896,903,918][k]-10*a-29*layer+7*sin(j*2.7)),
                 15,mid if j%3 else dark,down if k!=2 else 'b45732',(1,0,0),(0,-12,22-2*layer))
    section('Upper bill')
    length=[55,68,61,91][k]
    for lower in (False,True):
        section('Lower bill' if lower else 'Upper bill')
        def point(i,j):
            t=i/12
            a=j*tau/16
            broad=k==3
            width=(18+13*sin(t*2.3)+3*t if broad else 19*(1-t**1.8))*(1-.88*t**12)+.7
            h=(7 if lower else 10 if broad else 17)*(1-t**4)+.6
            z=(780-(24 if broad else 13)*t if lower else 795+7*sin(pi*t)-[14,21,10,8][k]*t**3)
            return width*sin(a),-53-t*length*(.79 if lower else 1),z+h*cos(a)
        grid([[point(i,j) for j in range(16)] for i in range(13)],
             lambda i,j:'c36c51' if lower and min(j,15-j)<4 else '362425' if lower else bill)
    for s,side in SIDES:
        section('Upper bill')
        ball((s*11,-78,812 if k!=3 else 808),(4,7,3),dark,9,5)
        section(side+' wing')
        spread=[57,60,92,59][k]
        def x(t):return 105+spread*sin(min(t*1.25,1)*pi/2)+11*t
        def at(t,u,r=0):
            return s*(x(t)+u*14+r),u*(59+25*sin(pi*t))+28*t,663-t*354
        curve([at(t,0) for t in (0,.18,.38,.55,.72)],[27,29,25,22,10],mid)
        ball((s*105,1,648),(29,54,39),down,16,9)
        for layer in range(4):
            for j in range(-4,5):
                u=j/4
                start=[.35,.245,.12,.02][layer]+.06*u*u
                end=[1,.72,.53,.36][layer]+.11*u-.12*u*u
                c=[dark,mid,down,light if k==0 else mid][layer]
                vane(at(start,u,4+layer*5),at(end,u,7+layer*6),19 if layer==0 else 16,
                     c if j%3 else mid,light if layer in (2,3) else down,(s*.23,1,.08),
                     (s*(14+layer),-8,3),k==1 or (k==2 and layer==2))
    section('Tail fan')
    for j in range(-5,6):
        u=j/5
        vane((30*u,64,432),(u*71,66+[130,152,119,107][k]-22*u*u,[256,256,256,290][k]+48*u*u),
             16,mid if j%2 else dark,light if k!=1 else down,(1,0,0),(0,14,10),k in [0,1,3])
