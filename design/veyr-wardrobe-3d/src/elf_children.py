"""Willowmere children. Draft in plate units with a child-specific limb block.

The jacket, shoulder, sleeve, wrist and palm share edges. A shared crotch
bridge joins the two gathered trouser legs. Keep swing panels and hair
independent so the fitting pass can articulate them separately.
"""
from math import sin, cos, tau, pi, sqrt
from mathutils import Vector
from form import section, mesh, mat, loft, ball, tube
from fox_men import Panels, grid, patch, stripe, ellipse, metres, SIDES

LINEN, IVORY, RED, BLUE = 'e9c9a0', 'fff1cd', 'a03926', '354364'
UMBER, OAK, HIDE, INK = '472a20', '784a32', 'a36a38', '231514'
OCHRE, SUN, TEAL, AQUA = 'ce8123', 'e9a130', '27625f', '88b9d1'
GOLD, CORD = 'ecb65c', 'd39959'


def loop(x, y, z, w, h, radius, colour, n=10):
    stripe([(x+w*cos(i*tau/n),y,z+h*sin(i*tau/n)) for i in range(n)], radius, colour, 5, True)


def portrait(code, skin, hair):
    """Rounded cheeks with the nose bridge formed in the facial edge rings."""
    section('Cheeks and nose bridge')
    width = {113: 53, 123: 50, 133: 55, 143: 52}[code]
    skull = [(758,12,22,0,-24),(763,24,34,0,-18),(774,39,47,0,-12),
             (786,width-5,56,0,-6),(796,width,59,0,-4),(803,width+1,60,0,-3),
             (811,width,58,0,-4),(825,width-1,59,0,-3),(842,width,61,0,-1),
             (858,width-2,56,0,1),(871,42,45,0,3),(881,26,30,0,3),(885,9,10,0,2)]
    def face(i,j):
        z,w,d,x,y = skull[i]
        a = tau*j/32
        nose = (0,0,0,0,4,12,6,2,0,0,0,0,0)[i]
        return w*sin(a), y-d*cos(a)-nose*(1 if j==0 else .19 if j in (1,31) else 0), z
    grid([[face(i,j) for j in range(32)] for i in range(len(skull))],skin)
    section('Neck')
    loft([(688,29,30),(722,29,31),(751,26,27),(782,31,34)],skin,14)
    section('Smile and eyes')
    stripe([(x,-64+.013*x*x,785+.013*x*x) for x in range(-22,23,4)],
           [.45,1.1,1.5,1.7,1.7,1.9,1.9,1.7,1.7,1.5,1.1,.45],'7c3123',5)
    stripe([(-12,-63,782),(0,-64,781),(12,-63,782)],[.2,1.6,.2],'d6785c',6)
    if code == 123:
        stripe([(-15,-62,785),(0,-65,784),(15,-62,785)],[.5,1.7,.5],IVORY,5)
    for s,side in SIDES:
        rot = (0,-s*.10,s*.43)
        def eye(x,d,z):
            return (s*(21+.9*x+.43*d),-56.5+.43*x-.9*d,819+z)
        for d,r,c in [(0,(12,4,6),'edd2ab'),(2.6,(7.7,2.5,6),'603019'),(4,(5.6,1.8,5.2),INK)]:
            ball(eye(0,d,0),r,c,9,5,rot)
        ball(eye(-1.6*s,5.6,1.8),1.25,'ffffff',6,4)
        stripe([eye(-11,1,1),eye(-6,4,5),eye(1,5,6),eye(8,3,5),eye(13,0,3)],
               [.4,1.2,1.5,1.6,.25],INK)
        stripe([eye(-11,1,14),eye(-4,3,18),eye(4,3,18),eye(13,0,13)],
               [1.4,2.2,2,.4],hair,6)
        for j in range(2):
            stripe([(s*x,-64.7+.011*x*x,799+6*j+3*sin((x-18)*.12)) for x in (23,29,35,41)],
                   [.5,1.45,1.45,.4],AQUA if code==143 else IVORY,5)
        section(side+' tapered ear')
        length = {113:134,123:136,133:118,143:122}[code]
        rows = [(41,10,14,805),(53,13,17,808),(65,11,15,811),(83,8,11,815),
                (length-13,4,4,819),(length,1,1,820)]
        def swept(x):
            return 4+53*(max(0,x-66)/(length-66))**2.5
        grid([[(s*x,swept(x)-d*cos(j*tau/12),z+h*sin(j*tau/12)) for j in range(12)]
              for x,d,h,z in rows],lambda i,j: 'a55139' if j in (0,1,10,11) and i<4 else skin)
        stripe([(s*x,swept(x)-d-1,z+h*.66) for x,d,h,z in rows],[2,3,2.7,2,1,.25],skin)
        section('Smile and eyes')
    section('Crown and temple locks')
    rows=[]
    for i in range(10):
        row=[]
        for j in range(24):
            a=tau*j/24
            boundary=1.98-.93*cos(a)+.11*sin(5*a)
            b=.05+(boundary-.05)*i/9
            r=1+.025*sin(9*a+b*2)
            row.append((r*(width+8)*sin(a)*sin(b),3-r*70*cos(a)*sin(b),818+76*cos(b)))
        rows.append(row)
    grid(rows,hair,cap=False)
    for s,_ in SIDES:
        for i in range(3):
            stripe([(s*5,-42,880-i*4),(s*(23+i*7),-57+i*6,863+i*2),
                    (s*(35+i*6),-55+i*8,843+i*4),(s*(53+i*4),-30+i*8,825+i*6),
                    (s*(45+i*5),-32+i*9,797+i*8)],[4,9,7,5,.3],hair if i!=1 else '66341f',7)
    if code==133:
        for i in range(40):
            a=2.4*i
            b=.25+(1.45-.51*cos(a))*sqrt((i+.5)/40)
            p=(62*sin(a)*sin(b),3-66*cos(a)*sin(b),819+72*cos(b))
            ball(p,(16,17,18),['492218','72371d','60351c'][i%3],8,5)
        for k in range(27):
            a=tau*k/27
            b=1.92-.93*cos(a)+.26*sin(5*a)
            pos=Vector((59*sin(a)*sin(b),3-62*cos(a)*sin(b),822+71*cos(b)))
            ball(pos,(17,17,20),['582a19','70351c','492218'][k%3],8,5)
            if k%2==0:
                stripe([pos+Vector((18*sin(a),-18*cos(a),-7))+Vector((cos(a)*12*cos(t),sin(a)*12*cos(t),11*sin(t)))
                        for t in (0,1,2,3,4,5)],[2.5,4,4,4,3,.8],'834523',5)


