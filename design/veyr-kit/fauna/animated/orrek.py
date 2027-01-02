"""Orrek, the Ever-Burning. Built from the L1–L4 boards and D-07."""
from math import pi, sin, cos
import numpy as np
from forms import loft, oval, blade, surface, unit
from skin import Rig, Pose, linear

r=Rig('Orrek')
rng=np.random.default_rng(17)
tau=2*pi
basalt='414154'
ash='535465'
slate='343041'
deep='211D2A'
rim='D9984F'
iron='84502E'
gold='E8AC5D'
copper='AE673D'
ember='FF8828'
r.material['Basalt']=(.94,0)

def rock(key,rows,color=basalt,n=12,blend=None,faults=(),erosion=.065):
    """Split hand-profiled volumes at selected strata. Leave a hot core between the cuts."""
    verts=[]
    tris=[]
    pigments=[]
    weights=[]
    edges=[]
    for row,(x,y,z,rx,rz) in enumerate(rows):
        shift=.08*sin(row*2)
        for j in range(n):
            angle=tau*j/n+shift
            f=rng.uniform(1-erosion,1+erosion)
            dy=rng.uniform(-.05,.05)*min(rx,rz) if row not in (0,len(rows)-1) else 0
            verts.append([x+rx*f*sin(angle),y+dy,z+rz*f*cos(angle)])
            pigments.append(linear(color)*rng.uniform(.68,1.21))
            if blend:weights.append(blend[1][row])
            if row:
                b=n*row+j
                c=n*row+(j+1)%n
                tris.extend([(b-n,c-n,b),(b,c-n,c)])
    end=(len(rows)-1)*n
    for j in range(1,n-1):tris.extend([(0,j+1,j),(end,end+j,end+j+1)])
    surface(r,key,verts,tris,pigments,'Basalt',False,(blend[0],weights) if blend else None)
    for j,lo,hi in faults:
        # Fracture strips run along the angular mesh edges, offset out of the faces.
        line=[]
        for i in range(lo,hi+1):
            v=np.array(verts[i*n+(j+(i%3==1))%n])
            vec=unit((v-np.array(rows[i][:3]))*np.array([1.,0,1.]))
            width=.009 if i in (lo,hi) else .022
            line.append((*tuple(v+vec*.007),width,width))
        loft(r,key,line,ember,6,'Coal',False)

def hoop(key,at,rx,ry,radius,clr,angle=0):
    p=[];t=[]
    for j in range(20):
        a=tau*j/20
        for k in range(6):
            b=tau*k/6
            dx=(rx+radius*cos(b))*cos(a)
            dz=radius*sin(b)
            p.append(np.array(at)+[dx*cos(angle)+dz*sin(angle),(ry+radius*cos(b))*sin(a),
                                    -dx*sin(angle)+dz*cos(angle)])
            i=j*6+k
            m=j*6+(k+1)%6
            t.extend([(i,(i+6)%120,m),(m,(i+6)%120,(m+6)%120)])
    surface(r,key,p,t,clr,'Alloy')

def cast(key,a,b,w,h,color,axis=(1,0,0),n=8):
    a,b=np.array(a),np.array(b)
    rows=[(*(a+(b-a)*t),w*f,h*f) for t,f in ((0,.84),(.1,1),(.9,1),(1,.84))]
    loft(r,key,rows,color,n,'Alloy',False,axis,pi/n)

r.joint('Root',(0,0,0))
r.joint('Spine',(0,2.4,-.14),'Root')
r.joint('Sternum',(0,3.54,.02),'Spine')
r.joint('Neck',(0,4.65,.18),'Sternum')
r.joint('Mask',(0,5.22,.47),'Neck')
r.joint('Jaw',(0,5.28,.6),'Mask')
rock('Spine',[(0,1.96,-.13,.53,.47),(0,2.26,-.12,.87,.61),(0,2.6,-.15,.88,.57),
              (0,2.91,-.16,.83,.54),(0,3.35,-.18,.87,.64),(0,3.7,-.15,1.07,.75),
              (0,4.1,-.12,1.25,.84)],basalt,15,('Sternum',[0,0,0,.09,.38,.7,1]))
rock('Sternum',[(0,3.25,-.16,.87,.65),(0,3.69,-.12,1.19,.79),(0,4.1,-.08,1.41,.84),
                 (0,4.59,-.13,1.62,.92),(0,4.9,-.15,1.36,.77),(0,5.18,-.21,.66,.49)],
     basalt,18,('Spine',[.46,.22,.04,0,0,0]),[(0,1,4),(12,2,5),(6,2,5)])
rock('Neck',[(0,4.48,-.17,.71,.58),(0,4.86,.11,.68,.6),(0,5.12,.29,.55,.49),
             (0,5.52,.47,.45,.36)],slate,12,('Sternum',[1,.62,.08,0]),[(0,1,3)])
# A deep jaw and receding eye sockets remain visible from the platforms below.
rock('Mask',[(0,5.02,.52,.33,.32),(0,5.27,.53,.51,.51),(0,5.53,.5,.56,.52),
             (0,5.76,.45,.51,.48),(0,5.946,.43,.38,.37),(0,6,.45,.19,.23)],ash,14,erosion=.04)
