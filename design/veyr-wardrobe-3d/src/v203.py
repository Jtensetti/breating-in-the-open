"""V203. Tavara scout. Fitted flight suit with asymmetric frog fastening."""
from form import *
import form, elf_women as e
from fox_men import SIDES, grid, stripe, patch, ellipse, metres, sprig
from fox_womenswear import blossom

INK, DARK, TEAL, MOSS='191823','302731','24494b','384321'
SUN, GOLD, EDGE, RED='e49b19','ebb556','a7551c','84241f'
SKIN='be7348'


def portrait():
    e.face(2)
    for name in ['Left long ear','Right long ear','Cheek paint','Crown']:
        del form._parts[name]
    for name,(vs,fs,c,_) in form._parts.items():
        vs[:]=[(x*.94,y*.98,z) for x,y,z in vs]
        c[:]=[SKIN if col==e.SKIN[2] else INK if col==e.HAIR[2] else col for col in c]
    for s,side in SIDES:
        section(side+' ear')
        ball((s*39,0,809),(7,8,14),SKIN)
        ball((s*43,-3,810),(4,5,9),'964332')
        ball((s*42,-5,798),3,GOLD)
        section('Swept side locks')
        curve([(s*25,-39,858),(s*36,-32,844),(s*41,-23,819),
               (s*42,-18,787),(s*35,-24,759)],[9,9,5,2,.2],INK,7)
    section('Black plait')
    ball((0,43,817),(37,29,39),INK)
    for k in range(3):
        pts=[]
        for i in range(92):
            t=i/91
            a=t*tau*7+k*tau/3
            pts.append(((12-6*t)*sin(a),51+38*sin(pi*t*.73)+6*sin(2*a),824-236*t))
        stripe(pts,[10-i*.054 for i in range(92)],DARK if k==1 else INK,7)
    ball((0,80,587),(12,11,7),GOLD)
    curve([(0,80,588),(0,78,574),(3,72,546)],[7,10,.5],INK,8)
    section('Wind cap')
    def cap(a,t):
        b=1.86-.75*cos(a)+.14*cos(4*a)-.48*max(0,-cos(a))**3
        return (47*sin(t*b)*sin(a),3-56*sin(t*b)*cos(a),827+67*cos(t*b))
    grid([[cap(j*tau/40,.02+.98*i/16) for j in range(40)] for i in range(17)],RED,cap=False)
    stripe([cap(j*tau/40,1) for j in range(40)],2.1,GOLD,6,True)
    for s,side in SIDES:
        section(side+' feelers')
        for d in (0,1):
            p=[(s*19,-43,852),(s*36,-65,883),(s*68,-85,887-d*12),
               (s*(84-6*d),-98,874-d*28),(s*(91-7*d),-102,859-d*57)]
            curve(p,[1.6,1.3,1,.95,.45],'773f26',6)
            ball(p[-1],1.7,'dd6930')
        section(side+' cap streamer')
        pts=[(s*26,23,863),(s*29,68,864+12*s),(s*44,104,850+15*s),
             (s*71,136,854+19*s),(s*87,172,848+22*s),(s*99,190,855+24*s)]
        stripe(pts,[24,19,10,5,4,.45],RED,9)
        stripe([(x,y,z+q) for (x,y,z),q in zip(pts,[22,18,9,4,3,0])],1.2,'c64029',5)
        section('Crest')
        for j in range(4):
            stripe([(s*6,-42,855),(s*(8+5*j),-21,883),(s*(4+j*9),26+j*11,917-7*j)],
                   [3,7,.2],['755747','e2c29a'][j%2],6)
        sprig(lambda u,t:cap(s*(1.55+.24*u),.95-.22*t),GOLD,.77,3)


