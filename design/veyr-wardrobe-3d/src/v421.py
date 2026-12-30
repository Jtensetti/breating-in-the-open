"""V421. Winter acquisitions. Five separate house seals, one trailing cloth."""
from form import *
import form,shadow_interim as nave
from fox_men import stripe,metres,ellipse,grid,patch,profile,SIDES
from v212 import branch

INK='322c42'
SKIN='42354b'
SMOKE='484658'
DUSK='343448'
GILT='b7894c'
SUN='e5bd78'
CLAY='c6aa92'
IVORY='dac6ad'
GREY='968378'
SOOT='26232a'


def buyer():
    nave.portrait(0)
    for name,(v,_,cols,_) in form._parts.items():
        v[:]=[(1.27*x/nave.b.unit,1.08*y/nave.b.unit,785+(z/nave.b.unit-765)*.93) for x,y,z in v]
        if name=='Nape':
            v[:]=[(x*1.28,y*1.38,z-16) for x,y,z in v]
        if name=='Porcelain':
            cols[:]=['f4dfbf']*len(cols)
    section('Gold repairs')
    seam=[(-40,-50,847),(-32,-58,840),(-15,-62,828),(0,-63,815),
          (14,-59,801),(16,-52,796)]
    stripe(seam,1.5,GILT)
    stripe([seam[2],(-3,-63,844),(8,-61,856),(14,-55,875),(24,-49,886)],1.35,GILT)
    section('Brocade')
    loft([(340,119,84),(403,125,93),(490,118,89),(542,115,91,0,-6),
          (586,116,94,0,-8),(635,123,88,0,-5),(683,129,78),
          (707,118,65),(732,64,46),(741,44,37)],DUSK,48,9,.022)
    section('Hood')
    # Hollow, turned back edge, tallest behind the skull.
    rings=[]
    for w,d,z,lift in [(85,76,687,14),(113,96,717,30),(109,96,751,48),
                       (102,91,760,50),(88,82,756,50),(72,69,730,42),(54,53,715,29)]:
        rings.append([(w*sin(a),14-d*cos(a),z-lift*cos(a)+6*sin(3*a)) for a in [tau*i/48 for i in range(48)]])
    grid(rings,lambda i,j: SMOKE if i<4 else GREY,cap=False)
    for row in [2,3,4]:stripe(rings[row],1.6,GILT,6,True)
    section('Collar')
    for s in (-1,1):
        for j in range(3):
            pts=[(s*x,y,z-j*10) for x,y,z in [(-85,36,766),(-95,-12,751),(-73,-72,720),
                (-34,-92,691),(12,-101,659),(65,-85,624),(108,-49,578)]]
            if s==-1:pts=[(x,y-9,z) for x,y,z in pts]
            stripe(pts,[18,22,23,21,17,14,7],SMOKE if j!=1 else DUSK,12)
            if j==0:stripe([(x,y-d,z+3) for (x,y,z),d in zip(pts,[16,20,23,21,17,14,7])],1.6,GILT)
    section('Cross wrap')
    for s in (1,-1):
        def hem(t,u):
            a=s*(-1.75+3.68*t)
            z=305+116*t+u*(240-110*t)+8*sin(7*t)
            return ((145-23*u+4*cos(11*t))*sin(a),-(111-18*u+s*5)*cos(a),z)
        patch([[hem(i/48,j/9) for i in range(49)] for j in range(10)],SMOKE if s>0 else DUSK)
        for u in [0,.03,.17]:stripe([hem(i/48,u) for i in range(49)],1.65,GILT)
        for k in range(8):
            branch(lambda x,y:hem((k+.5+.4*x)/8,.035+.13*y),.52,2)
    # A continuous rear flounce covers the gap between the crossed fronts.
    def back(t,u):
        a=1.17+3.99*t
        z=273+86*t+u*(271-86*t)+10*sin(7*t)
        return ((153-33*u)*sin(a),-(112-14*u)*cos(a),z)
    patch([[back(i/56,j/12) for i in range(57)] for j in range(13)],DUSK)
    for u in (0,.025,.19,.2):
        stripe([back(i/56,u) for i in range(57)],1.8,GILT)
    for k in range(11):
        branch(lambda x,y:back((k+.5+.45*x)/11,.031+.146*y),.65,3)
    section('Folded back')
    def fold(t,u):
        a=1.23+t*3.82
        return ((96+22*u)*sin(a),18-(76+12*u)*cos(a),
                590+129*u+88*abs(t-.54)+7*cos(8*t))
    patch([[fold(i/48,j/9) for i in range(49)] for j in range(10)],SMOKE)
    for u in (0,.06,.12,.87):
        stripe([fold(i/48,u) for i in range(49)],2,GILT if u!=.12 else GREY)
    for j in range(7):
        branch(lambda x,y:fold((j+.5+.42*x)/7,.16+.71*y),.91,4)
    section('Sash')
    for j in range(4):
        rows=[]
        for k,d in [(-12,0),(0,6),(12,1)]:
            rows.append([((122+d)*sin(a),-6-(98+d)*cos(a),526+14*j+9*sin(2*a+j)+k) for a in [tau*i/48 for i in range(48)]])
        grid(rows,GREY if j%2==0 else 'b39b87',cap=False)
    for i,x in enumerate([-83,-43,0,43,83]):
        section('House seal '+str(i+1))
        y=-154+23*(x/83)**2
        stripe([(x,y+51,537),(x,y+8,527),(x,y,520),(x,y,487)],2.9,GILT,8)
        stripe([(x+7*sin(a),y,491+8*cos(a)) for a in [j*tau/16 for j in range(16)]],2,SUN,6,True)
        box((x,y,462),(31,12,52),SOOT,5)
        box((x,y-6,462),(26,4,44),'65533f',2)
        box((x,y-8,462),(23,3,41),SOOT,1)
        n=i+3
        stripe([(x+9*sin(a),y-10,462+16*cos(a)) for a in [j*tau/n for j in range(n)]],1.3,GILT,5,True)
        ball((x,y-10,462),(3,2,4),GILT,8,4)


