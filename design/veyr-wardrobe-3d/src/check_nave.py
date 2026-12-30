"""Reopen the four plates, measure the two fitted states and probe the in-between."""
import sys,json,bpy
from pathlib import Path
from mathutils import Matrix
sys.path.insert(0,str(Path(__file__).resolve().parent))
import check_travellers as fit

sides=['Right','Left']
body='Joined shoulders sleeves wrists and palms'
fit.CLEAR.update({
    '413':[(a+' satchel',b) for a in ('Chest','Rear') for b in ('mitten','blue sleeve','Shoulder wrap','Snow coat border')]
        + [('mitten',b) for b in ('Blue snow coat','Red girth','Snow coat border')],
    '423':[('First horn button','Riding cowl'),('Left riding skirt','Right riding skirt'),
           ('cuff braid','riding skirt'),('fingers','riding skirt'),('Shell mask','Riding cowl')],
    '433':[('open hand',p) for p in ('Front apron','Rear apron','Apron knot','baker breeches')]
        + [('flour sleeve','Folded sash'),('Front apron','baker breeches'),('Rear apron','baker breeches')],
    '443':[('fingers',p) for p in ('Horn toggles','Pier knot','lapped panel')]
        + [('Oiled half cape',body),('Horn toggles','Canal collar'),('Pale branch','open sleeve')]
})
fit.CONTACT.update({
    '413':[(a+' satchel',b) for a in ('Chest','Rear') for b in ['Right red harness','Left red harness',a+' lock','Red girth']]
        + [(s+' knee repair','Joined seat and gathered legs') for s in sides]
        + [(s+' red star',s+' mitten') for s in sides]+[('Sun pin','Shoulder wrap')],
    '423':[(a+' horn button',b) for a in ('First','Second','Third','Fourth') for b in ('Swept placket',body)]
        + [(s+' galloping foal',s+' riding skirt') for s in sides]+[(s+' quilt stitching',s+' breeches') for s in sides],
    '433':[('Flour scatter','Front apron'),('Laurel selvage','Folded kerchief')]
        + [('Folded sash',p) for p in ('Front apron','Rear apron','Apron knot')]
        + [(s+' open hand',s+p) for s in sides for p in (' moon inlay',' flour sleeve')],
    '443':[('River pin','Oiled half cape'),('River pin','Canal collar'),('Pale branch','Oiled half cape'),
           ('Horn toggles','Offset facing'),('Pier knot','Cross wound sash')]
        + [(s+' tall boot',s+' tucked breeches') for s in sides]+[(s+' crescent',s+' fingers') for s in sides]
})
collar={'413':'Shoulder wrap','423':'Riding cowl','433':'Folded kerchief','443':'Canal collar'}


def test(code):
    result=fit.inspect(code)
    parts={o.name:o for o in bpy.data.objects[code].children}
    hood=parts['Folding hood']
    key=hood.data.shape_keys.key_blocks['Lowered']
    targets=['Shell mask','Night crown','Left obsidian eye','Right obsidian eye',collar[code]]
    if code=='423':targets.append('First horn button')
    trees={p:fit.mesh_tree([parts[p]],Matrix.Identity(4)) for p in targets}
    poses=[]
    for weight in [i/20 for i in range(21)]:
        key.value=max(0,2*weight-1)
        hood.data.shape_keys.key_blocks['Clearance'].value=1-abs(2*weight-1)
        bpy.context.view_layer.update()
        obj=hood.evaluated_get(bpy.context.evaluated_depsgraph_get())
        tree=fit.mesh_tree([obj],Matrix.Identity(4))
        top=max((obj.matrix_world@v.co).z for v in obj.data.vertices)
        hits={p:len(t.overlap(tree)) for p,t in trees.items()}
        poses.append(dict(weight=weight,top_m=round(top,6),intersections=hits))
        if weight in (0,1) or any(n for p,n in hits.items() if p!=collar[code]):
            for p,n in hits.items():
                if bool(n)!=(p==collar[code]):raise ValueError((code,weight,p,n))
    result['samples']=poses
    result['drop_mm']=round(1000*(poses[0]['top_m']-poses[-1]['top_m']))
    if code=='443':
        branch=parts['Pale branch']
        result['branch_lowest_m']=round(min((branch.matrix_world@v.co).z for v in branch.data.vertices),5)
    for group in ('clearance','attachment'):
        for row in result[group]:
            if bool(row['intersecting_triangle_pairs'])!=(group=='attachment'):
                raise ValueError((code,group,row))
    print('NAVE '+json.dumps(result),flush=True)


if __name__=='__main__':
    for code in sys.argv[sys.argv.index('--')+1:]:
        test(code)
