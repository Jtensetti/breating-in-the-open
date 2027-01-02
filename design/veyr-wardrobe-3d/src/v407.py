"""Winter Regatta. Flared fan collar, a right-to-left wrap and gold-leaf soles."""
from fox_womenswear import *


def build():
    gold=mat('Gold leaf','f9c04e',.87,.28)
    silk,sun,dusk='da8a25','f6b440','ab5d17'
    sky,glove,ice='6285a1','416380','bbced8'
    white,pale='fff0cf','ebd5b6'
    face(51,48,96,731,'59bcf4')
    brush(71,201,52,1)
    tights('cae0ed',49,white,206,gold)
    swell=[1.11,1.22,1.03,1.03,1.02,1.19,1.08,1.25,1.29,1.62,1.76,.81,.72,.68,.67,.67,.8,.83,.83]
    def dye(i,j,s,c):return glove if i>=11 else c
    body,seam=bodice(silk,silk,glove,178,swell,dye,glove)
    for s,side in SIDES:
        # Gild the complete underside and welt, including the heel.
        pts,faces,cols,_=form._parts[side+' heeled boot']
        for k,f in enumerate(faces):
            if max(pts[j][2] for j in f)<=13:cols[k]=gold
        section(side+' fur cuff')
        stripe([seam(s,10,i,2) for i in range(16)],9,white,7,True)
        section(side+' sleeve leaves')
        bosses(lambda r,h:Vector(seam(s,9-round(6*h),2,3))+Vector((s*r*7,8*r,0)),white,1.28)
    section('Winter fan')
    def fan(u,t,d=0):
        a=u*(pi-.16-1.11*t)+pi
        radius=67+32*t+43*t*t+d
        return (radius*sin(a),6-(73+37*t+d)*cos(a),
                685+30*abs(sin(a))+t*(115-35*cos(a))+4*t*cos(11*a))
    rows=[[fan(j/16,i/8) for j in range(-16,17)] for i in range(9)]
    patch(rows,lambda i,j:ice if i==7 else sky)
    for path in (rows[-1],rows[0],[r[0] for r in rows],[r[-1] for r in rows]):
        stripe(path,3.8,white,4)
    for u in (-.33,0,.33):
        bosses(lambda r,t:fan(u+.047*r,.13+.78*t,3),IVORY,1.35)
    section('Gathered shoulder wrap')
    for j in range(3):
        path=[(-61,-19,577+j*6),(-42,-53,600+8*j),(-8,-74,625+8*j),
              (32,-82,649+8*j),(66,-64,681+8*j),(88,-31,708+8*j),
              (102,0,700+6*j),(89,39,692+6*j)]
        stripe(path,[6,11,15,15,18,16,15,6],(dusk,silk,sun)[j],7)
    for s,side in SIDES:
        stripe([(s*64,-39,718),(s*111,-31,674),(s*126,-2,669),(s*112,36,714)],
               [9,20,19,7],silk,7)
    section('Gold wrap belt')
    belt(553,68,57,silk,sun,32)
    concho((34,-54,553),gold,16)
    for s,side in SIDES:
        section(side+' pale underskirt')
        def under(u,t):
            a=u*(pi-.56*min(1,5*t)**.62)
            bias=6*sin(12*a+t)*t
            return (s*(76+82*t**.56+bias)*sin(a),4-(66+63*t**.50+bias)*cos(a),
                    540-(357+63*u)*t+15*t*sin(8*a)+37*t*cos(a))
        patch([[under(i/16,j/9) for i in range(17)] for j in range(10)],
              lambda i,j:IVORY if i==8 else '7898ae' if j%3 else 'a2baca')
        section(side+' royal skirt')
        def cut(u,t,bias=0):
            front=.063+(.34 if s<0 else .44)*t+.13*sin(7*t)
            gap=.59*min(1,5*t)**.64
            a=front+u*(pi-front-gap)
            f=5*sin(18*a+6*t)*t
            w=78+108*t**.55+bias+f
            depth=75+77*t**.55+bias+f
            z=554-(287+94*u-64*s)*t-45*t*t*sin(8*a)+28*t*sin(4*u+1)
            return s*w*sin(a),2-depth*cos(a),z
        rows=[[cut(i/17,j/11) for i in range(18)] for j in range(12)]
        patch(rows,lambda i,j:sun if j in (0,1,7,12) else silk)
        for u in (.86,.94):
            bosses(lambda r,h:cut(u+.038*r,.87-.67*h,4),white,1.62)
        section(side+' fur border')
        for path in (rows[-1],[r[0] for r in rows],[r[-1] for r in rows]):
            stripe(path,[7.1+1.5*sin(2.51*j) for j in range(len(path))],white,6)
    section('Fur lined diagonal')
    def gather(u,t):
        a=.49-1.58*t+u*(.29+.48*t)
        w=81+90*t**.54+9*sin(2*u*pi)
        dy=79+93*t**.50+8*sin(2*u*pi)
        return w*sin(a),-dy*cos(a),551-188*t+48*u*t+13*sin(2*t*pi)
    rows=[[gather(j/4,i/11) for j in range(-4,5)] for i in range(12)]
    patch(rows,lambda i,j:sun if j%4 else silk)
    stripe([r[-1] for r in rows]+list(reversed(rows[-1][:-1])),7,white,6)
    metres(1.825)