def plaits(code, hair):
    for s,side in SIDES:
        section(side+' plait and tie')
        path = [(s*45,-6,793),(s*49,-24,761),(s*52,-58,733),(s*56,-86,704),
                (s*58,-99,668),(s*61,-107,632),(s*63,-115,593)]
        if code==143:
            path=[(s*46,-10,788),(s*48,-53,748),(s*49,-89,727),(s*51,-108,713),
                  (s*54,-133,694),(s*57,-120,651),(s*61,-104,585)]
        if code==123:
            path=[(s*46,7,791),(s*58,-28,751),(s*63,-52,718),(s*66,-64,684),
                  (s*68,-68,646),(s*69,-74,612),(s*70,-79,580)]
        for k in range(3):
            strand=[]
            for i in range(26):
                u=i*(len(path)-1)/25
                j=min(int(u),len(path)-2)
                p=Vector(path[j]).lerp(Vector(path[j+1]),u-j)
                a=tau*k/3+i*.98
                strand.append(p+Vector((6.3*sin(a),5*cos(a),0)))
            stripe(strand,6.8,[hair,'633521',UMBER][k],5)
        x,y,z=path[-1]
        stripe([(x,y,z+8),(x,y,z-8)],12.5,GOLD if code!=123 else RED,8)
        stripe([(x,y,z-8),(x+s*3,y-3,z-28),(x+s*1,y-7,z-50),(x-s*4,y-8,z-61)],
               [8,12,8,.4],hair,8)
        if code==143 and s==1:
            ball((x,y-8,z+27),(11,10,13),'8bb7a8',8,5)


