"""Honorary Admiral of the Fleet. Four rigid awards hang from the left breast."""
from bird_men import *

ANCHORS=[V(v) for v in [(18,-81,666),(73,-56,660),(32,-83,614),(48,-77,677)]]
PENDANTS=[V(v) for v in [(17,-96,628),(75,-83,571),(27,-113,547),(56,-153,470)]]
NAVY='1a2342'
GILT='d79536'
SATIN='6e5350'
SILVER='d4c8c0'


def build():
    k=2
    rows=start(k)
    steel=form.mat('Bright silver',SILVER,.68,.34)
    section('Throat pouch')
    shape([(747,5,7,0,-29),(783,15,12,0,-32),(808,22,18,0,-36),(825,20,24,0,-44),
           (834,15,19,0,-57)],'d0872b',12)
    for s,side in SIDES:
        stroke([(s*3,-36,751),(s*10,-46,790),(s*15,-53,813),(s*17,-62,833)],
               [1,3,2,1],STRAW)
        section(side+' anklet')
        shape([(45,16,19,s*61,6),(48,18,20,s*61,6),(60,17,20,s*61,7),(63,16,19,s*61,7)],
              lambda i,j:b.brass if i!=1 else GILT,10)
        pipe([(s*73,6,54),(s*90,6,54)],[5,1],b.brass,5)
        section(side+' coat corner')
        def robe(t,u):return corner(2,s,t,u)
        sheet(robe,13,12,lambda i,j:GOLD if j in (0,11) or i==12 else
              SATIN if i<8 and j<3 else NAVY)
        sheet(lambda t,u:corner(2,s,t,u,-4),13,12,IVORY)
        for q in (0,1):
            stroke([corner(2,s,t/12,q,4) for t in range(13)],2.3,GOLD,(0,1 if q==1 else -1,0))
            for i in range(6):
                t=.5+.071*i
                def pt(t,a):return corner(2,s,t,abs(q-a),5)
                stroke([pt(t,.093),pt(t-.02,.13),pt(t-.063,.16)],[1,4,1],GOLD)
                stroke([pt(t,.093),pt(t-.03,.082),pt(t-.052,.066)],[1,3,1],GILT)
        section('Throat pouch')
    section('Naval bars')
    for i in range(5):
        h=569+30*i
        path=[on(rows,-52+10*j,h,6) for j in range(7)]
        pipe(path,4.2,steel,6)
        for p in (path[0],path[-1]):orb(p,7,steel,7,4)
    section('Officer braid')
    def back(x,z):return on(rows,x,z,3,True)
    stroke([back(0,z) for z in range(557,715,14)],2.3,GOLD,(0,1,0))
    for s,side in SIDES:
        stroke([back(s*x,z) for x,z in [(0,557),(17,571),(39,608),(43,658),(61,697)]],2.2,GOLD,(0,1,0))
        for j in range(6):
            h=583+j*19
            for x,length in ((0,18),(43,10)):
                stroke([back(s*x,h),back(s*(x+6),h+13),back(s*(x+length),h+19),
                        back(s*(x+length+6),h+14)],[1.3,4,3,.8],GOLD,(0,1,0))
    section('Fringe')
    def bias(t,u):
        # The front band descends to the left, above a second cream layer.
        a=(u-.5)*2.3
        depth=50+108*u
        p=corner(2,1 if a>=0 else -1,(depth*t)/399,0)
        return V((abs(p.y)*1.14*sin(a),p.y*cos(a)-22,-t*depth+559))
    sheet(bias,8,18,lambda i,j:GOLD if i==7 else NAVY if j<9 else SATIN)
    cord(lambda u:bias(1,u),18,2.4,GOLD)
    for i in range(25):
        p=bias(1,i/24)
        dx=(i-12)*.81
        pipe([p,p+V((dx,-8,-31)),p+V((dx*1.6,-14,-77+6*sin(3*i)))],
             [3.8,4.3,2.7],GILT if i%2 else GOLD,4)
    for s,side in SIDES:
        section(side+' back fringe')
        for i in range(12):
            q=i/11
            p=V((s*(6+63*q),79+20*q,556-46*q))
            pipe([p,p+V((2*s,17,-24)),p+V((s*5,42,-72+4*sin(4*i)))],
                 [4.1,4.5,2.7],GOLD if i%2 else GILT,4)
        sheet(lambda t,q:V((s*(7+64*q),59-21*q+t*(21+41*q),557-46*q*t)),4,12,NAVY)
        for i in range(12):
            q=i/11
            t=.097+.196*q
            p=corner(2,s,t,1-q*.42,6)
            pipe([p,p+V((4*s,5,-21)),p+V((s*9,13,-68+6*sin(4*i)))],
                 [4.1,4.5,2.7],GOLD if i%2 else GILT,4)
    for i,(pin,end) in enumerate(zip(ANCHORS,PENDANTS)):
        section('Insignia '+str(i))
        pipe([pin+V((0,37,0)),pin],3.2,b.brass,5)
        orb(pin,6,b.brass,7,4)
        stroke([pin,pin.lerp(end,.53),end],[5,4,5],RUBY if i!=1 else GILT)
        pipe([pin,end],2,b.brass,5)
        for j in range(1,4):
            orb(pin.lerp(end,j/4),4,RUBY if (i+j)%2 else b.brass,6,3)
        r=(9,11,12,17)[i]
        pipe([end,end-V((0,6,0))],r,b.brass,10)
        orb(end-V((0,6,0)),(r*.76,4,r*.76),[RUBY,steel,'73a4ba',steel][i],8,5)
        if i==3:
            orb(end-V((0,10,0)),6,'4e80a7',7,4)
            for j in range(10):
                a=tau*j/10
                axis=V((sin(a),0,cos(a)))
                pipe([end+r*.91*axis,end+(r+8)*axis],[4,.3],b.brass,4)
            pipe([end-V((0,0,r)),end-V((0,0,r+44))],[3,9],RUBY,6)
