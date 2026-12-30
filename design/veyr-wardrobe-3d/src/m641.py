"""641 · Channel pilot. Heron's neck, signalling wing and tide mantle.
Plate units and cambered vanes are shared with the Wind Reader.
"""
from v214 import pt,ball3,cord,sweep,binding,rows3,grid,surface,params,leaf,feather
from form import *

cream,pearl,grey,shade='efddbe','dccbb8','998f8b','776968'
blue,ink,lead,slate='37425a','171722','514c54','626575'
ivory,bronze,ochre='fff2d6','996132','d5a252'
teal,sea,weft='335254','466867','788c79'

def wader():
    nail=mat('Water polished claw','342927',.07,.27)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' long tarsus and scutes')
        x=s*49
        rows=[(20,14,16,x,1),(32,13,16,x,1),(53,9,10,x,3),(86,7,8,s*47,5),
              (129,8,10,s*46,7),(167,11,13,s*43,9),(189,16,15,s*42,9),(214,12,16,s*42,6)]
        rows3(rows,'785441',18)
        for i in range(19):
            z=31+i*8.6
            w,r,c,d=params(rows,z)
            binding((c,d,z),w-.9,r-1,1.52,'493331',16)
            ball3((c,d-r+1,z+3.9),(w*.76,2.4,4.1),'bd9772' if i%3 else 'ae855d',10,6)
        ball3((x,8,34),(14,18,11),'795640')
        section(side+' mud feet')
        for k,(dx,dy) in enumerate([(12,-82),(-36,-51),(42,-48),(-5,47)]):
            D=Vector((s*dx,dy,0))
            T=D.normalized()
            C=Vector((0,0,1))
            L=T.cross(C)
            def toe(t):
                return Vector((x,1,10+19*(1-t)**3+1.6*t))+D*t+L*(3*s*sin(pi*t))
            sweep([toe(i/6) for i in range(7)],[12,11,9,8,8.5,7,7],'997155',10)
            count=12 if k==0 else 8
            for i in range(1,count+1):
                t=i/count
                arc=[toe(t)+(11.2-4*t)*(L*cos(pi*j/7)+C*sin(pi*j/7)) for j in range(8)]
                cord(arc,1.32,'513932',5)
                cord([v+T*1.72 for v in arc[1:-1]],1.15,'c89b70',5)
            p=toe(1)
            sweep([p-3*T,p+5*T+C,p+11*T-C,p+16*T-C*5,p+18*T-C*11.4],[5,6.6,4.7,2.9,.45],nail,10)
        section(side+' salt darkened breeches')
        r=[(184,25,26,43,9),(190,26,27,43,9),(206,25,26,43,8),(213,30,30,42,6),
           (222,27,30,42,2),(238,33,38,41,-5),(251,33,39,41,-4),(278,33,40,41,0),
           (344,39,47,38,4),(403,37,48,36,7),(476,32,41,31,5)]
        rows3([(z,a,b,s*c,d) for z,a,b,c,d in r],'443837',32,7,.055)
        binding((43*s,9,188),25.5,26.5,1.5,'8b7055')
        binding((43*s,8,206),25,26,2.2,'302529')
        sweep([(s*68,8,204),(s*76,0,240),(s*75,0,281),(s*79,4,340)],1.2,'735847')

