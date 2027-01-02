"""Cloud Orchard children. Cheek rings and eyes adapted from elf_children."""
from form import *
from fox_men import stripe, grid, SIDES, metres
from elf_children import INK, IVORY

def portrait(code):
    """Rounded cheeks with the nose bridge formed in the facial edge rings."""
    section('Cheeks and nose bridge')
    skin,hair,glint,width={
        313:('de9366','662b19','994421',55),
        323:('9c502d','301b17','592f1d',53),
        333:('e5a078','9a3816','d86a26',52),
        343:('b9673d','3d1d16','69301c',56)}[code]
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
    if code == 333:
        stripe([(-15,-62,785),(0,-65,784),(15,-62,785)],[.5,1.7,.5],IVORY,5)
    for s,side in SIDES:
        rot = (0,-s*.10,s*.43)
        def eye(x,d,z):
            return (s*(21+.9*x+.43*d),-56.5+.43*x-.9*d,819+z)
        for d,r,c in [(0,(12,4,6),'edd2ab'),(2.6,(7.7,2.5,6),'603019'),(4,(5.6,1.8,5.2),INK)]:
            ball(eye(0,d,0),r,c,9,5,rot)
        ball(eye(-1.6*s,5.6,1.8),1.25,'ffffff',6,4)
        stripe([eye(-11,1,1),eye(-6,4,5),eye(1,5,6),eye(8,3,5),eye(13,0,3)],
               [.4,1.2,1.5,1.6,.25],INK)
        stripe([eye(-11,1,14),eye(-4,3,18),eye(4,3,18),eye(13,0,13)],
               [1.4,2.2,2,.4],hair,6)
        for i in range(10 if code==333 else 5):
            x=13+29*((i*.618)%1)
            ball((s*x,-64+.010*x*x,798+11*(i*.37%1)),1.15,'954127',6,4)
        section(side+' ear')
        ball((s*width,0,808),(10,9,16),skin)
        ball((s*(width+6),-4,808),(5,5,10),'a35336')
        section('Smile and eyes')
    section('Curled crown')
    def cap(a,b):
        return Vector(((width+7)*sin(a)*sin(b),5-69*cos(a)*sin(b),819+76*cos(b)))
    def edge(a):return 1.94-.97*cos(a)+.11*sin(5*a)
    grid([[cap(j*tau/32,.04+edge(j*tau/32)*i/16) for j in range(32)] for i in range(17)],hair,cap=False)
    for i in range(68):
        a=i*2.4
        b=.2+(edge(a)-.22)*sqrt((i+.5)/68)
        p=cap(a,b)
        r=(11 if code==323 else 15)+2*sin(i)
        ball(p,(r,r,r*.94),glint if i%7==3 else hair,9,6)
        normal=(p-Vector((0,5,819))).normalized()
        u=Vector((cos(a),sin(a),0))
        v=normal.cross(u).normalized()
        stripe([p+normal*r*.72+r*.73*(u*sin(t*.58)+v*cos(t*.58)) for t in range(10)],
               [1,2,3,3,3,3,3,2,1,.4],glint,5)
    if code==313:
        # Short curls overlap the gathered hair at the back of the crown.
        for j in range(4):
            for i in range(-2,3):
                a=pi+i*.36+.11*(j%2)
                b=.66+j*.32+.09*sin(i+j)
                c=cap(a,b)
                ball(c,(16,17,16),hair,10,7)
                stripe([c+Vector((12*cos(t),13+2*cos(t),11*sin(t))) for t in (0,1,2,3,4,5)],
                       [2,3,4,3,2,1],glint,6)
        section('Hood braid')
        for s in (-1,1):
            curve([(s*12*sin(j*1.52),60+76*sin(j*.126)+s*6*cos(j*1.52),815-j*10) for j in range(13)],
                  [14-j*.58 for j in range(13)],hair if s==1 else glint,9,4)
        ball((0,136,704),(17,12,6),'c48839')
    if code in (333,343):
        section('Wrapped knot')
        x=24 if code==343 else 0
        z=887 if code==343 else 826
        for i in range(12):
            a=i*tau/12
            ball((x+28*sin(a),75+9*sin(2*a),z+26*cos(a)),(22,28,21),hair if i%4 else glint,12,8)
        ball((x,82,z),32,hair)
        tie='697238' if code==333 else '267272'
        for s in (-1,1):
            curve([(x,102,z-20),(x+s*28,111,z-16),(x+s*22,112,z-34),(x,104,z-20),
                   (x+s*10,100,z-55),(x+s*18,107,z-86)],4,tie,6)
        ball((x,106,z-21),9,tie)
    for s,side in SIDES:
        section(side+' feelers')
        for j in range(2):
            if code==323:
                pts=[(50,-34,834-9*j),(86,-46,840-10*j),(112,-40,848-14*j),(134,-28,842-24*j),(142,-20,826-23*j)]
            else:
                pts=[(35,-32,864),(53,-41,896-12*j),(80,-39,919-31*j),(104+14*j,-30,919-38*j),(119+16*j,-13,903-38*j)]
            curve([(s*x,y,z) for x,y,z in pts],[2.5,1.9,1.5,1.25,1.1],'9c5424',7,5)
            x,y,z=pts[-1]
            ball((s*x,y,z),(2.6,2.5,4),'edaa4d',8,5)
    return skin


