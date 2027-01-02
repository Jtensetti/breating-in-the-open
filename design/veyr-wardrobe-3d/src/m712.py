"""712. Short climbing jacket, Y harness and left coil belayed above the hip."""
from fox_men import *


def build():
    brass=mat('Weathered brass','bd905b',.62,.39)
    leather,canvas,trim='433129','ad5426','d58b47'
    portrait(49,54,93,737,notch=True)
    brush(82,193,52,5)
    breeches('393333',leather,71,1,151,OAK)
    body=tunic(canvas,'84401e',0,149)
    section('Rolled climbing collar')
    collar=[(680,73,71,0,-3),(713,68,60,0,0),(745,53,48,0,1),(761,56,48,0,5),(774,49,38,0,6)]
    for s,side in SIDES:
        cloth=[[ellipse(collar,s*(.009+i*(pi-.009)/21+(1-i/21)*.007*(z-680)),z) for i in range(22)]
               for z in [680,704,724,745,761,774]]
        patch(cloth,'8e431d')
        stripe([row[0] for row in cloth]+cloth[-1][1:],3,trim)
    section('Dust scarf')
    loft([(702,12,16,0,-46),(728,39,39,0,-9),(751,39,37,0,-4)],'836046',16)
    for k in range(3):
        stripe([(-31,-28,743-k*10),(0,-58,719-k*9),(31,-28,743-k*10)],4.7,'b6956d')
    section('Back brace and shoulder webbing')
    for s,side in SIDES:
        web=[(72,-30,612),(74,-43,637),(68,-53,667),(64,-51,705),(58,-38,728),
             (54,-14,740),(53,18,739),(42,42,726),(25,57,709),(9,65,688)]
        patch([[(s*(x+d),y,z) for d in (-8,0,8)] for x,y,z in web],leather)
        for d in (-8,8):
            stripe([(s*(x+d),y,z) for x,y,z in web],1.7,BARK)
        buckle((s*63,-55,702),10,8,brass)
    stripe([(0,62,545),(0,64,602),(0,65,652),(0,66,691)],9,leather,8)
    pip((0,67,688),(20,6,20),leather)
    for x,z in [(-9,693),(9,693),(0,678)]:
        pip((x,73,z),3,brass)
    section('Zipper and four inset pockets')
    stripe([ellipse(body,0,z,2) for z in (542,558,569,595,622,641,661,685,699)],3.3,BARK)
    pip((0,-75,680),(3.1,3.8,8),brass)
    for s,_ in SIDES:
        for path in [[ellipse(body,s*(.21+.095*j),674,2) for j in range(6)],
                     [ellipse(body,s*(.56+.04*j),571+j*12,2) for j in range(6)]]:
            stripe(path,3.9,'7c3919',4)
            stripe([(x,y-2,z+2) for x,y,z in path],1.4,trim)
            pip(path[-1],3.7,brass)
    for s,side in SIDES:
        section(side+' jacket point')
        cut=skirt(s,545,61,108,93,.59,.04,15)
        panel(cut,canvas,trim,16,5)
        pip(cut(.94,.7,2),5,brass)
        section(side+' canvas knee shield')
        def pad(u,v):
            a=s*(u*1.04+.04)
            z=277+v*(47-12*abs(u))+14*u
            return (s*59+56*sin(a),-5-62*cos(a),z)
        cloth=[[pad(i/4,j) for i in range(-4,5)] for j in (-1,-.5,0,.5,1)]
        patch(cloth,'66513a')
        for path in [cloth[0],cloth[-1],[r[0] for r in cloth],[r[-1] for r in cloth]]:
            stripe(path,2.4,HIDE)
        section(side+' gaiter lacing')
        for d in (-1,1):
            stripe([(s*71+32*sin(tau*i/10),-35*cos(tau*i/10),85+3*i)
                    for i in range(21)] if d==1 else
                   [(s*71-32*sin(tau*i/10),-35*cos(tau*i/10),85+3*i) for i in range(21)],3.1,HIDE,4)
            for k in range(3):
                y=-84+16*k
                stripe([(s*71-y*s*.16-d*19,y,30+5*k),(s*71-y*s*.16,y+5,37+6*k),
                        (s*71-y*s*.16+d*19,y+10,31+6*k)],2.3,HIDE,4)
    section('Belt and keeper')
    belt(532,87,77,leather,OAK,29)
    buckle((0,-80,532),16,12,brass)
    section('Left climbing coil')
    for k in range(4):
        stripe([(87+18*cos(tau*i/15)+k*3,-58+10*cos(tau*i/15)-5*k,
                 494+(37+k*2)*sin(tau*i/15)) for i in range(15)],4.6,'b17b42' if k%2 else 'd5a361',5,True)
    stripe([(79,-46,529),(78,-65,542),(84,-83,529),(95,-77,522)],7.3,OAK,7)
    metres(1.862)
