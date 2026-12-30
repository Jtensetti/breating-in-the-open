"""Forest guardians from the Cinderweald. Z up, positive X to the wearer's left."""
from math import sin,cos,tau,pi,sqrt,exp
from mathutils import Vector as V
import form
import horn_women
from bear_dress import (b,SIDES,orb,pipe,band,shape,skin,section,on,xyz,sheet,petal,bloom,cord)
from bear_tailoring import patch,plate,leaf

# Metres per 900 units, stance, shoulder, elbow, wrist, work clip.
CUT={
    'V117':(1.83/900,58,87,108,143,'scan'),
    'V217':(1.79/900,64,80,103,135,'listen'),
    'V317':(1.76/900,54,83,115,145,'seedbed'),
    'V417':(1.81/900,50,82,117,166,'breeze')
}
SKIN=('91533a','99583e','92583e','935940')
HAIR=('251e20','3d261c','564139','dac7aa')
LOCK=('45312d','865739','907563','99846c')
INK='271d1d'
PARCHMENT='f7e3c9'
LINEN='e5bb8c'
WHEAT='e4b464'
AMBER='db8526'
COPPER='b44120'
BARK='523b2b'
BUD='ed6720'
LEATHER='49332c'
OUTLINE='8a5d40'
RUST='9e3020'
WOOL='f4d6ab'
MOSS='414022'


def crown(s,side,k):
    """The two connected stems start in the brow, below any headwear."""
    section(side+' antler')
    def at(x,y,z):
        return s*x,y,z
    path=[at(x,y,z) for x,y,z in [(22,-35,847),(29,-38,855),(40,-37,864),
          (48,-34,874),(51,-27,885),(49,-19,894),(44,-17,902),(42,-18,908)]]
    pipe(path,[6,7.3,6.6,5.3,4,3.5,2.1,.42],BARK,9)
    pipe([(x,y-4,z+1) for x,y,z in path[:5]],[2.5,2.7,2,1.6,.6],'966744',5)
    section(side+' forks')
    stems=(
        [(39,-37,864),(53,-32,868),(68,-26,875),(73,-20,888),(72,-14,899)],
        [(31,-39,858),(37,-43,873),(35,-39,884),(31,-34,891)],
        [(66,-27,874),(78,-28,877),(87,-24,884),(91,-18,885)],
        [(50,-25,883),(58,-16,891),(63,-15,900)],
        [(72,-18,889),(82,-16,894),(85,-14,900)])
    for pts in stems:
        pipe([at(*p) for p in pts],[4.4-3.85*i/(len(pts)-1) for i in range(len(pts))],BARK,7)
    if k==1:
        for x,y,z in stems[0][1:]+stems[1][1:]:
            orb(at(x+3,y,z-3),3.7,'a82818',6,4)
    for name,pairs in [('inner',[(35,-39,884,-14,-2,7),(58,-16,891,10,3,11),
                                  (43,-17,905,-14,3,-4)]),
                       ('outer',[(82,-16,893,4,-3,14),(87,-24,883,14,0,-8),
                                (79,-27,878,3,0,-15),(70,-23,882,-5,9,13)])]:
        section(side+' '+name+' leaves')
        for i,(x,y,z,dx,dy,dz) in enumerate(pairs):
            size=1.2 if k==3 else 1.05 if k==1 else .9
            p=V(at(x,y,z))
            axis=V((s*dx,dy,dz))*size
            span=axis.cross(V((.25,-1,.37*i-.7))).normalized()*(5.6*size)
            # A raised midrib between two tapered blades.
            pts=[p,p+axis*.31+span*.85,p+axis*.61+span*.94,p+axis,
                 p+axis*.6-span,p+axis*.3-span*.75,p+axis*.42+V((0,-2.5,.9))]
            form.mesh([xyz(p) for p in pts],[(j,(j+1)%6,6) for j in range(6)],
                      [BUD,AMBER,BUD,COPPER,BUD,COPPER])


