"""Under a Black Sun. The Dry Nave traveller in a Stormkin riding coat."""
from form import *
import form,shadow_interim as nave
from fox_men import SIDES, grid, stripe, patch, ellipse, metres, sprig

VELVET='211c2b'
INK='15111e'
GRAIN='49374a'
GILT='d09a49'
GOLD='f8ca77'
RED='822023'
WINE='521920'
ONYX='241e31'
PEARL='fff0cc'


def figure():
    nave.portrait(0)
    nave.body(0)
    for name in list(form._parts):
        if name.endswith((' leg',' sleeve',' crescent')):
            del form._parts[name]
            continue
        v,_,c,_=form._parts[name]
        v[:]=[(x/nave.b.unit,y/nave.b.unit,z/nave.b.unit) for x,y,z in v]
        if name=='Porcelain':c[:]=['f3e4c9']*len(c)
        if name=='Dress body':c[:]=[VELVET]*len(c)
        if name=='Waist yoke':c[:]=[ONYX]*len(c)
    rows=[tuple(list(r)+[0]*(5-len(r))) for r in nave.TORSO]
    section('Boning')
    for s,side in SIDES:
        for i in [0,1,2,3,7,8,9,10]:
            a=s*(.11+.287*i)
            stripe([ellipse(rows,a,z,1.3) for z,*_ in rows[1:]],.82,GRAIN)
        stripe([ellipse(rows,s*.035,z,1.5) for z,*_ in rows[1:]],1.15,GILT)
    section('Folded stock')
    for i in range(5):
        stripe([(53*sin(a),3-53*cos(a),721+i*9+10*sin(a+i*.76)-9*cos(a)) for a in
                [j*tau/32 for j in range(32)]],10,VELVET if i%2 else INK,8,True)
    section('Velvet bow')
    for s,side in SIDES:
        def loop(t,a):
            return s*(5+70*t),-65-13*cos(a)*sin(pi*t)**.54-9*cos(t*pi),707+11*t+41*(.12+sin(pi*t*.78))*sin(a)
        grid([[loop(.04+.96*i/14,j*tau/22) for j in range(22)] for i in range(15)],VELVET)
        stripe([loop(1,j*tau/22) for j in range(22)],1.9,GILT,5,True)
        for a in (-.96,0,1):
            stripe([loop(.08+.92*i/8,a) for i in range(9)],1.9,GRAIN)
        def end(u,t):
            return s*(7+22*t+u*(8+13*t)),-75-12*sin(pi*t)+3*sin(6*u),709-t*(114+16*s)+u*10*t
        patch([[end(j/5-1,i/15) for j in range(11)] for i in range(16)],VELVET)
        stripe([end(1,i/12) for i in range(13)],1.5,GILT)
        sprig(lambda u,t:end(.64*u,.95-.47*t),GILT,.85,4)
    ball((0,-75,709),(17,18,24),GRAIN)
    ball((0,-91,709),(9,4,13),VELVET)


