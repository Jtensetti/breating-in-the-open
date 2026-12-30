"""Dry Nave. Two fitted hood states share one pattern and one editable mesh."""
from form import *
from fox_men import SIDES, grid, stripe, profile, patch
import form

SKIN='28203c'
BONE='f6dcb1'
RIDGE='fff0c9'
EDGE='b88651'
PATTERN={
    413:('c68225','8e3622',56,3,111),
    423:('9c3520','e6a658',52,3,130),
    433:('efcfaa','a75443',49,4,120),
    443:('ebb128','b5692f',54,3,108)}
HOOD='Folding hood'


def head(code):
    cloth,trim,w,ridges,depth=PATTERN[code]
    section('Throat')
    loft([(686,32,31),(715,30,30),(751,28,30),(781,37,43)],SKIN,24)
    section('Night crown')
    ball((0,3,819),(62,65,75),SKIN,48,30)
    for s,side in SIDES:
        ball((s*61,2,804),(10,10,19),SKIN,16,10,(.3,s*.3,0))
        ball((s*65,-4,804),(5,5,11),'503548')
    for i in range(255):
        a=i*2.39996+code
        b=acos(1-2*(i+.5)/255)
        if cos(a)>.6:continue
        ball((62*sin(a)*sin(b),3-65*cos(a)*sin(b),819+75*cos(b)),
             .75+1.25*(i%11==0),['be884d','82637a','ffd88b'][i%3],6,4)
    section('Mask lining')
    loft([(739,4,5,0,-52),(758,24,17,0,-48),(793,w-9,24,0,-44),
          (826,w,25,0,-42),(861,w-8,20,0,-39),(889,15,12,0,-35)],'191329',36)
    section('Shell mask')
    rows=[(738,2,3,0,-61),(746,15,12,0,-57),(775,w*.66,28,0,-53),
          (803,w*.92,38,0,-51),(830,w,40,0,-48),(849,w*.97,39,0,-45),
          (871,w*.74,29,0,-44),(888,w*.38,15,0,-41),(893,2,3,0,-38)]
    def face(x,z,d=0):
        width,h,_,y=profile(rows,z)
        return (x*width,y-h*sqrt(max(0,1-x*x))-d,z)
    for s,side in SIDES:
        def eye(t,k,d=0):
            slope={413:12,423:4,433:3,443:11}[code]
            return face(s*(.19+.595*t),801+slope*t+(k-.5)*(24 if code in (423,433) else 19)*sin(pi*t)**.62,d)
        for k in (0,1):
            def panel(u,v):
                z=eye(max(0,min(1,(u-.19)/.595)),k)[2]
                return face(s*u,z+((893 if k else 738)-z)*v)
            patch([[panel(i/40,j/22) for i in range(41)] for j in range(23)],BONE)
            patch([[eye(i/32,k,-d) for i in range(33)] for d in (0,5)],EDGE)
            stripe([eye(i/32,k,.2) for i in range(33)],1.9 if k else 1.3,RIDGE,7)
        stripe([face(s,z) for z in range(738,894)],1.7,EDGE,6)
        for j in range(ridges):
            def brow(t):
                z=826+12*j+(13 if code!=443 else 8)*(1-t**2)+(-8*cos(6*t) if code==443 else 0)
                return face(s*t*.92,z,1)
            stripe([brow(i/27) for i in range(28)],[3.6-2.9*(i/27)**3 for i in range(28)],RIDGE,8)
            stripe([Vector(brow(i/27))+Vector((0,.6,-3.1)) for i in range(26)],1.05,EDGE,6)
        section(side+' obsidian eye')
        patch([[eye(i/32,k/8,-4.7) for i in range(33)] for k in range(9)],'090719')
        p=Vector(eye(.45,.5,-3.7))
        ball(p,(4,2,4),'228499')
        ball(p+Vector((0,-2,0)),2.3,'79ebff')
        ball(p+Vector((-1,-3,1)),1.02,'ffffff')
        section('Shell mask')
    stripe([face(0,z,1) for z in range(741,834,3)],1.9,RIDGE)
    section(HOOD)
    hood(code,False)
    global lowered
    up=form._parts.pop(HOOD)
    hood(code,True)
    lowered=form._parts.pop(HOOD)[0]
    form._parts[HOOD]=up
    return SKIN


def hood(code,down):
    cloth,trim,w,_,depth=PATTERN[code]
    def pt(a,t,h=0):
        ca,sa=cos(a),sin(a)
        wave=3*sin(7*a+6*t)+2*sin(12*a-7*t)
        b=(1-ca)*.5
        if down:
            radius=68+20*sin(pi*t)+wave+h
            return (sa*radius,-ca*radius+34*b*t,708+14*t+b*(39*t-12)+5*sin(t*pi*5+a*2))
        # Trace from the neckline over the crown to the opening.
        path=[(0,-62,68,700,721,68),(.18,-70,depth*.84,705,793,80),
              (.36,-74,depth,708,865,85),(.56,-77,depth*.74,710,906,86),
              (.76,-80,21,713,922,82),(1,-73,-46,718,910,71)]
        front,back,low,high,r=profile(path,t)
        if code==443:r+=13*sa**2*max(0,-ca+.45)*t
        if code==433:r-=3
        return (sa*(r+wave+h),front*(1-b)+back*b+wave*b-h*ca,
                low*(1-b)+high*b+wave*b+h*b)
    grid([[pt(i*tau/56,j/36) for i in range(56)] for j in range(37)],cloth,cap=False)
    for t,r,c in [(1,4,cloth),(.961,2,trim),(.934,2.1,cloth)]:
        stripe([pt(i*tau/72,t,1) for i in range(72)],r,c,7,True)
    for i in range(44):
        stripe([pt(tau*(i+u)/44,.95+u*.026,2.4) for u in (0,.58)],1.2,'ffdfa0',5)
    stripe([pt(pi,i/40,2) for i in range(41)],2,trim,6)


def fit_hood(parts):
    obj=next(o for o in parts if o.name==HOOD)
    obj.shape_key_add(name='Basis')
    key=obj.shape_key_add(name='Lowered')
    if len(key.data)!=len(lowered):raise ValueError('Hood topology changed')
    scale=obj.data.vertices[0].co.y+obj.location.y
    scale/= -62
    for v,p in zip(key.data,lowered):
        v.co=Vector(p)*scale-obj.location
    key.value=0.0
    add_mid(obj)


def add_mid(obj):
    """Open the rim above the crown before bringing it down to the shoulders."""
    keys=obj.data.shape_keys.key_blocks
    mid=obj.shape_key_add(name='Clearance',from_mix=False)
    scale=(obj.data.vertices[0].co.y+obj.location.y)/-62
    for v,a,b in zip(mid.data,keys['Basis'].data,keys['Lowered'].data):
        p=(a.co+obj.location)/scale
        q=(b.co+obj.location)/scale
        w=max(0,min(1,(p.z-716)/172))
        x=(p.x+q.x)*.5*(1+.37*sin(w*pi))
        y=(p.y+q.y)*.5+w*(100-.42*p.y)
        z=.53*p.z+.47*q.z+80*w*w
        v.co=Vector((x,y,z))*scale-obj.location
    mid.value=0.0
