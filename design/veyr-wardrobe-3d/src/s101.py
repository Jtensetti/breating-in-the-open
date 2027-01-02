"""S101 · The Current Runner."""
from elf_summer import *
from v118 import arm

SEA='13fafa'
PULL='ffbc04'


def lights(parts):
    import bpy
    harness=next(ob for ob in parts if ob.name=='Guide light')
    lamp=bpy.data.materials.new('Guide light')
    lamp.use_nodes=True
    shader=lamp.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value=(.01,.75,.66,1)
    shader.inputs['Emission Color'].default_value=(.015,.82,.83,1)
    shader.inputs['Emission Strength'].default_value=1.
    harness.data.materials[0]=lamp


def crown():
    section('White curls')
    for i in range(57):
        a=tau*i*.618
        r=min(1.,.18+i*.016)
        c=(1.06 if cos(a)>.39 else 1.5)*r
        p=V((45*sin(a)*sin(c),7-54*cos(a)*sin(c),845+49*cos(c)))
        orb(p,(10,12,11),CREAM if i%4 else MILK,7,4)
        if i%3==0:
            pipe([p+V((sin(a)*11+cos(a)*6*cos(t),-cos(a)*11+sin(a)*6*cos(t),7*sin(t)))
                  for t in (0,1.3,2.6,3.8,5.1)],2.3,MILK,4)
    section('Nape drop')
    orb((0,47,795),8,JADE,7,4)
    for i in (-1,1):
        pipe([(0,47,793),(i*4,50,768),(i*8,58,739),(i*13,62,714)],[2.5,2.4,1.8,.4],GOLD)
    section('Ear drops')
    pipe([(-44,-9,811),(-48,-14,789),(-47,-21,766)],1.9,b.brass)
    orb((-47,-21,770),(5,6,8),JADE,8,4)


def straps():
    for s,side in SIDES:
        section('Y harness')
        pts=[(0,60,604),(0,64,657),(s*26,59,681),(s*59,40,712),
             (s*66,14,726),(s*66,-16,725),(s*62,-42,708),(s*58,-55,679)]
        band(pts,30,10,BLACK,out=(0,1,.65))
        band([(s*58,-56,688),(s*68,-55,651),(s*66,-40,620),(s*42,-45,575)],18,5,BLACK)
        buckle((s*61,-57,688),22,23,3,dye=b.iron)
        section('Guide light')
        knots=[(x,y+(6 if y>0 else -6),z+(6 if z>709 else 0)) for x,y,z in pts]
        band(knots[1:],16,5,SEA,out=(0,1,.65))
        section('Pocket straps')
        band([(s*70,-26,530),(s*65,-39,508),(s*50,-61,486)],10,4,'5e5853')
        pipe([(s*59,-54,503),(s*58,-57,481)],3,PULL)
    section('Guide light')
    band([(0,68,599),(0,70,657)],17,6,SEA)
    section('Y harness')
    band([(0,60,566),(0,60,627)],31,10,BLACK)
    form.box(xyz((0,67,566)),xyz((42,16,50)),BLACK)
    buckle((0,77,566),28,32,4,dye=b.iron)
    pipe([(0,81,572),(0,82,554)],3,PULL)
    shape([(543,69,55),(550,69,57),(577,64,52)],BLACK,24)