def portrait(k):
    code='V'+str(k+1)+'17'
    scale,stance,shoulder,elbow,wrist,_=CUT[code]
    # Keep the adult Hornfolk face and clavicle proportions. Exchange the
    # coiled horns for brow roots, the forehead marks and a plaited coiffure.
    q=max(k,1)
    old=horn_women.SKIN[q],horn_women.HAIR[q]
    horn_women.SKIN[q],horn_women.HAIR[q]=SKIN[k],HAIR[k]
    try:
        horn_women.portrait(q)
    finally:
        horn_women.SKIN[q],horn_women.HAIR[q]=old
    for name in list(form._parts):
        if name.endswith((' horn',' temple curl',' temple wave')) or name=='Coiled knot':
            del form._parts[name]
            continue
        vs=form._parts[name][0]
        for j,p in enumerate(vs):
            x,y,z=V(p)/b.unit
            x*=.90
            if name!='Nape':z=831+(z-829)*.86
            else:z+=10*max(0,(z-720)/80)
            vs[j]=(x*scale,y*scale,z*scale)
    b.scale(scale*900,900)
    section('Mycelium markings')
    for s,side in SIDES:
        def cheek(x,z):
            w=38 if z<821 else 41
            return s*x,-7-45*sqrt(max(.02,1-(x/w)**2)),z
        for line in [[(13,820),(21,817),(31,821),(37,825)],[(21,817),(26,812),(28,804)],
                     [(26,812),(33,809)],[(31,821),(34,817),(37,812)]]:
            pipe([cheek(x,z) for x,z in line],[1.38-.84*j/len(line) for j in range(len(line))],PARCHMENT,4)
        section(side+' swept locks')
        for i in range(7):
            a=s*(.22+.43*i)
            w=1.12 if k==3 else .96
            pipe([(s*3,-18+i*6,880),(33*sin(a),-42*cos(a),878),
                  (w*46*sin(a),-52*cos(a),861),(w*49*sin(a),-40*cos(a)+6,842),
                  (41*sin(a),45-10*cos(a),823),(s*23,54,819)],
                 [5,8,7.5,7,9,4],LOCK[k] if i%3==2 else HAIR[k],6)
        crown(s,side,k)
        if k in (1,3):
            section(side+' earring')
            pipe([(s*43,-9,806),(s*43,-9,787)],1.9,b.brass,5)
            leaf((s*43,-9,790),(s*43,-10,771),4.6,b.brass)
    if k in (0,3):
        section('Gathered locks')
        orb((0,47,821),(42,35,42),HAIR[k],14,8)
        for i in range(11):
            a=tau*i/11
            pipe([(j*41*sin(a),72-27*j,821+j*42*cos(a)) for j in (0,.5,.82,1.,.72)],
                 [6,12,16,14,6],HAIR[k] if i%3 else LOCK[k],6)
    if k==0:
        section('Loose locks')
        for j in range(13):
            a=-.61-.135*j
            z=763+15*sin(3*j)
            pipe([(0,-17,882),(25*sin(a),-42*cos(a),881),
                  (44*sin(a),-52*cos(a),853),(52*sin(a)-6,-58*cos(a),830),
                  (55*sin(a)-6,-57*cos(a),800),(53*sin(a)-6,-45*cos(a),z)],
                 [6,7,8,7,5,.9],HAIR[k] if j%3 else LOCK[k],6)
        section('Nape cords')
        for s,side in SIDES:
            pipe([(s*43,-5,850),(s*43,38,842),(s*28,75,836),(0,84,822),
                  (-s*12,74,804),(-s*14,69,795)],[2.4,2.4,2.4,2,1.5,.8],LINEN,5)
    elif k in (1,2):
        section('Back locks')
        for i in range(-5,6):
            w=10*i
            z=564+abs(i)*15+12*sin(i*1.67) if k==1 else 648+abs(i)*9
            pipe([(w*.42,38,859),(w*.81,53,829),(w,63,789),
                  (w+8,78,745),(w-5,82,709),(w+6,91,(684+z)/2),(w,90,z)],
                 [11,14,14,15,12,9,1],HAIR[k] if i%4 else LOCK[k],6)
        if k==2:
            section('Heavy plait')
            braid((0,76,831),(0,115,544),24,k)
            for s,side in SIDES:
                section(side+' brow braid')
                pipe([(s*31,-36,860),(s*46,-19,852),(s*48,19,839),(s*39,54,833),
                      (s*12,80,821)],[7,10,11,11,6],LOCK[k],7)
    else:
        for s,side in SIDES:
            section(side+' ear plait')
            braid((s*42,8,809),(s*50,26,743),8,k)
    return stance,shoulder,elbow,wrist


