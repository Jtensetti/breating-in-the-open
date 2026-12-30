"""Rooftop Cartographer. The left arm and vernier are the working pair."""
from elf_women import *


def build():
    k=0
    face(k)
    sand,shade,bone,coal,ochre='d9bd94','b9966d','eee0cb','37313a','c38b37'
    steel=mat('Vernier','c9bfb1',.79,.32)
    brass=mat('Slide','b08551',.7,.34)
    body,seam=blouse(k,SKIN[k])
    legs=feet(k,coal,'574840',FLAX)
    section('Standing lapels')
    def edge(a,h):
        return 46*sin(a),2-45*cos(a),721+55*h-16*cos(a)
    for s,side in SIDES:
        patch([[edge(s*(.55+j*.225),t) for j in range(13)] for t in (0,.5,1)],bone)
        foil([edge(s*(.55+j*.225),1) for j in range(13)],1.9,sand)
        section(side+' folded shoulder')
        rows=[
            [(s*30,-39,706),(s*64,-36,724),(s*97,-29,721)],
            [(s*31,0,736),(s*67,0,742),(s*104,-2,733)],
            [(s*29,39,726),(s*61,43,732),(s*89,36,710)]]
        patch(rows,bone)
        foil([row[-1] for row in rows],2.7,sand)
        section(side+' waistcoat fold')
        for back in (False,True):
            def front(t,u):
                a=.18+t*.43+.46*u if not back else pi-(.76+.16*t+.49*u)
                return ellipse(body,s*a,529+206*t,4+10*sin(t*pi)+4*sin(u*pi))
            rows=[[front(i/13,u/5) for u in range(6)] for i in range(14)]
            patch(rows,lambda i,j:bone if j<3 else sand)
            for j in (0,5):foil([r[j] for r in rows],1.6,shade)
        patch([[ellipse(body,s*(.08+j*.21),638+i*11+4*j,5) for j in range(5)]
               for i in range(4)],sand)
        section(side+' belt wing')
        patch([[ellipse(body,s*(.22+2.86*j/18),532+32*i+19*sin(.35*j),7+4*i)
                for j in range(19)] for i in (0,1)],bone)
        section(side+' waist hinge')
        p=(s*47,-67,554)
        pip(p,6,brass)
        buckle((s*46,-63,558),10,6,brass)
        section(side+' ankle binding')
        loft([(72,24,27,s*66,0),(86,26,32,s*66,0),(98,29,35,s*66,0)],coal,18,8,.052)
        for j in range(3):
            stripe([(s*50,-66+j*14,22+j*8),(s*72,-70+j*14,31+j*9),
                    (s*96,-57+j*15,18+j*8)],4,bone,5)
        section(side+' pocket crease')
        for a in (.63,1.94):
            pts=[ellipse(legs,a+.22*sin(z*.022),z,4) for z in range(117,398,21)]
            foil([(s*x,y,z) for x,y,z in pts],1.7,shade)
    section('Detachable map')
    def mapfold(t,u):
        x=-51+70*u+18*t
        z=540-136*t-33*(1-u)*t
        y=-70-15*t-5*sin(pi*u)+4*sin(2*t*pi)
        return x,y,z
    rows=[[mapfold(i/6,u/4) for u in range(5)] for i in range(7)]
    blade(rows,bone,sand)
    for j in (0,2,4):foil([row[j] for row in rows],1.1,shade)
    for i in (0,3,6):foil(rows[i],1.5,shade)
    for t in (.15,.9):pip(mapfold(t,.15),4.6,brass)
    section('Ivory crossing fold')
    def fold(i,j):
        return (84-96*i-31*j,-53-43*i-6*j,526-89*i+45*j)
    blade([[fold(i/6,j) for j in (0,1)] for i in range(7)],sand,bone)
    for j in (0,1):foil([fold(i/8,j) for i in range(9)],2,bone)
    section('Back map fold')
    for s in (-1,1):
        patch([[(s*(77-112*t-29*u),56+53*t+4*u+9*s*t,529-113*t+49*u+13*s*t) for u in (0,.45,1)]
               for t in (0,.25,.5,.75,1)],bone if s>0 else sand)
    section('Right folded ochre')
    for n,z in enumerate((346,276,214)):
        def part(i,j):
            x,y,h=ellipse(legs,.43+1.66*j,z-69*i+39*cos(pi*j),9+7*i)
            return -x,y,h
        rows=[[part(i/4,j/8) for j in range(9)] for i in range(5)]
        patch(rows,ochre if n!=1 else shade)
        foil(rows[-1],1.6,HIDE)
    section('Right belt pouch')
    box((-130,-30,274),(40,59,80),'584437',6,(.09,.21,.33))
    box((-145,-34,304),(15,68,31),'6c5947',3,(.09,.21,.33))
    section('Left instrument straps')
    for z in (327,394):
        for h in (-5,5):
            stripe([ellipse(legs,tau*j/14,z+h,4) for j in range(14)],5,HIDE,5,True)
        buckle((63,-66,z),11,9,brass)
    section('Left measuring tool')
    box((84,-76,369),(10,9,132),steel,1)
    for i in (0,1):
        box((82,-77,415+i*18),(48-i*5,10,9),steel,1)
        box((63,-77,408+i*21),(6,11,14),steel,1)
    for i in range(13):
        foil([(80,-81,319+7*i),(86-i%2*3,-81,319+7*i)],.83,INK)
    for s,side in SIDES:
        section(side+' wrist bands')
        for n in range(1 if s==1 else 4):
            stripe([seam(s,15-n,j,3) for j in range(0,16,2)],3.3,brass if n==0 else HIDE,5,True)
    section('Left wrist joint')
    ball((156,-18,463),(14,18,10),INK,10,6)
    for i in (9,12,16):
        for j in (2,6):pip(seam(1,i,j,3),5,steel)
    section('Left arm band')
    stripe([seam(1,2,j,2) for j in range(16)],4.4,HIDE,6,True)
    section('Right temple strings')
    for j in (-1,1):
        path=[(-38,-26,844),(-44,-36,814),(-43+j*4,-48,776),
              (-53+j*5,-62,733),(-56+j*5,-77,680),(-64+j*3,-86,620)]
        stripe(path,[2,3,3,3,4,2],HIDE,5)
        for i in (2,4):
            ball(path[i],7 if i==2 else 9,JADE,9,5)
            x,y,z=path[i]
            for t in (-1,1):ball((x,y,z+t*10),4.6,brass,5,3)
    metres(k)