def puffs():
    for s,side in SIDES:
        section(side+' gathered cuff')
        rings=[(526,35,37,145,-14),(535,37,40,143,-11),
               (546,34,37,140,-9),(557,46,48,140,-9),(567,42,42,138,-8),
               (577,38,38,137,-6),(588,51,48,135,-6),(604,45,43,130,-5),
               (611,39,39,127,-2),(620,46,47,125,-1),(633,44,45,116,-1),
               (649,41,43,107,-1)]
        def fold(i,a,x,y,z):
            f=4*sin(5*a+.6*i)
            return x+f*sin(a),y-f*cos(a),z+4*sin(4*a+.34*i)+6*sin(a)*s
        def silk(i,j):
            if i<2:return 'b49e81' if j%2 else CREAM
            if (i+j*3)%11==1:return 'a28ca1'
            if (i+j*7)%11==2:return '8da59c'
            return MILK if i in (3,6,9) else CREAM
        shape([(z,r,d,s*x,y) for z,r,d,x,y in rings],silk,18,warp=fold,cap=False)
        section(side+' yellow tabs')
        for q in (-1,1):
            x=s*(139+q*24)
            y=-47+4*q
            band([(x-6*s,y+7,606),(x,y-4,588),(x+s*4,y,555)],7,4,b.iron)
            pipe([(x-6*s,y+1,606),(x,y-9,588),(x+s*4,y-4,555),
                  (x+s*11,y-6,526),(x+s*17,y-5,535),(x+s*4,y-4,555)],2.4,PULL)
        section(side+' hip return')
        band([(0,55,563),(s*36,55,554),(s*79,41,553),(s*115,19,577)],38,8,CREAM,out=(0,1,0))


def footwear():
    for s,side in SIDES:
        x=s*86
        section(side+' shoe')
        shape([(3,24,44,x,-12),(9,27,45,x,-12),(17,28,47,x,-12),
               (36,27,46,x,-11),(53,24,32,x,-4),(68,22,25,x,0)],lambda i,j:BLACK if i==0 else CREAM,14,.72)
        for q,pad in ((-1,'inner pad'),(1,'outer pad')):
            w=12 if q<0 else 17
            key=side+' '+pad
            section(key)
            xx=x+s*q*(w+2)
            shape([(0,w-2,34,xx,-66),(6,w,36,xx,-66),(11,w,35,xx,-66),
                   (25,w-1,33,xx,-65),(32,w-3,26,xx,-57),(36,w-6,16,xx,-49)],
                  lambda i,j:BLACK if i<2 else MILK,12,.62)
        section(side+' ankle strap')
        shape([(53,25,30,x,-3),(63,24,29,x,-3)],BLACK,14,cap=False)
        band([(x,-27,62),(x,-46,42),(x,-66,33)],8,4,BLACK)
        buckle((x,-32,58),12,11,2,dye=b.iron)


def gaiters():
    for s,side in SIDES:
        section(side+' runner patch')
        for z,r in [(98,57),(208,75),(323,112)]:
            p=s*(86-44*max(0,(z-160)/265))
            for q in (-1,1):
                def patch(t,u):
                    w=16*sin(pi*(.01+.98*t))**.81
                    return p+(u-.5)*2*w+s*(.31-t)*15,q*87,z+t*r
                sheet(patch,6,5,lambda i,j:'625f67' if j in (0,4) else '917d69' if i in (0,3) else '796572' if j==2 else '697774')
        press(side+' runner patch',side+' leg',2.4)
        section(side+' leg zip')
        for z,h in ((75,84),(389,56)):
            for q in (-1,1):
                x=s*(102 if z==75 else 78)
                points=[(x,q*78,z+i*h/4) for i in range(5)]
                band(points,8,3,BLACK)
                pipe([(x,q*91,z+h),(x,q*93,z)],2.4,PULL)
        press(side+' leg zip',side+' leg',3.3)


def build():
    start(0)
    crown()
    bodice(0,BLACK,548,True)
    arms(0)
    arm()
    legs(0)
    gaiters()
    straps()
    footwear()
    puffs()

    # A little more abduction leaves room for the open collar of the
    # gathered sleeve on the inside of the mechanical arm.
    for name in ('Left sleeve','Right sleeve','Upper casing','Shoulder cup','Mechanical root',
                 'Left gathered cuff','Right gathered cuff'):
        pts=form._parts[name][0]
        for j,p in enumerate(pts):
            x,y,z=V(p)/b.unit
            f=max(0,min(1,(z-591)/45))*max(0,min(1,(717-z)/44))
            pts[j]=tuple(xyz((x+copysign(17*f,x),y,z)))
