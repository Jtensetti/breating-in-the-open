"""Memorial guest. Formal robes in the ferryman's drawing coordinates."""
import form,m442
from m442 import *

def build():
    # Keep the anatomical studies only. Pull the forearms forwards to clear the
    # hidden lilies and elongate the face below the lens openings.
    m442.build()
    for name in list(form._parts):
        if name not in ('Nape and speckled head','Dark mask seat','Oval mask with two tactile crests',
                        'Inlaid lenses','Speckled torso') and not name.endswith((' bare arm',' crescent hand')):
            del form._parts[name]
            continue
        verts=form._parts[name][0]
        for i,p in enumerate(verts):
            x,y,z=Vector(p)/U
            t=926-z
            if name.endswith((' bare arm',' crescent hand')):
                x+=copysign(12*min(1,max(0,(t-180)/105))+7*exp(-((t-278)/43)**2),x)
                y-=57*min(1,max(0,(t-317)/130))
            if name in ('Dark mask seat','Oval mask with two tactile crests','Inlaid lenses'):
                x*=.937
                t+=max(0,t-89)*.22
            verts[i]=xyz((x,y,t))
    chalk=mat('Memorial ivory','ead4b5',.045,.72)
    ash=mat('Faint damask','c9ad91',.05,.73)
    pearl=mat('White thread','fff2d6',.18,.44)
    gold=mat('Champagne edging','d9b677',.5,.4)
    blue=mat('Dusk lining','303661',.12,.53)
    indigo='222546'
    silver=mat('Moon thread','dcd3c8',.36,.41)
    sable='231d27'
    section('Inner indigo')
    core=shape([(149,34,32),(171,91,54),(205,96,72),(252,80,66),(293,73,58),(357,79,63),
                (404,72,61),(490,74,63),(540,74,64)],indigo,42)
    for s,side in ((-1,'Right'),(1,'Left')):
        section(side+' mourning boot')
        X=s*47
        foot=shape([(428,41,58,s*39),(549,39,47,X),(632,31,38,X,-8),(659,29,34,X,-7),
                    (691,34,40,X),(749,31,36,X,5),(804,21,26,X,6),(848,19,23,X),
                    (875,21,30,X,-5),(898,26,54,X,-28),(916,27,64,X,-36),(926,27,65,X,-36)],sable,24,2)
        for t in (653,662,831,850,860,914):loop(foot,t,2.1,'55424a',1)
        section(side+' half stole')
        def stole(u,v):
            a=s*(u*1.76+.064*(1-v))
            h=520-112*u+68*sin(pi*u)+52*(s==1)
            t=329+h*v
            gap=(.10+.38*v)*v
            a+=s*gap
            wave=6*sin(12*a+v*3)+5*cos(8*a-v*4)
            r=77+76*v+11*min(1,v*6)+wave+4*sin(25*a+v*5)
            d=69+50*v+9*min(1,v*6)+wave
            return r*sin(a),-d*cos(a)+v*32,t
        grid(stole,50,39,chalk)
        for u in (0,.047,1):
            l([stole(u,i/45) for i in range(46)],1.9,pearl if u!=.047 else gold)
        l([stole(i/50,1) for i in range(51)],2.3,pearl)
        for j in range(19):
            v=.07+j*.048
            l([stole(.022+.016*sin(i*pi/4),v+i*.0057) for i in range(9)],.85,ash)
        section(side+' folded lapel')
        for k in range(3):
            def lapel(u,v):
                a=.18+k*.06+u*(pi-.18-k*.06)
                w=46+14*k+v*(26+11*k)
                x=s*(w*sin(a)+10*v*cos(a)**2*(1-u)**1.5+14*(1-u)**3)
                y=-(76+9*k+v*21)*cos(a)+3
                t=100+k*31+57*v+44*cos(a)+57*(1-u)**5*v+31*sin(pi*u)**2*v+115*u**4
                return x,y,t
            grid(lapel,40,9,chalk if k!=1 else ash)
            for v in (0,.94,1):
                l([lapel(i/40,v) for i in range(41)],2.6 if v!=.94 else 1,pearl if v!=.94 else gold)
            l([lapel(0,i/10) for i in range(11)],2,gold)
    section('Midnight cascade')
    for k in range(4):
        def tab(u,v):
            s=(-1)**k
            x=s*(u-.5)*(100-12*v)
            t=506-k*65+154*v+26*u
            return x,-96-5*k+18*(u-.5)**2+5*cos(4*pi*u+v)+max(0,392-t)*.48,t
        grid(tab,24,16,blue if k%2 else indigo)
        l([tab(i/24,1) for i in range(25)],2,gold)
        l([tab(1,i/16) for i in range(17)],1.4,gold)
    section('Black sash')
    band=shape([(276,79,69),(293,81,71),(340,82,74),(360,85,87)],sable,52)
    for j in range(8):
        l([band(a,285+10*j+9*sin(2*a+.94*j),3) for a in [tau*i/54 for i in range(54)]],
          4.9,'42343a' if j%2 else '2b222d',7,True)
    b((45,-74,341),(23,19,23),sable)
    l([(44,-81,336),(60,-102,364),(63,-109,455),(83,-99,589),(74,-104,638)],
      [9,14,16,12,2],sable,10,False,4)
    section('Train')
    def train(u,v):
        a=1.43+u*3.424
        w=5*sin(16*a+v)+v*10*sin(23*a+2*v)
        x=(77+90*v+16*v**6+w)*sin(a)
        y=-(62+71*v+w)*cos(a)+59*v**4
        t=326+v*(591+6*sin(12*a)+3*cos(4*a))
        return x,y,t
    grid(train,86,31,chalk)
    for j in range(3):
        def dart(u,v):
            a=1.75+u*2.96
            r=89+65*v+4*j+7*cos(12*a+j)
            return r*sin(a),-(83+91*v+7*j)*cos(a)+29*v,331+v*(476-115*j+59*sin(a+j*2))
        grid(dart,58,18,chalk if j!=1 else ash)
        l([dart(i/58,1) for i in range(59)],2.6,pearl)
    for s,side in ((-1,'Right'),(1,'Left')):
        section(side+' lily lining')
        def lining(u,v,d=0):
            w=17+97*sin(v*pi)**.82
            x=144+9*sin(pi*v)+u*w
            return s*x,53-73*u*u-47*sin(pi*v)*u+21*sin(v*4)+d,366+395*v+54*u
        grid(lining,34,40,blue)
        for u in (0,1):
            l([lining(u,i/42) for i in range(43)],3,gold)
        section(side+' lilies')
        def stitch(u,v):
            return lining(u,v,-2)
        l([stitch(.48+.15*sin(i*.225),.20+i/64) for i in range(42)],1.8,silver)
        for k in range(4):
            c=.48+(-1)**k*.09
            h=.28+k*.144
            for j in range(6):
                a=tau*j/6
                def petal(u,v):
                    w=.018*sin(v*pi)*(2*u-1)
                    t=.057*v
                    return lining(c+4*(t*sin(a)+w*cos(a)),h+t*cos(a)-w*sin(a),-3-3*sin(v*pi))
                grid(petal,4,8,silver if j%2 else pearl)
            b(lining(c,h,-6),5,gold)
        section(side+' layered sleeve')
        for k in range(3):
            def mantle(u,v):
                a=tau*u
                start=148+k*49
                w=24+v*(25+k*9)
                x=83+14*k+v*(38+14*k)+w*sin(a)
                y=5-(w+15)*cos(a)-19*v
                t=start+v*(111+55*k-60*cos(a)+32*sin(a*2+.71*k))
                return s*x,y,t
            grid(mantle,48,21,chalk if k!=1 else ash,True)
            for v in (.87,.95,1):
                l([mantle(i/48,v) for i in range(48)],1.9 if v!=1 else 3.1,pearl if v!=.95 else gold,6,True)
            l([mantle(i/48,.89+.04*sin(tau*i/4)) for i in range(48)],1.2,ash,5,True)
        section(side+' outer fall')
        def outer(u,v):
            p=Vector(lining(1,v))
            return (p.x+s*(30*sin(pi*u)+4*u-70*u*v),p.y+u*(163+90*v),p.z+(133+51*cos(4*u))*u+27*sin(5*pi*u)*v)
        grid(outer,32,31,chalk)
        for v in (0,1):
            l([outer(i/32,v) for i in range(33)],2.3,pearl)