def upper(code,skin,cloth,trim):
    """The shirt under each cuff continues through a narrow wrist to the palm."""
    body=Panels()
    reach={113:153,123:146,133:150,143:143}[code]
    rows=[(469,110,83,0,0),(478,108,81,0,0),(509,93,76,0,0),
          (540,82,70,0,0),(575,82,69,0,-2),(600,85,70,0,-2),
          (619,88,68,0,-2),(642,91,66,0,-1),(664,93,65,0,0),
          (686,93,60,0,0),(703,85,53,0,0),(716,53,41,0,0),(724,35,34,0,0)]
    loops=[]
    for i,(z,*_) in enumerate(rows):
        line=body.loop(ellipse(rows,tau*j/24,z) for j in range(24))
        if i:
            def dye(j):
                if code==133 and min(j,23-j)<3:
                    return OCHRE if i>=4 else RED if j%2 else LINEN
                return cloth
            body.join(loops[-1],line,dye,(4,5,6,7,16,17,18,19) if 7<=i<=10 else ())
        else:
            body.face(reversed(line),cloth)
        loops.append(line)
    body.face(line,cloth)
    boundary=[(4,8),(4,9),(4,10),(5,10),(6,10),(7,10),(8,10),(8,9),
              (8,8),(8,7),(8,6),(7,6),(6,6),(5,6),(4,6),(4,7)]
    for s,side in SIDES:
        prev=[loops[i][s*j] for j,i in boundary]
        arm=[(661,101,15,33,39,cloth),(643,108,23,35,30,cloth),
             (615,115,31,34,22,cloth),(588,122,28,33,13,cloth),
             (573,126,31,36,9,cloth),(560,129,32,36,8,cloth),
             (548,131,31,35,7,cloth),(525,135,32,36,6,cloth),
             (507,137,35,37,8,cloth),(497,139,36,39,9,cloth),
             (493,139,36,38,9,trim),(481,140,37,39,9,cloth),
             (476,141,37,39,9,trim),(474,141,26,27,6,cloth),
             (461,reach-4,27,29,5,LINEN),(450,reach-3,30,31,3,LINEN),
             (443,reach-2,20,20,3,LINEN),(439,reach-2,18,19,3,trim),
             (430,reach-1,21,21,3,LINEN),(428,reach-1,14,15,2,LINEN),
             (419,reach,13,14,2,skin),(409,reach+2,14,15,2,skin),
             (394,reach+3,16,20,0,skin),(384,reach+3,14,19,0,skin)]
        for z,x,w,d,tilt,col in arm:
            def arm_point(a):
                q=1+(.05 if z>430 else .01)*cos(6*a+.05*z)
                return (s*(x+w*sin(a)*q), -max(0,565-z)*.13-d*cos(a)*q,z+tilt*sin(a))
            line=body.loop(arm_point(tau*j/16) for j in range(16))
            body.join(prev,line,col)
            prev=line
        body.face(line,skin)
        section(side+' fingers')
        for k in range(4):
            y=-37+9*k
            z=[353,348,351,358][k]
            stripe([(s*(reach+4),y,391),(s*(reach+5),y,374),(s*(reach+2),y-1,z+7),
                    (s*(reach-3),y-2,z)],[5.3,5.1,4.6,2.9],skin,6)
        stripe([(s*(reach-4),-28,406),(s*(reach-12),-36,395),(s*(reach-13),-41,378),
                (s*(reach-10),-42,372)],[9,7,6,3],skin,7)
    section('Joined shoulders sleeves wrists and palms')
    body.emit()
    return rows