def braid(start,end,w,k):
    a=V(start)
    d=V(end)-a
    for i in range(3):
        points=[]
        widths=[]
        steps=10 if k==3 else 18
        for j in range(steps+1):
            u=j/steps
            r=w*(1-.41*u)*min(1.0,6*(1-u)+.07)
            t=(2 if k==3 else 4)*tau*u+tau*i/3
            points.append(a+d*u+V((r*.55*sin(t),r*.48*cos(t)+12*sin(pi*u),0)))
            widths.append(.58*r)
        pipe(points,widths,LOCK[k] if i==0 else HAIR[k],6)


def body(k,colour,collar):
    """One continuous jacket surface, with inset front and a short raised collar."""
    section('Bodice')
    rows=[(448,69,53,0,3),(469,80,61,0,5),(491,84,63),(514,79,59),
          (544,65,48),(568,56,45),(587,54,44),(612,56,47),
          (634,62,58,0,-6),(650,70,68,0,-9),(665,73,65,0,-8),
          (682,79,56,0,-3),(702,86,49),(712,76,44),(719,58,39),(725,32,32)]
    normalized=[(*r,0,0)[:5] for r in rows]
    shape(normalized,colour,32)
    section('High collar')
    shape([(709,42,38),(720,38,35),(737,32,32),(753,34,32),(756,34,32)],
          lambda i,j:WHEAT if i==3 else collar,20,warp=lambda i,a,x,y,z:
          (x,y,z-15*max(0,cos(a))**4))
    return normalized


def arms(k,s,side,shade,wide):
    _,_,shoulder,elbow,wrist,_=CUT['V'+str(k+1)+'17']
    section(side+' sleeve')
    # Longitudinal support loops bracket the elbow and wrist on a single surface.
    rows=[(462,14,15,wrist,-22),(470,14,16,wrist-1,-21),(484,15,17,wrist-2,-19),
          (509,18,19,wrist-6,-15),(524,22,22,elbow+13,-9),(543,24,25,elbow+9,-6),
          (565,23,24,elbow+4,-3),(579,21,22,elbow+2,1),(589,21,23,elbow,2),
          (601,23,24,elbow-3,3),(622,24,27,elbow-8,3),(650,27,30,shoulder+12,3),
          (675,29,33,shoulder+7,2),(695,28,32,shoulder,2),(706,22,24,shoulder-6,1),
          (712,12,16,shoulder-14,0)]
    if k!=1:
        # Keep the transition from the extended wrist to the elbow continuous.
        rows=[(z,w,d,wrist+(elbow-wrist)*(z-462)/127 if i<8 else x,y)
              for i,(z,w,d,x,y) in enumerate(rows)]
    rows=[(z,w*wide[i],d*wide[i],s*x,y) for i,(z,w,d,x,y) in enumerate(rows)]
    def fold(i,a,x,y,z):
        if k==1:
            w=max(0,wide[i]-1)*3*sin(6*a-.08*z)
            x+=w*sin(a)
            y-=w*cos(a)
        return x,y,z
    shape(rows,shade,16,warp=fold)
    section(side+' hand')
    c=SKIN[k]
    def hand(u,d,z):
        return (s*(wrist+3+.68*u-.73*d),-24+.73*u+.68*d-.094*(460-z),z)
    shape([(411,10,9,s*(wrist+3),-29),(423,14,13,s*(wrist+3),-28),
           (442,16,14,s*(wrist+3),-25),(458,14,13,s*wrist,-23),(476,9,10,s*(wrist-4),-21) if k==3 else (476,12,13,s*wrist,-22)],c,12)
    for i in range(4):
        u=(i-1.5)*7.5
        pipe([hand(u,0,427),hand(u,0,412),hand(u,1,394+3*abs(i-1)),
              hand(u,6,386+4*abs(i-1))],[4.7,4.4,4,2.8],c,6)
    pipe([hand(-7,1,446),hand(-16,3,433),hand(-20,5,419),hand(-19,8,415)],
         [7,6,5,3],c,6)
    return rows


