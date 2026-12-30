"""The bride's elder sister. Single right corsage and paired back ribbons."""
from bear_dress import *


def build():
    fur='985227'
    wine='62102a'
    head(2,(fur,'b86934','63351e','e6bc90'),912,2.11,53)
    lower(2,'814627','b27338','422921',83)
    body=torso(2,wine,GOLD,fur)
    skirt(2,'f0d7b4','caa378',GOLD,73,202,156,502,fur)
    section('Cream ruff')
    for i in range(22):
        a=tau*i/22
        orb((86*sin(a),-86*cos(a),724+7*sin(4*a)),(16,17,15+6*cos(i*3)),CREAM if i%2 else SILK,7,4)
    section('Right ear wreath')
    for i,(x,y,z,dye) in enumerate([(-38,-51,891,'2e497c'),(-68,-34,860,RUBY),(-62,-40,880,LEAF)]):
        orb((x,y,z),(19,14,16),dye,8,4)
        bloom((x,y-14,z),21,dye,n=8)
    section('Ribbon knot')
    orb((0,42,875),(16,19,14),RUBY)
    for s,side in SIDES:
        section(side+' wedding ribbon')
        def streamer(t,v):
            return (s*(6+30*t)+27*(v-.5),26+112*(1-exp(-5*t))+4*sin(t*9),885-287*t+14*t*abs(v-.5))
        sheet(streamer,14,4,lambda i,j:RUBY if j else 'c63b32')
        section(side+' gold stems')
        for x in (43,73):
            cord(lambda t:on(body,s*(x+6*sin(8*t)),515+148*t,6),10,1.6,GOLD)
            for i in range(5):
                petal(on(body,s*x,524+22*i,9),s*(12 if i%2 else -12),16,4,GOLD)
        bloom(on(body,s*54,618,13),22,'c33523')
        bloom((s*174,-63,570),20,RUBY)
    section('Wedding frogs')
    for z in (531,588,646):
        orb(on(body,0,z,9),(11,6,11),b.brass,8,4)
        cord(lambda t:on(body,-22+t*44,z,6),5,3,GOLD)
    cord(lambda t:on(body,0,492+216*t,5),14,2,GOLD)
    section('Bird apron')
    def apron(t,u):
        f=2*u-1
        return ((69+67*t)*f,-115-64*sin(t*pi*.5)+32*f*f,514-275*t+64*abs(f)*t**4+10*cos(f*3*pi)*t**6)
    sheet(apron,11,16,lambda i,j: RUBY if j in (0,15) or i==10 else CREAM if j not in (1,14) else 'c38a55')
    for u in (0,.25,.5,.75,1):
        x,y,z=apron(1,u)
        orb((x,y,z),(7,6,8),GOLD,6,4)
        pipe([(x,y,z),(x,y,z-11),(x,y,z-32)],[3,7,10],RUBY,6)
    section('Birds and posy')
    for s in (-1,1):
        x,y,z=apron(.61,.5+s*.22)
        p=(x,y-8,z)
        petal(p,26*s,17,13,'b23320')
        petal(p,39*s,-12,6,RUBY)
        orb((x-5*s,y-9,z+11),(7,4,7),RUBY,7,4)
        petal((x-8*s,y-10,z+10),-9*s,-1,3,GOLD)
    cord(lambda t:(0,-121-64*sin(t*pi*.5),502-232*t),12,2,LEAF)
    for j in range(6):
        x,y,z=apron(.2+.105*j,.5)
        for s in (-1,1):petal((x,y-8,z),21*s,13,5,LEAF)
    bloom((0,-147,456),14,RUBY)
