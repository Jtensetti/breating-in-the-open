"""Dawn Soloist. Two pale cascades over tightly pleated olive silk."""
from wing_evening import *


def build():
    code='V319'
    skin='89452b'
    rows=halter(code,skin,'66281c',INDIGO,541,skin,'e7b08a',PALE)
    liner(INDIGO,391)
    curls(('7f3319','8d3c22','66281c'))
    for s,side in SIDES:
        section('Blossom crown')
        for j in range(4):
            a=s*(.39+.65*j)
            petals((55*sin(a),12-58*cos(a),877+5*cos(2*a)),14,ROSE if j%2 else MILK,j>1)
        section('Side laces')
        for n in (1,-1):
            stripe([ellipse(rows,s*(1.46+n*(-1)**j*.39),544+18*j,6)
                    for j in range(6)],2,GOLD,5)
        for j in range(6):
            ball(ellipse(rows,s*(1.46+(-1)**j*.39),544+18*j,6),4,brass(),5,3)
        section(side+' ribbons')
        for k in (-1,1):
            stripe([(s*(49+23*sin(a)),-24*cos(a),45+9*i)
                    for i,a in enumerate([k*(j-2.5)*.72 for j in range(6)])],
                   4,PALE,4)
    section('Green pleats')
    def pleat(a,t):
        w=76+39*t**.56+(8*cos(26*a)+3*cos(6*a))*t
        d=64+34*t**.61+(7*cos(26*a)+3*cos(6*a))*t
        return (w*sin(a),-d*cos(a),542-(164-4*cos(11*a))*t)
    grid([[pleat(tau*j/52,t) for j in range(52)]
          for t in (0,.19,.35,.54,.72,.90,.97,1)],
         lambda i,j:'797035' if i==5 else '3f4624' if j%4==1 else OLIVE,cap=False)
    for s,side in SIDES:
        section(side+' pale cascade')
        def fold(a,t):
            k=.77+a*1.52
            f=(9*cos(10*pi*a)+6*cos(14*pi*a)*sin(pi*t))*t
            w=76+69*t**.54+f
            d=64+67*t**.50+f
            return (s*w*sin(k),-d*cos(k),
                    545-(230+89*a+27*sin(4*pi*a)-34*cos(3*pi*a))*t)
        patch([[fold(j/24,t) for j in range(25)] for t in
               (0,.09,.19,.31,.44,.55,.68,.79,.90,.975,1)],
              lambda i,j:ROSE if i==9 or j in (0,23) else 'efbea0' if j%6==0 else PALE)
        foil([fold(j/24,1) for j in range(25)],2,ROSE)
        section(side+' floral point')
        def edge(v,t):
            ang=v*(.675-.62*t**3)
            return ((82+32*t**.36)*sin(ang),s*(66+48*t**.57)*cos(ang),
                    551-(169-29*abs(v))*t)
        patch([[edge(j/6,t) for j in range(-6,7)] for t in
               (0,.12,.29,.45,.60,.78,.9,1)],
              lambda i,j:ROSE if j in (0,11) else AZURE)
        anchor=V(edge(0,.27))
        anchor.y+=s*4
        petals(anchor,21,ROSE,s>0)
        foil([edge(0,t) for t in (.26,.47,.70,.9)],2,GOLD)
        for k in (-1,1):
            for t in (.48,.62):
                leaf(edge(0,t),(k*22,s*3,20),GOLD,1.2)
    section('Blue tie')
    ring_at(0,1,544,76,62,7,INDIGO)
    back_stem(GOLD)
    finish(code)
