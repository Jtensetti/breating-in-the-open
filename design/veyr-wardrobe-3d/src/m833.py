"""833 · Apple picker in two green jacket fronts over a striped apron."""
from math import sin,cos,tau,pi,sqrt
from form import section
import bear_cubs as c


def build():
    c.b.scale(1.342,894)
    cream,light,shade='e0b683','eed0a6','9d693f'
    green,trim,flax='3c401f','585532','d69b45'
    red,plum,mulberry='8c291d','743343','4d2434'
    c.head(cream,light,shade,'d9aa7d','b97c51','f6dab7',72,.93,smile=.97)
    section('Gathered shirt')
    shirt=[(451,109,91),(515,114,101),(556,115,105),(623,122,107),(674,126,105),
           (698,120,99),(722,89,80),(737,68,72),(748,67,71)]
    c.shape(shirt,lambda i,j: 'ceb487' if j in (0,23) else 'e8cea2',24)
    section('Shirt buttons')
    for z in [574,612,650,686,713]:
        c.orb(c.on(shirt,0,z,5),(5,5,6),'8a4c24',7,4)
    jacket=[(515,139,112),(521,140,113),(552,131,112),(591,132,118),(628,139,118),
            (675,145,111),(692,142,107),(718,116,94),(728,89,87),(745,87,87)]
    section('Cropped apple jacket')
    rows=[]
    for z,w,d in jacket:
        gap=.25 if z<720 else .44
        rows.append([(w*sin(a),-d*cos(a),z-14*sin(a)**2*max(0,(560-z)/45))
                     for a in [gap+(tau-gap*2)*j/32 for j in range(33)]])
    c.skin([r+[(x*.94,y*.94,z) for x,y,z in reversed(r)] for r in rows],green)
    for border in [rows[0],rows[-1],[r[0] for r in rows],[r[-1] for r in rows]]:
        c.pipe(border,2.4,flax,4)
    c.pipe([c.on(jacket,0,z,3,True) for z in (515,585,635,684,715,741)],1.9,flax,4)
    section('Cream brush')
    c.orb((0,129,450),(25,33,26),light,12,8)
    for s,side in c.SIDES:
        section(side+'jacket tabs')
        for z in (568,621,673):
            c.band([c.on(jacket,s*x,z,9) for x in (20,32,49)],14,9,'8c4c28')
            for x in (24,46):
                c.orb(c.on(jacket,s*x,z,14),2.7,c.b.brass,6,4)
        section(side+'apple and sprig')
        def branch(x,z,q=5):
            return c.on(jacket,s*x,z,q)
        c.pipe([branch(x,z) for x,z in [(83,611),(79,638),(81,659),(86,685)]],1.6,flax,5)
        for x,z,d in [(79,644,-1),(80,647,1),(82,663,-1),(84,670,1)]:
            c.pipe([branch(x,z),branch(x+10*d,z+6),branch(x+19*d,z+16)],[1,6,.45],flax,6)
        for j in (-1,1):
            c.orb(branch(83+j*6,610,8),(10,6,15),'ac3021',9,5,(0,.27*j*s,0))
        c.orb(branch(86,616,14),2.6,'e08b48',6,4)
        c.sleeves(s,side,[(466,56,61,195,-10),(472,59,61,195,-9),(481,58,61,194,-6),
             (487,56,59,193,-5),(510,56,59,187,-3),(536,54,60,178,0),
             (555,51,60,172,1),(577,53,60,165,1),(604,53,59,159,1),(642,57,58,144,0),
             (672,52,55,132,0),(694,33,42,110,0),(700,16,30,102,0)],
             green,flax,16,.6,'a38552')
        section(side+'linen cuff')
        c.shape([(z,w,w+2,s*x,y) for z,w,x,y in
                 [(428,37,206,-20),(438,39,205,-19),(453,44,203,-16),(461,41,201,-14),
                  (482,45,196,-11),(511,45,190,-7)]],
                lambda i,j:'c5905d' if i==1 else 'edd2a6',14,warp=lambda i,a,x,y,z:(x,y,z+7*s*sin(a)))
        section(side+'paw')
        c.paw(s,206,-21,434,cream,size=1.02)
        c.leg(s,side,'814225',88,82,1,True)
        c.boot(s,side,88,82,'993430','542f1d','be8044','993729',.96)
    for sign,part in [(-1,'Market apron'),(1,'Rear apron')]:
        section(part)
        back=sign>0
        hem=321 if back else 208
        rows=[]
        for t in (0,.025,.38,.59,.78,.9,1):
            row=[]
            for j in range(-12,13):
                a=(1.34 if back else 1.28)*j/12
                w=186-58*t
                d=145-33*t
                x=(w+2*cos(j*pi))*sin(a)
                y=sign*(d+2*cos(j*pi))*cos(a)
                z=hem+(498-hem)*t+15*(1-t)*sin(a)**2
                if back:
                    z-=81*sqrt(max(0,1-(x/40)**2))*max(0,(t-.38)/.62)
                row.append((x,y,z))
            rows.append(row)
        c.panel(rows,lambda i,j:mulberry if j%4 else plum,-sign*6)
        c.pipe(rows[0],2.2,'cb8756',4)
        for k in range(0,25,2):
            c.pipe([(r[k][0],r[k][1]+sign*2,r[k][2]) for r in rows],1.95,'e3a469',4)
    for s,side in c.SIDES:
        section(side+'coin pocket')
        # The mouth is open. Each reinforced rim accepts an opposing knuckle.
        c.patch_pocket(s*83,-128,407,97,119,67,plum,'d69662',mulberry)
        c.panel([[(s*x,-132,z) for x in (45,83,121)]
                 for z in (301,373,398)],plum,65)
    c.sash('852a20','5d1a17','a84123',81,495,133,117,47)