def riding_boots():
    e.feet(1,SUN,TEAL,EDGE)
    v=form._parts['Joined seat and folded trousers'][0]
    for i,(x,y,z) in enumerate(v):
        # Broader riding thigh, tucked below the top of the boot.
        v[i]=(x*(1+.08*exp(-((z-355)/70)**2)),y*(1+.14*exp(-((z-359)/60)**2)),z)
    for s,side in SIDES:
        section(side+' stirrup braid')
        def shin(a,z,d=0):
            k=(z-82)/118
            w=26+12*k
            y=7*k-(w+4+d)*cos(a)
            return s*(56+(w+d)*sin(a)-y*.15),y,z
        sprig(lambda u,t:shin(.18*sin(5*t)+.43*u,85+t*80,1),GOLD,1,6)
        blossom(shin(0,164,1),'db6020',GOLD,10)
        stripe([shin(a*tau/24,194,1) for a in range(24)],5,HIDE,8,True)
        stripe([shin(1.48+u,194+z,6) for u,z in [(-.22,-8),(.22,-8),(.22,8),(-.22,8)]],2,GOLD,6,True)
        for z in [245,276,310]:
            frog((s*(81+.08*(z-245)),-5,z),pi/2*s)


HIDE='714127'
def frog(p,a):
    x,y,z=p
    def at(u,v):return x+u*cos(a),y+u*sin(a),z+v
    for s in (-1,1):
        stripe([at(s*u,v) for u,v in [(0,0),(7,3),(12,2),(13,0),(10,-3),(0,0)]],2.2,MOSS,6)
    ball(p,4.7,MOSS,9,5)
    ball((x+4*sin(a),y-4*cos(a),z),2,GOLD,7,5)


def waistcoat():
    torso,_=e.blouse(2,SUN,[1,.93,.87,.82,.71,.76,.69,.78,.70,.78,.71,.78,.62,.56,.52,.49,.59,.65,.64])
    key='Shoulders and continuous sleeves'
    pts,faces,cols,_=form._parts[key]
    cols[:]=[SKIN if col in (e.MILK,e.SKIN[2]) else col for col in cols]
    for s,side in SIDES:
        hand=form._parts[side+' hand'][2]
        hand[:]=[SKIN]*len(hand)
    section('Cropped vest')
    def cut(u,v,offset=0):
        z=606+134*v+14*abs(cos(u*pi))
        a=.49+.13*sin(v*pi)+u*(tau-.98-.26*sin(v*pi))
        return ellipse(torso,a,z,7+offset)
    patch([[cut(j/56,i/20) for j in range(57)] for i in range(21)],TEAL)
    for v in (0,1):
        stripe([cut(j/56,v) for j in range(57)],2,GOLD,6)
    for u in (0,1):
        stripe([cut(u,i/20) for i in range(21)],2,GOLD,6)
        s=1-2*u
        section(('Left' if not u else 'Right')+' vest flower')
        sprig(lambda x,t:cut(u+s*(.055+.036*x),.05+.43*t,1),GOLD,1.1,5)
        blossom(cut(u+s*.055,.47,1),'ef783a',GOLD,11,s*.88)
        sprig(lambda x,t:cut(u+s*(.055+.032*x),.55+.29*t,1),GOLD,.85,3)
        section('Cropped vest')
    section('Sun collar')
    loft([(724,45,43),(740,34,32),(759,31,32),(768,32,33)],SUN,24)
    ring((0,0,766),33,34,1.9,EDGE)
    section('Crossed frog closures')
    bars=[(0,731),(-.12,709),(-.29,686),(-.4,663),(-.19,632),(.26,608),
          (-.12,584),(-.57,559),(-.85,535)]
    stripe([ellipse(torso,a,z,1.3) for a,z in bars],2.5,EDGE)
    for a,z in bars:
        frog(ellipse(torso,a,z,2),a)
    for s,side in SIDES:
        section(side+' half belts')
        for z in (551,582):
            stripe([ellipse(torso,s*(.88+.09*k),z,1) for k in range(18)],5,HIDE,7)
            stripe([ellipse(torso,s*(1.12+u),z+v,6) for u,v in [(-.16,-7),(.16,-7),(.16,7),(-.16,7)]],2,GOLD,5,True)
        section(side+' hip frogs')
        for z,w in [(512,78),(478,88),(444,96),(410,98)]:
            frog((s*w,-15,z),s*1.35)


def build():
    portrait()
    waistcoat()
    riding_boots()
    from orchard_flight import wings
    wings('V203',43,54,686,1)
    metres(1.76)
