"""Painter. Raised thread on the velvet, flat dye changing the apron weave."""
from elf_town import *


def build():
    k=2
    head(k)
    body=jacket(k,WINE)
    arms(k,WINE,BONE)
    trousers(k,'95857c','49302a')
    section('Cloth belt')
    shape([(548,102,84),(559,105,86),(569,105,86),(579,100,86)],lambda i,j:GOLD if i!=1 else '795027',24)
    section('Ivory bib')
    for s,side in SIDES:
        cord(lambda t:on(body,s*(26+8*sin(t*pi)),580+163*t,5),16,2.4,GOLD)
    for z in range(606,749,32):orb(on(body,0,z,6),(4,5,4),b.brass,8,4)
    for s,side in SIDES:
        section(side+' peonies')
        stem(body,s,63,603,False,ROSE)
        stem(body,s,42,606,True,ROSE)
        section(side+' cuff bouquet')
        for x,y,z in [(155,-55,532),(149,-41,571),(134,-48,642),(120,-51,681)]:
            bloom((s*x,y,z),16,ROSE,n=7)
            petal((s*x,y,z-15),s*13,-17,6,GOLD)
            petal((s*x,y,z-15),-s*13,-17,6,GOLD)
        section(side+' waist cord')
        pipe([(0,-93,568),(s*18,-99,550),(s*24,-105,529),
              (s*19,-112,490),(s*22,-122,468)],[5,4,3.8,4,7],GOLD,6)
    section('Back emblem')
    bloom((0,98,673),26,ROSE,True,8)
    for back in (False,True):
        section('Rear petal apron' if back else 'Paint apron')
        def panel(t,u):
            a=(u-.5)*pi
            w=100+40*sin(t*pi*.56)
            d=86+33*sin(t*pi*.56)
            q=(1 if back else -1)
            return w*sin(a),q*(d+4*cos(11*a)*t)*cos(a),560-t*(211+48*exp(-abs(a*12)))
        def dye(i,j):
            # Corner colours remain on these vertices when the cloth bends.
            x=abs(2*j-31)
            if x in (15,17,19):return BLUE if (i+j)%3 else '8799a6'
            if x in (13,21) or i==19:return 'bd615c'
            if x<4 and i in (5,6,7,8,9,10,12,13,14):return ['bb564d',JADE,WINE][i%3]
            if x in (5,7,9) and i in (5,6,12,13) and x+2*(i%2)<10:return ROSE
            if (i+j)%13==0 and 11<i<18:return '9f7870'
            return 'eab499'
        sheet(panel,20,32,dye)
        for t in (0,1):cord(lambda u:panel(t,u),32,1.9,'a44d48')
