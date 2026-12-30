"""The Air Surveyor. The dark sleeve and survey pouch are on his left."""
from wing_men import *


def build():
    code='V111'
    skin='ac613d'
    iron=form.mat('Elevation screw','ad7840',.63,.43)
    def dye(i,j,s):
        if s>0:return FLINT if i<17 else BARK
        return COPPER if i<7 else PEARL if i in (9,12,17) else MILK
    rows,_=cut(code,skin,ORANGE,dye,FLINT,MILK,BRASS,1.02,
               [1,1.13,1.16,1.26,1.1,1.25,1.14,1.19,.93,1.14,.96,1.17,.92,1.08,.88,.93,.95,.81,.76])
    section('Topknot')
    for k in range(9):
        a=tau*k/9
        stripe([(29*sin(a),23+27*cos(a),860),(23*sin(a),35+21*cos(a),878),
                (34*sin(a+.7),36+34*cos(a+.7),896),(26*sin(a+1.6),37+26*cos(a+1.6),912),
                (7*sin(a),33+9*cos(a),916)],[9,9,12,10,4],SILVER if k%3 else HAZE,6)
    ring_at(0,30,877,28,30,4,BARK)
    section('Altimeter')
    ball((21,-55,844),(13,9,14),iron,9,5)
    ball((21,-65,844),(9,4,10),FLINT,9,5)
    ball((21,-70,844),4,PEARL,6,4)
    for z in (840,850):foil([(27,-52,z),(44,-31,z),(50,4,z),(41,28,z)],2,BARK)
    section('Vented stock')
    loft([(711,51,43),(734,56,50),(754,63,56),(773,64,56)],PEARL,22,cap=False)
    for z,w,d in [(728,55,49),(766,65,58)]:ring_at(0,0,z,w,d,3,BARK)
    for s,side in SIDES:
        for i in range(6):
            a=s*(1.12+.18*i)
            stripe([(w*sin(a),-d*cos(a),z) for w,d,z in [(61,55,739),(65,58,755)]],3,FLINT,6)
        section('Field jacket')
        buckles(rows,s,.54 if s>0 else 1.15,555,iron)
        stripe([ellipse(rows,s*(.04+max(z-599,0)*.007),z,4)
                for z in range(541,722,10)],3,COPPER,5)
        boot(s,side,code,96,PEARL,BARK)
        section(side+' leg straps')
        for h in ([306,207] if s>0 else [380]):
            radius=36 if s>0 else 45
            ring_at(s*49,-2,h,radius,radius*1.1,6,BARK)
            ball((s*49,-radius*1.1-5,h),9,iron,7,4)
        section('Vented stock')
    section('Field jacket')
    patch([[ellipse(rows,-a,713-54*t*(1.35-a),8) for a in (.06,.25,.5,.75,1,1.23)]
           for t in (0,.5,1)],PEARL)
    section('Left chart pouch')
    form.box((148,-23,627),(44,48,68),BARK,6)
    form.box((148,-46,649),(47,11,32),'87613f',4)
    form.box((147,-52,625),(11,6,57),FLINT,1)
    ball((147,-56,637),6,iron,6,4)
    finish(code)
