"""Snow races and evening dress. Positive X is the wearer's left side."""
from math import cos,sin,pi,tau,sqrt,exp,asin
from mathutils import Vector as V
import form
import horn_women
import horn_garden
from bear_dress import (b,SIDES,orb,pipe,band,shape,skin,section,on,xyz,sheet,petal,bloom,cord)
from bear_tailoring import leaf

CUT={
    'V120':(1.775/900,69,92,139,174,'crosswind'),
    'V220':(1.725/900,64,88,123,155,'race'),
    'V320':(1.722/900,61,83,121,154,'bench'),
    'V420':(1.789/900,55,89,129,169,'theatre')
}
SKIN=('a5623e','a65736','8e4230','c6845a')
HAIR=('322422','322021','8f2014','eeb875')
LOCK=('756054','523120','cd361a','a96b39')
INK='271d21'
GOLD='e2ad61'
CREAM='ffe7c0'
CLAY='aa602f'
LAVA='ff6512'
RUST='a62318'
RED='c41a19'
VELVET='7d101d'
BLUE='506279'
NAVY='1d2740'
SMOKE='443a37'
STONE='817062'
SHELL='bc9876'
BRASS='b57537'
COPPER='ac5020'
ROSE='732d18'


def portrait(k):
    code='V'+str(k+1)+'20'
    scale,stance,shoulder,elbow,wrist,_=CUT[code]
    # Fit the Orrek's Throat face. Keep the angular nose and ear roots.
    old=horn_women.SKIN[1],horn_women.HAIR[1]
    horn_women.SKIN[1],horn_women.HAIR[1]=SKIN[k],HAIR[k]
    try:
        horn_women.portrait(1)
    finally:
        horn_women.SKIN[1],horn_women.HAIR[1]=old
    for name in list(form._parts):
        if name.endswith((' horn',' temple wave')):
            del form._parts[name]
            continue
        vs=form._parts[name][0]
        for j,p in enumerate(vs):
            x,y,z=V(p)/b.unit
            x*=1.04 if k==0 else .97
            vs[j]=(x*scale,y*scale,z*scale)
    b.scale(scale*900,900)
    horn=['c9a077','77513b','86543a','422c26'][k]
    ridge=['99704a','573826','633c2b','231b1c'][k]
    for s,side in SIDES:
        section(side+' horn')
        # Broad at the temple, then a short constant-radius turn and a taper.
        pts=[]
        sizes=[]
        for i in range(35):
            t=i/34
            a=5.34*t-.71
            x=34+(57 if k==1 else 48)*sin(pi*.85*t)
            radius=49-28*t
            pts.append(xyz((s*x,4+radius*sin(a),841+radius*cos(a)-(19 if k==1 else 0))))
            sizes.append(b.unit*((23-17*t)*(1.12 if i%2 else 1) if i<34 else .75))
        colours=[LAVA if k==0 and j in (5,6,9,10,14) else ridge if j%2 else horn for j in range(34)]
        form.tube(pts,sizes,[c for c in colours for _ in range(9)]+[ridge,horn],9)
        section(side+' temple wave')
        for j in range(3):
            a=s*(2.5+.24*j)
            pipe([(s*3,14,885),(33*sin(a),-50*cos(a),880),
                  (49*sin(a),-55*cos(a),856),(48*sin(a),-57*cos(a),825),
                  (s*19,47,798)],[7,10,10,10,4],LOCK[k] if j==1 else HAIR[k],6)
        for j in range(6):
            a=s*(.24+.44*j)
            pipe([(s*3,-28+8*j,887),(38*sin(a),-47*cos(a),873),
                  (49*sin(a),-48*cos(a),855),(54*sin(a),-34*cos(a)+15,831),
                  (s*32,47,821)],[6,9,7,6,4],LOCK[k] if j in (1,5) else HAIR[k],6)
        if k!=3:
            section(side+' temple curl')
            for j in range(2):
                pipe([(s*(41+4*j+4*sin(11*t)), -20+7*j+5*cos(11*t),835-(74+9*j)*t)
                      for t in (0,.16,.31,.44,.55,.69,.79,.92,1)],
                     [4,4,3.8,3,3,2.4,2,1.5,.4],HAIR[k] if j else LOCK[k],5)
    if k==3:
        section('Blonde bob')
        for i in range(17):
            a=1.04+i*(tau-2.08)/16
            u=sin(a)
            v=-cos(a)
            pipe([(u*12,18+v*15,883),(u*41,v*47,877),(u*49,v*56,845),
                  (u*53+4,v*58,819),(u*52-4,v*64,789),(u*61,v*68,771),
                  (u*55+3,v*58,755+6*cos(4*a))],
                 [11,14,13,11,14,14,3],LOCK[k] if i%5==1 else HAIR[k],6)
    else:
        section('Braided knot')
        z0=777 if k==1 else 802
        orb((0,48,z0),(41,32,31),HAIR[k],14,8)
        for j in range(3):
            p=[]
            for i in range(19):
                a=tau*i/18
                t=tau*j/3+a*5
                r=36+7*cos(t)
                p.append((r*sin(a),57+10*sin(t)-10*cos(a),z0+.77*r*cos(a)))
            pipe(p[:-1],10,LOCK[k] if j==1 else HAIR[k],6,True)
    return stance,shoulder,elbow,wrist


