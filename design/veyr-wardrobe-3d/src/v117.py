"""The Mycelium Seeker. The branching guard goes on her right, opposite the pouch."""
from horn_garden import *


def build():
    k=0
    portrait(k)
    stone='615757'
    chalk='9e9083'
    black='383033'
    cobalt='2d4d93'
    steel=form.mat('Mycelium silver','b1aa9f',.7,.33)
    rim=form.mat('Silver relief','f3dfc5',.62,.39)
    def dye(i,j):
        n=min(j,31-j)
        if i<4:return black
        if n<min(2,(i-4)*.5):return SKIN[k]
        if i>=11 and 5<n<10:return SKIN[k]
        return chalk if n in (2,3,13) else stone
    rows=body(k,dye,stone)
    section('Cross belts')
    for sign in (-1,1):
        for j in (0,1):
            t=517+j*12
            path=[(76*sin(a),-66*cos(a),t-18*sign*sin(a)-6*cos(a))
                  for a in (i*tau/32 for i in range(33))]
            pipe(path,9,black if j==0 else stone,7)
    for rear in (False,True):
        b.buckle((13,84 if rear else -84,522),37,21,3.2,.15,steel)
    section('Jacket plates')
    for s,side in SIDES:
        facing(rows,s,[(3,552,2),(11,584,2),(23,654,3),(28,698,2),(29,720,2)],2.3,chalk)
        for amt in (0,10):
            facing(rows,s,[(19+amt,557,3),(25+amt,611,2),(43+amt,663,3),
                           (57+amt,685,3),(38+amt,710,2)],2.3,chalk,True)
        section(side+' hip panel')
        def tab(v,u):
            a=s*(.57+1.79*u)
            return (81+23*v)*sin(a),-(79+13*v)*cos(a),541-v*((106 if s>0 else 132)+23*cos(pi*u))
        sheet(tab,5,10,stone if s<0 else chalk)
        pipe([tab(1,i/10) for i in range(11)],2.2,OUTLINE,5)
        section('Jacket plates')
    section('Crossed kilt')
    for rear in (False,True):
        def tab(v,u):
            x=-61+103*u
            return x,(83+9*v-6*(x/63)**2)*(1 if rear else -1),523-v*(121-57*u)
        sheet(tab,6,12,black)
        pipe([tab(1,i/12) for i in range(13)],2,OUTLINE,4)
        for u in (.06,.94):orb(tab(.92,u),3,b.brass,6,3)
    section('Field case')
    shape([(432,14,20,95,-4),(436,16,23,95,-4),(496,16,23,91,-4),
           (501,17,25,90,-4),(509,16,24,88,-4)],stone,12,.54)
    band([(90,-26,508),(94,-31,489),(96,-30,478)],32,4,chalk)
    orb((97,-33,484),3,b.brass,6,4)
    for s,side in SIDES:
        arms(k,s,side,SKIN[k],([1,.83,.72,.68,.69,.74,.85,1] if s<0 else [1]*8)+[.89]*8)
        leg=legs(k,s,side,lambda i,j:cobalt if j not in (4,15) else '293e75',black)
        section(side+' trouser seams')
        def cloth(z,a):
            w,d,x,y=b.sample(leg,z)
            return x+s*(w+5)*sin(a),y-(d+6)*cos(a),z
        pipe([cloth(z,a) for z,a in [(210,.72),(259,.94),(304,.38),(363,.41),(398,.8)]],
             1.7,'4b5e84')
        if s>0:
            band([cloth(342,.42),cloth(379,.74),cloth(408,1.1)],9,3,black)
            pipe([cloth(342,.42),cloth(379,.74),cloth(408,1.1)],1.5,steel)
    section('Right silver bracer')
    rows=[(462,16,18,-143,-22),(470,19,20,-141,-21),(477,18,20,-141,-20),
          (540,29,31,-119,-7),(565,28,30,-113,-4),(572,29,31,-112,-3)]
    shape(rows,lambda i,j:steel if i in (0,2,4) else black,18,warp=lambda i,a,x,y,z:
          (x,y,z-12*sin(a)*max(0,(i-3)/2)))
    def position(z,a):
        w,d,x,y=b.sample(rows,z)
        return x-(w+2)*sin(a),y-(d+2)*cos(a),z
    for start in (.42,1.45):
        pipe([position(z,start+.16*sin(.12*z)) for z in range(473,558,12)],1.8,rim,5)
        for j in range(4):
            t=483+j*17
            a=start+(-1)**j*.48
            pipe([position(t,start),position(t+9,(a+start)*.5),position(t+14,a)],
                 [1.8,1.4,.9],rim,5)
            orb(position(t+14,a),2.7,rim,5,3)
