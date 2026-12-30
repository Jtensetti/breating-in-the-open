"""The Flight Controller. Two pairs of articulated membranes behind a lighted Y."""
from wing_cuts import *


def build():
    code='S103'
    steel=form.mat('Brush brass','a27342',.68,.37)
    face(SKIN,HAIR)
    rows,seam=body(code,SKIN,PEARL,
        lambda i,j,s:DARK if (6<i<13 and 1<j<8 or i==15) else MILK if j%4 else PEARL,
        PEARL,BARK,steel)
    section('Visor')
    for s,side in SIDES:
        lens=[(s*x,y,z) for x,y,z in [(0,-63,838),(22,-61,842),(44,-48,839),
              (35,-54,814),(21,-61,812),(11,-64,815),(3,-64,824)]]
        for j in range(len(lens)):
            mesh([lens[j],lens[(j+1)%len(lens)],(s*19,-67,829)],[(0,1,2)],
                 '619ab9' if j in (0,1,6) else '285778')
        stripe(lens,1.9,'9aced7',5,True)
        foil([(s*44,-48,833),(s*49,-22,833),(s*48,4,829)],3,steel)
        ball((s*48,-5,828),(5,8,7),steel,7,4)
        section('Visor')
    section('Collar')
    loft([(724,45,43),(740,40,39),(761,35,34),(772,36,35)],PEARL,18)
    ring_at(0,0,770,36,35,2.1,steel)
    section('Centre seam')
    foil([ellipse(rows,0,z,2.6) for z,*_ in rows],2.2,BARK)
    for s,side in SIDES:
        section('Flight webbing')
        path=[(s*x,y,z) for x,y,z in [(44,-47,555),(55,-29,586),(68,-25,621),(75,-44,657),
              (71,-45,688),(63,-41,712),(62,-26,734),(58,0,744),(57,33,737),(51,56,724),
              (0,67,672)]]
        stripe(path,12,DARK,7)
        for z in (551,586,621):
            stripe([ellipse(rows,s*a,z,5) for a in (.71,1.,1.4,1.8,2.1)],5,BARK,5)
            ball(ellipse(rows,s*.99,z,9),6,steel,6,3)
        section(LIGHT)
        stripe([(x,y+(-10 if y<0 else 10 if y>0 else 0),z+7) for x,y,z in path[4:]],7,CYAN,7)
        section(side+' elbow plate')
        stripe([seam(s,j,3,5) for j in (4,6,8,11,13)],6,steel,6)
        for j in (12,15,17):foil([seam(s,j,l,3) for l in range(1,8)],2.3,BARK)
        section(side+' greave')
        x=s*48
        loft([(40,22,25,x,0),(60,24,28,x,0),(105,26,29,x,0),(156,33,36,x,0),
              (211,33,37,x,0),(225,30,36,x,0),(245,32,36,x,0)],PEARL,12)
        stripe([(x,-31,62),(x,-41,153),(x,-44,210),(x,-44,236)],9,BARK,6)
        for z,w in ((53,23),(74,23),(208,35)):ring_at(x,0,z,w,w+4,3.8,steel)
        ball((x,-35,223),(24,16,30),steel,10,5)
        ball((x,-49,223),(13,5,21),BARK,8,4)
        section(side+' shoe')
        for z,y in ((17,-73),(25,-61),(32,-45)):
            stripe([(x+s*(j*6-y*.14),y,z+7-1.6*j*j) for j in range(-4,5)],3,steel,4)
        section(side+' thigh inlay')
        panel=[]
        for j in range(9):
            t=j/8
            z=292+95*t
            panel.append([(s*(46-21*(1-t)+u*(6+10*sin(t*pi))),-37-22*t,z+6*u) for u in (-1,0,1)])
        patch(panel,lambda i,j:'433c36' if i%2 else '554a43')
        for row in panel[1:-1:2]:foil(row,1.7,BARK)
    section('Flight webbing')
    stripe([(0,67,672),(0,61,619),(0,59,562),(0,72,506)],11,DARK,8)
    section(LIGHT)
    stripe([(0,75,678),(0,69,620),(0,67,573)],7.7,CYAN,7)
    section('Ribbed hip inset')
    for s,side in SIDES:
        path=[(s*x,y,z) for x,y,z in [(83,-40,516),(75,-58,491),(50,-65,462),(29,-66,436),(18,-57,412)]]
        stripe(path,4,BARK,5)
        foil([(x+s*6,y+1,z+2) for x,y,z in path],2,BRASS)
    section('Power coil')
    def at(j):
        a=j/60*pi
        return V((-83-32*sin(a)+4*cos(j*1.76),-44-13*sin(a)+4*sin(j*1.76),538-146*j/60))
    stripe([at(j) for j in range(61)],4,DARK,5)
    for j in (0,60):ball(at(j),10,steel,7,4)
    finish(code)