def heron():
    section('Curved neck and throat')
    neck=[(619,49,47,0,-13),(667,39,40,0,-8),(696,31,35,0,-8),
          (712,28,30,0,-5),(726,24,24,0,5),(741,24,24,0,20),
          (759,25,27,0,26),(779,30,34,0,23),(799,32,33,0,10),(815,19,25,0,6)]
    rows3(neck,pearl,36,9,.02)
    for i in range(28):
        a=i*tau/28
        for z in [707,739,770]:
            n=Vector((sin(a),-cos(a),0))
            feather(surface(neck,a,z+14,-3),surface(neck,a+.061*sin(i),z-29-6*sin(3*i),4),
                    6.7,[cream,pearl,'c4b2a1',ivory,pearl][i%5],n*5,n,None,.52)
    for i in range(-5,6):
        a=i*.19
        feather(surface(neck,a,723,-3),surface(neck,a*.8,630+7*abs(i),5),7.4,
                cream if i%2 else ivory,(sin(a)*6,-8,0),(sin(a),-cos(a),0),pearl)
    section('Malar tufts and crown')
    ball3((0,-4,804),(40,62,38),pearl,32,18)
    ball3((0,1,821),(39,53,25),ink,28,16)
    bill=mat('Amber bill','d78d32',.06,.36)
    tip=mat('Worn culmen','754221',.03,.37)
    eye=mat('Jet pupil','100f18',0,.17)
    for s in (-1,1):
        for j in range(10):
            a=j/9
            feather((s*(9+23*a),-47+a*32,794+14*a),(s*(26+20*a),15+24*a,754+33*a),
                    9.5,[ivory,cream,pearl][j%3],(s*7,0,-6),(s*.9,-.6,0),cream,.69)
        for j in range(4):
            feather((s*6,-60,800+j*2),(s*(44-2*j),30+j*10,818+j*6),
                    8.5,ink if j!=2 else '2b2c3b',(s*12,-2,4),(s,-.55,.2),lead,.62)
        # Oblique eyes remain readable in both the elevation and the profile.
        p=Vector((s*20,-47,809)); d=Vector((s*.67,-.74,0))
        ball3(p,(13,13,12),ink,20,12)
        ball3(p+6*d,(8.7,8.7,8.4),'f2a622',20,12)
        ball3(p+10*d,(5.6,5.6,6),eye,16,10)
        ball3(p+15*d+Vector((-1,0,3.3)),1.63,'fffaf0',10,6)
        for j in range(3):
            feather((s*4,-68,806+2*j),(s*(38-j*5),-11+j*11,838+j*4),6.6,
                    ivory if j==0 else 'aaa7a4',(s*4,-10,5),(s*.5,-1,.3),cream,.48)
    section('Two mandibles and nares')
    for s in [1,-1]:
        rows=[]
        for y,w,z,h in [(-38,20,794,14),(-56,15,790,13),(-72,12,786,10),
                        (-119,8,774,6),(-158,3.8,764,3.4),(-179,.36,758,.44)]:
            rows.append([(w*cos(pi*j/12),y,z+s*h*sin(pi*j/12)) for j in range(13)])
        grid(rows,lambda i,j:tip if i==4 else ('957059' if s>0 and 4<=j<=7 and i<=2 else (bill if s>0 else 'f2ae4c')))
        cord([(s*x,y,z) for x,y,z in [(17,-47,792),(15,-56,790),(12,-72,786),(8,-119,774),(3.8,-158,764),(.36,-179,758)]],[1.8,1.5,1.4,1,.6,.25],ink)
        ball3((s*10.8,-75,790),(1.6,10,1.6),'533326',12,6,(.24,0,0))
    section('Long wind crest')
    for s in [-1,1]:
        for i,(x,y,z,h) in enumerate([(67,151,767,45),(67,129,708,62),(51,105,666,57),(24,87,723,38),(53,95,838,17),(14,104,855,11)]):
            sweep([(s*(6+i*2),-48,822),(s*(18+i*2),-1,842-i*1.4),(s*(x*.82),y*.56,822+h*.21),
                   (s*(x+3),y, z+(827-z)*.53),(s*(x-3),y-6,z)],
                  [5,8-i*.52,6-i*.61,3.6-i*.4,.26],ink if i%3 else '303043',8,5)
    for i in range(-3,4):
        feather((i*3,-59,818),(i*10,31,848-abs(i)*2),9,blue if i%2 else slate,
                (i*3,-1,12),(0,-.2,1),grey,.47)

def flight():
    section('Seat with tail opening')
    rows3([(380,34,41,0,9),(404,54,51,0,4),(422,66,56,0,5),(451,66,60,0,4),(475,63,53,0,3)],'443837')
    section('Stepped pale tail')
    ball3((0,56,423),(28,19,21),grey,20,12)
    for k in range(3):
        for i in range(-4,5):
            a=i/4
            feather((i*4.2,57+k*3,434+3*k),(a*(58-8*k),129-15*a*a-12*k,203+63*a*a+k*63),
                    16-2*k,[grey,pearl,'c3b4a7',cream][(i+2*k)%4],(a*7,9,0),
                    (a*.42,1,0),cream,.48)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' elbow')
        rows3([(435,16,23,s*134,12),(483,31,37,s*115,4),(545,32,40,s*97,2),
             (605,28,34,s*82,0),(653,24,29,s*74,0),(673,15,20,s*69,2),(680,5,8,s*62,2)],shade,24)
        def vane(p,q,w,c,bend,n,shaft):
            def m(v):return (s*v[0],v[1],v[2])
            feather(m(p),m(q),w,c,m(bend),m(n),shaft,.53)
        section(side+' charcoal flight vanes')
        for i in range(11):
            a=i/10
            vane((122-16*a,36*a-2,464+30*a),(151-51*a,105*a+3,223-56*sin(pi*a)+114*a+20*(i%2)),
                 15,[lead,'443a39','393338'][i%3],(20-12*a,0,0),(1,a*.35,0),shade)
        for f in (-1,1):
            for i in range(6):
                a=i/5
                vane((88+a*52,23*f+7,548-81*a),(98+67*a,f*(38-20*a)+27,333-82*sin(pi*.8*a)+12*sin(i*5)),
                     16,[shade,lead,'413d43'][i%3],(11,f*12,0),(a*.38,f,0),grey)
                vane((90+a*30,f*26,554-51*a),(98+73*a,f*(41-16*a)+13,416-96*a),
                     16,lead if i%2 else shade,(14,f*13,0),(a*.49,f,0),grey)
            section(side+(' inner' if f<0 else ' outer')+' coverts')
            for k,(z,h,x,wid,pnt) in enumerate([(579,430,105,66,79),(617,487,91,64,69),(645,532,83,56,66),(669,579,73,48,42)]):
                for i in range(7):
                    a=i/6
                    vane((x-11+23*a, f*(30-9*a), z-19*a),
                         (x+wid*a,f*(45-21*a)+9,h-a*pnt-5*sin(9*a)),
                         14-k*.83,[pearl,grey,'b7aa9e',cream,'c1b09f'][(i+k+1)%5],
                         (7,f*14,0),(.38*a,f,0),cream)
        section(side+' leading edge')
        for i in range(8):
            a=i/7
            vane((81+41*a,0,659-124*a),(116+56*a,9+7*a,575-186*a),
                 17,grey if i%2 else 'bcb1ad',(9,0,0),(1,0,0),pearl)

