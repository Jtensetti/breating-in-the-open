"""Hornfolk workers from Orrek's Throat. Positive X is the wearer's left."""
from math import cos,sin,pi,tau,sqrt,exp
from mathutils import Vector as V
import form
import horn_snow as snow
from horn_snow import b,SIDES,orb,pipe,band,shape,skin,section,on,xyz,sheet,petal,bloom,cord,leaf,vine
from bear_tailoring import patch,plate

# Scale, ankles, shoulders, elbows, wrists, action.
CUT={
    'V105':(1.775/900,84,108,149,197,'points'),
    'V205':(1.792/900,65,91,127,162,'cast'),
    'V305':(1.707/900,81,106,163,211,'sort')
}
SKIN=('a6603c','c58155','b7704a')
HAIR=('e1c49b','832a19','766861')
LOCK=('fff0ca','b1431b','cebbac')
CREAM='f2d3ab'
STRAW='d2a369'
GOLD='e1a95e'
LINEN='c5a380'
OCHRE='986433'
RUST='84231e'
RED='b13720'
PINE='62612e'
COAL='302420'
INK='241d1c'
SPICE='c64b13'
FELT='6c5a4f'
CLOUD='a08774'
BARK='52362b'
STEEL='aba89f'


def portrait(k):
    code='V'+str(k+1)+'05'
    scale,stance,shoulder,elbow,wrist,_=CUT[code]
    old=snow.SKIN,snow.HAIR,snow.LOCK,snow.CUT['V220']
    snow.SKIN=[SKIN[k]]*4
    snow.HAIR=[HAIR[k]]*4
    snow.LOCK=[LOCK[k]]*4
    snow.CUT['V220']=CUT[code]
    try:
        snow.portrait(1)
    finally:
        snow.SKIN,snow.HAIR,snow.LOCK,snow.CUT['V220']=old
    for name in list(form._parts):
        if (k!=2 and name=='Braided knot') or (k==0 and name.endswith(' temple curl')):
            del form._parts[name]
            continue
        vs=form._parts[name][0]
        for j,p in enumerate(vs):
            x,y,z=V(p)/scale
            if name.endswith(' horn'):
                x*=.91 if k==1 else 1.03
                y+=6
                z-=5 if k==0 else 0
            elif name!='Nape':
                x*=1.17 if k!=1 else 1.02
                if k==2:z=835+.97*(z-835)
            vs[j]=(x*scale,y*scale,z*scale)
    if k==0:
        section('Short crest')
        orb((0,35,834),(47,30,39),HAIR[k],13,6)
        for i in range(-4,5):
            pipe([(i*6,-42,856),(i*7,-42,873),(i*6,-23,887-abs(i)),
                  (i*6,7,899-3*abs(i)),(i*6+5,18,903-5*abs(i))],
                 [4,7,9,6,.5],LOCK[k] if i%2 else HAIR[k],5)
    if k==1:
        section('Copper fall')
        orb((0,39,835),(41,29,39),HAIR[k],12,6)
        for i in range(-6,7):
            line=[]
            for j in range(13):
                t=j/12
                a=i*.76+3*tau*t
                line.append((i*(6+5*sin(2*t))+8*sin(a),44+63*sin(1.83*t)-i*i*.53+8*cos(a),
                             862-(287-12*abs(i)+8*sin(i))*t))
            pipe(line,[9,15,16,16,13,14,14,14,12,10,9,7,.6],
                 HAIR[k] if i%3 else LOCK[k],6)
    if k==2:
        section('High plait')
        for s in (-1,0,1):
            line=[]
            for i in range(16):
                t=i/15
                a=3*tau*t+tau*s/3
                line.append((14*sin(a),35+42*sin(1.55*t)+8*cos(a),888-92*t))
            pipe(line,11,LOCK[k] if s<0 else HAIR[k],6)
    return stance,shoulder,elbow,wrist


def body(k,dye):
    section('Fitted jacket')
    rows=[(442,68,54,0,3),(463,81,62,0,4),(490,85,62),(514,79,59),
          (540,69,51),(560,59,46),(578,55,44),(597,56,46),
          (618,59,52,0,-2),(634,65,61,0,-6),(650,71,68,0,-9),(665,74,65,0,-8),
          (682,79,56,0,-3),(702,86,49),(712,76,44),(719,58,39),(725,32,32)]
    w,d=((1.25,1.1),(1.13,1.08),(1.48,1.32))[k]
    rows=[(z,w*x,d*y,u,v) for z,x,y,u,v in [(*r,0,0)[:5] for r in rows]]
    shape(rows,dye,32,warp=lambda i,a,x,y,z:(x,y,z+22*abs(cos(a))**4 if i==0 else z))
    return rows


def arms(k,s,side,c,wide):
    old=snow.SKIN,snow.CUT['V220']
    snow.SKIN=[SKIN[k]]*4
    snow.CUT['V220']=CUT['V'+str(k+1)+'05']
    try:
        return snow.arms(1,s,side,c,wide)
    finally:
        snow.SKIN,snow.CUT['V220']=old


def legs(k,s,side):
    section(side+' leg')
    d=CUT['V'+str(k+1)+'05'][1]
    rows=[(59 if k==0 else 44,17,18,d,0),(68,17,20,d,0),(95,19,21,d,2),(109,24,26,d,4),
          (132,26,30,d-1,4),(156,28,34,d-1,5),(181,31,35,d-3,6),(211,31,36,d-4,5),
          (241,27,30,d-6,1),(260,26,30,d-7,-3),(276,27,32,d-7,-6),
          (291,30,35,d-8,-4),(323,34,41,d-11,0),(351,38,47,d-13,1),
          (386,42,52,d-15,1),(416,44,55,d-17,2),(437,46,58,46,2),
          (465,43,61,43,3),(492,38,53,39,2),(511,31,45,36,0)]
    def cut(i,a,x,y,z):
        if k==0 and 4<=i<=14:
            q=8*sin(5*a+1.49*i)+5*sin(3*a-i)
            x+=q*sin(a)
            y-=q*cos(a)
            z+=6*sin(3*a+.76*i)
        return x,y,z
    def width(i):
        if k==0:return [1,1.08,1.19,1.29,1.98,2.38,2.16,1.98,1.93,1.94,
                        1.83,1.74,1.58,1.48,1.27,1.17,1.1,1.15,1.28,1.24][i]
        return 1.09 if k==1 else 1.34
    rows=[(z,w*width(i),h*width(i),s*x,y) for i,(z,w,h,x,y) in enumerate(rows)]
    shape(rows,lambda i,j:COAL if k!=1 or j%3 else '382b28',16,warp=cut)
    return rows
