"""While the Herd Rests. Two knee covers and a split below three plaits."""
from horn_seeds import *


def headdress():
    section('Russet crescent')
    def at(t,u):
        a=(u-.5)*pi
        return (83+10*t)*sin(a),17+(56+5*t)*cos(a),796+17*cos(a)+t*(42+41*abs(sin(a))**4)
    sheet(at,6,18,'a4431a')
    pipe([at(1,i/18) for i in range(19)],4.4,'c75a1b')
    for s,side in SIDES:
        section('Russet crescent')
        p=V((s*85,18,811))
        pipe([p,(s*89,12,840),(s*85,24,862),(s*67,46,875),(s*47,58,877)],
             [9,16,14,9,1.4],RUST,7)
        for j in range(3):
            leaf((s*10,80,824),(s*(26+11*j),75-j*4,847-9*j),5,GOLD,(0,1,0))
        section(side+' fur seal')
        # A small annulus sewn into the brow band encloses the root.
        pipe([(s*24+11*cos(a),-37+10*sin(a),851+2*cos(3*a))
              for a in [tau*i/14 for i in range(14)]],5.6,INK,7,True)
        path=[(s*30,-36,848),(s*48,-32,839),(s*59,-25,831),
              (s*70,-4,817),(s*75,22,805),(s*60,45,803),(s*40,57,801)]
        pipe(path,[8,14,17,18,17,14,9],INK,7)
        section(side+' beads')
        for d in (0,1):
            line=[(s*(54+d*8),-25+5*d,z) for z in range(822,749-20*d,-13)]
            pipe(line,1.1,b.brass,4)
            for i,p in enumerate(line):
                orb(p,4.2,RED if i%3!=2 else b.brass,6,3)


def skirt(s,side):
    section(side+' knee panel')
    def at(t,u,lift=0):
        a=(.052+.48*t**.68)+(pi-.11-.52*t**.68)*u
        width=67+29*sin(1.7*pi*t)+72*t
        width=max(width,65+79*t)
        r=lift+5*t*sin(9*a+2*t)
        return s*(width+r)*sin(a),-(56+48*(1-(1-t)**5)+14*t+r)*cos(a),557-t*(433+15*cos(5*a))
    sheet(at,15,20,lambda i,j:GOLD if i==14 else BLUE)
    for u in (0,1):pipe([at(i/15,u) for i in range(16)],2.8,GILT,4)
    section(side+' panel shoots')
    for a in (.065,.91):
        def get(x,z):
            return at(.924-z/460,a+x/426,4)
        vine(get,25,176,GILT,GOLD)


def build():
    k=1
    portrait(k)
    headdress()
    rows=jacket(lambda i,j:RUST if i<4 and min(j,31-j)<3 else BLUE)
    section('Russet collar')
    shape([(709,44,40),(724,41,38),(741,38,34),(745,38,34)],
          lambda i,j:'843619' if i<2 else GILT,18)
    section('Five frogs')
    def point(z):
        return -31*sin((z-551)/155*pi)
    pipe([on(rows,point(z),z,2.4) for z in range(552,712,11)],2.1,GILT,5)
    for z in (554,587,623,664,699):
        x=point(z)
        pipe([on(rows,x+14*cos(a),z+5*sin(a),1.6) for a in [tau*i/9 for i in range(9)]],
             1.8,b.brass,4,True)
        orb(on(rows,x-12,z,3),4,b.brass,6,4)
    for s,side in SIDES:
        skirt(s,side)
        arm=sleeve(k,s,side,lambda i,j:LOAM if i<3 else BLUE,
                   [1.4,1.38,1.23,1.24,1.68,1.57,1.42,1.19,1.1,1.06,1.35,1.29,1.2,1.11,1,1])
        section(side+' summer wheat')
        for z,h in ((515,63),(602,73)):
            def get(x,u):
                w,d,c,_=b.sample(arm,z+u)
                return on(arm,c+s*(.41*w+x),z+u,2.7)
            vine(get,16,h,GILT,GOLD)
        for z in (470,488,505):
            w,d,c,y=b.sample(arm,z)
            pipe([(c+w*sin(a),y-(d+2)*cos(a),z) for a in [tau*i/12 for i in range(12)]],2,
                 b.brass,4,True)
        legs(k,s,side)
