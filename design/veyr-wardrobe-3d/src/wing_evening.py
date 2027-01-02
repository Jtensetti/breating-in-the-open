"""Close-fitting halters for four Cloud Orchard evening variations."""
from wing_cuts import *

SIZES.update({'V119':(1.758,162,69),'V219':(1.776,154,49),
              'V319':(1.724,177,49),'V419':(1.802,178,54)})
WING_HUES.update({'V119':DARK,'V219':'69412c','V319':'213351','V419':'82251c'})
OLIVE='51562b'
INK='28212a'
TANGERINE='f47927'
RUBY='892436'
TEAL='195858'
AWNING='dfa051'
INDIGO='233967'
AZURE='465c8c'
CORAL='de644a'
PALE='ffdab9'
ROSE='f5a083'
CLARET='9c201d'
GOLD='f7bc6c'


def brass():
    return form.mat('Burnished clasp','dea14d',.62,.39)


def halter(code,skin,hair,dye,hem,trouser,shoe,welt):
    face(skin,hair)
    rows,_=body(code,skin,skin,lambda *_:skin,trouser,shoe,welt)
    p,f,c,_=form._parts[UPPER]
    # The armholes share their loops with the fitted back and bare arms.
    # Place the neckline edges on narrow surface strips above the same grid.
    for i,face_ids in enumerate(f):
        if max(face_ids)>=294:continue
        x,y,z=sum((V(p[j]) for j in face_ids),V())/len(face_ids)
        if y>0 and z>max(hem,594) and abs(x)<48:c[i]=dye
        if code=='V319' and z<=640:c[i]=dye
        if code=='V119' and z>=hem and z<651:c[i]=dye
    for s,side in SIDES:
        section('Halter')
        def edge(v,z,extra=2.7):
            t=ease((z-hem)/(705-hem))
            u=ease((z-692)/57)
            inner=.046+(.31 if code=='V119' else .41)*t
            outer=(1.34 if code=='V319' else .54)+(.60 if code!='V319' else -.13)*t
            a=inner+(outer-inner)*v+u*(.24+.09*v)
            return ellipse(rows,s*a,z,extra+1.6*sin(pi*v))
        heights=[hem]+[z for z,*_ in rows if z>hem]
        patch([[edge(j/6,z) for j in range(7)] for z in heights],
              lambda i,j:dye if j!=4 or code=='V119' else
                    {'V219':'296761','V319':'304677','V419':'b3291e'}[code])
        for v in (0,1):
            stripe([edge(v,z,3.8) for z in heights],1.7 if not v else 1.4,
                   dye if code=='V119' else GOLD,4)
        section('Harness')
        stripe([edge(.7,739),(s*33,-11,748),(s*35,9,747),
               (s*42,36,727),(s*42,48,707),(s*35,54,677),(s*30,50,646),
               (s*23,49,618)],7.4,dye,6)
    return rows


def fasteners(rows,count,dye,base=592,step=22):
    section('Rib fasteners')
    for s,side in SIDES:
        for i in range(count):
            z=base+step*i
            stripe([ellipse(rows,s*a,z,3) for a in (.83,1.08,1.35,1.58,1.86,2.1,2.49)],
                   3.2,dye,4)
            x,y,z=ellipse(rows,s*1.265,z,7)
            stripe([(x+s*3*cos(a),y+7*cos(a),z+6*sin(a)) for a in
                    [tau*j/10 for j in range(10)]],2,brass(),4,True)
            ball((x,y,z),3.7,brass(),6,3)


def curls(shades,n=7):
    section('Crown')
    for j in range(17):
        a=tau*j/17
        z=845+13*cos(3*a)+17*cos(a)
        ball((48*sin(a),15-43*cos(a),z),(15,14,20),shades[j%len(shades)],n,4)
    for j in range(13):
        a=tau*j/13
        ball((34*sin(a),14-33*cos(a),883+9*cos(5*a)),(15,15,12),shades[j%len(shades)],n,4)


def back_stem(dye):
    section('Back embroidery')
    for s,side in SIDES:
        foil([(s*3,56,618),(s*14,56,643),(s*13,57,665),(s*5,57,678),
              (s*11,53,705),(s*21,46,723)],2,dye)
        for z,x in ((641,14),(666,12),(688,7),(707,12)):
            leaf((s*x,55 if z>685 else 58,z),(s*13,-1,18),dye)


def liner(colour,hem):
    """The stage briefs share the hip and thigh loops under the split skirts."""
    p,f,c,_=form._parts[LOWER]
    for j,face_ids in enumerate(f):
        z=sum(p[i][2] for i in face_ids)/len(face_ids)
        if hem<z<505:c[j]=colour


def fitted_root(code):
    """Build the joint-looped motion copy while keeping the published standing study intact."""
    from mathutils import Matrix
    from importlib import import_module
    from surface import prepare
    bpy.ops.wm.read_factory_settings(use_empty=True)
    form.reset()
    import_module('evening_'+code.lower()).build()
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