def body(k,colour):
    section('Fitted jacket')
    rows=[(442,68,54,0,3),(463,81,62,0,4),(490,85,62),(514,79,59),
          (540,69,51),(560,59,46),(578,55,44),(597,56,46),
          (618,59,52,0,-2),(634,65,61,0,-6),(650,71,68,0,-9),(665,74,65,0,-8),
          (682,79,56,0,-3),(702,86,49),(712,76,44),(719,58,39),(725,32,32)]
    normalized=[(*r,0,0)[:5] for r in rows]
    def cut(i,a,x,y,z):
        n=round(a*32/tau)
        u=min(n,32-n)
        if k==3 and i>=6 and u<=6:
            # Put the fourth column of vertices on the sloping velvet facing.
            top=[2,10,16,22,28,33,38,41,38,32,25][i-6]
            width=normalized[i][1]
            edge=asin(top/width)
            alpha=edge*u/4 if u<=4 else edge+(u-4)*(6*pi/16-edge)/2
            x=width*sin(alpha)*(1 if n<16 else -1)
            y=normalized[i][4]-normalized[i][2]*cos(alpha)
        if i==0:
            z+=19*max(0,cos(a))**4+17*max(0,-cos(a))**4
        return x,y,z
    shape(normalized,colour,32,warp=cut)
    return normalized


def arms(k,s,side,shade,wide):
    # Reuse the continuous adult elbow rings and the sculpted five-digit hand.
    # The joint spacing in CUT belongs to this outfit.
    code='V317'
    old=horn_garden.CUT[code],horn_garden.SKIN
    horn_garden.CUT[code]=CUT['V'+str(k+1)+'20']
    horn_garden.SKIN=[SKIN[k]]*4
    try:
        rows=horn_garden.arms(2,s,side,shade,wide)
        # Recess the buried top ring of the hand into the sloped cuff.
        _,_,_,elbow,wrist,_=CUT['V'+str(k+1)+'20']
        vs=form._parts[side+' hand'][0]
        for j,p in enumerate(vs):
            x,y,z=V(p)/b.unit
            if z>=458:
                f=min(1.,(z-458)/18)
                x+=(.24*(s*wrist-x)+s*(elbow-wrist)*.112)*f
                y+=.22*(-21-y)*f
                vs[j]=tuple(xyz((x,y,z)))
        return rows
    finally:
        horn_garden.CUT[code],horn_garden.SKIN=old


def legs(k,s,side,dye,boot):
    stance=CUT['V'+str(k+1)+'20'][1]
    section(side+' leg')
    rows=[(44,17,18,stance,0),(68,17,20,stance,0),(94,19,21,stance,2),
          (143,24,29,stance-1,4),(180,29,34,stance-3,6),(211,29,34,stance-4,5),
          (229,27,31,stance-5,2),(242,26,30,stance-6,0),(257,26,29,stance-7,-3),
          (268,27,30,stance-7,-4),(277,27,32,stance-7,-6),(291,30,35,stance-8,-4),
          (307,32,37,stance-9,-2),(324,33,39,stance-11,0),(365,37,48,stance-15,0),
          (400,43,54,stance-17,1),(437,46,61,42,2),(464,43,62,41,3),
          (493,38,53,39,2),(512,31,45,36,0)]
    def cut(z):
        if k==1:return 1+.17*exp(-((z-360)/73)**2)
        return (.96,1,.83,.94)[k]
    rows=[(z,w*cut(z),d*cut(z),s*x,y) for z,w,d,x,y in rows]
    shape(rows,dye,16)
    section(side+' shoe')
    sole=[(0,26,62,stance,-24),(7,29,66,stance,-24),(12,30,66,stance,-24),
          (16,30,65,stance,-23),(25,29,61,stance,-21),(32,28,52,stance,-14),
          (40,25,39,stance,-8),(51,24,29,stance,-2),(61,23,26,stance,0)]
    if k==2:
        sole=[(z,w,d,x,y) for z,w,d,x,y in sole[:7]]+[(47,20,30,stance,-6)]
    else:
        sole+=[(72,24,27,stance,1),(90,24,27,stance,1)]
        sole+=[[(100,28,34,stance,2),(115,29,36,stance,2),(123,29,36,stance,3)],
               [(133,31,38,stance-1,4),(170,34,40,stance-3,7),
                (180,35,41,stance-3,6),(186,36,42,stance-3,5)],
               [],[(132,29,36,stance-1,4),(178,34,39,stance-3,7),(210,35,40,stance-4,5),
                   (221,36,42,stance-4,5),(225,36,42,stance-4,5)]][k]
    def profile(i,a,x,y,z):
        if k==1 and i>=len(sole)-2:
            z+=24*abs(sin(a))
        if k in (2,3) and i<6:
            z+=min(1,max(0,(y+57)/54))*(23,21,17.5,15,9,4)[i]
        return x-s*min(0,y+8)*.10,y,z
    shoe=[(z,r,d,s*x,y) for z,r,d,x,y in sole]
    trim=(SHELL,RED,BRASS,SMOKE)[k]
    shape(shoe,lambda i,j:INK if i==0 else trim if i in (1,len(sole)-2) else boot,
          16,.83,warp=profile)
    if k in (2,3):
        section(side+' heel')
        shape([(0,9,9,s*stance,18),(7,10,10,s*stance,18),(24,15,16,s*stance,17),
               (31,17,18,s*stance,11)],'bea88d' if k==3 else '683423',10,.75)
    return rows,shoe


def vine(get,extent,height,c,accent):
    """Use a surface sampler to keep the embroidery on its supporting cloth."""
    stem=[get(.13*extent*sin(pi*i/4),height*i/4) for i in range(5)]
    pipe(stem,1.4,c,4)
    for i in range(3):
        for d in (-1,1):
            leaf(stem[i],get((.12+d*(.85-.18*i))*extent,height*(.23+.24*i)),.18*extent,c)
    for d in (-1,0,1):
        leaf(stem[3],get(.33*extent*d,height*(1.17-.09*abs(d))),.19*extent,accent)