rock('Jaw',[(0,4.87,.83,.24,.25),(0,4.98,.8,.415,.42),(0,5.11,.81,.45,.44),
            (0,5.19,.81,.4,.36)],basalt,12,erosion=.035)
rock('Mask',[(0,5.12,.98,.37,.24),(0,5.23,.99,.405,.21),(0,5.265,.99,.35,.17)],deep)
rock('Mask',[(0,5.222,1,.36,.225),(0,5.29,1,.35,.23),(0,5.36,.97,.29,.19)],basalt)
rock('Mask',[(0,5.297,1.12,.14,.12),(0,5.39,1.12,.123,.16),(0,5.6,.956,.068,.12)],ash,8)
for i in range(-4,5):
    x=.068*i
    loft(r,'Mask',[(x,5.147+.04*x*x,1.223-1.14*x*x,.031,.024),
                   (x,5.224+.04*x*x,1.217-1.14*x*x,.036,.038)],'E2BC83',6,smooth=False)
for s,k in ((1,'L'),(-1,'R')):
    oval(r,'Mask',(s*.21,5.505,1.004),(.175,.087,.088),deep,8,smooth=False)
    oval(r,'Mask',(s*.172,5.499,1.075),(.098,.021,.033),ember,8,'Coal')
    rock('Mask',[(s*.185,5.49,1.027,.158,.095),(s*.246,5.605,.951,.268,.195),
                 (s*.22,5.732,.837,.172,.12)],ash,8)
    rock('Mask',[(s*.33,5.21,.845,.105,.14),(s*.367,5.4,.903,.147,.162),
                 (s*.41,5.547,.81,.111,.135)],basalt,8)
    oval(r,'Mask',(s*.094,5.322,1.229),(.045,.022,.03),deep,7)
    hoop('Mask',(s*.55,5.37,.54),.10,.128,.021,rim,s*.95)
    r.joint('Thigh'+k,(s*.59,2.52,-.12),'Root')
    r.joint('Shin'+k,(s*.86,1.24,.08),'Thigh'+k)
    r.joint('Foot'+k,(s*.96,.34,-.035),'Shin'+k)
    rock('Thigh'+k,[(s*.84,1.08,.1,.33,.33),(s*.82,1.35,.13,.43,.48),
                    (s*.747,1.91,-.09,.55,.56),(s*.58,2.39,-.11,.58,.56),(s*.55,2.63,-.14,.36,.42)],
         slate,11,('Spine',[0,0,.05,.32,.52]),[(1 if s==1 else 9,0,3)])
    rock('Shin'+k,[(s*.96,.25,-.02,.324,.32),(s*.95,.54,-.055,.33,.39),
                   (s*.89,.96,-.01,.44,.49),(s*.85,1.34,.12,.43,.44),(s*.845,1.57,.14,.22,.31)],
         basalt,10,faults=[(0,1,4)])
    rock('Foot'+k,[(s*.96,0,.16,.51,.69),(s*.96,.156,.17,.54,.737),
                   (s*.965,.33,.04,.48,.52),(s*.95,.51,-.09,.337,.366)],slate,12)
    for j in range(4):
        x=s*(.61+j*.217)
        rock('Foot'+k,[(x,.015,.71,.119,.23),(x,.136,.72,.126,.25),(x,.246,.61,.103,.188)],basalt,7)
    # Shoulder mass, counterweight forearms and four individually cut knuckles.
    shoulder='Shoulder'+k
    arm='Arm'+k
    wrist='Fist'+k
    r.joint(shoulder,(s*1.29,4.59,-.065),'Sternum')
    r.joint(arm,(s*2.045,3.39,-.035),shoulder)
    r.joint(wrist,(s*2.13,2.235,.515),arm)
    rock(shoulder,[(s*2.045,3.17,.0,.337,.38),(s*1.973,3.58,-.06,.5,.49),
                   (s*1.86,3.966,-.137,.61,.626),(s*1.76,4.378,-.11,.728,.756),
                   (s*1.557,4.832,-.093,.74,.744),(s*1.427,5.086,-.14,.439,.49),
                   (s*1.35,5.16,-.18,.227,.28)],basalt,13,('Sternum',[0,0,0,.07,.29,.45,.5]),
         [(0,1,5),(4 if s==1 else 9,2,6)])
    rock(arm,[(s*2.08,2.016,.604,.365,.36),(s*2.14,2.34,.48,.43,.46),
              (s*2.216,2.869,.207,.623,.648),(s*2.16,3.187,.066,.551,.574),
              (s*2.038,3.52,-.048,.384,.422)],ash,12,(shoulder,[0,0,.012,.16,.56]),[(0,1,4),(6,0,3)])
    rock(wrist,[(s*2.05,1.499,.713,.321,.344),(s*2.123,1.808,.75,.49,.462),
                (s*2.119,2.094,.63,.471,.437),(s*2.124,2.33,.478,.34,.34)],slate,11)
    for i in range(4):
        x=s*(1.79+i*.2)
        z=1.14-.03*(i-1)**2
        rock(wrist,[(x,1.445+.033*i,z-.24,.097,.132),(x,1.54+.044*i,z,.122,.167),
                    (x,1.838+.026*i,z,.107,.174),(x,1.98+.01*i,z-.154,.108,.096)],basalt,8)
    rock(wrist,[(s*1.689,1.626,.96,.157,.115),(s*1.668,1.946,1.015,.181,.22),
                (s*1.843,2.148,.774,.128,.137)],ash,9)
    rock('Sternum',[(s*.59,3.61,.417,.44,.33),(s*.658,4.026,.482,.724,.405),
                     (s*.701,4.58,.382,.779,.461),(s*.731,4.848,.222,.54,.336)],basalt,11,
         faults=[(0,0,3)])
    # Two independent lock plates, over-shoulder bails, suspended chain and a live strip.
    yoke='Yoke'+k
    chain='Chain'+k
    r.joint(yoke,(s*1.16,4.433,.87),'Sternum')
    r.joint(chain,(s*1.16,4.433,1.244),yoke)
    r.joint('Stripe'+k,(s*1.23,4.668,.893),shoulder)
    r.sockets['Lock'+k]=(yoke,r.bind[chain])
    r.sockets['Grip'+k]=(chain,np.array((s*1.16,3.08,1.333)))
    cast(yoke,(s*.02,4.13,.935),(s*1.185,4.438,.94),.17,.10,copper,(0,1,0))
    cast(yoke,(s*.02,4.13,1.033),(s*1.185,4.438,1.036),.052,.02,gold,(0,1,0))
    loft(r,yoke,[(s*1.16,4.437,.951,.179,.077),(s*1.24,4.951,.65,.19,.095),
         (s*1.27,5.189,.341,.203,.092),(s*1.28,5.25,-.22,.203,.099),
         (s*1.19,4.976,-.82,.198,.101),(s*1.16,4.46,-1.05,.183,.101)],copper,8,'Alloy',False,twist=pi/8)
    cast(yoke,(s*1.16,4.433,.571),(s*1.16,4.433,1.119),.394,.394,iron,n=16)
    hoop(yoke,(s*1.16,4.433,1.11),.349,.349,.052,rim)
    cast(yoke,(s*1.16,4.433,1.061),(s*1.16,4.433,1.276),.175,.175,gold,n=10)
    for i in range(8):
        a=tau*i/8
        oval(r,yoke,(s*1.16+.257*sin(a),4.433+.257*cos(a),1.138),(.033,.033,.031),rim,6,'Alloy')
    for i in range(8):
        hoop(chain,(s*1.16,4.286-.187*i,1.323),.082,.139,.032,iron if i%2 else rim,pi*.42*(i%2))
    loft(r,'Stripe'+k,[(s*1.431,4.558,.683,.032,.016),(s*1.618,4.69,.689,.059,.032),
                       (s*1.942,4.6,.66,.038,.019),(s*2.108,4.56,.612,.015,.012)],
         ember,6,'Coal',False,(0,1,0))
