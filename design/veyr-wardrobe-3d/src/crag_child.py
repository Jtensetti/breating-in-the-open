"""Young Hornfolk. Facial rings adapted from orchard_child. Dimensions in plate units."""
from form import *
from fox_men import stripe, grid, SIDES, metres
from elf_children import INK, IVORY

def head(code):
    """Rounded cheeks with the nose bridge formed in the facial edge rings."""
    section('Cheeks and nose bridge')
    skin,hair,glint,width={
        513:('ce7c48','522912','854319',55),
        523:('995333','301b17','592f1d',53),
        533:('cd875e','37201a','673920',52),
        543:('d47e48','2a1c19','544038',56)}[code]
    skull = [(758,12,22,0,-24),(763,24,34,0,-18),(774,39,47,0,-12),
             (786,width-5,56,0,-6),(796,width,59,0,-4),(803,width+1,60,0,-3),
             (811,width,58,0,-4),(825,width-1,59,0,-3),(842,width,61,0,-1),
             (858,width-2,56,0,1),(871,42,45,0,3),(881,26,30,0,3),(885,9,10,0,2)]
    def face(i,j):
        z,w,d,x,y = skull[i]
        a = tau*j/32
        nose = (0,0,0,0,4,12,6,2,0,0,0,0,0)[i]
        return w*sin(a), y-d*cos(a)-nose*(1 if j==0 else .19 if j in (1,31) else 0), z
    grid([[face(i,j) for j in range(32)] for i in range(len(skull))],skin)
    section('Neck')
    loft([(688,29,30),(722,29,31),(751,26,27),(782,31,34)],skin,14)
    section('Smile and eyes')
    stripe([(x,-64+.013*x*x,785+.013*x*x) for x in range(-22,23,4)],
           [.45,1.1,1.5,1.7,1.7,1.9,1.9,1.7,1.7,1.5,1.1,.45],'7c3123',5)
    stripe([(-12,-63,782),(0,-64,781),(12,-63,782)],[.2,1.6,.2],'d6785c',6)
    if code == 533:
        stripe([(-15,-62,785),(0,-65,784),(15,-62,785)],[.5,1.7,.5],IVORY,5)
    for s,side in SIDES:
        rot = (0,-s*.10,s*.43)
        def eye(x,d,z):
            return (s*(21+.9*x+.43*d),-56.5+.43*x-.9*d,{513:818,523:815,533:819,543:816}[code]+z)
        for d,r,c in [(0,(12,4,6),'edd2ab'),(2.6,(7.7,2.5,6),'603019'),(4,(5.6,1.8,5.2),INK)]:
            ball(eye(0,d,0),r,c,9,5,rot)
        ball(eye(-1.6*s,5.6,1.8),1.25,'ffffff',6,4)
        stripe([eye(-11,1,1),eye(-6,4,5),eye(1,5,6),eye(8,3,5),eye(13,0,3)],
               [.4,1.2,1.5,1.6,.25],INK)
        stripe([eye(-11,1,14),eye(-4,3,18),eye(4,3,18),eye(13,0,13)],
               [1.4,2.2,2,.4],hair,6)
        for i in range(10 if code==533 else 5):
            x=13+29*((i*.618)%1)
            ball((s*x,-64+.010*x*x,798+11*(i*.37%1)),1.15,'954127',6,4)
        section(side+' ear')
        ball((s*width,0,808),(10,9,16),skin)
        ball((s*(width+6),-4,808),(5,5,10),'a35336')
        section('Smile and eyes')
    section('Curled crown')
    def cap(a,b):
        return Vector(((width+7)*sin(a)*sin(b),5-69*cos(a)*sin(b),819+76*cos(b)))
    def edge(a):return 1.81-.85*cos(a)-(.26*max(0,-cos(a)) if code==543 else 0)+.11*sin(5*a)
    grid([[cap(j*tau/32,.04+edge(j*tau/32)*i/16) for j in range(32)] for i in range(17)],hair,cap=False)
    for i in range(68):
        a=i*2.4
        b=.2+(edge(a)-.22)*sqrt((i+.5)/68)
        p=cap(a,b)
        r=({513:14,523:10,533:11,543:18}[code])+2*sin(i)
        ball(p,(r,r,r*.94),glint if i%7==3 else hair,9,6)
        normal=(p-Vector((0,5,819))).normalized()
        u=Vector((cos(a),sin(a),0))
        v=normal.cross(u).normalized()
        stripe([p+normal*r*.72+r*.73*(u*sin(t*.58)+v*cos(t*.58)) for t in range(10)],
               [1,2,3,3,3,3,3,2,1,.4],glint,5)
    # Each ring is normal to the growing axis, including the recurved tip.
    for s,side in SIDES:
        section(side+' horn')
        path={
            513:[(26,-39,855,13),(31,-55,865,11),(36,-61,880,8),(36,-60,891,3),(34,-59,894,1)],
            523:[(39,-24,858,22),(60,-34,860,24),(76,-28,851,22),(85,-11,834,20),
                 (86,15,811,17),(80,38,800,14),(72,50,807,11),(68,53,821,7),(70,49,831,1)],
            533:[(30,-34,863,18),(43,-43,873,20),(59,-37,872,17),(70,-22,859,14),
                 (71,-11,841,11),(67,-13,831,8),(62,-24,830,5),(62,-31,834,1)],
            543:[(29,-46,848,14),(34,-60,853,12),(37,-67,862,9),(36,-68,873,5),(32,-67,880,1)]
        }[code]
        ivory=code in (513,543)
        tip,mid,root=('ffe2a1','dcac72','ac6536') if ivory else ('eed69b','b67a46','724130')
        pts=[Vector((s*x,y,z)) for x,y,z,_ in path]
        rows=[]
        u=Vector((0,0,1))
        for i in range(len(pts)-1):
            a,b=pts[i:i+2]
            for j in range(7 if i==len(pts)-2 else 6):
                f=j/6
                tangent=((b-pts[max(i-1,0)]).normalized().lerp((pts[min(i+2,len(pts)-1)]-a).normalized(),f)).normalized()
                v=tangent.cross(u).normalized()
                u=v.cross(tangent).normalized()
                r=(path[i][-1]*(1-f)+path[i+1][-1]*f)*(1+.058*sin(2*tau*f))
                rows.append([a.lerp(b,f)+r*(u*cos(tau*k/14)+v*sin(tau*k/14)) for k in range(14)])
        grid(rows,lambda i,j: tip if i>=len(rows)-6 else root if i%3==2 else mid)
        if code==533:
            section(side+' plait')
            for k in range(3):
                pts=[]
                for i in range(41):
                    t=i/40
                    a=tau*(k/3+t*4.5)
                    pts.append((s*(53+10*sin(t*pi)+9*sin(pi*min(1,t*2.7))+7*cos(a)),26-111*(1-cos(pi*min(1,t*1.53)**.82))*.5+5*sin(2*a),789-177*t))
                stripe(pts,[8.6-.102*i for i in range(41)],hair if k else glint,7)
            ball((s*53,-85,614),(12,11,7),'b66a24')
            curve([(s*53,-85,610),(s*54,-86,602),(s*60,-87,587)],[7,10,1],hair)
    return skin
