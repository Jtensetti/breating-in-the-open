"""722. Winter coat with two split riding skirts and raised red feather-grass."""
from fox_men import *


def build():
    brass=mat('Gilt clasps','edb250',.72,.34)
    velvet,edge,scarlet,chestnut='213e41','ae7846','b94020','79361f'
    portrait(53,53,97,739)
    brush(79,180,51,-4)
    breeches('855d38',chestnut,67,-4,177,'b56035')
    body=tunic(velvet,edge,7,160)
    section('Clasp placket')
    stripe([ellipse(body,a,z,2) for a,z in [(-.42,535),(-.58,569),(-.57,595),
            (-.52,622),(-.43,641),(-.33,661),(-.22,685),(0,701)]],3,edge)
    for k in range(3):
        z=573+45*k
        x=-33+k*9
        y=-66-k*5
        for sign,_ in SIDES:
            pip((x+sign*18,y,z),(11,6,10),brass)
            pip((x+sign*18,y-5,z),(5,3,6),HIDE)
        stripe([(x-18,y-6,z),(x,y-9,z+1),(x+18,y-6,z)],3.7,brass,7)
    section('Scarlet wool neck wrap')
    loft([(700,34,41,0,-12),(723,36,46,0,-10),(754,41,43,0,-4)],'842c1b',16)
    ball((0,-59,713),(16,19,22),scarlet,10,6)
    section('Fleece collar and lapels')
    def fleece(a,t):
        u=abs(a)
        r=48+t*(53+11*cos(a))
        return (r*sin(a),-(r*.8+3)*cos(a),765-32*cos(a)-36*t-14*cos(a)*t+3*sin(a*22))
    grid([[fleece(j*tau/36,t) for j in range(36)] for t in (0,.4,.8,1)],'f6d5aa',cap=False)
    stripe([fleece(j*tau/36,1) for j in range(36)],10.6,LINEN,7,True)
    for s,side in SIDES:
        stripe([(s*57,-36,740),(s*58,-61,722),(s*42,-75,705),
                (-s*12,-80-7*s,683)],[15,20,20,6],'f3d9b2',8)
        section(side+' riding skirt')
        cut=skirt(s,539,322,163,111,.43,.365,8)
        panel(cut,velvet,edge,16,8)
        for u in (.25,.49,.695):
            stripe([cut(u,j/9,1) for j in range(10)],1.55,'336b4d',4)
        section(side+' scarlet feather grass')
        for u,h in [(.92,.70),(.795,.48)]:
            sprig(lambda v,t:cut(u+.053*v,.96-h*t,4),scarlet,1.35,7)
        section(side+' boot and cuff fittings')
        pip((s*171,-42,493),5,brass)
        buckle((s*79,-35,169),9,7,brass)
        ring([(168,34,37,s*67,0),(171,34,37,s*67,0)],170,4,BARK,16)
    sash(-1,550,'992f19','75251a','e26d33',222)
    section('Riding belt')
    belt(525,88,78,BARK,HIDE)
    buckle((0,-82,525),19,15,brass)
    metres(1.913)
