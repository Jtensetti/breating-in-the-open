"""Fresh spoon cloths. One mesh per pointed strip, including its embroidery."""
from horn_women import *


def build():
    portrait(2)
    navy='25213b'
    silk='de9168'
    arms(2,'e6a233','b4502e')
    legs(2)
    body=trunk(2,navy)
    section('Brass hooks')
    for i in range(4):
        z=581+24*i
        cord(lambda t:on(body,-20+40*t,z,4),7,1.9,b.brass)
        for s in (-1,1):
            orb(on(body,s*18,z,4),(4,4,5),b.brass,6,3)
    for s,side in SIDES:
        section(side+' tulip')
        trim_flower((s*39,-62,597),s,'bd5c34')
        section(side+' lace cuff')
        def lace(t,u):
            a=u*tau
            return s*(122+6*t)+(28+t*10)*sin(a),-(30+t*7)*cos(a),582-t*(33+5*cos(9*a))
        sheet(lace,5,27,lambda i,j:'e7b791' if (j%3==0 and i==3) else MILK)
        section(side+' tie loop')
        pipe([(s*3,59,558),(s*18,78,543),(s*39,89,502),(s*49,83,507),
              (s*42,75,532),(s*9,67,558)],[9,9,10,9,8,7],silk,7)
        band([(s*10,66,558),(s*25,81,515),(s*23,105,463),(s*27,111,406),
              (s*40,117,344)],27,4,silk)
    section('Wash tie')
    shape([(543,71,55),(551,72,56),(559,67,53),(565,63,50)],
          lambda i,j:'ffc1a0' if i==1 else silk,24)
    orb((0,67,558),(13,14,16),silk,8,5)
    # A strip is a single cut of cloth. Motifs share its surface frame.
    for i in range(12):
        section(f'Spoon cloth {i+1:02d}')
        phi=(i+.5)*tau/12
        if phi>pi:phi-=tau
        length=321-121*abs(phi)/pi+12*sin(i*3)
        def strip(t,u,relief=0):
            a=phi+(u-.5)*.479
            x=70+71*sin(t*pi/2)**.78+relief
            d=60+51*sin(t*pi/2)**.72+relief
            return x*sin(a),-d*cos(a),558-length*t+37*abs(u-.5)*t**9+6*cos(6*t+phi)
        sheet(strip,11,6,lambda r,j:'e99f7c' if j in (0,5) else 'f4b994')
        def line(path,w,dye):
            pipe([strip(t,u,3.8) for t,u in path],w,dye,4)
        line([(.38,.5),(.51,.5),(.63,.5),(.7,.5)],2,'725a29')
        for side in (-1,1):
            for j in range(2):
                line([(.67-.1*j,.5),(.64-.1*j,.5+side*.19),(.615-.1*j,.5+side*.25)],
                     [2,3.4,.4],'817438')
            line([(.4,.5),(.36,.5+side*.19),(.325,.5+side*.24)],[4,5,.3],SCARLET)
        line([(.4,.5),(.342,.5),(.31,.5)],[3.6,4,.4],'cf6337')
        line([(.77,.15),(.85,.5),(.77,.85),(.73,.5),(.77,.15)],2.3,navy)
