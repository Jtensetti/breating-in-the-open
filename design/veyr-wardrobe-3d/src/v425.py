"""The Countess. Forward horn tips clear the ermine. The back gathers at her left."""
from horn_women import *


def build():
    portrait(3)
    body=trunk(3,INK)
    arms(3,INK,INK)
    legs(3)
    section('Tall black collar')
    shape([(688,64,43),(710,43,38),(729,34,32),(757,37,35),(763,39,36)],
          lambda i,j:'764630' if i==3 else INK,20,cap=False)
    section('Winter column')
    def column(t,a,extra=0):
        w=54+103*t**.73
        d=46+86*t**.72
        fold=(4+2*sin(3*a))*sin(16*a)*t**.8
        return (w+fold+extra)*sin(a),-(d+fold+extra)*cos(a),586-530*t+3*t*sin(8*a)
    sheet(lambda t,u:column(t,tau*u),11,38,lambda i,j:'302329' if j%3==1 else INK)
    cord(lambda u:column(1,u*tau),48,2.1,'855738')
    section('Diagonal back drape')
    def fold(t,u):
        # The folds radiate from a knot above her left hip.
        a=.49+4.42*u
        v=.05+.27*abs(u-.36)+t*(.55+.21*sin(u*pi)+.04*sin(3*u*pi))+.07*sin(3*u*pi+t*3)
        return column(v,a,12+t*(15+13*cos(t*10*pi+u*9)))
    sheet(fold,18,27,lambda i,j:'362429' if i%5==1 else '271c21')
    cord(lambda u:fold(1,u),42,2.6,GILT)
    cord(lambda t:fold(t,0),24,2.6,GILT)
    section('Pearl closures')
    for z in (728,671,616,558,495,423,349,282):
        pos=(0,-40,z) if z==728 else on(body,0,z,6) if z>=580 else column((586-z)/530,0,6)
        orb(pos,(17,7,9),MILK,10,5)
        for s in (1,-1):
            orb((s*15,pos[1],z),(5,5,6),b.brass,6,4)
    for s,side in SIDES:
        section(side+' ermine')
        def sleeve(t,u,puff=0):
            a=u*tau
            r=22+34*t**.45+14*sin(pi*t)-13*t**11+puff+3*sin(a*12+t*7)
            h=84+94*t**.76
            return s*h+r*sin(a),-8*t-(r+9)*cos(a),712-312*t-57*s*sin(a)*t**4+6*cos(a*7)
        sheet(sleeve,14,21,lambda i,j:'efd4b7' if (j*7+i)%9==0 else 'f9e7d2')
        for j in range(5):
            for r in range(3):
                u=(j+.37*(r%2))/5
                t=.2+.282*r+.048*sin(j*6.2+r*2)
                pipe([sleeve(t+x,u,5) for x in (-.039,0,.03,.095)],[.6,4.2,3,.4],INK,5)
        section(side+' ermine tips')
        for j in range(15):
            u=(j+.5)/15
            pipe([sleeve(t,u,3) for t in (.84,.92,1.045+.02*sin(j*5))],[6.5,9,.6],
                 'f8e6d3' if j%2 else 'efd4b6',5)
