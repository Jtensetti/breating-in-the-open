"""The Garden's Uninvited Queen. A raised green hem over cream tiers."""
from horn_seeds import *


def hem(t,a,raise_by=0):
    lift=max(0,cos(a-.74))**3.25
    z=552-t*(512-363*lift-23*max(0,cos(a))**4)
    d=552-z
    r=raise_by+(.33+.67*t)*(7*sin(7*a-4*t)+8*sin(10*a+9*t)+4*sin(13*a))
    breadth=72+46*(1-(1-d/520)**7)+28*t**6
    depth=58+61*(1-(1-d/520)**9)+42*t**6
    return (breadth+r)*sin(a),-(depth+r)*cos(a)+23*t*t,z


def gown():
    section('Garden train')
    patch([[hem(i/16,tau*j/48) for j in range(48)] for i in range(17)],
          lambda i,j:'a29036' if i==15 else MOSS if j%4 else FERN,closed=True)
    section('Green swags')
    for j in range(3):
        def at(t,u):
            a=.68+u*4.89
            r=2+27*sin(.86*pi*t)
            q=(.07+.135*j+.2*t)*sin(pi*(u*.87+.065))+.04
            return hem(q,a,(r+5*j*t)*(1-.59*abs(sin(a))**4))
        sheet(at,5,21,lambda i,k:FERN if i==4 else MOSS)
    section('Cream scallops')
    dew=form.mat('Dew silver','d7edff',.84,.14)
    for i in range(3):
        def at(t,u):
            a=-.52+2.55*u
            v=V(hem(1,a))
            f=min(1,max(0,(v.z-43)/152))
            # All three rows turn under the green facing at the header.
            v.z+=f*(29-t*(63+27*i-18*cos(16*pi*u)))+12*(1-t)
            add=-10+(t**.5)*(25-6*i)
            v.x+=add*sin(a)
            v.y-=add*cos(a)
            return v
        sheet(at,3,32,lambda j,h:CREAM if j==2 or h%4==0 else LINEN)
        if i==1:
            section('Dew on raised edges')
            for j in (9,13,17,21):
                u=j/32
                p=at(1,u)
                a=-.52+2.55*u
                n=V((sin(a),-cos(a),0))
                d=V((cos(a),sin(a),0))*4
                h=V((0,0,7))
                plate([p+d,p+h,p-d,p-h],n,3,6,dew)
            section('Cream scallops')


def build():
    k=3
    portrait(k)
    rows=jacket(lambda i,j:SKIN[k] if i>=12 else FERN if i==10 else MOSS if i>7 else PINE)
    section('Gold bodice')
    for s,side in SIDES:
        def at(t,u):
            z=620+48*u+24*t
            x=s*(-12+22*t+49*u)
            return on(rows,x,z,-3+6*sin(pi*t))
        sheet(at,5,10,lambda i,j:FERN if i in (0,2,4) else MOSS)
        vine(lambda x,z:on(rows,s*(38+x+z*.09),548+z,3),20,63,GILT,GOLD)
        section('Gold bodice')
        pipe([on(rows,s*x,543+17*sin(pi*x/83),3) for x in range(0,74,7)],4,GOLD,6)
    gown()
    for s,side in SIDES:
        forearm=sleeve(k,s,side,SKIN[k])
        section(side+' arm threads')
        filaments(forearm,s,488,569)
        section(side+' leaf sleeve')
        for j in range(8):
            a=tau*j/8
            def point(t,u):
                a0=a+(u-.5)*(.82+.53*sin(pi*t)-.78*t**4)
                r=31+26*sin(2*t)+4*sin(pi*u)+4*sin(3*a)
                return (s*(99+19*t+r*sin(a0)),2-r*cos(a0),661-t*(87+16*sin(2*a+.5)))
            sheet(point,6,4,lambda i,j:FERN if j==1 else MOSS)
        pipe([(s*(99+36*sin(a)),2-34*cos(a),661+5*sin(5*a))
              for a in [tau*i/23 for i in range(23)]],2.7,GOLD,5,True)
        section(side+' wrist gold')
        pipe([(s*(159+19*sin(a)),-20-19*cos(a),478-8*cos(a)+6*sin(3*a))
               for a in [tau*i/18 for i in range(18)]],3,GOLD,5,True)
        section(side+' earrings')
        pipe([(s*43,-9,806),(s*45,-13,783)],2.3,GOLD)
        orb((s*45,-14,780),(6,4,8),PINE,6,4)
        leaf((s*46,-12,785),(s*47,-14,761),4,GOLD)
        legs(k,s,side)
