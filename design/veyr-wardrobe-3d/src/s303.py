"""The Pear Grafter on the Ladder."""
from wing_cuts import *


def build():
    code='S303'
    skin='c68559'
    face(skin,'fff4de',True)
    swell=[1,1,1.1,1.14,1.22,1.27,1.29,1.34,1.28,1.32,1.39,1.36,1.28,1.22,1.22,.96,.78,.79,.77]
    rows,seam=body(code,skin,GREEN,lambda i,j,s:PEARL if i in (15,18) else MILK,
                   GREEN,BARK,BRASS,swell,1.31,.43)
    p,f,col,_=form._parts[UPPER]
    for j,face_ids in enumerate(f):
        if max(face_ids)>=294:continue
        x,y,z=sum((V(p[i]) for i in face_ids),V())/len(face_ids)
        if y<0 and abs(x)<55:col[j]=MILK if abs(x)>39 else RUST
    p,f,col,_=form._parts[LOWER]
    for j,face_ids in enumerate(f):
        x,y,z=sum((V(p[i]) for i in face_ids),V())/len(face_ids)
        if z<225:col[j]=YELLOW if j%4 else STRAW
        elif z<249:col[j]=BARK
        elif j%2:col[j]='45482d'
    section('Collar')
    loft([(715,49,47),(743,40,40),(760,37,35),(771,37,37)],MILK,18)
    section('Striped girdle')
    waist=[(482,109,84,0,2),(500,109,81,0,1),(524,103,79,0,1),(545,92,76,0,0),
           (561,86,74,0,0),(574,85,73,0,0),(590,82,72,0,0),(604,83,74,0,0),(615,85,77,0,0)]
    grid([[(x+w*sin(tau*j/28),y-d*cos(tau*j/28),z) for j in range(28)] for z,w,d,x,y in waist],lambda i,j:[RUST,STRAW,RED,MILK,RED,YELLOW,RED,RUST][i],cap=False)
    for s,side in SIDES:
        section('Vest sprigs')
        bosses(lambda x,t:ellipse(rows,s*(.42+.18*x),621+97*t,5),STRAW,.92)
        section(side+' pear spray')
        def pt(i,j=0,bias=5):return V(seam(s,i,j,bias))
        stripe([pt(i,j) for i,j in [(1,2),(3,1),(6,2),(9,1),(12,2),(14,1)]],2.3,RUST,5)
        for i,j in ((4,1),(8,2),(12,0)):
            base=pt(i,j,10)
            x,y,z=base
            stripe([pt(max(1,i-2),1),base],2,RUST,4)
            loft([(z-17,4,4,x,y-4),(z-11,9,7,x,y-5),(z-2,5,4,x,y-3),
                  (z+5,3,3,x,y)],YELLOW,7)
            leaf(base,(s*11,0,12),RED)
        section(side+' lacing')
        for j in range(9):
            x=s*(102+9*sin(j*pi/8))
            z=266+j*14
            foil([(x,-21,z),(x+s*3,13,z+11)],2,BRASS)
            foil([(x,13,z),(x+s*3,-21,z+11)],2,BRASS)
        section(side+' lacing')
        for j in range(6):
            a=(j-2.5)*.49
            path=[(s*(x+w*sin(a)),y-d*cos(a)-1,z) for z,x,w,d,y in
                  [(243,60,31,37,-3),(273,60,38,47,-6),(308,60,45,56,-5),
                   (351,55,54,67,0),(380,50,59,68,1),(399,46,54,65,2),(424,46,44,64,3)]]
            foil(path,1.1,'9a753d')
        ring_at(60*s,-4,245,30,37,3,BARK)
        section(side+' shoe')
        for k in range(3):foil([(s*(54+22*t),-31+8*k,39+3*k) for t in (0,1)],2,RED)
    section('Ribbon falls')
    for j in range(3):
        patch([[(46+j*17+u*9+5*sin(3*t),-88-10*t+4*j+4*sin(7*t),525-(223-23*j)*t)
                for u in (-1,0,1)] for t in [i/11 for i in range(12)]],[RUST,STRAW,RED][j])
    section('Rosette')
    # Solid rosette core reaches the girdle. Pleats share the same centre.
    ball((57,-69,537),(37,24,33),RUST,14,7)
    for j in range(22):
        def spoke(a,r):
            return (57+r*sin(a),-87-6*(j%2)+.32*r*sin(a),537+r*cos(a))
        mesh([spoke(tau*j/22,9),spoke(tau*j/22,49),spoke(tau*(j+1)/22,49),spoke(tau*(j+1)/22,9)],
             [(0,1,2,3)],STRAW if j%2 else RED)
    ball((57,-94,537),(16,10,16),RUST,10,5)
    finish(code)
