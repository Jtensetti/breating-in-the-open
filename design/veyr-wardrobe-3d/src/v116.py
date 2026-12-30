"""V116 · The Gatekeeper at the Pass. Segmented ivory harness."""
from math import cos,sin,pi,tau
from form import section,mat
import bear_men as b
from bear_tailoring import plate,patch,sleeve,tail


def build():
    b.scale(2.215,912)
    fur,highlight='dfbb91','f7e3be'
    black,coal,leather,welt='282021','40302d','52362b','93683d'
    ivory=('ead0a7','f5dfbd','c8ac89','eee1c8','d6bea0')
    amber=mat('Amber glass','cc6d16',.12,.18)
    bronze=mat('Burnished bronze','af743b',.62,.35)
    b.portrait(fur,highlight,'826043','cfb18b','99654a','2e1f1c',.97,1.12,53,-3)
    section('Scar')
    b.pipe([(47,-58,843),(39,-72,828),(32,-79,816)],[.7,2,.6],'9f3828',4)
    section('Amber visor')
    b.shape([(859,68,70),(872,67,68)],leather,22,cap=False)
    def lens(u,t):
        return 49*u,-69+27*u*u-4*sin(t*pi)+10*t,873+17*(1-u*u)+20*t
    grid=[[lens(j/7-1,i/3) for j in range(15)] for i in range(4)]
    patch(grid,amber)
    for i in (-1,0):
        b.pipe([grid[0][i],grid[-1][i],(grid[-1][i][0],-23,878)],5,leather,6)
    for row in (grid[0],grid[-1]):
        b.pipe(row,3.8,leather,5)
    for s,side in b.SIDES:
        b.buckle((54*s,-55,872),16,18,3,.78*s,bronze)
        b.orb((61*s,-49,867),(6,6,8),bronze,6,4)
    b.legs(black,'312525','573d2c','3c2a27',161,93,'211917')
    body=[(440,113,91),(494,118,99),(524,114,102),(559,119,108),(608,126,112),
          (671,138,117),(709,151,108),(741,148,91),(763,95,79)]
    section('Arming doublet')
    b.shape(body,black,24)
    section('Quilted throat guard')
    b.shape([(719,83,82),(739,89,85),(759,87,86),(780,90,90),(802,89,89),(809,87,86),(807,82,82),(763,78,78)],
            lambda i,j:coal if i in (0,4) else black,24,warp=lambda i,a,x,y,z:(x,y,z-15*cos(a)),cap=False)
    for z in (758,778):
        b.pipe([(91*sin(a),-91*cos(a),z-14*cos(a)) for a in [j*tau/24 for j in range(24)]],6,coal,5,True)
    b.buckle((0,-97,753),18,27,3,0,bronze)
    section('Studded waist belt')
    b.shape([(497,125,108),(503,127,110),(526,127,110),(530,125,108)],lambda i,j:leather if i==1 else welt,24,cap=False)
    b.buckle((0,-116,511),37,22,4,0,bronze)
    tail(92,437,fur,highlight)
    for s,side in b.SIDES:
        for rear in (False,True):
            sign=1 if rear else -1
            section(side+('back defence' if rear else 'breastplate'))
            outline=([(3,745),(67,747),(96,710),(91,654),(78,614),(34,635),(2,637)] if rear else
                     [(5,727),(59,737),(95,679),(79,633),(94,603),(57,579),(46,541 if s==1 else 561),(4,547 if s==1 else 563)])
            pts=[b.on(body,s*x,z,16 if x<12 else 10,rear) for x,z in outline]
            plate(pts,(s*.28,sign,0),16,41,ivory,'8d6948')
            b.pipe(pts,1.6,'fff2d6',4,True)
            for x,z in ((58,721),(74,670)):
                b.orb(b.on(body,x*s,z,22,rear),4.4,bronze,7,4)
        section(side+'shoulder strap')
        b.band([(s*73,-95,710),(s*88,-83,735),(s*105,-51,757),(s*111,0,763),(s*92,73,729)],24,9,leather)
        b.buckle((s*84,-93,729),24,24,4,.34*s,bronze)
        sleeve(s,side,[(463,30,31,219,-27),(474,34,38,217,-25),(529,38,46,207,-17),(555,44,47,197,-9),
                        (567,47,52,194,-6),(584,49,53,191,-4),(599,46,50,189,-3),(624,50,58,180,0),
                        (674,51,65,161,0),(711,48,57,147,0),(737,35,46,133,2),(750,15,19,116,2)],
               black,'392821','191211',leather)
        section(side+'vambrace')
        for z,x,w in [(465,218,35),(540,202,45)]:
            b.shape([(z-6,w,w+2,s*x,-19),(z+6,w+2,w+5,s*x,-19)],welt,14,cap=False)
            b.orb((s*(x+27),-50,z),7,bronze,8,4)
        plate([(s*(x+13),y,z) for x,y,z in [(184,-68,556),(221,-60,569),(242,-50,548),(229,-53,463),
                (202,-64,451),(191,-66,485)]],(s*.52,-.9,0),16,12,ivory,welt)
        section(side+'guarded gauntlet')
        plate([(s*x,y,z) for x,y,z in [(201,-64,446),(240,-59,442),(242,-62,405),(214,-69,399),(196,-63,412)]],(0,-1,0),9,7,ivory)
        for u in (-20,-6,8,22):
            b.pipe([(s*(219+u),-52,417),(s*(219+u),-55,402),(s*(217+u),-51,388)],[8,8,6],ivory[0],5)
        for i in range(3):
            section(side+'lamellar row '+str(i+1))
            for k,(a,c) in enumerate(((.30,.74),(.75,1.85),(1.86,2.77))):
                pigment=(leather if not k else '382d2a' if k==2 else 'b44f2c' if s>0 else ivory[0])
                def row(t):
                    w=163+13*i-32*t
                    d=121+8*i-22*t
                    return [(s*w*sin(u),-d*cos(u),396-74*i+109*t-9*sin(2*u)) for u in [a+(c-a)*j/4 for j in range(5)]]
                lo,hi=row(0),row(1)
                b.skin([[(x,y,z) for x,y,z in ring]+[(x*.964,y*.959,z) for x,y,z in reversed(ring)] for ring in [lo,hi]],pigment,False)
                b.pipe(lo,3.8,'714832' if s>0 or k!=1 else 'a58265',4)
                for x,y,z in (lo[0],lo[-1]):
                    b.orb((x*1.012,y*1.014,z+9),3.7,bronze,6,3)
        section(side+'belt pouch')
        b.shape([(423,31,29,s*115,-77),(433,39,31,s*115,-77),(479,36,32,s*113,-78),
                 (494,33,26,s*107,-71)],leather,10,.5)
        b.band([(s*113,-80,497),(s*114,-113,480),(s*114,-111,452)],55,6,coal)
        b.orb((s*114,-116,460),6,bronze,6,4)
    section('Breast clasps')
    for z in (581,654):
        y=b.on(body,0,z,19)[1]
        b.buckle((0,y,z),38,22,4,0,bronze)
        b.pipe([(0,y-3,z-13),(0,y-3,z+13)],5,bronze,7)
    for i in range(3):
        section('Right pauldron '+str(i+1))
        x=-144-i*23
        z=763-35*i
        pts=[(x+8,-70,z-9),(x+6,-8,z+8),(x+17,42,z),(x,73,z-15),
             (x-43,70,z-40),(x-63,-3,z-63),(x-51,-70,z-42)]
        plate(pts,(-.71,0,.71),18,29,ivory,leather)
        b.pipe(pts,2.6,'b89972',4,True)
    section('Left shoulder case')
    b.shape([(623,32,28,186,-41),(634,38,33,183,-41),(697,37,29,170,-37),(711,29,21,166,-36)],leather,10,.55)
    b.buckle((174,-73,683),42,11,3,.3,bronze)