def limbs(s,side):
    section(side+' gathers')
    loft([(39,26,32,s*63,0),(63,30,34,s*63,0),(79,45,47,s*65,1),
          (101,55,62,s*68,2),(144,65,75,s*70,4),(211,65,80,s*67,0),
          (314,60,78,s*62,0),(380,58,72,s*57,0),(430,55,67,s*52,0)],IVORY,48,9,.081,s)
    section(side+' shoe')
    loft([(0,33,60,s*63,-21),(7,35,62,s*63,-21),(18,34,61,s*63,-21),
          (29,30,48,s*63,-10),(40,28,34,s*63,0),(54,25,30,s*63,0)],SOOT,20)
    loft([(44,31,34,s*63,0),(57,33,35,s*63,0),(69,34,36,s*63,0)],CLAY,24,7,.053)
    section(side+' arm')
    loft([(425,18,22,s*166,-21),(468,21,25,s*171,-18),(516,31,32,s*172,-9),
          (549,31,34,s*168,-6),(575,30,33,s*161,-4),(652,41,43,s*126,0)],SKIN,20)
    section(side+' hand')
    loft([(373,17,16,s*169,-32),(389,21,21,s*169,-31),(413,20,23,s*167,-26),
          (437,17,19,s*166,-20)],SKIN,16)
    for k in range(4):
        x=s*(154+10*k)
        stripe([(x,-36,386),(x,-38,361),(x-s*4,-32,335+6*abs(1-k)*1.5),(x-s*6,-27,332+6*abs(1-k)*1.5)],
               [6,5.6,4.6,2],SKIN,8)
    stripe([(s*155,-39,403),(s*144,-49,383),(s*142,-48,360)],[10,8,4],SKIN,8)
    stripe([(s*(167+12*sin(a)),-54,400+11*cos(a)) for a in [j*.27 for j in range(18)]],
           [1+3*sin(j*pi/17) for j in range(18)],IVORY,6)
    section(side+' sleeve')
    loft([(593,46,49,s*151,0),(627,45,54,s*138,0),(677,49,59,s*118,0),
          (710,40,47,s*109,0),(724,15,32,s*97,0)],SMOKE,32,8,.045)
    for z in [593,599,624]:
        stripe([(s*(152-(z-593)*.4)+47*sin(a),-55*cos(a),z) for a in [j*tau/32 for j in range(32)]],2,GILT,6,True)


def train():
    section('West fall')
    def at(t,u):
        a=t*3.42-1.24
        x=-205+88*u**4
        d=78+14*sin(2*pi*u)
        return (x-(40+30*u)*cos(a)+4*cos(6*a),d*sin(a)-6,8+675*u+42*t+24*sin(pi*t)-6*cos(4*a))
    patch([[at(i/48,j/32) for i in range(49)] for j in range(33)],SMOKE)
    for t in (0,.025,.13,.86,.98,1):
        stripe([at(t,i/48) for i in range(49)],1.8,GILT)
    for u in (.002,.02,.14,.56,.58,.96):
        stripe([at(j/48,u) for j in range(49)],1.8,GILT)
    for i in range(9):
        for t in (.075,.92):
            branch(lambda x,y:at(t+.049*x,(i+y)/9),.77,3)
    for j in range(6):
        branch(lambda x,y:at((j+.5+.44*x)/6,.024+.112*y),.91,4)


def build():
    buyer()
    for s,side in SIDES:limbs(s,side)
    for s,side in SIDES:
        for label in (' hand',' arm'):
            v=form._parts[side+label][0]
            v[:]=[(x+s*6*q,y-30*q,z) for x,y,z in v for q in [min(1,max(0,(538-z)/103))]]
    train()
    metres(1.86)