def lower(code,colour,metal):
    pants=Panels()
    top={113:208,123:158,133:173,143:166}[code]
    stance={113:50,123:55,133:57,143:54}[code]
    for z,w,d in [(411,101,74),(433,103,76),(458,100,75),(481,94,71),(504,78,64)]:
        if code==143:
            w,d=w*.79,d*.84
        line=pants.loop((w*sin(tau*j/24),-d*cos(tau*j/24),z) for j in range(24))
        if z==411:
            hips=line
        else:
            pants.join(prev,line,colour)
        prev=line
    pants.face(line,colour)
    fork=pants.loop([(0,38,399),(0,0,391),(0,-38,398)])
    for s,side in SIDES:
        prev=[hips[s*j] for j in range(13)]+fork
        leg=[(398,51,48,62),(367,52,49,61),(336,55,50,59),(294,56,52,59),
             (276,57,51,57),(257,57,52,58),(242,57,54,60),(229,56,53,56)]
        if top<200:
            leg += [(216,56,49,53),(top+29,stance,51,54)]
        leg += [(top+17,stance,43,45),(top+9,stance,31,34),(top-6,stance,27,29)]
        for z,x,w,d in leg:
            def leg_point(a):
                q=1+.065*cos(a*7-z*.034+s)+.044*sin(4*a+z*.06)
                taper=max(.79,min(1,1-.0024*(z-310))) if code==143 else 1
                return (s*max(2,x+w*q*sin(a))*taper,-d*q*cos(a)*taper,z+sin(3*a+z*.025)*3)
            line=pants.loop(leg_point(tau*(j-2)/16) for j in range(16))
            pants.join(prev,line,colour)
            prev=line
        pants.face(line,colour)
        section(side+(' wooden clog and stocking' if code==133 else ' boot and bindings'))
        def foot(x,y,z):
            return s*(stance+x-y*.12),y+x*.12,z
        shoe=[(0,30,69,-38,UMBER),(6,35,73,-38,UMBER),(13,36,74,-38,HIDE),
              (19,36,74,-38,UMBER),(31,36,70,-35,OAK),(39,33,59,-25,OAK),
              (49,30,45,-14,OAK),(58,27,34,-5,OAK),(69,26,30,-2,OAK)]
        if code==133:
            shoe=[(z,w,d,y,HIDE if z>=19 else c) for z,w,d,y,c in shoe]
            shoe += [(71,23,26,-1,UMBER),(83,27,28,0,LINEN),(98,24,26,0,LINEN),
                     (107,28,30,0,LINEN),(116,24,27,0,LINEN),(129,30,31,0,LINEN),
                     (135,26,27,0,LINEN),(166,26,28,0,LINEN),(171,32,33,0,UMBER),
                     (191,32,34,0,colour)]
        else:
            tone='43332e' if code!=123 else '70472e'
            shoe += [(77,26,29,-1,tone),(91,29,30,-1,tone),(99,26,27,0,tone),
                     (top-50,29,32,0,tone),(top-34,34,37,0,tone),
                     (top-19,35,38,0,tone),(top-5,38,40,0,tone),(top+6,37,39,0,HIDE)]
            if code==143:
                stripe([foot(36*sin(a*tau/16),-39*cos(a*tau/16),top-12) for a in range(16)],5,OAK,5,True)
                stripe([foot(40,y,top-12+z) for y,z in [(-14,-8),(-14,8),(10,8),(10,-8)]],2.7,metal,5,True)
            else:
                z=105 if code==113 else top-29
                trim=CORD if code==113 else RED
                for t in (0,1):
                    stripe([foot(35*sin(a*tau/14),-38*cos(a*tau/14),z+8*t+(1-2*t)*5*sin(a*tau/14))
                            for a in range(14)],4,trim,5,True)
                stripe([foot(35,0,z+4),foot(42,-3,z-10),foot(46,1,z-37)],[4,3,1],trim)
        grid([[foot(w*sin(j*tau/16),y-d*cos(j*tau/16),z) for j in range(16)] for z,w,d,y,_ in shoe],
             lambda i,j: shoe[i+1][-1])
    section('Joined seat and gathered legs')
    pants.emit()


def hood(code,c):
    """Leave a rectangular gusset opening around each ear in the cut shell."""
    section('Hood with two open side gussets')
    rows=[(702,72,76,.70),(725,93,91,.62),(747,98,94,.76),(772,87,94,.79),
          (789,81,91,.79),(812,79,91,.78),(836,79,91,.72),(853,74,89,.63),
          (875,66,79,.46),(891,49,59,.27),(901,29,40,.16),(909,4,8,.06)]
    def at(i,j):
        z,w,d,gap=rows[i]
        # Sixteen intervals across the back, four on each side of the opening.
        k=abs(12-j)
        a=pi-k*pi/16 if k<=8 else (pi/2-(k-8)*(pi/2-gap)/4)
        a=a if j<=12 else tau-a
        q=1+.035*sin(a*8+z*.03)
        if 4<=i<=6 and 7<=k<=9:
            corner=k!=8 and i!=5
            y=6+(8-k)*(15 if corner else 20)
            return w*sin(a)*q, y, 813+(i-5)*(16 if corner else 20)
        return w*sin(a)*q, 4-d*cos(a)*q, z+3*cos(a*5)
    body=Panels()
    for i in range(len(rows)):
        line=body.loop(at(i,j) for j in range(25))
        if i:
            body.join(prev,line,c, (3,4,19,20,24) if i in (5,6) else (24,))
        prev=line
    body.emit()
    stripe([at(i,0) for i in range(12)]+[at(i,24) for i in reversed(range(12))],3.2,GOLD,5)
    stripe([at(i,12) for i in range(12)],2.3,CORD)
    for j in [4,20]:
        stripe([at(i,j+k) for i,k in [(4,-1),(4,0),(4,1),(5,1),(6,1),(6,0),(6,-1),(5,-1)]],
               2.4,GOLD,5,True)


