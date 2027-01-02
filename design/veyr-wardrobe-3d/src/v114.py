"""The Lookout. Left sight and a centred brass battery over the high split."""
from bird_men import *

BRONZE='98725a'
LEAD='55474a'
HIDE='453539'
CLOTH='813575'


def build():
    k=0
    rows=start(k)
    section('Brass sight')
    p=V((39,-59,829))
    for u,v,r,dye in ((-9,-3,15,b.iron),(-4,1,18,b.brass),(0,7,17,b.iron),(6,9,16,b.brass)):
        pipe([p-V((0,u,0)),p-V((0,v,0))],r,dye,14)
    orb((39,-68,829),(13,3,13),'274653',12,6)
    orb((42,-71,832),(3,1,4),'ffe5b5',6,4)
    pipe([(42,-63,829),(47,-44,828),(52,-12,824),(44,14,819),(32,30,816)],4,b.brass,6)
    for pos in [(48,-41,828),(45,14,819)]:orb(pos,6,b.iron,8,5)
    section('Back battery')
    box((0,60,636),(67,32,118),b.iron,6)
    box((0,78,637),(50,7,96),b.brass,3)
    box((0,82,637),(44,3,87),'775343')
    for x in (-27,27):
        for z in (586,685):orb((x,76,z),4,b.brass,7,4)
    for z in (601,607,613):box((0,84,z),(31,1,3),INK)
    section('Battery straps')
    for s,side in SIDES:
        stroke([on(rows,s*x,h,6,True) for x,h in ((22,656),(46,650),(60,635),(68,611))],
               [11,14,11,6],BRONZE,(0,1,0))
    section('Storm flap')
    def edge(t,u,h=0):
        a=(-.33-.061*t+.13*sin(t*pi))+u*(.98-.19*t)
        z=543+147*t+16*u*t-57*(1-u)*t*t
        return spot(rows,a,z,3+h)
    sheet(edge,10,7,lambda i,j:BRONZE if i==9 else '594549' if j<4 else LEAD)
    for u in (0,1):cord(lambda t:edge(t,u),10,1.8,BRONZE)
    cord(lambda u:edge(1,u,1),8,2.5,b.brass)
    p=edge(1,0,3)
    b.buckle(p-V((0,1,9)),8,18,2)
    section('Coat belt')
    shape([(534,83,70),(538,84,71),(553,81,68),(557,80,67)],
          lambda i,j:BRONZE if i!=1 else '322328',24,cap=False)
    for s,side in SIDES:
        b.buckle((s*56,-53,546),19,21,2.2,s*.6)
        section(side+' coat corner')
        def flap(t,q,r=0):return corner(0,s,t,q,r)
        sheet(flap,11,12,lambda i,j:'73554e' if j in (0,11) or i==10 else
              ('574142' if j in (6,7,8) else HIDE))
        sheet(lambda t,q:flap(t,q,-3),11,12,lambda i,j:CLOTH if j<2 or j>9 else '542145')
        for q in (0,1):cord(lambda t:flap(t,q),11,1.9,'c4956e' if q==0 else BRONZE)
        section(side+' belt pouch')
        if s>0:
            box((94,-71,445),(40,32,91),'5f4540',5,(0,-.17,.44))
            box((90,-87,470),(40,10,37),'755649',3,(.14,-.17,.44))
            orb((94,-92,456),5,b.brass,7,4)
        else:
            box((-94,-71,436),(42,28,101),LEAD,3,(0,.24,-.44))
            box((-92,-85,461),(40,7,44),b.iron,2,(0,.25,-.44))
            for z in (448,455,462):box((-92,-89,z),(27,3,3),INK,0,(0,.21,-.44))
        section(side+' gaiter')
        shape([(51,16,17,s*63,5),(59,23,24,s*63,7),(79,19,21,s*63,11),
               (89,22,25,s*63,11),(103,20,22,s*63,12),(131,26,27,s*63,11),(138,24,25,s*63,9)],
              lambda i,j:BRONZE if i in (0,5) else '332831' if i in (2,3) else '756057',12)
        b.buckle((s*76,-8,91),16,18,2.4,s*.5)
    section('Battery vent')
    def cover(t,q):
        u=q*2-1
        return u*(30+34*t),60+93*t-14*t*t+17*sin(t*pi)-4*u*u,572-t*(101+23*abs(u))
    sheet(cover,9,10,lambda i,j:BRONZE if i==8 or j in (0,9) else LEAD)
    section('Pointed front')
    def point(t,u):
        w=34*(1-.91*t**3)
        return 12+w*(u*2-1),-70-53*(1-(1-t)**4)-3*cos(4*u),546-307*t
    sheet(point,12,6,lambda i,j:BRONZE if j in (0,5) else '523c41')
