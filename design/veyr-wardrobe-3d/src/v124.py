"""After Closing. Bald electrician with sun-yellow tool trousers."""
from elf_town import *


def build():
    k=0
    head(k)
    charcoal='332b29'
    body=jacket(k,charcoal)
    arms(k,charcoal,'805f40')
    trousers(k,'f4af10','372521')
    band_neck(body,691,46)
    section('Worn belt')
    shape([(483,109,91),(515,112,96),(520,112,95)],'483326',22)
    buckle((0,-97,498),39,26,4)
    for s,side in SIDES:
        section(side+' lapel')
        def drape(t,u):
            a=.49+u*2.65
            z=742-64*sin(a)**2-(314-43*sin(3*a))*t
            w,d,cx,cy=(*b.sample(body,z),0,0)[:4]
            return s*(w+8+21*t**4)*sin(a),cy-(d+9+24*t**4)*cos(a),z
        sheet(drape,14,18,lambda i,j:'735436' if i in (11,13) or j==0 else '3b302b' if j<9 else charcoal)
        cord(lambda t:drape(t,0),15,3,'7c5f3d')
        band([drape(t,.82) for t in (.20,.4,.5,.75,.91)],8,4,'5e4734')
        section(side+' tool case')
        def case(t,v):
            a=.75+.84*v
            return s*(153+22*t)*sin(a),-(91+27*t)*cos(a),398-172*t-33*v
        sheet(case,7,8,lambda i,j: '202d52' if j%3==0 else BLUE)
        sheet(lambda t,v:tuple(Vector(case(t*.25,v))+Vector((s*7,-7,7))),4,8,
              lambda i,j:'856542' if s>0 else '303462')
        for v in (.14,.84):
            x,y,z=case(.16,v)
            orb((x+s*8,y-10,z+6),(5,5,5),b.brass,7,4)
        band([case(.19,.62),case(.52,.61),case(.82,.61),case(1.13,.53)],14,5,BLUE)
        section(side+' tool strap')
        pipe([(s*83,-66,498),(s*103,-72,435),(s*114,-71,405),(s*114,-69,391)],
             [7,6,6,5],GOLD if s<0 else '77614a')
    section('Left shoulder plate')
    sheet(lambda t,u: (80+74*t,55*cos(pi*u),704-36*t+17*sin(pi*u)),6,12,'967d61')
    for x,z in [(88,694),(118,683),(148,667)]:
        orb((x,-56,z),(6,3,6),b.brass,7,4)

    section('Geometric back yoke')
    for s in (-1,1):
        for z in (503,551,625):
            pipe([(0,95,z),(s*48,91,z+37),(s*85,65,z+73)],2.3,'99765b')
    section('Panelled left case latch')
    buckle((128,-72,349),19,26,2.3)