def cloak(code,c,metal):
    """Use one surface for the school cape and an open, biased cut at the lock."""
    school=code==113
    section('Pointed school cape' if school else 'Diagonal rain cape')
    def at(a,t,extra=0):
        side=abs(sin(a))
        front=cos(a)
        if school:
            low=559-220*(1-side)**1.68
        else:
            low=556+144*max(0,front)**3-242*max(0,-front)**1.35+180*sin(a)*max(0,-front)
        drop=739-low
        # Broaden fast enough to cover the shoulders and upper sleeve.
        x=47+68*min(1,t*3.4)+68*t
        y=49+40*min(1,t*3.1)+41*t
        q=1+.019*cos(10*a+2*t)
        if not school and front>0:
            y-=36*front*t
        # Keep a common shoulder yoke before dropping to the unequal corners.
        shoulder_drop=min(28,drop*.5)
        fall=shoulder_drop*(t/.3)**1.5 if t<.3 else shoulder_drop+(drop-shoulder_drop)*(t-.3)/.7
        return (x*q+extra)*sin(a),-(y*q+extra)*cos(a),739-fall+3*t*sin(9*a)
    start=.0 if school else .105
    angles=[start+(tau-2*start)*i/48 for i in range(48 if school else 49)]
    cuts=[0,.10,.20,.30,.40,.51,.63,.74,.80,.83,.94,.96,1]
    grid([[at(a,t) for a in angles] for t in cuts],
         lambda i,j: RED if school and i==9 else GOLD if i in (8,10) else c,
         closed=school,cap=False)
    stripe([at(a,1) for a in angles],2.1,GOLD,4,school)
    if school:
        stripe([at(j*tau/64,.85 if j%2 else .92,3) for j in range(64)],1.9,LINEN,4,True)
        section('Y harness with paired falls')
        for d in [0,pi]:
            for s,_ in SIDES:
                patch([[at(d+s*.87*(1-k/9)+u*.078,.10+k*.048,5) for u in (-1,0,1)] for k in range(10)],BLUE)
            patch([[at(d+u*.077,.51+k*.042,6) for u in (-1,0,1)] for k in range(9)],BLUE)
            x,y,z=at(d,.55,10)
            loop(0,y,z,16,15,2.4,metal,6)
        section('Collar pendant')
        for s,_ in SIDES:
            stripe([at(s*.49,.04,5),at(s*.25,.17,5),at(0,.255,6)],2.3,CORD)
        ball(at(0,.263,9),(12,7,13),'679991',9,5)
        section('Mittens and safety cords')
        x,y,z=at(0,.61,10)
        loop(x,y,z,16,17,3,metal)
        for s,_ in SIDES:
            stripe([(s*12,y,z-8),(s*41,-128,509),(s*67,-140,461)],3.3,LINEN,6)
            loft([(397,5,6,s*76,-146),(405,17,14,s*75,-144),(423,19,14,s*72,-143),
                  (448,14,12,s*68,-141),(462,16,13,s*67,-140)],LINEN,10)
            ball((s*56,-146,421),(8,9,16),LINEN,8,5)
            stripe([(s*(71+15*cos(t)), -158,430+11*sin(t)) for t in [0,pi/2,pi,pi*1.5]],2.6,RED,4,True)
    else:
        section('Reed embroidery')
        stripe([at(a,.87,3) for a in angles],2.2,AQUA,4)
        for i in range(2,47,2):
            a=angles[i]
            stripe([at(a,.87,3),at(a+.037,.81,4),at(a+.046,.77,4)],[1,4,.2],AQUA,5)
        for side in [0,-1]:
            stripe([at(angles[side],t,1) for t in cuts],2,GOLD)
        section('Cape pin')
        for s,_ in SIDES:
            loop(s*26,-96,695,10,10,3.8,metal)
        stripe([(-28,-99,695),(0,-101,695),(28,-99,695)],4.3,metal)