cast('Sternum',(0,4.128,.872),(0,4.128,1.114),.208,.208,rim,n=8)

def performance(u,action):
    p=Pose()
    t=tau*u
    v=sin(t)
    held=(1-cos(pi*min(1,u*4/3)))/2 if action=='Draw' else 0
    hot=sin(pi*u)**2 if action=='Pour' else 0
    if u>.75:held*=(1+cos(pi*(u-.75)*4))/2
    p.turn('Spine',-.074*held+.014*v,.115*hot)
    p.turn('Sternum',-.13*held+.014*v,.024*v,-.132*hot)
    p.turn('Neck',-.172*held+.021*sin(t+.4),.065*v)
    p.turn('Mask',-.18*held+.13*hot,.23*hot)
    p.turn('Jaw',.38*held+.17*hot+.022*(1+v))
    for k,s in [('L',1),('R',-1)]:
        side=hot if k=='L' else hot*.19
        p.turn('Shoulder'+k,-.19*held-.73*side,0,s*(.064+.025*v+.26*held+.36*side))
        p.turn('Arm'+k,-.38*held-.67*side-.053*sin(t+.46),s*.26*side)
        p.turn('Fist'+k,.185*side,s*.066*v)
        p.turn('Chain'+k,.114*sin(t-.35*s)+.315*held,s*.095*v,-s*(.53*held+.075*sin(t+.2*s))+.092*hot)
        p.shift('Stripe'+k,s*.194*side,.026*side,-.02*side)
        p.scale('Stripe'+k,1,1+1.6*side,1+.38*side)
    return p

if __name__=='__main__':
    r.clip('Idle',4.6,lambda u:performance(u,'Idle'))
    r.clip('Draw',4,lambda u:performance(u,'Draw'),gather_s=3)
    r.clip('Pour',2.6,lambda u:performance(u,'Pour'),tell_s=1.3)
    r.save()
