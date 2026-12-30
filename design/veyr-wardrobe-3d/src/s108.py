"""Ice Hotel hostess. Inlaid cyan Y, amber guide line and quilted shell."""
from bear_dress import *


def build():
    dark='372321'
    red='9d211f'
    head(0,(dark,'503731','231619','b28a68'),900,2.13,49)
    lower(0,'5a3732',FLAX,'342527',86)
    body=torso(0,red,INK,dark)
    skirt(0,red,'64151b','c95438',101,166,135,411,dark)
    section('Gloss collar')
    def edge(t,u):
        a=.49+u*(tau-.98)
        return (99+9*t)*sin(a),-(92+8*t)*cos(a),684+t*(97-16*cos(a))
    sheet(edge,8,36,lambda i,j: INK if i in (0,7) else 'cd352c' if i in (2,6) else red)
    for t in (0,1):
        cord(lambda u:edge(t,u),34,4,'6d1617')
    section('Glacier spectacles')
    for s,side in SIDES:
        cord(lambda u:(s*26+19*cos(tau*u),-83,851+12*sin(tau*u)),14,2.2,'ffc71e')
        pipe([(s*44,-83,852),(s*61,-46,854),(s*73,-11,860)],2.3,'ffb119')
    pipe([(-7,-83,851),(0,-86,855),(7,-83,851)],2.3,'ffb119')
    section('Storm zip')
    for s,side in SIDES:
        cord(lambda t:on(body,s*(4+67*t*t),617+113*t,5),10,6,'411c1c')
    cord(lambda t:on(body,0,505+117*t,6),10,6,INK)
    cord(lambda t:on(body,0,510+95*t,12),11,2.5,FLAX)
    section('Waxed belt')
    shape([(z,w,d) for z,w,d in [(606,122,113),(610,123,116),(631,136,127),(634,132,127)]],INK,26,cap=False)
    orb((0,-129,619),(20,6,18),FLAX)
    for s,side in SIDES:
        section(side+' rescue strap')
        strap=[(s*58,-114,618),(s*73,-109,661),(s*89,-80,704),(s*99,-43,722),
               (s*106,0,732),(s*92,61,721),(s*69,96,690),(s*5,128,647)]
        band(strap,28,8,'292029',out=(s,0,0))
        for x,y,z in (strap[0],strap[2]):
            orb((x,y-6,z),(11,6,11),'996539',8,4)
        section(side+' forearm plate')
        shape([(z,w,d,s*x,y) for z,w,d,x,y in [(466,39,42,190,-19),(479,41,46,190,-19),
               (523,56,61,185,-13),(551,57,62,179,-6),(568,52,55,178,-3)]],
              lambda i,j:CREAM if (i+j)%3 else 'd5bda9',14,cap=False)
        pipe([(s*196,-64,481),(s*202,-72,526),(s*212,-57,552)],4,INK)
        section('Amber strips')
        pipe([(s*210,-68,487),(s*218,-77,526)],2.4,'ffba45')
        section('Cyan guidance')
        pipe([(s*69,-118,655),(s*89,-88,704),(s*103,-44,732),(s*105,1,740),
              (s*96,61,727),(s*73,99,695),(0,132,643)],7,'4afaff',7)
    section('Cyan guidance')
    pipe([(0,132,644),(0,121,621),(0,99,595),(0,93,562)],7,'4afaff',7)
    section('Amber strips')
    for z in range(129,526,51):
        if 353<=z<=449:continue
        cord(lambda t:(0,108+34*sin((534-z-t*35)/433*pi*.5),z+t*35),5,3.8,'ffba45')

    clearance(14)

def lights(parts):
    import bpy
    for name,color in [('Cyan guidance',(0.04,.81,1,1)),('Amber strips',(1,.34,.036,1))]:
        part=next(o for o in parts if o.name==name)
        mat=bpy.data.materials.new(name)
        mat.use_nodes=True
        shader=mat.node_tree.nodes.get('Principled BSDF')
        shader.inputs['Base Color'].default_value=color
        shader.inputs['Emission Color'].default_value=color
        shader.inputs['Emission Strength'].default_value=1
        part.data.materials[0]=mat
