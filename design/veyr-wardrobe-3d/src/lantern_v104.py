"""The Signal in the Fog. The storm shell is split and folds over the left shoulder."""
from shadow_lantern import *


def build():
    start('V104',ROSE)
    section('Cerise skirt')
    rows=[(442,91,70),(448,91,71),(468,90,70),(493,84,66),(536,70,56),(568,60,48)]
    shape(rows,lambda i,j:WINE if not i else PINK if j in (20,21,2) else ROSE,24)
    section('Wrap seam')
    for s in (-1,1):
        pipe([on(rows,s*32,z,1.7) for z in range(443,540,19)],1.4,WINE,4)
        pipe([on(rows,s*64-12*s*k,484+5*k,1.8) for k in range(8)],1.3,WINE,4)
    for s,side in SIDES:
        section(side+' storm sleeve')
        puff=[(523,20,24,124,-20),(540,21,25,123,-14),(548,34,32,120,-11),
              (582,40,39,119,-4),(608,33,35,111,-2),(650,36,43,105,1),
              (685,35,39,88,0),(711,29,24,76,0),(719,15,12,65,0)]
        shape([(z,r,d,s*x,y) for z,r,d,x,y in puff],
              lambda i,j:'887171' if (i+j)%3 else '655452',10,.88)
        section(side+' cuff')
        shape([(526,22,25,s*124,-18),(534,24,26,s*123,-17),
               (544,25,25,s*123,-15)],LINING,12)
        # Work from centre front round to the back. The two edges meet on
        # the upper back, with reinforced folds on both sides of the vent.
        def shell(t,u):
            a=u*pi
            drop=709-518*t+68*t*abs(sin(a))+9*t*cos(a)
            corner=abs(sin(a))
            w=98+75*t*t+30*t**4
            d=94+58*t
            x=s*(w*sin(a)+(.5-.5*cos(2*pi*t))*6*sin(5*a))
            y=-d*cos(a)+59*t*corner**2
            front=max(0,1-u*5)
            x+=s*front*(-28+108*t**.77)
            y-=front*8
            return x,y,drop
        section(side+' translucent shell')
        sheet(shell,9,12,lambda i,j:'6f6061' if j%3 else '93837d')
        section(side+' seam')
        for u in (0,.836):
            cord(lambda t:shell(t,u),10,2.4,LINING)
        cord(lambda u:shell(1,u),13,2.5,LINING)
        section(side+' shoulder')
        sheet(lambda t,u:(s*(53+79*t),-63+132*u,715-90*t+21*sin(pi*u)-29*abs(u-.5)),
              4,6,SMOKE)
    section('Cross wrap')
    sheet(lambda t,u:(43-83*t+(u-.5)*68,-97-10*sin(pi*t),706-150*t+(u-.5)*29),
          6,3,LINING)
    pipe([(71,-99,716),(34,-110,674),(-49,-104,589),(-81,-97,571)],2,SMOKE)
    silver=form.mat('Shell clasps',SILVER,.56,.4)
    for i,(x,y,z) in enumerate([(48,-103,701),(-41,-110,634),(-54,-104,566)]):
        section('Fastening '+str(i))
        buckle((x,y,z),25,13,2,0,silver)
    section('Storm hood')
    shape([(656,22,16,0,45),(678,54,31,0,51),(718,85,56,0,45),
           (751,77,40,0,44),(772,73,32,0,47)],lambda i,j:LINING if i==3 else SMOKE,16)
    section('Folding collar')
    for s,_ in SIDES:
        def collar(t,u):
            a=.11+u*3.04
            return s*((67+10*t)*sin(a)+(-14+16*t)*(1-u)**8),-(85+10*t)*cos(a),691+62*t-15*cos(a)
        sheet(collar,4,12,lambda i,j:LINING if not i else SMOKE)
        cord(lambda u:collar(1,u),15,3.8,LINING)
        cord(lambda t:collar(t,0),4,2.5,LINING)
        section('Folding collar')