def legs(k,s,side,dye,boot):
    stance=CUT['V'+str(k+1)+'17'][1]
    section(side+' leg')
    rows=[(40,17,18,stance,0),(68,17,20,stance,0),(94,19,21,stance,2),
          (143,24,29,stance-1,4),(180,29,34,stance-3,6),(211,29,34,stance-4,5),
          (242,26,30,stance-6,0),(264,27,30,stance-7,-3),(277,27,32,stance-7,-6),
          (292,30,35,stance-8,-4),(324,33,39,stance-11,0),(365,37,48,stance-15,0),
          (400,43,54,stance-17,1),(437,46,61,42,2),(464,43,62,41,3),
          (493,38,53,39,2),(512,31,45,36,0)]
    if not k:
        rows=[(150,22,28,58,0),(167,26,31,58,2),(176,30,33,58,0),(186,43,46,58,0),
              (211,48,56,58,1),(234,43,50,58,0),(254,53,59,58,0),(271,54,63,58,-6),
              (288,56,62,58,-9),(309,52,55,57,-4),(350,50,57,55,2),(390,48,58,53,4),
              (424,50,64,50,5),(472,44,65,44,6),(496,35,48,40,4),(511,34,49,39,5)]
    rows=[(z,w*(.85 if k>=2 else 1),d*(.85 if k>=2 else 1),s*x,y) for z,w,d,x,y in rows]
    def pleat(i,a,x,y,z):
        if not k and 3<=i<=11:
            w=sin(a*7+i*.79)*4+3*sin(a*3-i*.82)
            x+=w*sin(a)
            y-=w*cos(a)
            z+=5*sin(2*a+.13*i)
        return x,y,z
    shape(rows,dye,20 if k<2 else 12,warp=pleat)
    section(side+' shoe')
    sole=[(0,26,62,-24),(7,29,66,-24),(12,30,66,-24),(16,30,65,-23),
          (25,29,61,-21),(32,28,52,-14),(40,25,39,-8),(51,24,29,-2),(61,23,26,0),
          (72,24,27,1),(90,24,27,1)]
    sole+=[[(124,26,31,4),(159,28,34,4),(165,29,36,4),(177,29,36,4)],
           [(133,29,35,4),(180,34,40,7),(210,35,40,6),(218,36,43,4),(232,36,43,4)],
           [(120,24,31,4),(139,26,32,4)],[(119,25,31,4)]][k]
    def top(i,a,x,y,z):
        return x-s*min(0,y+8)*.10,y,z+(18*abs(sin(a)) if k==1 and i>=len(sole)-2 else 0)
    shape([(z,r,d,s*stance,y) for z,r,d,y in sole],
          lambda i,j:INK if i==0 else OUTLINE if i in (1,len(sole)-2) else boot,16,.79,warp=top)
    section(side+' fastenings')
    if k<2:
        for t in ((44,110) if not k else (68,)):
            if k:
                y=-29
                shape([(t-6,26,33,s*stance),(t+5,26,33,s*stance)],OUTLINE,14,cap=False)
            else:
                w,d,cy={44:(28,50,-11),110:(30,37,4)}[t]
                y=cy-d
                shape([(t-6,w,d,s*stance,cy),(t+5,w,d,s*stance,cy)],OUTLINE,16,.79,cap=False)
            b.buckle((s*(stance+15),y-2,t),17,12,2,s*.47)
    else:
        for i in range(4):
            for d in (-1,1):
                pipe([(s*stance-12,-24,61+12*i+d*4),(s*stance,-28,61+12*i),
                      (s*stance+12,-24,61+12*i-d*4)],1.3,OUTLINE,4)
    return rows


def facing(rows,s,coords,w,colour,back=False):
    pipe([on(rows,s*x,z,depth,back) for x,z,depth in coords],w,colour,5)


def skirt(k,dye,trim):
    """Continuous fluted skirt. Return a sampler shared with embroidery and piping."""
    broad=k==3
    rows=[(76 if broad else 103,193 if broad else 133,171 if broad else 130),
          (90 if broad else 125,192 if broad else 132,170 if broad else 129),
          (163,175 if broad else 126,160 if broad else 124),(254,149 if broad else 114,138 if broad else 115),
          (337,129 if broad else 103,122 if broad else 103),(411,113 if broad else 96,104 if broad else 91),
          (479,97,84),(503,89,72),(531,74,60),(556,62,54),(579,57,51)]
    def at(a,z,extra=0):
        w,d=b.sample(rows,z)
        f=max(0,min(1,(550-z)/441))
        ripple=f*(10*cos(a*12-.004*z)+4*cos(a*16+.002*z))
        x=(w+ripple+extra)*sin(a)
        y=-(d+ripple+extra)*cos(a)
        z+=f*f*(8*sin(a*7)+9*cos(a*4))+f**3*16*cos(a)
        return x,y,z
    section('Fluted skirt')
    skin([[at(tau*j/48,z) for j in range(48)] for z,_,_ in rows],
         lambda i,j:trim if i==0 else dye,cap=False)
    return at
