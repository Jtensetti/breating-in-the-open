"""Owner of the Air Post. Coordinates rise from the heel, positive X to his left."""
from elf_town import *
from orchard_flight import wings
from form import mat

def build():
    blue=mat('Ink faille','1a203a',.19,.41)
    silk=mat('Warm silver','b1a3a2',.24,.47)
    hair='211e2c'
    gilt=mat('Pale chased brass','e3bb79',.64,.32)
    light='ffe8b8'
    shoe=mat('Ink patent','242139',.25,.25)
    head(3)
    for name in list(form._parts):
        if name not in ('Brow cheek and chin','Left expression','Right expression','Lower lip','Nape'):
            del form._parts[name]
            continue
        if name=='Nape':continue
        for i,p in enumerate(form._parts[name][0]):
            x,y,z=Vector(p)/b.unit
            form._parts[name][0][i]=tuple(xyz((x*.97,y,832+.93*(z-832)-.115*y)))
    section('Raked crown')
    orb((0,18,856),(51,53,53),hair,24,16)
    orb((0,-4,878),(45,46,34),hair,24,14)
    for s,side in SIDES:
        section(side+' ear')
        orb((s*44,-2,822),(9,9,16),DYES[3],12,8)
        orb((s*46,-10,820),(4,2,9),'6e3526')
        section('Raked crown')
        for i in range(8):
            x=s*(4+i*5)
            t=4*sin(i)
            p=[(x,-50+2*i,864+t),(x+s*7,-56+3*i,883+t),(x+s*6,-31,906+t-i*3),
               (s*(23+i*4),10,899-i*4),(s*(26+i*3),45,875-i*4),(s*20,55,825-i*2),(s*7,52,790)]
            pipe(p,[1,7,10,12,11,8,2],hair if i%2 else '2b273d',9)
            pipe([(a+s*3,u-4,v+8) for a,u,v in p[1:5]],[.4,1.3,1,.2],'504258')
        section(side+' feelers')
        for j in range(3):
            p=[(s*x,y,z) for x,y,z in [(27,-31,881),(46,-44,900-j*6),
               (65+j*7,-53,909-12*j),(87+j*8,-62,901-17*j),(95+5*j,-65,890-26*j)]]
            form.curve([xyz(q) for q in p],b.unit*.93,gilt,7)
            orb(p[-1],(2,2,4),gilt)
    section('Side curl')
    form.curve([xyz(p) for p in [(-5,-41,879),(-26,-62,889),(-45,-60,876),(-51,-65,852),(-62,-66,848)]],
               [r*b.unit for r in (3,7,6,3,.4)],hair,8)
    section('Nape queue')
    for j in range(3):
        pipe([(14*sin(i*.53+j*tau/3),56+min(26,i*2.9)+9*cos(i*.53+j*tau/3),818-4.1*i)
              for i in range(33)],[10-i*.22 for i in range(33)],hair if j!=1 else '383045',8)
    orb((0,78,784),(20,17,6),gilt)
    section('Court coat')
    coat=[(492,75,54),(521,69,53),(550,62,47),(586,65,48),(626,78,56),
          (671,89,61),(696,90,57),(708,82,52),(721,66,42),(738,36,37)]
    shape(coat,blue,44)
    shape([(718,43,42),(741,38,38),(765,41,42)],blue,36)
    section('Lace throat')
    shape([(760,40,41),(773,43,45),(778,45,46)],'f2dcba',80,
          warp=lambda i,a,x,y,z:(x+3*sin(a)*cos(20*a),y-3*cos(a)*cos(20*a),z+3*i*cos(20*a)))
    arms(3,blue,gilt)
    for k in range(6):
        z=555+k*30
        section('Gilt bars')
        pipe([on(coat,x,z,2) for x in range(-31,32,2)],3,gilt,7)
        for x in (-25,0,25):
            p=on(coat,x,z,3)
            orb(p,(7,4,7),gilt)
            orb((x,p[1]-4,z),3,light)
    for s,side in SIDES:
        section('Court coat')
        pipe([on(coat,4*s,z,1) for z in range(520,738,5)],1,gilt)
        pipe([(s*4,-38,727),(s*11,-40,752),(s*32,-28,765),(s*41,0,765),(s*32,26,765),(0,42,765)],2,gilt)
        section(side+' chains')
        # Suspend the three arcs between two clasps on the outside of the shoulder.
        for j in range(3 if s>0 else 1):
            def arc(t):
                return (s*(59+52*t),-49+19*t-8*sin(t*pi),714+2*t-(31+21*j)*sin(pi*t))
            cord(arc,30,1.27,gilt)
            for i in range(1,24):
                orb(arc(i/24),(1.6,1.7,2.4),light,6,4)
        for x,y,z in (arc(0),arc(1)):
            orb((x,y+11,z-3),(8,15,8),gilt)
        section(side+' cuffs')
        for j in range(5):
            z=470+14*j
            x=s*(158-j*2.7)
            y=-49+j*1.8
            pipe([(x,y,z),(x+s*8,y+1,z+7),(x+s*14,y+3,z+21)],[1.3,3,.1],gilt)
            pipe([(x,y,z),(x-s*7,y,z+6),(x-s*12,y+4,z+14)],[1,2.4,.2],light)
        section(side+' silver leg')
        rows=[(149,22,25,51),(182,25,26,50),(215,29,33,49),(246,28,30,47),
              (286,24,27,45),(299,27,29,45),(311,27,31,44),(326,29,34,44),
              (357,34,42,43),(400,38,49,42),(455,41,56,39),(488,40,55,36),(522,35,48,33)]
        shape([(z,r,d,x*s,4 if z<280 else -3) for z,r,d,x in rows],silk,28,
              warp=lambda i,a,x,y,z:(x,y,z+(3*sin(3*a+i) if 4<=i<=8 else 0)))
        section(side+' high boot')
        X=s*51
        shape([(0,23,33,X,-60),(7,25,36,X,-59),(16,24,39,X,-55),(23,23,36,X,-49),
               (34,23,39,X,-25),(48,22,32,X,-11),(60,20,22,X,-4),(82,19,21,X,2),
               (94,21,24,X,3),(132,25,28,X,3),(166,30,34,X,3),(184,33,36,X,3)],
              lambda i,j:gilt if i in (0,10) else shoe,24,.82,
              lambda i,a,x,y,z:(x,y,z-(max(i-9,0)*12*max(0,cos(a))**4)))
        shape([(0,5,6,X,15),(10,4,5,X,15),(29,7,10,X,11),(40,16,19,X,7),
               (49,19,22,X,1)],lambda i,j:shoe if i==0 else gilt,16)
        for j in range(4):
            z=81+j*18
            for sign in (-1,1):
                pipe([(X,-21-2*j,z),(X+sign*10,-19-2*j,z+11),(X+sign*18,-15-2*j,z+25)],[1,3,.2],gilt)
    section('Ferry silk')
    damask=[mat('Jacquard '+str(i),c,.26,.45) for i,c in enumerate(('ad837b','daa990','a87876','b6988c'))]
    def fall(u,v):
        a=.62-(tau+.06)*u
        t=sin(pi*u)
        depth=60+330*exp(-((u-.335)/.168)**2)+163*exp(-((u-.79)/.117)**2)
        z=543-22*t-v*depth
        q=min(1,(543-z)/102)
        wave=3*sin(a*8+v*6)+2*cos(16*a+v*9)+2*sin(24*a+v*3)
        w=83+24*q+15*v*t+wave
        d=69+10*q+10*v*t+wave
        return (w*sin(a),-d*cos(a),z)
    sheet(fall,144,26,lambda i,j:gilt if j in (0,24) else damask[(i//4+j//3)%4])
    for v in (.04,.13,.33,.61,.89,1):
        cord(lambda u:fall(u,v),160,1.45 if v==1 else 1,gilt if v!=.61 else light)
    section('Cross wrap')
    def fold(u,v):
        a=.68-u*2.08
        r=4*sin(v*9*pi+u*2)
        return ((96+26*u+9*v+r)*sin(a),-(78+19*u+10*v+r)*cos(a),550-116*u-(28+81*u)*v)
    sheet(fold,60,36,lambda i,j:damask[(j//8)%4])
    for v in (0,.12,.43,.84,1):
        cord(lambda u:fold(u,v),60,1.5,gilt)
    section('Post star')
    orb((53,-67,533),(18,13,19),gilt)
    for j in range(9):
        a=tau*j/9
        pipe([(53,-81,533),(53+13*sin(a),-80,533+13*cos(a)),
              (53+26*sin(a),-74,533+26*cos(a))],[2,4.2,.25],light)
    orb((53,-82,533),6,blue)
    wings('V411',45*b.unit,52*b.unit,678*b.unit,b.unit)