def shade():
    section('Great brim')
    def edge(a,r,h=0):
        x=r*sin(a)
        y=-.87*r*cos(a)
        return x,y,889+.227*x-.337*y+.00039*r*r+h
    rings=[(39,0),(66,4),(118,4),(158,3),(182,1),(190,-3),(189,-9),(165,-8),(117,-6),(65,-6),(39,-6)]
    mesh([edge(j*tau/96,r,h) for r,h in rings for j in range(96)],
         [tuple(reversed(f)) for f in form._skin(len(rings),96,loop=True)],INK,False)
    for r,h in [(186,-8),(189,-2),(132,-7)]:
        stripe([edge(j*tau/96,r,h) for j in range(96)],1.6,GILT,6,True)
    section('Lacquer crown')
    loft([(858,38,28,0,27),(880,46,37,0,29),(900,44,43,0,31),(912,26,34,0,3)],INK,32)
    section('Crown brocade')
    for j in range(24):
        a=tau*j/24
        for sign in (-1,1):
            stripe([edge(a+sign*.095*sin(pi*i/12),64+10*i,5.5-i*.43) for i in range(13)],1.35,GILT,5)
    section('Gold underbrim')
    for i in range(12):
        a=tau*i/12
        for s in (-1,1):
            sprig(lambda u,t:edge(a+s*(.021+.197*t),149+17*u+13*sin(3*t),-8.6),GILT,.82,4)
        for j in range(9):
            b=j*tau/9
            stripe([edge(a+.081*t*sin(b),149+13*t*cos(b),-8.5) for t in (0,.4,.7,1)],
                   [1.1,2.4,1.4,.22],GOLD,4)
    for s,side in SIDES:
        section(side+' pearl drops')
        for k in range(3):
            x=s*(54+6*k)
            y=-30+10*k
            top=edge(atan2(x,-y/.87),hypot(x,y/.87),-2)[2]
            low=783+6*k
            stripe([(x,y,top+7),(x,y,low)],.9,GILT)
            n=round((top-low)/7.6)
            for i in range(n):
                ball((x,y,top-(top-low)*i/n),3.7,PEARL,7,4)
            ball((x,y,low),(5.4,5.4,8),PEARL,9,6)


def cuffs(s,side):
    section(side+' puff')
    p=[(515,23,29,143,-17),(526,47,45,144,-13),(551,57,55,142,-9),
       (579,55,52,136,-4),(608,43,47,124,-1),(649,31,37,106,0),
       (687,26,33,96,0),(710,24,26,86,0),(719,12,17,75,0)]
    def at(a,i):
        z,w,d,x,y=p[i]
        r=1+.095*sin(a*12+i*.24)
        return s*(x+w*r*sin(a)),y-d*r*cos(a),z+sin(7*a)*4
    grid([[at(j*tau/48,i) for j in range(48)] for i in range(len(p))],VELVET)
    for j in range(12):
        stripe([at((j+.25)*tau/12-i*.02,i) for i in range(len(p))],.95,GRAIN)
    section(side+' gauntlet')
    rows=[(442,15,19,s*151,-36),(458,15,18,s*151,-34),(499,20,23,s*146,-22),(527,26,28,s*143,-16)]
    loft(rows,INK,20)
    for z in [445,518]:
        stripe([ellipse(rows,j*tau/22,z,1) for j in range(22)],1.7,GILT,5,True)
    sprig(lambda u,t:ellipse(rows,s*(.33+.67*u),449+68*t,1.1),GILT,1,6)


def boot(s,side):
    section(side+' trousers')
    loft([(348,33,38,s*45,0),(375,39,43,s*44,0),(410,42,47,s*44,0),
          (444,42,54,s*43,0),(482,37,51,s*42,0),(505,28,43,s*38,0)],ONYX,22)
    for j in range(12):
        a=j*2.4
        ball((s*(44+40*sin(a)),-46*cos(a),383+j*5),1.25,GRAIN,6,3)
    section(side+' scarlet boot')
    def at(a,z,w,d,x,y):
        q=y-d*cos(a)
        h=z+min(1,max(0,(q+57)/42))*max(0,27-z*.47) if z<58 else z
        return s*(x+w*sin(a)-.12*q),q,h
    p=[(0,22,57,57,-31),(6,25,60,57,-32),(12,25,61,57,-32),(22,24,56,57,-30),
       (31,23,49,57,-22),(43,22,35,57,-9),(64,19,24,57,0),(76,24,26,57,0),
       (90,21,24,57,0),(104,24,26,56,0),(150,27,30,55,0),(190,34,37,54,1),
       (220,33,38,53,0),(249,30,34,51,-4),(265,33,39,51,-6),(284,29,34,50,-7),
       (302,34,41,49,-6),(329,34,41,47,-2),(367,39,46,46,-1),(381,42,48,45,0)]
    grid([[at(j*tau/24,*r) for j in range(24)] for r in p],lambda i,j:WINE if i<2 or i==18 else RED)
    loft([(0,14,15,s*55,9),(6,15,16,s*55,9),(36,20,21,s*55,9)],WINE,16)
    for j in range(5):
        h=121+j*21
        stripe([at(a,h+5*sin(3*a+j),26+j*2.35,29+j*2.5,56-j*.84,0)
                for a in [-1.4,-1.2,-.8,-.4,0,.4,.8,1.2,1.4]],[.4,1.6,2.1,2.8,3,2.8,2.1,1.6,.4],RED)
    section(side+' boot buckle')
    stripe([(s*(57+25*sin(a)),-28*cos(a),74-6*cos(a)) for a in [j*tau/22 for j in range(22)]],5,WINE,6,True)
    stripe([(s*81,y,z) for y,z in [(-16,65),(-16,81),(6,81),(6,65)]],2,GOLD,6,True)
    stripe([(s*81,-16,73),(s*84,-1,73)],1.8,GOLD)


