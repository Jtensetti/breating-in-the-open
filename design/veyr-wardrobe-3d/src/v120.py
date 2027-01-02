"""Soot and Snow. Diagonal half zip over a closed inner cape."""
from horn_snow import *


def collar():
    section('Storm collar')
    # Stiff facets, orange lining, high sides and lower front.
    def at(j,k):
        a=tau*j/14
        point=max(cos(a),0)**10
        back=max(-cos(a),0)**8
        w,d,z=[(36,35,716),(89,73,691),(115,91,717),(111,93,761),
               (105,88,761),(92,77,743),(70,60,714),(40,37,706)][k]
        return w*sin(a),-d*cos(a),z-(47*point+57*back if k in (1,2) else 42*point if k in (3,4,5) else 0)
    skin([[at(j,i) for j in range(14)] for i in range(8)],
         lambda i,j:STONE if i<4 else 'da5612',False,False)
    pipe([at(j,3) for j in range(14)],2.8,SHELL,5,True)


def wing(s,side,n):
    section(side+' point '+str(n))
    span=(64,58,77)[n]
    start=(680,620,532)[n]
    length=(233,326,343)[n]
    def flap(t,u):
        # The pleat wraps behind the forearm. Orange lining rolls over the cut edge.
        a=pi*(.18+.63*u)
        root=48+10*n
        x=s*(root+sin(a)*(38+t*span)+22*t+8*t*sin(6*u))
        y=25+(u-.5)*(119-12*n)+48*t+5*n
        z=start-length*t*(1-.38*abs(2*u-1))
        if n>0:y+=8
        return x,y,z
    sheet(flap,7,10,lambda i,j:LAVA if j==0 else STONE if i==6 or j==9 else
          ('62534f' if n==0 else '766155' if n==2 else SMOKE))
    pipe([flap(1,i/10) for i in range(11)],3.3,'dd5b1d',5)
    pipe([flap(i/7,0) for i in range(8)],5.4,LAVA,5)


def build():
    k=0
    portrait(k)
    collar()
    section('Closed cape')
    rows=[(268,129,117),(315,134,115),(380,126,104),(417,119,99),(492,107,93),
          (540,96,83),(584,90,81),(628,92,84),(669,98,87),(705,105,66),
          (718,81,54),(731,27,29)]
    def at(a,z):
        w,d=b.sample(rows,z)
        h=max(0,(411-z)/143)**2
        return w*sin(a),-d*cos(a),z+h*(41*cos(2*a)+35*sin(a*3)-45*exp(-((sin(a)+.21)/.2)**2))
    skin([[at(j*tau/44,z) for j in range(44)] for z,_,_ in rows],
         lambda i,j:'574b48' if i>0 else '665854',cap=False)
    section('Diagonal facing')
    def edge(z):
        return 43-(705-z)*.23
    def facing(t,u):
        z=360+337*t
        x=edge(z)-u*(72-5*t)
        p=on(rows,x,z,3.8)
        return p
    sheet(facing,14,9,lambda i,j:STONE if i<5 or j==0 else 'a68e7d')
    section('Zip and pull')
    pipe([on(rows,edge(z),z,6) for z in range(348,708,12)],5,INK,7)
    steel=form.mat('Zip steel','c2a883',.64,.32)
    for z in range(351,699,9):
        a=on(rows,edge(z)-3,z,11)
        b0=on(rows,edge(z)+3,z,11)
        pipe([a,b0],1.6,steel,4)
    x,y,z=on(rows,edge(632),632,14)
    b.buckle((x,y,z),11,19,1.8,dye=steel)
    band([(x,y,625),(x+3,y-2,593)],10,4,LAVA)
    section('Square field pocket')
    def pocket(t,u):
        return on(rows,39+53*u,369+98*t+21*u,9+4*t)
    sheet(pocket,5,7,'5b4b42')
    sheet(lambda t,u:on(rows,37+57*u,443+24*t+21*u,17+2*t),2,7,STONE)
    band([on(rows,65,z,16) for z in (460,433,406)],8,4,LAVA)
    b.buckle(on(rows,65,412,20),15,18,3,.6,dye=steel)
    section('Back quilt')
    def back(x,z):
        return on(rows,x,z,2,True)
    for i in range(10):
        z=520+16*i
        path=[back(x,z+.33*x) for x in range(-65+4*i,84,16)]
        pipe(path,6.6,'4e4345',5)
    for z in (483,476):
        pipe([on(rows,x,z+1.12*(x+86),10,True) for x in range(-79,82,12)],5.7,STONE,5)
    for s,side in SIDES:
        arms(k,s,side,SMOKE,[1.06,1.08,1.10,1.11,1.10,1.1,1.12,1.15,1.15,1.2,1.3,1.3,1.25,1.17,1,1])
        section(side+' mantle sleeve')
        rings=[(502,43,59,157,-14),(514,45,59,156,-13),(546,48,53,149,-8),
               (583,43,54,141,-4),(630,41,46,124,1),(668,46,49,108,2),
               (692,41,44,96,1),(708,31,34,81,0),(716,18,26,65,0)]
        shape([(z,w,d,s*x,y) for z,w,d,x,y in rings],
              lambda i,j:STONE if i==0 else SMOKE if i<4 else
              ('a18871' if s<0 else '4c4240'),16,warp=lambda i,a,x,y,z:
              (x,y,z+47*max(cos(a),0)**2*max(0,(3-i)/3)),cap=False)
        section(side+' cuff lining')
        shape([(501,38,53,s*157,-14),(521,39,50,s*155,-11),(562,37,42,s*145,-6)],
              LAVA,16,warp=lambda i,a,x,y,z:(x,y,z+45*max(cos(a),0)**2*(1-.37*i)),cap=False)
        for j in range(3):wing(s,side,j)
        leg,shoe=legs(k,s,side,'372e30','e3ccb3')
        section(side+' zip seam')
        pipe([on(leg,p[3],p[0],1.7) for p in leg[2:14]],1.7,STONE,5)
        section(side+' buckle')
        shape([(86,29,33,s*69,1),(108,31,38,s*69,1)],'d3b797',14,.82,cap=False)
        b.buckle((s*85,-33,99),19,15,2.4,s*.51,dye=steel)
        for i in range(3):
            y=-63+12*i
            band([(s*55,y,33+i*7),(s*77,y,36+i*7),(s*94,y,25+i*7)],7,4,SHELL,(0,0,1))
