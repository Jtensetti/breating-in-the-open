"""Willowmere women. Work in portrait units with X to the wearer's left.

The facial rings share the Hornfolk portrait block. The shoulders and inseam
use the continuous adult patterns, with new hands, feet and leg profiles.
"""
from math import *
from mathutils import Vector
import form
import horn_women
from fox_womenswear import (bodice, SIDES, grid, patch, ellipse, profile, stripe, foil,
                            bosses, ring, belt, buckle, concho, pip, Panels)
from form import section, mesh, mat, loft, ball, box

INK='241920'
MILK='fff0d6'
FLAX='e5bd85'
HIDE='77432c'
RUST='ad3224'
SAGE='69733e'
JADE='638d80'
SKIN=['94512f','ae6241','d09466','cd8969']
DARK=['513530','85422f','975742','ac6557']
HAIR=['536378','fff3db','34201b','7b422f']
RAY=['b5bdc0','e0bfa5','633f2c','c4522a']
WRIST=[158,132,162,140]
STANCE=[66,56,48,46]
STATURE=[1.83,1.805,1.782,1.866]


def metres(k):
    u=STATURE[k]/900
    for p,*rest in form._parts.values():
        p[:]=[tuple(q*u for q in v) for v in p]


def face(k):
    # Use the neutral adult features only. Exchange the curls and short ears
    # for the long Willowmere ear with its pronounced rim and recessed bowl.
    horn_women.portrait(1)
    for name in list(form._parts):
        if name not in ('Nape','Cheeks and nose bridge','Brows and mouth','Combed hair'):
            del form._parts[name]
            continue
        p,f,c,sm=form._parts[name]
        t=horn_women.b.unit
        scale=[.89,.9,.95,.90][k]
        p[:]=[(x/t*scale,y/t*.97,771+(z/t-771)*.98) for x,y,z in p]
        replace={horn_women.SKIN[1]:SKIN[k],horn_women.HAIR[1]:HAIR[k],
                 '594037':'613628' if k!=2 else '442222','6a2e26':'8f362e'}
        c[:]=[replace.get(j,j) for j in c]
        if name=='Cheeks and nose bridge' and k==2:
            for i,polygon in enumerate(f):
                if min(p[j][2] for j in polygon)>850 and max(p[j][1] for j in polygon)>-14:
                    c[i]=HAIR[k]
        if name=='Combed hair' and k in (0,3):
            # Leave the shaved temples clear under the swept crest.
            p[:]=[(x*.79 if z<859 and y<29 else x,y,z) for x,y,z in p]
    for s,side in SIDES:
        section(side+' long ear')
        length=[91,94,105,106][k]
        rows=[(35,0,10,12,810),(47,1,13,14,812),(56,5,11,12,815),
              (66,12,8,9,819),(length-11,28,5,4,822),(length,49,.55,.65,825)]
        grid([[(s*x,y-d*cos(tau*j/12),z+h*sin(tau*j/12)) for j in range(12)]
              for x,y,d,h,z in rows],lambda i,j:DARK[k] if j in (0,1,10,11) and i<4 else SKIN[k])
        stripe([(s*x,y-d,z+h*.66) for x,y,d,h,z in rows],[2,2.1,2.5,2.1,1,.16],SKIN[k],5)
        foil([(s*43,-12,808),(s*49,-13,813),(s*56,-7,816),(s*65,5,820)],
             [1.1,2,1.5,.4],SKIN[k])
        section('Cheek paint')
        for j in range(1 if k==0 else 2):
            pts=[(s*23,-44,811+j*5),(s*29,-39,812+j*5),(s*35,-32,815+j*5),(s*38,-27,819+j*5)]
            foil(pts,[.32,1.8,1.36,.21],MILK if k else FLAX)
    section('Crown')
    if k==1:
        for i in range(36):
            a=i*tau/18
            b=1.48-.48*cos(a)+.21*cos(i*4.77)+.31*(i//18)
            if cos(a)>.37:b=min(b,.94+sin(a)*.07+.05*(i%2))
            x,y,z=46*sin(a)*sin(b),5-53*cos(a)*sin(b),821+63*cos(b)
            ball((x,y,z),(11,11,12),HAIR[1] if i%4 else 'dfc3a7',7,4)
        for i in range(6):
            a=(i-3)*.33
            pts=[(47*sin(a+.12*t),-49*cos(a)+6*cos(5*t),868-15*t+6*sin(6*t+4*i)) for t in (0,.25,.5,.75,1)]
            stripe(pts,[3.5,4,4,3,.4],HAIR[1],5)
    elif k==2:
        ball((0,47,813),(46,36,37),HAIR[k],13,7)
        for s,side in SIDES:
            for i in range(5):
                stripe([(s*5,-28+i*10,884),(s*20,-52+i*12,868+i*4),
                        (s*42,-27+i*8,842+i*4),(s*43,15,835+i*4),
                        (s*25,58,809+i*4)],[5,11,9,10,4],RAY[k] if i==2 else HAIR[k],6)
            stripe([(s*37,-28,846),(s*44,-30,823),(s*40,-29,807),
                    (s*46,-27,788),(s*44,-22,777)],[5,4,3,1.8,.22],HAIR[k],5)
    else:
        s=-1 if k==0 else 1
        for i in range(11):
            d=i/10
            pts=[(s*(16-52*d),-41+15*d,859+12*d),(s*(33-57*d),-49+8*d,879+6*cos(i)),
                 (s*(38-62*d),-22,894+7*sin(4*i)),(s*(30-55*d),11,898+3*sin(i)),
                 (s*(27-60*d),46,881+5*cos(3*i)),(s*(21-56*d),69,845+16*cos(i)),
                 (s*(18-50*d),57,809+11*cos(i)),(s*(10-43*d),44,784+10*sin(3*i))]
            stripe(pts,[2,8,10,10,13,10,6,.45],HAIR[k] if i%3 else RAY[k],6)
            if i%2==0:
                foil([(x,y-4 if j<2 else y+4,z+7) for j,(x,y,z) in enumerate(pts)],1.9,'ded2bb')
        for sign,side in SIDES:
            if k==3 or sign==1:
                for j in range(3):
                    foil([(sign*32,-33,848+5*j),(sign*41,-16,851+4*j),(sign*44,6,846+6*j),
                          (sign*39,24,834+6*j)],1.8,'b69d86' if k==3 else 'c88959')


def blouse(k,dye,sleeve=None,pattern=None):
    reach=WRIST[k]
    skin=SKIN[k]
    def finish(i,j,s,c):
        if k==0:return MILK if s>0 and i>=8 else skin
        if k==1:return FLAX if i==15 else dye
        if k==2:return skin if i<2 or i>15 else MILK
        return skin if s==1 else dye
    if sleeve is None:
        sleeve=[1,.94,.87,.80,.71,.76,.69,.78,.70,.78,.71,.78,.68,.67,.67,.67,.81,.82,.83]
    rows,seam=bodice(dye,dye,dye,reach,sleeve,finish)
    p,f,c,sm=form._parts['Shoulders and continuous sleeves']
    for i,face in enumerate(f):
        if max(face)>=294:continue
        point=sum((Vector(p[j]) for j in face),Vector())/len(face)
        if pattern:c[i]=pattern(*point)
    for s,side in SIDES:
        del form._parts[side+' working paw']
        mechanical=k==0 and s>0
        section(side+' hand')
        material=MILK if mechanical else skin
        loft([(413,7,10,s*(reach+3),-24),(420,13,18,s*(reach+2),-23),
              (440,14,19,s*(reach+2),-22),(453,12,15,s*reach,-20),
              (465,11,13,s*reach,-19),(472,11,12,s*reach,-19)],material,12)
        for j in range(5):
            if mechanical:
                section('Left '+['index','middle','ring','little','thumb'][j])
            if j<4:
                y=-36+j*9
                z=[378,372,375,381][j]
                path=[(s*(reach+5),y,425),(s*(reach+6),y,408),
                      (s*(reach+3),y-1,z+13),(s*(reach-4),y-2,z+2),(s*(reach-7),y-2,z)]
                radii=[4.9,4.7,4.1,3.8,2.3]
            else:
                path=[(s*(reach-4),-29,441),(s*(reach-11),-38,427),
                      (s*(reach-14),-45,411),(s*(reach-12),-47,403)]
                radii=[8,6.9,5.1,3.2]
            stripe(path,radii,material,6)
            if mechanical:
                for v in path[1:-1]:
                    ball(v,5.3,INK,6,3)
                    x,y,z=v
                    ball((x+4.4,y,z),(1.6,2.6,2.6),'b4935c',5,3)
    return rows,seam


def feet(k,pants,shoe,welt):
    stance=STANCE[k]
    baggy=k==0
    base=(69,195,40,78)[k]
    body=Panels()
    upper=[(418,96,72),(450,94,72),(475,87,68),(495,82,64),(520,74,60),(538,65,56)]
    prev=None
    for z,w,d in upper:
        row=body.loop((w*sin(tau*j/24),3-d*cos(tau*j/24),z) for j in range(24))
        if prev is None:
            hem=row
        else:body.join(prev,row,pants)
        prev=row
    body.face(row,pants)
    inseam=body.loop([(0,41,401),(0,0,396),(0,-38,403)])
    if baggy:
        rows=[(base,22,25),(80,25,29),(95,27,32),(102,35,39),(122,48,51),
              (152,52,61),(181,61,64),(215,53,60),(235,54,60),(252,59,61),
              (270,54,57),(284,51,55),(302,50,59),(329,49,61),(370,48,60),(399,44,55)]
    else:
        rows=[(base-4,17,19),(base+4,18,20),(base+11,19,21)]
        rows+=[row for row in [(63,17,19),(95,17,20),(143,24,29),(181,29,34),
               (212,30,34),(243,24,29),(259,24,30),(274,26,30),(289,27,32),
               (309,30,36),(352,38,44),(380,42,49),(399,44,56)] if row[0]>base+17]
    legs=[(z,w,d,stance-(stance-46)*max(0,(z-265)/135),-6*cos((z-274)*.023)) for z,w,d in rows]
    for s,side in SIDES:
        prev=[hem[s*j] for j in range(13)]+inseam
        for z,w,d,x,y in reversed(legs):
            def pt(j):
                a=tau*(j-2)/16
                r=1+(.085 if baggy else .016)*sin(6*a+z*.088)
                return (s*max(2,x+w*r*sin(a)),y-d*r*cos(a),z+min(5,(400-z)*.12)*sin(2*a+.13*z+s))
            row=body.loop(pt(j) for j in range(16))
            body.join(prev,row,pants)
            prev=row
        body.face(row,pants)
        section(side+' shoe')
        if k==3:
            # An arched shoe on a narrow heel, with a cut-away instep.
            shoes=[(-93,3,7,4),(-80,15,12,9),(-63,22,14,12),(-44,25,17,17),
                   (-28,23,19,35),(-12,21,21,54),(1,23,26,66),(16,21,24,71),(27,13,16,75)]
            grid([[(s*(stance+w*sin(tau*j/12)-y*.13),y,max(0,z-d*cos(tau*j/12)))
                   for j in range(12)] for y,w,d,z in shoes],shoe)
            loft([(0,4,4,s*stance,17),(5,5,5,s*stance,17),(36,4,4,s*stance,14),
                  (59,9,12,s*stance,12)],welt,10)
            continue
        boot=[(0,24,59,-32),(5,27,62,-32),(11,28,62,-32),(17,28,59,-31),
              (25,25,55,-27),(33,23,46,-19),(41,21,31,-6),(48,20,23,0)]
        if k==0:boot+=[(60,22,25,0),(75,24,27,0),(81,22,26,0)]
        if k==1:
            boot+=[(56,24,25,-2),(72,22,24,1),(82,26,26,0),(108,26,29,0),
                   (158,32,36,3),(185,36,38,7),(200,37,42,6),(211,36,41,6)]
        def foot(z,w,d,cy,j):
            a=tau*j/16
            y=cy-d*cos(a)
            h=z
            if k in (1,2) and z<=25:h+=(21 if k==1 else 10)*max(0,min(1,(y+58)/51))
            if k==1 and z>=200:h+=14*abs(sin(a))
            return s*(stance+w*sin(a)-y*.15),y,h
        grid([[foot(*r,j) for j in range(16)] for r in boot],
             lambda i,j:INK if i==0 else welt if i==1 or i==len(boot)-2 else shoe)
        if k!=0:
            lift=24 if k==1 else 13
            loft([(0,18,18,s*stance,5),(6,20,20,s*stance,5),(lift,22,23,s*stance,5)],INK,12)
    section('Joined seat and folded trousers')
    body.emit()
    return legs


def blade(rows,c,returning=None):
    """A folded panel with a returned edge and a continuous underside."""
    def face(i,j):
        return c if j<len(rows[0])-1 else returning or c
    pts=[row+[(x,y+1.6,z) for x,y,z in reversed(row)] for row in rows]
    grid(pts,face,smooth=False)


def leaf(p,vec,col,scale=1):
    x,y,z=p
    u,v,w=vec
    foil([p,(x+u*.44,y+v*.44,z+w*.44),(x+u*.70,y+v*.70,z+w*.70),
          (x+u,y+v,z+w)],[.8,3.3*scale,2.9*scale,.24],col)


def petals(p,r,c,back=False,n=5):
    x,y,z=p
    sign=1 if back else -1
    for j in range(n):
        a=tau*j/n
        leaf(p,(r*sin(a),sign*3,r*cos(a)),c,r/11)
    ball((x,y+sign*3,z),r*.3,FLAX,6,3)