def piping(fn,col,r=1.6,sparks=None,n=48):
    cord([fn(j/n) for j in range(n+1)],r,col,7)
    if sparks:
        for i in range(n//2):
            cord([fn((2*i+u)/n) for u in [.12,.8,1.3]],.91,sparks,5)

def outfit():
    section('Midnight cross wrap')
    torso=[(456,65,57,0,5),(500,56,47,0,3),(540,53,49,0,1),
           (567,57,57,0,-6),(591,67,72,0,-12),(614,67,69,0,-12),
           (641,64,57,0,-7),(663,67,43,0,0),(676,54,41,0,0),(686,37,35,0,1)]
    rows3(torso,'27263a',48)
    for i in range(2):
        section('Starboard lapel' if i else 'Port lapel')
        def crossover(t,b,h=0):
            a=(1 if i else -1)*(1.12-2.14*t-.24*b)
            z=541+t*156-11*i-7*b
            return surface(torso,a,z,4+4*i+h+2.2*sin(b*pi))
        grid([[crossover(j/44,b/8) for b in range(9)] for j in range(45)],blue if i else '30314a',False,False)
        piping(lambda t:crossover(t,0,.7),ink,2.4)
        piping(lambda t:crossover(t,.35,1.4),ochre,1.1,bronze,32)
        piping(lambda t:crossover(t,1,1.1),'202238',1.8)
        piping(lambda t:surface(torso,(1 if i else -1)*(pi-.99*t),592+94*t,4),blue,5)
    section('Wing bindings')
    for s in (-1,1):
        for r,c in [(4.8,bronze),(2.3,ochre)]:
            cord([(s*(66+r*.5+7*sin(tau*i/48)),42*sin(tau*i/48),614+57*cos(tau*i/48)) for i in range(48)],r,c,8,True)
    skirt=[(245,105,80,0,4),(331,102,79,0,4),(401,96,79,0,5),
           (463,83,72,0,6),(523,61,54,0,2)]
    def cloth(a,z,h=0):
        return surface(skirt,a,z,h+(525-z)*.013*(sin(a*16)+.27*sin(a*22)))
    # Neither the underlap nor the face panel closes across the tail root.
    for s in (-1,1):
        section(('Right' if s<0 else 'Left')+' split undercoat')
        def under(t,v):
            a=s*((-.32 if s<0 else -.05)+t*((pi+.32 if s<0 else pi+.05)-.83*(1-v)))
            hem=274+49*sin(t*pi)+19*sin(2*t*pi)+7*s+159*t**4
            return cloth(a,hem+(515-hem)*v,1.3*s)
        grid([[under(i/46,j/20) for i in range(47)] for j in range(21)],'26273d' if s<0 else '34334a',False,False)
        piping(lambda t:under(t,0),'1e1e2d',2.2)
        piping(lambda t:under(t,.036),blue,1.1,ochre)
        piping(lambda t:under(1,t),ink,2.5)
        section(('Right' if s<0 else 'Left')+' diagonal overskirt')
        def over(t,v):
            a=s*((-.23 if s>0 else .44)+t*(pi+(.23 if s>0 else -.44)))
            hem=306+168*t+9*sin(2*pi*t)+5*s*(1-t)
            return cloth(a,hem+(515-hem)*v,6+s*1.6)
        grid([[over(i/56,j/19) for i in range(57)] for j in range(20)],'31334c' if s>0 else '29293e',False,False)
        piping(lambda t:over(t,0),ink,2.4)
        piping(lambda t:over(t,.048),bronze,.93,ochre,58)
        piping(lambda t:over(0,t),ink,2)
        piping(lambda t:over(.022,t),bronze,.93,ochre,28)
    section('Sea green wound sash')
    rows3([(481,70,62,0,3),(497,70,61,0,3),(534,64,59,0,2),(550,64,60,0,0)],teal,48)
    for k in range(4):
        def sash(a,t):
            z=487+k*17+t*27+9*sin(a*(1+k%2)+k*1.8)
            return surface(torso,a,z,(520-z)*.029+13+sin(pi*t)*4.4+.8*k)
        grid([[sash(tau*j/72,i/8) for j in range(72)] for i in range(9)],sea if k%2 else teal,True,False)
        for h,c,r in [(.09,teal,1.6),(.27,ochre,.8),(.95,weft,1.35)]:
            cord([sash(tau*j/72,h) for j in range(72)],r,c,6,True)
    section('Knot and woven sash ends')
    for i in range(3):
        ball3((48-i*4,-60-i*4,515-i*3),(11,13,19),[teal,weft,sea][i],18,12,(0,.6-.7*i,.5))
    for k in range(2):
        def end(u,p):
            z=509-u*(192-k*53)+p*u*8
            a=.57+.13*u+.15*p-.235*k
            return cloth(a,z,13+5*k+2.6*cos(p*6)+2*(1-u))
        grid([[end(j/24,i/6-1) for i in range(13)] for j in range(25)],sea if k else teal,False,False)
        for i in [-1,1]:piping(lambda t:end(t,i),weft,1.1,ochre,22)
        for u in [.94,.968,1]:piping(lambda t:end(u,t*2-1),ochre,.75,None,12)
        for i in range(13):
            p=Vector(end(1,i/6-1))
            cord([p,p+Vector((1,0,-5-i%3))],[1.2,.53],ochre,5)


def mantle():
    section('Signal mantle on right wing')
    # Control rails run from the disc over the folded wing to the spine.
    upper=[(-38,-57,671),(-52,-42,677),(-66,-20,689),(-67,5,691),(-53,33,687),(-42,49,683),(-32,50,680)]
    lower=[(-38,-58,669),(-82,-57,616),(-139,-48,571),(-147,0,562),(-139,56,585),(-76,74,582),(-3,79,545)]
    def rail(r,t):
        i=min(5,max(0,int(t*6)))
        f=t*6-i
        a,b,c,d=[Vector(r[max(0,min(i+j,6))]) for j in [-1,0,1,2]]
        return .5*(2*b+(-a+c)*f+(2*a-5*b+4*c-d)*f*f+(-a+3*b-3*c+d)*f**3)
    def flap(t,u,h=0):
        n=Vector((-sin(t*pi),-cos(t*pi),0))
        return rail(upper,t).lerp(rail(lower,t),u)+n*(h+sin(u*pi)*(15*sin(pi*t)**.4+max(0,t-.65)*26))+Vector((0,0,3*sin(t*pi*10)*u))
    grid([[flap(i/56,j/24) for i in range(57)] for j in range(25)],'324557',False,False)
    piping(lambda t:flap(t,0),blue,4)
    piping(lambda t:flap(t,1),cream,2.1)
    piping(lambda t:flap(1,t),ochre,1.8)
    section('Two sprays of sea lavender')
    for start,stop in [(.045,.488),(.957,.535)]:
        def stem(t):
            return flap(start+(stop-start)*t,.775+.037*sin(t*pi*3),2)
        piping(stem,'f1cc89',1.45,None,24)
        for i in range(10):
            t=.052+i*.085
            a=start+(stop-start)*(t+.075)
            n=(-sin(pi*a),-cos(pi*a),.03)
            leaf(stem(t),flap(a,.84 if i%2 else .57,3.8),3.7,cream if i%3 else ochre,normal=n)
            if i%2:ball3(flap(a,.52,3.5),2.1,cream,8,6)
    piping(lambda t:flap(.965,t,2.3),cream,1.15)
    for i in range(7):
        a=.15+i*.095
        leaf(flap(.966,a,2.6),flap(.927,a-.09,2.8),3.2,cream,normal=(0,1,0))
    section('Compass clasp')
    gold=mat('Hammered compass brass','d49c49',.58,.29)
    ball3((-39,-58,671),(16,7,16),bronze,24,12)
    for r in (12.9,14.7):
        cord([(-39+r*sin(i*tau/32),-66,671+r*cos(i*tau/32)) for i in range(32)],1.2,gold,6,True)
    for j in range(10):
        a=tau*j/10
        leaf((-39,-68,671),(-39+12*cos(a),-67,671+12*sin(a)),2.3,gold,(0,-1,0))
    ball3((-39,-69,671),3.1,ochre)
    
def build():
    wader()
    heron()
    flight()
    outfit()
    mantle()
