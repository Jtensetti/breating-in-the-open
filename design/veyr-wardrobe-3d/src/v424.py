"""Canal network carried by the fitted linen and the trailing panels."""
from elf_town import *


def build():
    k=3
    head(k)
    body=jacket(k,WHITE)
    arms(k,'ecd4b0',BONE)
    trousers(k,'edcf9f',WHITE)
    band_neck(body,693,34)
    for s,side in SIDES:
        section(side+' sleeve stitch')
        pipe([(s*157,-56,472),(s*142,-47,517),(s*124,-27,579),
              (s*122,-27,614),(s*106,-36,675),(s*91,-31,708)],2.3,GOLD)
        section(side+' shoulder')
        cord(lambda t:on(body,s*(38+28*sin(t*pi)),569+t*163,6),18,2.2,BONE)
        section(side+' sash fold')
        for j in range(3):
            pipe([on(body,s*49*sin(a*.25),534+10*j+s*7*(a-2),9+4*j) for a in range(-4,5)],
                 [6,8,9,10,11,11,9,8,6],WHITE if j%2 else 'dfba8a',7)
        section(side+' robe')
        def robe(t,u):
            a=.57+(pi-.57)*u
            w=74+67*t**.68
            d=60+45*t**.75
            ripple=(5+16*t)*sin(20*a+t*3)
            z=570-t*(401+33*sin(a*7)+33*cos(a*3)+30*t)
            return s*(w+ripple)*sin(a),-(d+ripple)*cos(a),z
        sheet(robe,16,29,lambda i,j: 'f9e3be' if (j+i//4)%4 else 'dab388')
        for u in (0,1):cord(lambda t:robe(t,u),18,2.6,BONE)
        cord(lambda u:robe(1,u),34,2.2,GOLD)
    section('Canal trunk')
    def network(t,u):
        if t<0:return on(body,u*74,570-149*t,6,True)
        x,y,z=robe(t,1-.28*abs(u))
        return copysign(x,u),y+5,z
    cord(lambda t:network(2*t-1,.015*sin(13*t)),48,2.4,GOLD)
    for s,side in SIDES:
        section(side+' canal branches')
        for j in range(3):
            start=-.1-j*.21
            cord(lambda t:network(start-.32*t,s*(.71+.1*j)*(t+.06*sin(9*t))),15,1.75,GOLD)
            cord(lambda t:network(start-.22-.21*t,s*(.37+.24*t)),8,1.45,GOLD)
            start=.015+j*.135
            cord(lambda t:network(start+.34*t,s*(.72*t+.08*sin(7*t))),15,2.0,GOLD)