def coat():
    rows=[(45,170,146,0,17),(80,158,142,0,15),(195,130,124,0,6),(344,112,103,0,1),
          (444,103,89,0,0),(487,96,79,0,0),(527,78,67,0,0),(562,57,51,0,0)]
    def at(a,z,d=0):
        fold=(.9+3.8*(562-z)/517)*(sin(16*a+.005*z)+.46*cos(23*a))
        return ellipse(rows,a,z,fold+d)
    for s,side in SIDES:
        section(side+' vented skirt')
        def panel(t,u,d=0):
            z=45+517*t
            f=min(1,max(0,(531-z)/158))**.81
            front=-.11-.27*f+s*(.08+f*.42)
            rear=pi-max(0,(358-z)/313)**.85*.23
            return at(front*(1-u)+s*rear*u,z,d)
        patch([[panel(i/44,j/48) for j in range(49)] for i in range(45)],VELVET)
        for u in (0,1):
            stripe([panel(i/44,u) for i in range(45)],1.9,GILT)
        stripe([panel(0,j/48) for j in range(49)],2.9,GILT)
        for j in range(2,47,3):
            stripe([panel(i/44,j/48,1) for i in range(45)],.89,GRAIN)
        section(side+' golden thistles')
        for u,sign in [(.115,1),(.89,-1)]:
            for j in range(3):
                def spot(x,t):
                    return panel(.019+(.22+.092*j)*t,u+sign*(.09*t*(j-1)+.043*x),1.2)
                sprig(spot,GILT,1,7)
                for k in range(9):
                    a=tau*k/9
                    stripe([spot(r*sin(a)*.56,1+r*.052*cos(a)) for r in (0,.4,.7,1)],
                           [1,2.1,1.9,.26],GOLD,5)
        section(side+' hip tab')
        strap=[at(s*(1.46-.11*j),545-j*3,3) for j in range(7)]
        stripe(strap,10,INK,9)
        ball(strap[-1],8,GILT)
    section('Solar embroidery')
    def sun(x,z):
        return at(pi+x/108,401+z,2)
    for j in range(18):
        a=tau*j/18
        stripe([sun(r*sin(a+.11*sin(r*.13)),r*cos(a+.11*sin(r*.13))) for r in
                (14,19,24,30,34 if j%2 else 41)],[1,3.8,2.5,1.4,.4],GILT,6)
    for r in (5,10,14,18):
        stripe([sun(r*sin(a),r*cos(a)) for a in [tau*j/32 for j in range(32)]],2.6,GOLD,6,True)
    ball(sun(0,0),5,GILT)


def build():
    figure()
    shade()
    for s,side in SIDES:
        cuffs(s,side)
        boot(s,side)
    coat()
    metres(1.78)


def velvet(parts):
    """Keep the velvet upper brim matte under grazing studio lights."""
    obj=next(o for o in parts if o.name=='Great brim')
    mat=obj.data.materials[0].copy()
    mat.name='Black sun velvet'
    shader=mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Roughness'].default_value=.97
    shader.inputs['Specular IOR Level'].default_value=0.
    obj.data.materials[0]=mat
