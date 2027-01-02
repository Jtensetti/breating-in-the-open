"""523 · By the Foal Paddock. Soft disc fastenings and a split Tavara coat."""
from math import sin,cos,pi,tau
import form
from form import section,ball
from fox_men import stripe,grid,patch,ellipse,metres,SIDES
from elf_children import lower,upper

WOAD,INK,DENIM='374b78','1d2948','485d86'
GOLD,STRAW,HONEY='df9d42','ffce79','bb7224'
FELT,MADDER,BRICK='c3432a','812916','e35d30'
HIDE,CLAY,BARK='714123','b98449','482821'


def breeches():
    lower(123,'bd915f',HONEY)
    # Tuck the extra cloth under a low boot lip and rotate the fold at each calf.
    pants=form._parts['Joined seat and gathered legs'][0]
    def gather(x,y,z):
        s=1 if x>0 else -1
        k=max(0,1-abs(z-215)/99)
        return x+s*k*4,y*(1+.07*k),z-25*max(0,min(1,(280-z)/90))+k*(.16*y+s*.12*(abs(x)-55))
    pants[:]=[gather(*p) for p in pants]
    for s,side in SIDES:
        v,_,col,_=form._parts[side+' boot and bindings']
        v[:]=[(x,y,z-25*max(0,min(1,(z-71)/81))) for x,y,z in v]
        col[:]=[HIDE if c=='a03926' else c for c in col]
        section(side+' crossed laces')
        def foot(x,y,z):
            return s*(55+x-y*.12),y+x*.12,z
        points=[(-59,56),(-36,67),(-30,79),(-33,91),(-37,103),(-39,115)]
        for t in (1,-1):
            for i,(y,z) in enumerate(points):
                ball(foot(13*t,y+4,z),(3.8,3.8,3.8),BARK,8,5)
                ball(foot(13*t,y+1,z),(2.6,2.4,2.6),CLAY,8,5)
                if i:
                    b,h=points[i-1]
                    stripe([foot(13*t,y+1,z),foot(0,(b+y)*.5-4-t,(h+z)*.5),foot(-13*t,b+1,h)],1.9,CLAY,6)
            stripe([foot(0,-42,117),foot(t*15,-48,126),foot(t*23,-44,115),
                    foot(t*16,-47,113),foot(0,-42,117),foot(-t*18,-41,97)],2.3,CLAY)
        for j in range(4):
            stripe([foot(10+2*j,-103+2*j,29),foot(14+2*j,-99+2*j,30)],.8,'c28e5a')


def jacket(skin):
    rows=upper(113,skin,WOAD,INK)
    for name in ('Joined shoulders sleeves wrists and palms','Right fingers','Left fingers'):
        v=form._parts[name][0]
        def extend(x,y,z):
            k=max(0,min(1,(abs(x)-95)/10))*max(0,min(1,(660-z)/145))
            # Release the peplum into the two skirt panels. Keep the sleeve cap clear.
            if z in (469,478,509,540) and abs(x)<=110 and name.startswith('Joined'):
                factor={469:.83,478:.84,509:.93,540:1}[z]
                return x*factor,y*factor,z
            return x+(1 if x>0 else -1)*k*19,y,z
        v[:]=[extend(*p) for p in v]
    for s,side in SIDES:
        section(side+' flared sleeve')
        def bell(a,z,x,w,d,tilt):
            fold=1+.034*sin(6*a+.02*z)
            return s*(x+6+.96*w*fold*sin(a)),-max(0,565-z)*.13-d*fold*cos(a),z+tilt*sin(a)
        shape=[(553,141,29,30,6),(531,146,36,39,9),(505,151,43,45,11),
               (487,155,48,50,13),(475,157,51,53,14),(470,158,52,54,15),
               (466,158,53,55,15),(465,158,48,50,15),(476,156,45,47,14),
               (490,154,29,32,12)]
        grid([[bell(tau*j/24,*row) for j in range(24)] for row in shape],
             lambda i,j: INK if i>=6 else DENIM if i in (3,5) else WOAD,cap=False)
        for i in range(16):
            stripe([bell(tau*(i+k)/16,481,156,51,53,13) for k in (.12,.68)],1.35,GOLD)
    return rows


