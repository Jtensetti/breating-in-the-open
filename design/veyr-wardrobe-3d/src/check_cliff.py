"""Saved Birdfolk fittings and a tapered throat expansion probe."""
from pathlib import Path
import sys, json
from mathutils import Matrix, Vector
import bpy
from math import radians
sys.path.insert(0,str(Path(__file__).resolve().parent))
import check_travellers as fit
from check_shaft import minimum

SIDES=('Left','Right')
CLEAR={
    '622':[(p,q) for p in ('long primaries','brown secondaries','root coverts')
           for q in ('Buckle and tether ring','Madder sash','Crossed saddle belts')]
          + [(p,q) for p in ('Long tail fan','Cream tail band','Chestnut tail coverts')
             for q in ('storm skirt','golden wheat')],
    '632':[(p,q) for p in ('long primaries','secondaries','layered coverts')
           for q in ('bronze side lacing','Split foundry apron','apron ties','apron skirt')]
          + [('Blue black tail fan','apron skirt')],
    '642':[(p,q) for p in ('Falling blue panel','Rising gold vine')
           for q in ('folded wing','black primaries','front coverts','rear coverts','leading edge')]
          + [('Black singing throat',q) for q in ('crossed lapel','Independent standing collar','Five gold bars')],

}
CONTACT={
    '622':[(s+' storm skirt',s+' golden wheat') for s in SIDES]
          + [('Madder sash','Crossed saddle belts'),('Long tail fan','Tail socket')],
    '632':[(s+' bronze side lacing',s+' split waistcoat') for s in SIDES]
          + [('Blue black tail fan','Tail socket'),('Fringed sash knot','Striped furnace sash')],
    '642':[('Falling blue panel',p) for p in ('Right robe bodice','Rising gold vine')]
          + [(s+' crossed lapel','Five gold bars') for s in SIDES],

}


def throat(parts):
    from math import sin,pi
    from mathutils.bvhtree import BVHTree
    from m611 import U
    throat=parts['Black singing throat']
    vs=[throat.matrix_world@v.co for v in throat.data.vertices]
    ts=[tuple(t.vertices) for t in throat.data.loop_triangles]
    targets=('Right crossed lapel','Left crossed lapel','Independent standing collar',
             'Right robe bodice','Left robe bodice','Falling blue panel')
    fixed=fit.mesh_tree([parts[name] for name in targets],Matrix.Identity(4))
    out=[]
    for swell in range(0,21,2):
        pts=[]
        for p in vs:
            a=min(1.,max(0.,(p.z/U-670)/146))
            k=sin(pi*a)**2*(swell/100)
            pts.append(p+Vector((k*p.x,k*(p.y+U*(9-20*a)),0.)))
        tree=BVHTree.FromPolygons(pts,ts,all_triangles=True)
        hits=len(tree.overlap(fixed))
        if hits:
            raise ValueError(('Inspect throat clearance',swell,hits))
        out.append(dict(max_expansion_percent=swell,triangle_pairs=hits,
                        nearest_sample_mm=round(min(fixed.find_nearest(p)[-1] for p in pts)*1000,3)))
    return dict(targets=targets,samples=out)


def verify(code):
    result=fit.inspect(code)
    parts={o.name:o for o in bpy.data.objects[code].children}
    samples={
        '622':[(s+' long primaries',q) for s in SIDES for q in ('Buckle and tether ring','Madder sash')],
        '632':[(s+' long primaries',q) for s in SIDES for q in (s+' bronze side lacing','Split foundry apron')],
        '642':[('Black singing throat',s+' crossed lapel') for s in SIDES]
              + [('Falling blue panel','Right black primaries')],

    }
    result['vertex_samples']=[minimum(parts,a,b) for a,b in samples[code]]
    if code=='642':
        result['throat_probe']=throat(parts)
    print('CLIFF '+json.dumps(result),flush=True)
    for test in ('clearance','attachment'):
        for row in result[test]:
            if bool(row['intersecting_triangle_pairs']) != (test=='attachment'):
                raise ValueError((code,test,row))


if __name__=='__main__':
    ids=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(CLEAR)
    fit.CLEAR.update(CLEAR)
    fit.CONTACT.update(CONTACT)
    for code in ids:
        verify(code)
