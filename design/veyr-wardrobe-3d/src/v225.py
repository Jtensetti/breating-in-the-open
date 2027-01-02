"""Final race. Cut the seat away from the raised piping, keep the feather independent."""
from horn_women import *


def build():
    portrait(1)
    body=trunk(1,INK)
    arms(1,INK,GILT)
    legs(1)
    section('Race belt')
    shape([(491,82,63),(515,76,61),(520,74,60)],lambda i,j:'7a1b1a' if i==0 else SCARLET,24)
    for s,side in SIDES:
        section('Short jacket')
        cord(lambda t:on(body,s*(29+21*t),627+87*t,5),11,2.6,GILT)
        cord(lambda t:(s*(29+34*t),-67*sqrt(1-((29+34*t)/70)**2)-5,626-12*t),11,2.6,GILT)
        orb(on(body,s*32,632,8),(8,4,9),b.brass,8,5)
        for t in (1,-1):
            trim_flower((s*50,51 if t>0 else -63,640),s,SCARLET)
        section(side+' mounted scrolls')
        trim_flower((s*132,-40,487),-s,'a83221')
        trim_flower((s*102,-34,605),s,'ac2b1d')
        section(side+' saddle seam')
        pipe([(s*x,y,z) for x,y,z in [(0,72,457),(22,71,470),(40,69,473),(65,55,461),
             (81,33,433),(89,5,402),(91,-7,368),(88,-12,325),(82,-8,291),
             (80,-6,259),(80,0,232)]],3.2,'38251f')
        section(side+' hip tab')
        b.buckle((s*55,-46,495),20,22,2.6)
    section('Riding breeches yoke')
    shape([(433,77,52,0,3),(451,84,66,0,3),(472,84,66),(500,81,62),(515,71,58)],SCARLET,26)
    section('Tilted race brim')
    def tilted(t,u):
        a=u*tau
        x=(42+96*t)*sin(a)
        return x,3-(48+60*t)*cos(a),925+x*.12-25*t*cos(a)**2+5*t*sin(3*a)
    sheet(tilted,7,36,'dfa117')
    cord(lambda u:tilted(1,u),36,3,'fdda60')
    shape([(880,28,30),(917,35,38),(935,47,50),(947,40,40),(952,8,7)],'d39c20',18,
          warp=lambda i,a,x,y,z:(x,y,z+x*.14))
    section('Blue race plume')
    def spray(t,w):
        return 21+101*t+w*9*sin(t*pi),6+121*t,939+164*t-126*t*t+w*26*sin(t*pi)
    cord(lambda t:spray(t,0),15,2.4,'19204b')
    for j in range(17):
        for sign in (-1,1):
            t=.055*j
            pipe([spray(t,0),spray(t+.053,sign),spray(t+.11,sign*1.35)],
                 [3,4,.45],BLUE if j%2 else '315bb7',5)
