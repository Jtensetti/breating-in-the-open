"""Tailoring for the inspector, crosswind rider and tea server."""
from wing_cuts import *
SIZES.update({'V103':(1.742,172,54),'V203':(1.798,151,53),'V403':(1.736,192,43)})
WING_HUES.update({'V103':'a53420','V203':GREEN,'V403':BRASS})
ORANGE='e2652b'
COPPER='9d381f'
INDIGO='302e59'
ROSE='e7a784'
LILAC='ab87a1'
VIOLET='674169'
TEAL='2c5751'
FLAX='f2c774'


def tuck(s,code,height):
    """Compress the concealed calf into the shaft, returning to full width above the rim."""
    points=form._parts[LOWER][0]
    centre=s*SIZES[code][2]
    for i,(x,y,z) in enumerate(points):
        if x*s<=0 or z>height+16:
            continue
        t=ease((height+16-z)/21)
        points[i]=(centre+(x-centre)*(1-.36*t),y*(1-.49*t)+t,z)


def boot(s,side,code,height,shade,trim):
    if height>160 or code=='V111':
        tuck(s,code,height)
    section(side+' shoe')
    x=s*SIZES[code][2]
    loft([(40,23,24,x,0),(61,25,26,x,0),(min(90,height*.76),24,28,x,1),
          (height*.88,33,38,x,2),(height,34,41,x,1)],
         shade,14)
    ring_at(x,1,height,34,41,3,trim)
    for i in range(2):
        stripe([(x+s*(5+j*7),-35+i*14,36+i*7-1.6*j*j) for j in range(-3,4)],3,trim,5)


def pleat(name,top,bottom,w,d,col,rise=0,fold=6):
    section(name)
    grid([[(sin(a)*(w*t+83*(1-t)+fold*t*cos(20*a)), -cos(a)*(d*t+69*(1-t)+fold*t*cos(20*a)),
            top+(bottom-top+rise*cos(a)+6*sin(10*a))*t)
           for a in [tau*i/60 for i in range(60)]]
          for t in (0,.12,.43,.70,.92,1)],col,cap=False)


def heel(s,side,code,height,shade,trim):
    if height>160:
        tuck(s,code,height)
    del form._parts[side+' shoe']
    section(side+' shoe')
    x=s*SIZES[code][2]
    shapes=[(-94,2,4,4),(-80,15,11,8),(-56,24,17,13),(-36,23,20,20),
            (-26,22,22,31),(-12,21,24,46),(8,21,23,58),(23,19,22,61),(27,9,13,63)]
    grid([[(x+s*(w*sin(tau*j/12)-y*.13),y,max(0,z-d*cos(tau*j/12)))
           for j in range(12)] for y,w,d,z in shapes],shade)
    loft([(0,4,5,x,16),(7,5,6,x,16),(36,5,6,x,13),(56,12,13,x,10)],trim,9)
    loft([(47,22,29,x,-4),(68,23,26,x,1),(height-12,27,24,x,1),
          (height,32,31,x,2)],shade,13)
    ring_at(x,2,height,32,31,2,trim)
    for k in range(2):
        foil([(x+s*22*sin(a),-27*cos(a),68+9*k+5*sin(a)) for a in (-1.6,-.9,0,.9,1.6)],3,trim)


def fitted_root(code):
    """Build the joint-looped motion copy while keeping the published standing study intact."""
    from mathutils import Matrix
    from importlib import import_module
    from surface import prepare
    bpy.ops.wm.read_factory_settings(use_empty=True)
    form.reset()
    import_module('work_'+code.lower()).build()
    group=bpy.data.collections.new(code+' Orchard fitting')
    bpy.context.scene.collection.children.link(group)
    parts=form.finish(group)
    wings=[o for o in parts if o.name.endswith(' wing')]
    assert len(wings)==4
    prepare([o for o in parts if o not in wings])
    for o in wings:o.data.uv_layers.new()
    bake(parts)
    root=bpy.data.objects.new(code,None)
    root['plate']=code
    group.objects.link(root)
    lo=min(p.co.z for o in parts for p in o.data.vertices)
    for o in parts:
        centre=sum((V(b) for b in o.bound_box),V())/8
        o.data.transform(Matrix.Translation(-centre))
        o.parent=root
        o.location=centre-V((0,0,lo))
    bpy.context.view_layer.update()
    return root
