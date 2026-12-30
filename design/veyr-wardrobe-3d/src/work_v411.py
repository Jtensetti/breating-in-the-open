"""Owner of the Air Post. Chain swags and a left-side ceremonial wrap."""
from wing_men import *


def build():
    code='V411'
    skin='bd7952'
    metal=form.mat('Bright metal','e3bb75',.73,.34)
    rows,_=cut(code,skin,NAVY,lambda i,j,s:PEARL if i==18 else NAVY,'a99391',NAVY,FLINT,
               1.08,[1,1.18,1.02,1.1,.94,.91,.9,.93,.87,1,.92,.99,.89,.92,.86,.92,.88,.86,.84])
    section('Wave')
    for s,side in SIDES:
        for i in range(5):
            stripe([(s*17,-28+i*8,871),(s*42,-29+i*10,884),(s*50,4+i*8,870),
                    (s*21,46+i*3,816),(s*23,36+i*3,780)],[7,15,12,11,3],NAVY if i%2 else FLINT,7)
    section('Pale stock')
    loft([(718,43,41),(737,44,43),(752,39,39),(766,44,40)],NAVY,18)
    for k in range(15):
        a=tau*k/15
        leaf((40*sin(a),-39*cos(a),761),(14*sin(a),-8*cos(a),16+6*cos(5*a)),PEARL)
    section('Bars')
    for k in range(5):
        h=576+32*k
        path=[ellipse(rows,j*.19,h,6) for j in range(-2,3)]
        stripe(path,4,metal,6)
        for i in (0,2,4):ball(path[i],7,PEARL,6,3)
    for s,side in SIDES:
        section(side+' Chains')
        for k in range(3):
            pts=[]
            for j in range(13):
                t=j/12
                pts.append((s*(47+59*t),-49-25*sin(pi*t)-k*4,744-t*23-(k*13+28)*sin(pi*t)))
            stripe(pts,1.7,metal,5)
            for i in (3,6,9):ball(pts[i],3,metal,5,3)
        section(side+' Brocade')
        for k in range(4):
            leaf((s*(150-k*5),-44,475+16*k),(s*(9 if k%2 else -9),3,29),BRASS)
        heel(s,side,code,213,NAVY,BRASS)
    section('Court wrap')
    def edge(t,v):
        a=.37+tau*v
        h=416-212*max(0,sin(a))**4+34*cos(a)
        return ((93+39*t+5*cos(18*a))*sin(a),-(71+49*t)*cos(a),
                561-20*cos(a+.8)-t*(561-h)+7*sin(6*a)*t)
    patch([[edge(t,j/41) for j in range(42)] for t in (0,.12,.19,.33,.41,.69,.76,.9,1)],
          lambda i,j:('b3867f','ecd0ab','a47568','eeceb2','c99982','ecbf9a','ab7773',PLUM)[i])
    for t in (.19,.69,1):foil([edge(t,j/41) for j in range(42)],2,BRASS)
    section('Order')
    ball((64,-62,544),(28,15,31),PLUM,10,5)
    petals((64,-78,544),24,metal)
    finish(code)
