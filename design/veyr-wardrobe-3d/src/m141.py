"""141 · The Reed Cutter. A knotted blouse and independently tied wetland wraps."""
from court import *


def build():
    skin=portrait(1.59, True, beard=False)
    amber=mat('Saffron linen','d78020',0,.8)
    gold=mat('Sash selvage','ffbd45',.06,.61)
    wrap=mat('Unbleached canvas','ebd4ad',0,.9)
    slate=mat('Flax blouse','667786',0,.76)
    indigo=mat('Indigo cloth','2a325a',0,.79)
    binding=mat('Ivory cord','ffdf9e',.05,.5)
    bronze=mat('Hammered bronze','b07742',.68,.37)
    jade=mat('River glass','65a78f',.28,.19)
    sole='66422c'
    white=['ece1d3','cfb599','fff0d4']
    section('Elven crown')
    for s in (-1,1):
        for i in range(3):
            p=[(.007*s,-.073,1.8),(.061*s,-.05,1.81),(.10*s,.005,1.77),(.077*s,.115,1.743),(.008*s,.153,1.706)]
            curve([Vector(a)+Vector((0,.011*i,.014*i)) for a in p],[.009,.017,.016,.018,.012],white[i],9)
        for t in (0,1):
            curve([(.062*s,-.093,1.785),(.093*s,-.072,1.74),(.087*s,-.064,1.672),(.096*s,-.071,1.614),(.09*s,-.091,1.555),(.115*s,-.092,1.43-.063*t)],[.006,.009,.006,.008,.004,.0005],white[2-t],7,5)
        ball((s*.092,-.013,1.661),.008,bronze)
        ball((s*.092,-.013,1.645),(.006,.006,.013),jade,10,7)
    section('Falling white braids')
    for i in range(-4,5):
        h=.533+.081*cos(i*1.52)-.019*abs(i)
        for j in range(3):
            def braid(t):
                a=t*7.7*pi+tau*j/3
                r=.0095*(1-.49*t)
                return (i*(.010+.014*sin(t*2.7))+.012*sin(t*8+i*2)+r*sin(a),
                        .153+.011*cos(i*2)+.073*sin(t*pi)+r*.67*cos(a*2),1.742-h*t)
            tube([braid(k/52) for k in range(53)],[.0107*(1-(k/54)**4) for k in range(53)],white[(i+j)%3],6)
    section('Wading shoes')
    for s in (-1,1):
        x=s*.127
        loft([(z,r,d,x,y) for z,r,d,y in [(.001,.043,.115,-.066),(.01,.057,.136,-.07),(.021,.055,.137,-.07),(.042,.054,.13,-.062),(.062,.047,.085,-.031),(.077,.044,.057,-.005)]],slate,26)
        ring((x,-.07,.014),.056,.137,.005,sole)
        ring((x,-.005,.074),.044,.057,.004,bronze)
        for k in [-1,1]:
            curve([(x,-.195,.033),(x+k*.021,-.141,.053),(x+k*.033,-.079,.062),(x+k*.044,-.011,.078)],.0035,binding,6)
        section('Right leg' if s<0 else 'Left leg')
        loft([(z,w,d,s*cx,y) for z,w,d,cx,y in [(.05,.037,.048,.127,0),(.098,.033,.039,.127,0),(.141,.032,.039,.124,0),(.262,.048,.058,.116,.007),(.36,.061,.07,.111,.011),(.402,.056,.067,.11,0),(.493,.052,.054,.111,-.021),(.542,.056,.064,.11,-.023),(.605,.059,.074,.109,-.01),(.701,.077,.089,.10,.003),(.814,.084,.094,.084,.002),(.903,.077,.081,.073,.001),(.986,.065,.074,.066,.001)]],skin,26)
        ball((s*.111,-.073,.519),(.038,.02,.046),skin,14,9)
        for k in [-1,1]:
            tube([(x+.036*sin(tau*i/15),-.044*cos(tau*i/15),.067+.077*i/31+.013*k*cos(tau*i/15)) for i in range(32)],.0046,'a37851',7)
        section('Right cutting arm' if s<0 else 'Left arm')
        loft([(z,w,d,s*cx,y) for z,w,d,cx,y in [(.894,.024,.032,.255,-.051),(.971,.03,.038,.244,-.043),(1.102,.044,.05,.227,-.02),(1.163,.041,.045,.217,-.004),(1.192,.037,.04,.214,-.001),(1.272,.045,.051,.203,.001),(1.36,.05,.054,.19,.003),(1.446,.057,.059,.168,.002),(1.478,.041,.047,.153,0)]],skin,22)
        hand(s*.255,-.051,.91,s,skin)
        section('Short sleeves')
        loft([(z,w,d,s*cx,y) for z,w,d,cx,y in [(1.37,.056,.068,.19,0),(1.398,.064,.071,.191,0),(1.436,.065,.067,.182,0),(1.477,.051,.063,.151,0),(1.50,.033,.046,.11,0)]],slate,28,8,.042)
        for z in [1.37,1.38]:ring((.191*s,0,z),.059,.069,.0026,binding,28)
    section('Torso')
    loft([(.872,.137,.106,0,.006),(.939,.141,.105,0,.006),(1.012,.145,.105),(1.103,.106,.08),(1.157,.101,.084),(1.226,.114,.091),(1.277,.129,.101),(1.331,.141,.111),(1.42,.155,.095),(1.476,.127,.077),(1.52,.07,.075),(1.57,.056,.068)],skin,36)
    ball((0,-.083,1.119),(.005,.004,.009),'663627',12,6)
    section('Wrap blouse')
    for s in (-1,1):
        def front(u,v):
            x0=.001+.071*v**2
            x1=.114+.06*sin(v*pi*.77)
            x=x0+(x1-x0)*u
            y=(-.102+.051*v*v)-.080*sin(pi*v)**1.62*max(.001,sin(.41+u*2.94))**.81+.083*u**3
            return (s*x,y-.004*cos(6*pi*u+v*1.22),1.23+.28*v-.035*u*(1-v))
        grid(front,30,20,slate)
        for j in [0,.054]:
            tube([front(j,i/32) for i in range(33)],.0025,binding,6)
        for v in [0,.072]:tube([front(i/24,v) for i in range(25)],.0034,binding,6)
        curve([(0,-.13,1.298),(.057*s,-.155,1.281),(.112*s,-.089,1.246),(.128*s,-.01,1.215)],[.014,.016,.014,.014],slate,9)
        curve([(0,-.137,1.292),(.013*s,-.145,1.265),(.012*s,-.121,1.191)],[.012,.015,.001],slate,8)
    loft([(1.197,.122,.103),(1.27,.14,.12),(1.352,.158,.126),(1.424,.169,.108),(1.475,.147,.086),(1.501,.106,.075)],slate,40,9,.035,cap=False)
    ball((0,-.143,1.293),(.022,.02,.024),slate,18,10)
    section('Two river necklaces')
    for j in [0,1]:
        curve([(0,-.106,1.432+j*.034),(-.071,-.081,1.474+j*.027),(-.084,-.016,1.525),(0,.087,1.53),(.084,-.016,1.525),(.071,-.081,1.474+j*.027)],.004,bronze,7,5,True)
    ellipse((0,-.116,1.42),.023,.024,.0043,bronze,18)
    ball((0,-.119,1.421),(.019,.011,.021),jade)
    # Each free edge starts at the same hip and drops at a different angle.
    def skirt(u,v):
        a0=-.52+.78*(1-v)**.9
        a1=tau-.52-.67*(1-v)**.82
        a=a0+(a1-a0)*u
        q=1+(.064-.051*v)*sin(13*a+.77*v)+.021*cos(a*8+3*v)
        x=(.242-.074*v+.018*sin(v*pi))*q*sin(a)
        y=.006-(.198-.069*v)*q*cos(a)
        h=.225+.087*abs(sin(a+.4))+.047*cos(a*2.7+.3)+.038*sin(a*4)
        return (x,y,h*(1-v)+1.042*v)
    section('Open wading wrap')
    grid(skirt,120,23,wrap)
    for u in [0,.013,.987,1]:
        tube([skirt(u,j/40) for j in range(41)],.0037,('b95833' if u in [.013,.987] else binding),6)
    tube([skirt(i/124,0) for i in range(125)],.0034,binding,6)
    for i in range(24):
        v=.05+.035*i
        tube([skirt(0,v),skirt(.013,v+.017),skirt(.025,v)],.0024,'b9522a',5)
    section('Inner river skirt')
    def inner(u,v):
        a=.09+.46*(1-v)+u*(tau-1.12-.91*(1-v))
        q=1+.088*sin(10*a+.32*v)
        return ((.21-.066*v)*q*sin(a),.012-(.176-.064*v)*q*cos(a),(.197+.086*abs(sin(a))+.019*cos(7*a))*(1-v)+1.01*v)
    grid(inner,80,14,'9d9c8b')
    section('Saffron waist wraps')
    loft([(.965,.193,.15),(1.016,.194,.151),(1.061,.182,.148),(1.1,.128,.095)],amber,46,9,.044)
    for k in range(4):
        def sash(u,v):
            a=u*tau
            q=.19-.005*k+.009*sin(pi*v)+.004*sin(8*a)
            return (q*sin(a),-q*.81*cos(a),.949+.032*k+.047*v+.045*sin(a)*(-1 if k%2 else 1))
        grid(sash,64,5,amber if k%2 else 'b06421',True)
        tube([sash(i/64,.91) for i in range(64)],.003,gold,6,True)
    ball((.104,-.134,1.015),(.046,.032,.043),amber,22,12)
    for i in range(-2,3):
        curve([(.074+.008*i,-.126,1.041),(.099+.009*i,-.154,1.023-.005*i),(.113+.009*i,-.143,.986)],[.003,.005,.002],gold,6)
    for k in range(2):
        def banner(u,v):
            t=v*(.43 if k==0 else .307)
            return (.103+.035*k+.088*(u-.5)+.058*t+.023*sin(t*9),-.138-.011*k-.021*sin(t*6)+.012*sin(u*5*pi+t*8),1.004-t-.033*u)
        grid(banner,25,15,amber if k==0 else gold)
        for u in [0,1]:tube([banner(u,j/26) for j in range(27)],.0032,binding,5)
        for j in range(14):
            p=Vector(banner(j/13,1))
            link(p,p+Vector((.003*sin(j),0,-.021-.012*cos(j))),.0027,.001,gold,6)
    section('Indigo mantle')
    # A saddle over one shoulder expands into an embroidered, sloping back edge.
    # Shape the mantle along curved seam guides running from chest to back.
    def shawl(u,v):
        path=[(.089,-.153,1.35,.251,-.079,1.302),(.086,-.121,1.461,.24,-.084,1.414),(.089,-.009,1.565,.268,.001,1.475),(.102,.139,1.511,.278,.078,1.325),(.06,.143,1.415,.284,.066,1.219),(.042,.169,1.298,.283,.054,1.121),(.044,.144,1.146,.254,.017,1.019),(.018,.178,.987,.223,.022,.899),(-.052,.20,.946,.188,.115,.717)]
        t=v*(len(path)-1);i=min(len(path)-2,int(t));k=t-i
        a,b,c,d,e,g=[n*(1-k)+m*k for n,m in zip(path[i],path[i+1])]
        q=.011*sin(u*17+2.6*v)
        return (a+(d-a)*u+q*u+.041*sin(pi*u)*v,b+(e-b)*u**2+q*(2*v-1)+.047*v*sin(pi*u),c+(g-c)*u+q*(1-v)-.031*sin(pi*u)*v)
    grid(shawl,40,36,indigo)
    for u in (0,1):tube([shawl(u,i/56) for i in range(57)],.004,binding,7)
    for v in (0,1):tube([shawl(i/40,v) for i in range(41)],.004,binding,7)
    for start in [.035,.275,.495,.705]:
        tendril(lambda dx,t:shawl(.84+dx*4,start+.21*t),7,binding,.0021,.026)
    tendril(lambda dx,t:shawl(t,.947+.75*dx),11,binding,.002,.025)

