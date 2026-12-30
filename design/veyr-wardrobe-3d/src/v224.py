"""The Saddle Auction. One bag on the left and a pair of horseshoe pockets."""
from elf_town import *


def build():
    head(1)
    body=jacket(1,GREEN)
    arms(1,GREEN,'403525')
    trousers(1,'363646','583522')
    band_neck(body,682,36)
    section('Shirt placket')
    cord(lambda u:on(body,0,514+164*u,4),11,3,'71562c')
    for z in range(528,677,32):orb(on(body,0,z,7),(4,4,5),BONE,7,4)
    section('Oval buckle')
    shape([(484,107,89),(496,109,90),(513,111,93)],'603f2a',28)
    orb((0,-98,502),(33,8,15),b.brass,12,6)
    for s,side in SIDES:
        section(side+' saffron embroidery')
        for z in (545,629):
            stem(body,s,52,z,False,'ce5920')
        stem(body,s,55,634,True,'ca5219')
        section(side+' saddle pocket')
        def pocket(t,u):
            a=-.64+u*1.29
            return s*(58+46*sin(a))+.3,82*cos(a)-10*t,479-t*(80-19*abs(2*u-1))
        sheet(pocket,5,10,lambda i,j:'856244' if i==0 else '393949')
        cord(lambda t:tuple(Vector(pocket(.46+.28*sin(-.48+4.1*t),.5+.30*cos(-.48+4.1*t)))+Vector((0,5,0))),18,4,GOLD)
        section(side+' sleeve blossom')
        for z,x in ((518,162),(567,150),(635,130),(681,124)):
            bloom((s*x,-48,z),16,'e26e24',n=6)
            pipe([(s*(x+9),-40,z-44),(s*(x+13),-43,z-25),(s*x,-48,z-4)],2.3,GOLD)
    section('Left carved pouch')
    shape([(390,18,9,97,-62),(397,32,17,95,-64),(414,38,22,93,-65),(445,39,22,91,-63),
           (481,41,22,88,-63),(489,38,19,88,-61)],'6b3721',18,.7)
    band([(87,-85,487),(90,-89,459),(96,-89,441)],67,5,'855132')
    bloom((92,-94,452),19,GOLD,n=6)
    buckle((95,-91,429),18,15,2.1)
    section('Pouch fringe')
    for j in range(-2,3):
        pipe([(97+j,-85,417),(96+2*j,-83,394),(100+j*3,-80,365)], [3,2.2,.7],GOLD)