def tails(code, c, trim):
    """Separate shirt and coat hems. Cut the riding vent on the back axis."""
    def panel(s,a,t,radius,depth,top,bottom,opening):
        back = (pi-a)<.9
        if back and code==123:
            a-=.19*t*t*max(0,1-(pi-a)/.9)
        elif not back:
            a+=opening*t*t*max(0,1-a/.9)
        ripple=2.8*sin(12*a+t)
        return (s*(75+(radius-75)*t+ripple)*sin(a),-(61+(depth-61)*t+ripple)*cos(a),
                top+(bottom-top)*t+4*sin(5*a)*t)
    for s,side in SIDES:
        if code in (113,123):
            section(side+' soft linen shirttail')
            def linen_pt(j,t):
                a=j*pi/16
                return panel(s,a,t,118,102,510,354+max(cos(a),0)*(62 if code==123 else 0),.04)
            patch([[linen_pt(j,i/8) for j in range(17)] for i in range(9)],LINEN)
        section(side+' split coat hem')
        def pt(j,t):
            a=j*pi/18
            return panel(s,a,t,128 if code!=143 else 136,112 if code!=143 else 127,551,
                         {113:391,123:429+41*cos(a),143:258}[code],.20 if code==123 else .10)
        rows=[[pt(j,t) for j in range(19)] for t in (0,.12,.24,.36,.48,.60,.72,.84,.93,.95,.98,1)]
        patch(rows,lambda i,j: trim if i==9 else c)
        for line in (rows[-1],[r[0] for r in rows],[r[-1] for r in rows]):
            stripe(line,2,trim,4)
        if code==123:
            section(side+' poppy at vent')
            x,y,z=pt(15,.61)
            y+=7
            for j in range(5):
                a=j*tau/5
                ball((x+15*cos(a),y-6*s*cos(a),z+15*sin(a)),(12,5,15),'c0372b',7,4,(0,-a+pi/2,-s*.44))
            ball((x,y+5,z),7,GOLD,7,4)
            stripe([(x,y,z-10),(x+s*7,y,z-28),(x+s*16,y,z-45)],2.2,'a89d54')


def hat(metal):
    section('Riding hat')
    # The front of the brim rises away from the face.
    grid([[(w*sin(a*tau/32),-d*cos(a*tau/32),z+k*cos(a*tau/32)) for a in range(32)]
          for w,d,z,k in [(123,125,848,24),(126,128,853,24),(100,104,853,19),
                          (79,83,858,14),(78,80,867,12),(67,70,890,7),
                          (50,55,902,4),(25,28,909,2),(4,6,911,0)]],
         lambda i,j: CORD if i==0 else '654333',cap=False)
    section('Braided brim band and tassel')
    for k in range(2):
        stripe([((80+2*cos(9*a))*sin(a),-(83+2*cos(9*a))*cos(a),865+13*cos(a)+(-1)**k*4*sin(9*a))
                for a in [j*tau/42 for j in range(42)]],3.7,RED if k else GOLD,5,True)
    ball((64,-54,873),(12,9,10),metal,8,5)
    ball((67,-57,873),(10,8,9),'9abcd2',8,5)
    for k in range(3):
        stripe([(-50,66,858),(-65,98,840),(-74+6*k,114,815),(-76+8*k,112,783+k*8)],
               [4,5,4,2],RED if k==1 else GOLD)


