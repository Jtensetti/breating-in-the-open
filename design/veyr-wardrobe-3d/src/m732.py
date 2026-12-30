"""732. Kharoven potter. Separate apron leaves follow each thigh at the wheel."""
from fox_men import *


def build():
    pins=mat('Antique pins','d09944',.6,.42)
    jacket,thread,flax='352d2e','df9845','ebd0a6'
    portrait(53,56,94,736)
    brush(105,187,57,-6)
    breeches(flax,'713e24',69,0,72,'bb7c45')
    body=tunic(jacket,thread,2,154,True,flax)
    section('Standing piped collar')
    collar=[(721,49,44,0,-1),(743,49,43,0,0),(770,50,43,0,3)]
    for s,side in SIDES:
        cloth=[[ellipse(collar,s*(.42+.2268*j),z) for j in range(13)] for z in [721,743,770]]
        patch(cloth,jacket)
        stripe(cloth[-1],1.9,thread)
        stripe([ellipse(body,s*.263,z,2) for z,*_ in body if z>=558],2,thread)
        section(side+' gilt jacket vine')
        sprig(lambda v,t:ellipse(body,s*(.565-.17*t+.198*v),588+136*t,3),thread,1.08,7)
        for k in range(3):
            z=584+19*k
            for sign in (-1,1):
                stripe([ellipse(body,s*(1.16+.11*sign),z,2),
                        ellipse(body,s*(1.16-.11*sign),z+18,2)],1.8,HIDE,4)
        section(side+' vented jacket')
        cut=skirt(s,542,78,114,106,.57,.99,42,3)
        panel(cut,jacket,thread,12,5)
        section(side+' split apron')
        for back in (False,True):
            if back:
                section(side+' back apron')
            def weave(u,t):
                a=(.035*t if not back else .59*min(1,t*3)**.72)+u*(1.1 if not back else .74)
                a=pi-a if back else a
                fold=3*sin(13*u+2*t)
                return (s*(76+67*t**.68+fold)*sin(a),
                        -(66+49*t**.65+fold)*cos(a),534-(290-31*u)*t)
            colors=['d1944c','d1944c','a34d30','d1944c','694138','d1944c','994938',
                    'd1944c','715349','d1944c','c88546','b47641']
            cloth=[[weave(j/12,i/8) for j in range(13)] for i in range(9)]
            patch(cloth,lambda i,j:colors[j])
            stripe(cloth[-1],2.1,flax,4)
            stripe([r[0] for r in cloth],1.9,HONEY,4)
    section('Embroidered tree of Kharoven')
    sprig(lambda v,t:ellipse(body,pi+.72*v,570+163*t,3),thread,1.12,10)
    for s,side in SIDES:
        for i in range(4):
            h=599+30*i
            stripe([ellipse(body,pi+s*a,h+z,2.4) for a,z in
                    [(.33,0),(.46,4),(.62,4),(.79,0)]],[1,1.3,3,.3],thread,4)
        section(side+' rolled shirt cuff')
        loft([(528,23,25,s*140,-6),(533,25,26,s*139,-5),
              (548,25,27,s*136,-4),(553,22,25,s*135,-4)],flax,14,7,.065)
        section('Embroidered tree of Kharoven')
    section('Shirt buttons')
    for z in (594,641,685):
        pip(ellipse(body,0,z,2),3.7,pins)
    sash(1,548,'e7a12d','a35a19','f4c561',183)
    metres(1.857)
