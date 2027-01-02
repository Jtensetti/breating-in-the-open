"""First cherries. Six removable fruits, a left plait and a swing apron."""
from elf_women import *


def build():
    k=2
    face(k)
    red,wine,rose,linen,deep='922b20','701819','c13e2d','eed7b2','422e27'
    brass=mat('Shoe buckle','eeb56a',.67,.31)
    def shade(x,y,z):
        skin=(SKIN[k] if abs(x)<20 and y<0 else red)
        if z>681:return SKIN[k]
        if z>=652 and y<0:return SKIN[k]
        return skin
    swell=[1,1.04,1.10,1.04,1.13,1.42,1.46,1.62,1.79,1.89,1.91,
           1.87,1.39,1.14,.86,.84,.83,.80,.83]
    body,seam=blouse(k,red,swell,shade)
    feet(k,SKIN[k],deep,HIDE)
    section('Berry wreath')
    def at(a,h=0):
        return Vector((57*sin(a),2-61*cos(a),858+18*cos(a)+h))
    stripe([at(i*tau/24) for i in range(24)],3.3,'474625',5,True)
    for i in range(9):
        a=tau*i/9
        pos=at(a,2*sin(17*a))
        petals(pos,11,rose if i%3==1 else MILK,pos.y>0,n=4)
        leaf(at(a+.13),(12*cos(a),13*sin(a),14),SAGE,1.27)
    for j in range(6):
        a=.31+tau*j/6
        section('Cherry %02d'%(j+1))
        p=at(a)+Vector((5*sin(a),-5*cos(a),-5))
        foil([at(a-.13),at(a,4),p],1.2,HIDE)
        ball(p,(6,6,6.6),'b8231e',7,4)
        ball(p+Vector((1,-4,4)),1.28,'ffd4b1',5,3)
    section('Left shoulder plait')
    for j in range(3):
        path=[]
        for i in range(17):
            t=i/16
            a=5.3*pi*t+j*tau/3
            x=37+23*sin(pi*t)-4*t
            y=58-131*min(1,t*1.72)-15*t
            z=817-197*t
            path.append((x+10*sin(a),y+9*cos(a),z+6*cos(a)))
        stripe(path,[10-4*i/16 for i in range(17)],HAIR[k] if j!=1 else '543525',5)
    ball((33,-88,624),(11,11,7),FLAX,9,5)
    stripe([(34,-89,621),(34,-86,603),(27,-86,581)],[9,9,1],HAIR[k],6)
    section('Bodice lace')
    for s,side in SIDES:
        patch([[ellipse(body,s*(.63+j*.095),659+i*7,4) for j in range(6)] for i in range(11)],red)
        foil([ellipse(body,s*.72,659+i*7,5) for i in range(11)],1.2,FLAX)
        stripe([(s*45,-38,709),(s*55,0,731),(s*54,36,717),
                (s*42,41,691),(s*44,41,678)],9,red,6)
        for i in range(3):
            z=561+25*i
            foil([ellipse(body,s*.31,z,4),ellipse(body,0,z+11,4),ellipse(body,-s*.31,z+22,4)],
                 1.59,wine)
        section(side+' smocked sleeve')
        for h in (2,14):
            stripe([seam(s,h,j,2+1.6*cos(j*pi)) for j in range(16)],5,linen,6,True)
        for j in (0,2):
            petals(seam(s,3,j,5),7,red,n=4)
        section(side+' shoe clasp')
        stripe([(s*25,-21,39),(s*48,-35,49),(s*72,-27,34)],6,HIDE,6)
        buckle((s*67,-36,43),8,7,brass)
    section('Bodice belt')
    belt(553,68,57,wine,red,13)
    section('Gathered skirt')
    def skirt(a,t):
        pleat=(3+3*t)*cos(24*a)
        w=72+62*t**.68+pleat
        d=61+59*t**.6+pleat
        return w*sin(a),2-d*cos(a),548-302*t+4*t*sin(11*a)
    grid([[skirt(tau*j/72,t) for j in range(72)] for t in (0,.12,.33,.52,.73,.96,1)],
         lambda i,j:FLAX if i==5 else linen if j%3 else MILK,cap=False)
    for s,side in SIDES:
        section(side+' embroidered point')
        def panel(u,t):
            a=.21+.23*t+u*(pi-.24-.54*t)
            x,y,z=skirt(a,.24*t)
            return s*(x+14*sin(a)),y-15*cos(a),554-t*(88-25*sin(a)+7*cos(2*a))
        rows=[[panel(j/16,i/4) for j in range(17)] for i in range(5)]
        patch(rows,red)
        foil(rows[-1],1.45,FLAX)
        for u in (.12,.93):
            bosses(lambda a,b:Vector(panel(u+.084*a,.86-.62*b))+Vector((0,3 if u>.5 else -3,0)),FLAX)
    section('Floral apron')
    def apron(u,t,p=0):
        x=(24+28*t)*u
        z=540-259*t-23*t*exp(-9*u*u)
        return x,-77-64*t**.58+6*u*u-p,z
    rows=[[apron(j/5,i/10) for j in range(-5,6)] for i in range(11)]
    patch(rows,MILK)
    for path in (rows[-1],[r[0] for r in rows],[r[-1] for r in rows]):
        foil(path,2.1,red)
    foil([apron(.1*sin(i),.08+i*.065,3) for i in range(15)],1.9,SAGE)
    for i in range(5):
        s=(-1)**i
        t=.20+i*.15
        petals(apron(.35*s,t,5),13,red if i%3 else rose)
        leaf(apron(.02,t+.09,5),(-s*19,1,11),SAGE)
    metres(k)
