"""Starting Signal. Cut the left shin away for the twin-leaf running spring."""
from horn_women import *


def build():
    portrait(0)
    body=trunk(0,INK)
    arms(0,'e7c018','b69121')
    legs(0)
    section('Left carbon socket')
    shape([(222,24,24,60,-2),(242,29,32,60,-2),(259,32,36,59,-3),
           (272,32,35,59,-4),(279,34,36,59,-5)],lambda i,j:'2a2022' if i>1 else b.iron,16)
    section('Left spring leaves')
    steel=form.mat('Spring steel','a49a88',.78,.31)
    for s in (-1,1):
        band([(63,-14,238),(63+8*s,4+19*s,215),(64+14*s,22+s*25,191),
              (64+15*s,22+s*28,152),(65+9*s,14+s*21,126),(66,4+s*9,95),
              (66,-2,72)],23,7,steel if s==1 else b.iron,out=(0,1,0))
    section('Left ankle joint')
    pipe([(45,-3,63),(86,-3,63)],16,b.iron,12)
    for x in (45,86):orb((x,-3,63),(5,9,9),b.brass,8,4)
    section('Raised collar')
    shape([(701,43,42),(726,36,34),(745,42,39),(749,43,40)],
          lambda i,j:'a59481' if i==2 else INK,20,cap=False)
    for s,side in SIDES:
        section(side+' racing panel')
        def flap(t,u):
            a=.57+(pi-.66)*u
            z=727-32*sin(a)**2-(289+117*sin(a)**2)*t+62*sin(3*pi*u)*t**3
            w,d,cx,cy=(*b.sample(body,z),0,0)[:4]
            return s*(w+6+43*max(0,(535-z)/200)-35*max(0,min(1,(z-575)/90))*sin(a)**2)*sin(a),cy-(d+6+35*max(0,(535-z)/200))*cos(a),z
        sheet(flap,18,16,lambda i,j:'867865' if j in (0,15) or (i+j==21) else
              '483b35' if (j>9 and i>10) or (i+j<12) else '332b29')
        cord(lambda t:flap(t,0),17,2,'b8aa91')
        cord(lambda t:flap(1,t),22,1.8,'c0ac90')
        section(side+' track stripes')
        def lapel(t,u):
            z=541+177*t
            x=s*(4+38*t+u*(37-19*t))
            return on(body,x,z,4)
        sheet(lapel,18,6,lambda i,j:'826f64' if j==5 else INK)
        cord(lambda t:lapel(t,0),18,1.3,'967d6b')
        b.buckle(on(body,s*54,701,13),13,17,2,dye=steel)
    section('Storm flap')
    sheet(lambda t,u:((1-t)*(-65+137*u)+t*18,53+14*(1-t)*sin(pi*u)+7*sin(t*4),
                       714-42*(1-u)-t*(140-38*(1-u))),8,8,lambda i,j:'977f68' if j<2 else '4c423c')


def veil(parts):
    import bpy
    ob=next(o for o in parts if o.name=='Left sleeve')
    veil=ob.data.materials[0].copy()
    veil.name='Saffron voile'
    node=veil.node_tree.nodes.get('Principled BSDF')
    node.inputs['Alpha'].default_value=.67
    veil.diffuse_color=(1,.75,.23,.67)
    veil.surface_render_method='BLENDED'
    veil.use_backface_culling=True
    ob.data.materials[0]=veil