def skirts():
    for s,side in SIDES:
        section(side+' vent panel')
        def on(a,t,out=0):
            w=81+56*t+3*sin(pi*t)+out+1.6*t*sin(9*a)
            d=68+43*t+6*sin(pi*t)+out+1.6*t*sin(9*a)
            return s*w*sin(a),-d*cos(a),554-237*t+6*t*cos(a)+2*t*sin(6*a)
        def panel(u,t,out=0):
            front=-s*(.426-.157*t)+.039+.093*t**3
            rear=pi-.044-.14*t**1.9
            return on(front+u*(rear-front),t,out)
        patch([[panel(j/40,i/20) for j in range(41)] for i in range(21)],WOAD)
        for u in (0,1):
            stripe([panel(u,i/28,1) for i in range(29)],2.45,INK)
            for i in range(19):
                stripe([panel(.014+.972*u,(i+k)/19,2) for k in (.10,.75)],1.46,GOLD)
        stripe([panel(i/40,1) for i in range(41)],2.8,INK)
        for i in range(34):
            stripe([panel((i+k)/34,.968,2) for k in (.14,.79)],1.4,GOLD)
        section(side+' embroidered pony')
        # Trace the rearing animal along the curvature, foreshortening its tail.
        def line(points,width,c=GOLD):
            stripe([on(pi-.549-.010*x,.665-z/206,1.9) for x,z in points],width,c,6)
        line([(5,-3),(12,-9),(6,-15),(15,-25)],[5,4,2,1.9],HONEY)
        line([(-10,6),(-20,11),(-26,5),(-25,0)],[4,2.5,2,1.4],HONEY)
        line([(-26,23),(-18,29),(-13,24),(-9,9),(-6,4),(2,1),(14,-3),(19,-5)],
             [3.5,5,6.6,8.5,8,7.2,9,5.7])
        line([(-18,30),(-17,37)],[2.5,.4],STRAW)
        line([(-16,31),(-8,30),(0,21),(9,20)],[2.9,3.3,2,1],STRAW)
        line([(-10,25),(-3,18),(6,15)],[3.5,2.5,.5],HONEY)
        line([(-8,5),(-16,1),(-24,4),(-26,-5)],[4,3,2,1.7],STRAW)
        line([(15,-3),(16,-14),(12,-20),(19,-32)],[5.3,4,2,1.8],STRAW)
        line([(16,2),(27,1),(31,-9),(36,-19),(40,-15)],[2.7,4.2,4,2.8,.5])
        line([(-20,28),(-20,27)],[1.2,1.1],INK)


def fasten(rows):
    section('Standing cross collar')
    def edge(a,t,h=0):
        w=52-5*t+h
        return w*sin(a),-(w+1)*cos(a),704+48*t-14*max(0,cos(a))**4-15*t*max(0,-cos(a))**2
    grid([[edge(j*tau/32,t) for j in range(32)] for t in (0,.4,.6,.87,.94,1)],
         lambda i,j: DENIM if i==1 else INK if i==4 else WOAD,cap=False)
    stripe([edge(i*tau/36,1) for i in range(36)],2.4,'e4c698',6,True)
    for i in range(26):
        stripe([edge((i+k)*tau/26,.84,1) for k in (.07,.74)],1.42,GOLD)
    section('Cross placket')
    path=[(45,-25,740),(28,-48,728),(2,-53,712),(-19,-56,696),
          (-36,-61,683),(-34,-63,657),(-34,-68,606),(-34,-66,556),(-36,-75,520)]
    stripe(path,5,INK,7)
    stripe([(x,y-4,z) for x,y,z in path],1.9,GOLD)
    for (x,y,z),(u,v,w) in zip(path,path[1:]):
        n=max(1,int((z-w)/10))
        for i in range(n):
            stripe([(x+7+t*(u-x),y-6+t*(v-y),z+1+t*(w-z)) for t in ((i+.05)/n,(i+.71)/n)],1.15,GOLD)
    for i,(x,y,z) in enumerate([(-20,-65,668),(-18,-71,604),(-18,-72,538),(-18,-88,472)]):
        section(('First','Second','Third','Fourth')[i]+' felt disc')
        stripe([(x,y+11,z),(x,y-7,z)],5,MADDER,8)
        ball((x,y-6,z),(16,7,16),MADDER,16,8)
        ball((x,y-10,z),(14.6,7,14.6),FELT,16,8)
        form.ellipse((x,y-14,z),11,11,1.87,BRICK,18)
        for k in (-1,1):
            stripe([(x+4*k,y-17,z-4),(x-4*k,y-17,z+4)],1.3,HONEY)
    section('Centre back seam')
    stripe([ellipse(rows,pi,z,0) for z,*_ in rows if z>=540],1.45,INK)


def build():
    from crag_child import head
    skin=head(523)
    breeches()
    rows=jacket(skin)
    skirts()
    fasten(rows)
    metres(1.23)
