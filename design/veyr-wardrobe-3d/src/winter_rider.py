"""Close mesh of the Lord of the Winter Trail, V212.

Resample only the riding panels and boot bindings from the garment pattern.
The armature, clip timing, panel bones and bead chains stay with Variant.
"""

from math import sin, cos, pi, tau
import bpy
import form
from fox_men import SIDES, grid, patch, ellipse, metres
import v212 as pattern

# Preserve the crest and outer fur sections. Give the carved face more of
# the budget than in the previous 32,957-triangle export.
BUDGET = {
    'Back tab': 208, 'Breast embroidery': 298, 'Brow ridges': 226,
    'Crimson doublet': 572, 'Diagonal closure': 397, 'Embroidered cap': 456,
    'Face lining': 116, 'Freckles': 76, 'Fur brim': 696, 'Gold tree': 717,
    'Night crown': 120, 'Porcelain': 344, 'Raised collar': 573,
    'Seat': 96, 'Nape': 74,
    'breeches': 240, 'fitted sleeve': 346, 'fur tips': 834,
    'gold scrolls': 1016, 'hand': 273, 'lens': 164, 'shoulder': 216,
    'sleeve braid': 459, 'small ear': 53, 'trail boot': 318,
    'turquoise drops': 460,
}


def panel(s, side):
    """Sample the original split cut with extra rows along both gold borders."""
    form.section(side+' saddle skirt')
    rows=[(82,162,165,0,50),(140,168,158,0,36),(213,145,141,0,24),
          (332,115,113,0,9),(405,104,97,0,0),(468,95,84,0,0),
          (515,79,67,0,0),(549,62,52,0,0)]

    def cut(t,u):
        front=.05+.47*t**1.12
        rear=pi-.05-.23*t**.9
        angle=s*(front+u*(rear-front))
        z=549-t*(349+97*sin(u*pi)+53*u+25*u*u+8*sin(3*pi*u))
        return ellipse(rows,angle,z,2.4*sin(10*angle+2*t))

    # Real bands on one continuous skin keep gold edges attached as the
    # rider's thighs spread. The borders share vertices with the coat.
    across=[0,.011,.036,.048]+[.09+.82*i/20 for i in range(21)]+[.952,.964,.989,1]
    along=[.916*i/20 for i in range(21)]+[.948,.958,.989,1]

    def dye(i,j):
        d=min(j,len(across)-2-j)
        if i in (21,23) or d in (0,2):
            return pattern.BRASS
        if i==22 or d==1:
            return pattern.EDGE
        return pattern.COAT
    patch([[cut(t,u) for u in across] for t in along],dye)


def bindings(s,side):
    """A continuous wrap, with a folded lip winding around the calf eight times."""
    form.section(side+' leg wraps')
    def edge(j,v,offset):
        t=j/13
        a=t*tau
        r=t*.98
        x=58-.4*r
        y=-(27+1.84*r+offset)*cos(a)
        return s*(x+(23+1.94*r+offset)*sin(a)-.17*y),y,58+18*t+v
    rows=[[edge(j,v,d) for v,d in [(0,1.8),(9,5),(15,5.3),(18,1.8)]]
          for j in range(105)]
    def dye(i,j):
        if j==2:
            return pattern.EDGE
        return pattern.HIDE if i//13%2 else pattern.WINE
    grid(rows,dye,closed=False,cap=False)


def recut(parts):
    """Replace the dense strips on an in-memory copy of the static .blend."""
    from surface import prepare
    bpy.ops.object.select_all(action='DESELECT')
    form.reset()
    for s,side in SIDES:
        panel(s,side)
        bindings(s,side)
    metres(1.86)
    targets={ob.name:ob for ob in parts}
    names=list(form._parts)
    replacements=form.finish(bpy.context.scene.collection)
    prepare(replacements)
    material=targets['Crimson doublet'].data.materials[0]
    for name,replacement in zip(names,replacements):
        dst=targets[name]
        data=replacement.data
        data.transform(dst.matrix_world.inverted())
        old=dst.data
        dst.data=data
        bpy.data.objects.remove(replacement,do_unlink=True)
        if not old.users:bpy.data.meshes.remove(old)
        data.name=name
        data.materials[0]=material
        data.update()

    # Retain the original shell count and colour assignments. Limit
    # reduction per object so facial and hand detail never compete with
    # the much longer lengths of boot trim or embroidered piping.
    for obj in parts:
        name=obj.name
        if name in names:continue
        region=name.split(' ',1)[1] if name.startswith(('Left ','Right ')) else name
        limit=BUDGET[region]
        count=len(obj.data.loop_triangles)
        if count<=limit:continue
        bpy.context.view_layer.objects.active=obj
        mod=obj.modifiers.new('Embroidery and silhouette','DECIMATE')
        mod.ratio=limit/count
        mod.use_collapse_triangulate=True
        bpy.ops.object.modifier_apply(modifier=mod.name)
        obj.data.validate()
        obj.data.update()

    # Align both contact surfaces to the floor after reduction. Retain the
    # boot's raised instep and clear the ground by a fraction of a millimetre.
    for obj in parts:
        if obj.name.endswith('trail boot'):
            floor=min((obj.matrix_world@v.co).z for v in obj.data.vertices)
            obj.location.z+=.00001-floor
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action='DESELECT')
    for obj in parts:
        obj.select_set(True)
    bpy.context.view_layer.objects.active=parts[0]
    bpy.ops.object.mode_set(mode='EDIT')
    try:
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=62*pi/180,island_margin=.0014,
                                 margin_method='ADD',scale_to_bounds=True)
    finally:
        bpy.ops.object.mode_set(mode='OBJECT')
    count=sum(len(obj.data.loop_triangles) for obj in parts)
    print('WINTER',count,flush=True)
    assert count<=18000