def toggles(code,metal):
    section('Stand collar and placket')
    trim=GOLD if code==123 else CORD
    loft([(688,43,43),(710,44,41),(733,38,38)],TEAL if code==123 else BLUE,16)
    stripe([(39*sin(tau*j/16),-39*cos(tau*j/16),733) for j in range(16)],2.8,LINEN,5,True)
    stripe([(x,y,z) for x,y,z in ([(44,-32,716),(6,-70,667),(-14,-78,619),(-26,-74,553)]
            if code==123 else [(0,-44,723),(0,-69,667),(0,-75,617),(0,-74,554),(0,-87,470)])],
           4,trim)
    section('Loop fastenings')
    for x,y,z in ([(0,-72,662),(-16,-78,608),(-21,-78,558)] if code==123 else
                  [(0,-74,642),(0,-76,600),(0,-83,501),(0,-92,450)]):
        lift=6 if code==123 else 0
        for s,_ in SIDES:
            ball((x+21*s,y,z+s*lift),(7,5,8),metal,7,4)
        stripe([(x-21,y-2,z-lift),(x,y-6,z),(x+21,y-2,z+lift)],4.5,trim,6)
    section('Tied sash')
    sash=LINEN if code==143 else RED
    if code==143:
        loft([(531,90,77),(538,94,79),(565,90,77),(570,86,75)],sash,22)
    x=56 if code==143 else -20
    # The rider's belt sits beneath the jacket, with only the falls exposed.
    if code==143:
        ball((x,-69,549),(20,13,16),sash,9,5)
    for k in range(2):
        def pt(u,t):
            return (x+u*13+(k*20-10)*t,-(72 if code==143 else 85)-35*t-4*k,
                    544-(163+19*k)*t+4*u)
        cloth=[[pt(j/2-1,i/10) for j in range(5)] for i in range(11)]
        patch(cloth,lambda i,j: BLUE if code==143 and i==8 else GOLD if i==8 else sash)
        for p in cloth[-1]:
            stripe([p,(p[0]+1,p[1],p[2]-14)],1.5,sash,4)


def orchard(metal):
    section('Shirt and laced waistcoat')
    patch([[(s*w,y,z) for s in (-1,0,1)] for w,y,z in [(38,-38,728),(36,-57,701),
           (25,-70,680),(3,-76,642)]],IVORY)
    for s,_ in SIDES:
        stripe([(s*37,-34,722),(s*77,-38,687),(s*64,-53,649),
                (s*60,-57,582),(s*73,-62,477)],5,OAK)
        stripe([(s*12,-76,639),(s*12,-78,598),(s*12,-77,551)],3,UMBER)
        for j in range(3):
            stripe([(s*12,-80,634-j*26),(-s*12,-80,611-j*26)],2.1,CORD,5)
        for k in (-1,1):
            ball((s*38+4*k,-67,616),(8,5,11),RED,8,5)
        stripe([(s*38,-68,627),(s*43,-69,633),(s*50,-66,634)],[2,4,1],'74823a')
    stripe([(0,62,685),(0,72,643),(0,72,582),(0,84,472)],2,HIDE)
    for z in [537,592]:
        ball((-69,-57,z),8,metal,8,5)
    for s,side in [(-1,'Front'),(1,'Rear')]:
        section(side+' striped picking apron')
        def pt(u,t):
            return (u*(64+36*t),s*(81+26*t-34*u*u+2.7*cos(10*u)),534-(224 if s==-1 else 170)*t+5*u*u)
        cloth=[[pt(j/11-1,k/12) for j in range(23)] for k in range(13)]
        patch(cloth,lambda i,j: RED if (j//2)%2==0 else LINEN)
        stripe(cloth[-1],1.7,CORD,4)
    section('Apron ties and jade')
    for i in (-1,1):
        stripe([(89*sin(a*tau/24),-80*cos(a*tau/24),534+i*6*sin(a*tau/24)) for a in range(24)],5,LINEN,5,True)
        stripe([(45,-73,534),(59+i*11,-83,509),(64+i*16,-102,406)],[6,7,5],LINEN,7)
        stripe([(i*29,-14,741),(i*24,-45,717),(0,-57,695)],2.6,HIDE)
    ball((0,-61,694),(9,6,12),'547552',9,5)


def child(code):
    metal=mat('Antique gold','d5a35b',.65,.32)
    skin={113:'c27a50',123:'ce815c',133:'be754b',143:'985033'}[code]
    hair={113:'302022',123:'4c2b1d',133:'602b17',143:'311a17'}[code]
    cloth={113:LINEN,123:TEAL,133:'513529',143:'303953'}[code]
    trim={113:RED,123:GOLD,133:HIDE,143:'ccac74'}[code]
    lower(code,{113:'922c24',123:'775039',133:'47332a',143:'815e42'}[code],metal)
    upper(code,skin,cloth,trim)
    portrait(code,skin,hair)
    if code!=133:
        plaits(code,hair)
        tails(code,BLUE if code==113 else cloth,trim)
    if code in (113,143):
        c=OCHRE if code==113 else SUN
        hood(code,c)
        cloak(code,c,metal)
    if code==123:
        hat(metal)
    if code in (123,143):
        toggles(code,metal)
    if code==133:
        orchard(metal)
    metres({113:1.26,123:1.31,133:1.215,143:1.29}[code])