def wings(code,y,z):
    """Two offset pivots per side. The two cambered sheets have distinct depths."""
    length,reach,sweep,tint,scale={
        313:(378,67,103,'f9d7a4',1.23),
        323:(396,54,112,'ffe5b6',1.26),
        333:(411,84,125,'ffe2a0',1.29),
        343:(390,86,115,'f6d395',1.21)}[code]
    clear=mat('Pollen glass',tint,.04,.32,.23)
    amber=mat('Thickened margin','eda754',.09,.39,.39)
    rim=mat('Leading vein','a55e2d',.25,.4)
    gold=mat('Capillary','e8ab57',.2,.39)
    for s,side in SIDES:
        section(side+' bound slot')
        ball((47*s,y,z),(14,12,25),'4b2c21')
        stripe([(s*(47+14*cos(i*tau/32)),y+5,z+25*sin(i*tau/32)) for i in range(32)],3.3,'c48a47',7,True)
        for j in (0,1):
            section(side+' bound slot')
            x0=47-4*j
            z0=z+9-17*j
            y0=y+24+32*j
            curve([(s*x0,y,z0),(s*x0,y0-7,z0+4),(s*x0,y0,z0)],[8,6,5],rim,9)
            section(side+(' lesser wing' if j else ' long wing'))
            def leaf(u,v):
                t=v*(.72 if j else 1)
                h=sin(pi*v)**.76
                w=(25 if j else 33)*(.75+.46*v)*h+2.6-2*v
                x=x0+(reach*.32 if j else reach)*v+w*u
                depth=y0+sweep*t+25*sin(pi*t)+w*.14*(1-u*u)-.12*u*w
                return (s*x,depth,z0-length*t-5*u*h)
            grid([[leaf(k/5-1,i/32) for k in range(11)] for i in range(33)],
                 lambda a,b: amber if b in (0,9) else clear,closed=False,cap=False)
            for k in (-1,-.38,.29,1):
                stripe([leaf(k,i/32) for i in range(33)],1.35 if abs(k)==1 else .88,rim if abs(k)==1 else gold,6)
            for i in range(2,29,3):
                for a,b in [(-1,-.38),(-.38,.29),(.29,1)]:
                    stripe([leaf(a+(b-a)*t/4,(i+(t*.44 if a!=-.38 else 1.76-t*.44))/32) for t in range(5)],.66,gold,5)
    metres(scale)
