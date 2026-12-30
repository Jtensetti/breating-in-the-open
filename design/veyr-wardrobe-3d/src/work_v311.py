"""Hop harvest. A red gather bag only on the wearer's right."""
from wing_men import *


def build():
    code='V311'
    skin='b77043'
    iron=form.mat('Antique gold','a9783f',.57,.48)
    rows,seam=cut(code,skin,YELLOW,
                  lambda i,j,s:BRASS if i in (2,18) else SAGE,
                  COPPER,BARK,BARK,1.05,
                  [1,.99,1.02,1.1,1.16,1.23,1.35,1.42,1.62,1.83,1.97,2.1,2.23,2.30,
                   2.26,2.40,2.54,2.59,2.54],.27)
    p,f,c,_=form._parts[UPPER]
    for j,item in enumerate(f):
        if max(item)>=294:continue
        x,y,z=sum((V(p[i]) for i in item),V())/len(item)
        if y<0 and (z<633 or abs(x)<(z-646)*.31):c[j]=skin
    section('Nape clasp')
    ball((0,47,821),(56,31,53),SILVER,12,6)
    form.box((0,78,838),(65,14,27),BARK,6)
    petals((0,86,836),15,iron,True)
    section('Harvest knot')
    ball((0,-84,662),(22,18,17),YELLOW,10,5)
    for s,side in SIDES:
        section('Harvest knot')
        stripe([(0,-89,664),(s*18,-89,630),(s*27,-84,599),(s*23,-80,575)],
               [9,15,12,1],YELLOW,6)
        section(side+' hops')
        def pt(i,j=0):
            x,y,z=seam(s,i,j,3)
            return (x+s*46*(ease((737-z)/230)+.08*ease((z-489)/149)),y,z)
        stripe([pt(i,int(1+sin(i*.67)*2)) for i in range(2,18)],2,BRASS,4)
        for i,j in ((5,2),(11,0),(15,2)):
            petals(pt(i,j),13,MILK if i!=11 else ORANGE)
        boot(s,side,code,208,PEARL,BARK)
        for j in range(5):
            foil([(55*s+32*sin(a),-36*cos(a),82+25*j+12*s*sin(a)*(-1)**j)
                  for a in [-1.52+k*.38 for k in range(9)]],4,STRAW)
        section(side+' lacing')
        for j in range(10):
            z=236+17*j
            x=s*(56-10*ease((z-307)/63))
            foil([(x-3,-59,z),(x+3,-57,z+9)],1.5,STRAW)
    section('Sepals')
    for j in range(8):
        def panel(t,u):
            a=tau*j/8+.43*u
            z=538-t*((214 if j%2==0 else 162)-50*abs(u))
            return ((91+43*t)*sin(a),-(71+47*t)*cos(a),z)
        patch([[panel(t,u/4) for u in range(-4,5)] for t in (0,.18,.5,.75,.93,1)],
              lambda i,u:BRASS if i==4 or u in (0,7) else PEARL if j%2==0 else SAGE)
        foil([panel(t,0) for t in (0,.22,.52,.73,.96)],2,RUST)
        if j==0:
            petals(panel(.56,0),14,RUST)
            petals(panel(.75,0),10,RUST)
    section('Woven sash')
    for i in range(4):ring_at(0,0,523+10*i,91-3*i,72-i,6,SAGE if i%2 else BRASS)
    section('Right hop bag')
    stripe([(-75,-41,540),(-103,-67,485),(-129,-91,405),(-133,-98,361)],4,BARK,6)
    loft([(309,15,14,-133,-98),(327,28,21,-133,-98),(353,18,15,-133,-98),
          (370,13,12,-133,-98),(378,19,17,-133,-98)],RUST,12)
    ring_at(-133,-98,368,15,14,3,iron)
    petals((-133,-121,335),9,ORANGE)
    finish(code)
