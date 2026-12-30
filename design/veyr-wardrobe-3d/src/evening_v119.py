"""Free Fall. A rust-bound braid between the two inner sockets."""
from wing_evening import *


def build():
    code='V119'
    skin='a45133'
    iron=form.mat('Iron brace','635345',.54,.48)
    rows=halter(code,skin,'291b20',INK,617,'f7e5cd','8a5b4b','bd996e')
    fasteners(rows,2,BARK,620,19)
    section('Orange ties')
    ball((0,-59,618),6,TANGERINE,7,4)
    for s,side in SIDES:
        stripe([(0,-60,618),(s*14,-61,625),(s*21,-62,616),(s*13,-65,612),
                (s*6,-66,617),(s*10,-67,599),(s*11,-66,560+9*s)],2.3,TANGERINE,5)
    section('Plait')
    ball((0,47,879),(32,30,31),HAIR,9,5)
    for j in range(3):
        points=[]
        for i in range(34):
            t=i/33
            phase=4.5*tau*t+j*tau/3
            points.append((sin(phase)*(10-6*t),80+7*sin(pi*t)+cos(phase)*(9-5*t),875-390*t))
        stripe(points,[12-8*(i/33)**1.8 for i in range(34)],'503028' if j==2 else HAIR,6)
    points=form._parts['Plait'][0]
    points[:]=[(x*(1-.45*ease((59-abs(z-697))/37)),y,z) for x,y,z in points]
    for z in (856,750,649,557):
        ring_at(0,84,z,21 if z>655 else 14,19 if z>655 else 15,3.9,'a14327')
    p,f,c,_=form._parts[LOWER]
    for i,face_ids in enumerate(f):
        z=sum(p[j][2] for j in face_ids)/len(face_ids)
        if z<343:c[i]=skin if z>147 else MILK
    for s,side in SIDES:
        section(side+' pouch')
        form.box((s*94,-48,449),(55,37,75),RUBY,8,(.08,s*.18,-s*.59))
        form.box((s*103,-65,464),(55,11,30),'a23942',5,(.08,s*.18,-s*.59))
        stripe([(s*(x+9),y-3,z) for x,y,z in [(61,-61,469),(76,-72,458),(94,-71,452),
                (107,-60,454),(119,-46,460)]],2.7,'552231',5)
        ball((s*104,-74,455),4,brass(),7,4)
        section('Load straps')
        for z,w,d in ((472,92,73),(501,83,68)):
            path=[(s*w*sin(a),3-d*cos(a),z+8*sin(a)) for a in
                  [.39+2.56*j/15 for j in range(16)]]
            stripe(path,6.3,'743136',6)
            x,y,h=path[1]
            form.box((x,y-3,h),(14,8,13),iron,1,(0,0,s*.55))
        section(side+' thigh harness')
        for z,x,w,d in ((307 if s>0 else 324,66,35,41),(276 if s>0 else 281,68,29,34)):
            ring_at(s*x,-4,z,w,d,7 if s>0 else 6,'533d34')
        if s>0:
            form.box((62,-43,291),(28,9,32),'bb9169',4)
        else:
            section('Right knee brace')
            for pts in [[(-101,-11,414),(-99,-19,346),(-100,-18,279),(-92,-15,244)],
                        [(-94,-16,396),(-72,-44,337),(-99,-19,279)],
                        [(-48,-35,325),(-83,-37,296),(-99,-19,279)]]:
                stripe(pts,6,iron,5)
                for q in pts[:2]:ball(q,5.6,brass(),6,3)
        section(side+' shoe')
        for k in range(3):
            ring_at(s*69,2,111+12*k,24,28,4,PEARL)
            stripe([(s*(76+j*5),-62+k*12,32+9*k-2*j*j) for j in range(-3,4)],2.6,TANGERINE,4)
        ring_at(s*69,-11,42,26,38,5,RUBY)
    finish(code)
