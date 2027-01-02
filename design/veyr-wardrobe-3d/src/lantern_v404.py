"""Owner of the Lock Stair. Three asymmetrical flounces pinned behind the hip."""
from shadow_lantern import *


def build():
    start('V404',WINE)
    gold=form.mat('Lock brass','dbab5b',.59,.34)
    section('Climbers')
    for i in range(7):
        orb(on(TORSO,0,571+23*i,1.7),(6,4,6),gold,7,4)
        if i:
            for s,_ in SIDES:
                x=s*13
                pipe([on(TORSO,x+4*s*sin(j*1.6),562+23*i+4*j,1) for j in range(5)],1.2,BRONZE,4)
    section('Wine collar')
    def edge(t,u):
        a=.03+6.22*u+.45*t*sin(tau*2*u)
        r=48+23*t+6*cos(10*t)
        return r*sin(a),-r*cos(a)+32*t,706+68*t-24*cos(a)+5*sin(5*a)
    sheet(edge,8,24,lambda i,j:WINE if i%2 else CRIMSON)
    cord(lambda u:edge(1,u),26,3,GOLD)
    for s,side in SIDES:
        section(side+' peplum')
        def tab(t,u):
            a=s*(pi*u+.06+.12*t*(1-u))
            hem=497-32*cos(a*3+1.93*s)
            return (65+40*t)*sin(a),-(56+27*t)*cos(a),572+(hem-572)*t
        sheet(tab,5,14,lambda i,j:WINE if (i+j)%3 else CRIMSON)
        cord(lambda u:tab(1,u),16,2.4,OCHRE)
        cord(lambda t:tab(t,0),6,1.9,OCHRE)
        for i in range(4):petal(tab(.83,.04+i*.034),11*s,14,3,GOLD)
    section('Gold waves')
    for i in range(8):
        z=107+43*i
        def crest(t):
            a=-1.1+t*2.35
            zz=z+21*sin(a+.45*i)
            w,d=sample([(90,18,20),(140,22,25),(200,25,30),(245,22,28),
                        (260,21,28),(274,22,28),(288,24,29),(302,25,31),(343,30,39),
                        (387,35,46),(419,37,48),(454,38,51)],zz)
            return (-44+(w+1)*sin(a),-(d+1.4)*cos(a)-5*exp(-((zz-270)/44)**2),zz)
        cord(crest,8,2.35,OCHRE)
        for j in range(6):
            p=crest(j/6)
            petal(p,7,19 if j%2 else 13,3.8,GOLD)
    for i,(h,low,spread) in enumerate([(551,392,124),(467,273,116),(374,143,109)]):
        section('Tier '+str(i+1))
        def tier(t,u):
            a=-1.28+u*2.61
            x0=6+14*i
            w=(94+t*(spread-94))*(1-.13*i)
            ripple=t*11*sin(13*a+t*1.6)
            depth=(52+28*i)+t*(119-43*i)
            x=x0+(w+ripple)*sin(a)+8*sin(t*pi)
            y=(depth+ripple)*cos(a)+7+28*i+16*t
            z=h+t*(low-h)+sin(a*3+i)*t*28+14*t*(1-cos(a))
            return x,y,z
        sheet(tier,8,24,lambda a,j:WINE if j%4 else CRIMSON)
        section('Piping '+str(i+1))
        cord(lambda u:tier(1,u),28,2.7,'bf4850')
        section('Pin '+str(i+1))
        bloom(tier(.07,.55),12,gold,True,6)
