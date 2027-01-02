"""At the Finish Line. Detachable curved seat, star spurs and three bindings."""
from wing_men import *


def build():
    code='V211'
    skin='87432a'
    steel=form.mat('Galvanised brass','c6883d',.63,.37)
    rows,_=cut(code,skin,NAVY,lambda *a:skin,PEARL,BARK,FLINT,1.24,
               [1,1.16,1.21,1.19,1.12,1.21,1.19,1.25,1.09,1,.97,1,.96,.91,.86,.81,.76,.76,.73],.09)
    p,f,c,_=form._parts[UPPER]
    for j,item in enumerate(f):
        if max(item)>=294:continue
        x,y,z=sum((V(p[i]) for i in item),V())/len(item)
        if z<594 or y<0 and abs(x)<32:c[j]=skin
    section('Race curls')
    for j in range(18):
        t=tau*j/18
        ball((51*sin(t),12-54*cos(t),855+13*cos(t)+6*sin(3*t)),(16,18,18),SILVER,8,4)
    for s,side in SIDES:
        section('Race curls')
        for k in range(3):
            leaf((s*48,-32,835+k*4),(s*(9+k*5),18,38-k*6),steel,1.3)
        section('Vest bindings')
        for a in (.37,1.27):
            stripe([ellipse(rows,s*a,z,5) for z in range(593,723,10)],2,BRASS,5)
        buckles(rows,s,.99,542,steel)
        section('Sprays')
        bosses(lambda u,t:ellipse(rows,s*(.79+.22*u),609+111*t,6),BRASS,.8)
        petals(ellipse(rows,s*.77,664,10),14,ORANGE)
        for k in (0,1):
            petals(ellipse(rows,s*.86,613+83*k,10),10,ORANGE)
        boot(s,side,code,237,BARK,steel)
        section(side+' shoe')
        stripe([(s*63,15,37),(s*63,48,37),(s*63,62,43)],4,steel,6)
        for k in range(8):
            a=tau*k/8
            foil([(s*63,61,44),(s*63,61+13*sin(a),44+13*cos(a))],[3,.7],steel)
        section(side+' lacing')
        for i in range(8):
            z=258+24*i
            x=s*(88+5*sin(pi*i/7))
            leaf((x,-8,z),(0,15*(-1)**i,23),BRASS)
    # Own patch with its own seam, offset directly from the seat loops.
    section('Replacement seat')
    def panel(u,v):
        a=u*(1.16+.15*v)
        z=418+32*u*u+v*(85-32*u*u)
        depth=79-(z-418)*.105
        return ((101-(z-418)*.18)*sin(a),4+depth*cos(a),z)
    patch([[panel((j-10)/10,k/7) for j in range(21)] for k in range(8)],MILK)
    for i in (0,1):foil([panel((j-10)/10,i) for j in range(21)],1.9,HAZE)
    for s,side in SIDES:foil([panel(s,k/7) for k in range(8)],2,HAZE)
    section('Fly')
    for z in (454,475,496,517):
        ball((0,-75+(z-454)*.16,z),5,steel,7,3)
    finish(code)
