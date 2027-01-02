"""Static, pose-specific rest measurements for the Bearfolk variations."""
import json
from pathlib import Path
import struct
import sys
import bpy
from mathutils import Matrix

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from check_foxfolk import mesh_tree

TESTS = {
    'V116': [('lamellar row 3','welted boot'),('lamellar row 2','paw'),
             ('lamellar row 1','Short brush')],
    'V216': [('Left moon half','Right moon half'),('Short brush','vented coat skirt')],
    'V316': [('Left green fan','welted boot'),('Apron fringe','paw'),
             ('Left green fan','paw')],
    'V416': [('Right trailing mantle','court shoe'),('Right trailing mantle','stocking'),
             ('Right trailing mantle','Short brush'),('Right trailing mantle','paw')]
}


def check(code):
    raw=(ROOT/'glb'/f'{code}.glb').read_bytes()
    doc=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])
    primitives=[p for m in doc['meshes'] for p in m['primitives']]
    assert all({'TEXCOORD_0','COLOR_0'}<=p['attributes'].keys() for p in primitives)
    tris=sum(doc['accessors'][p['indices']]['count']//3 for p in primitives)
    assert tris<=18000 and len(doc['materials'])<=2
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blend'/f'{code}.blend'),load_ui=False,use_scripts=False)
    bpy.context.view_layer.update()
    pieces=list(bpy.data.objects[code].children)

    def objects(name):
        group=[o for o in pieces if o.name in (name,'Right '+name,'Left '+name)]
        if len(group)!=(1 if name in bpy.data.objects else 2):
            raise KeyError(code+' missing mesh for '+name)
        return group

    def points(name):
        return [o.matrix_world@v.co for o in objects(name) for v in o.data.vertices]

    def tree(name):
        return mesh_tree(objects(name),Matrix.Identity(4))

    def span(name,axis=2):
        data=[v[axis] for v in points(name)]
        return min(data),max(data)

    result={'id':code,'triangles':tris}
    for a,b in TESTS[code]:
        result[a+' x '+b]=len(tree(a).overlap(tree(b)))
    if code=='V116':
        for side in ('Right ','Left '):
            rows=[span(side+'lamellar row '+str(i)) for i in range(1,4)]
            for j in range(2):
                result[side+'vertical overlap '+str(j+1)]=round(rows[j+1][1]-rows[j][0],5)
            result[side+'boot gap']=round(rows[2][0]-span(side+'welted boot')[1],5)
    elif code=='V216':
        result['seam gap']=round(span('Left moon half',0)[0]-span('Right moon half',0)[1],5)
        result['horse base']=round(span('Horse finial')[0],5)
        err=max(abs(a-b) for a,b in zip(span('Left moon half'),span('Right moon half')))
        result['vertical rim offset']=round(err,6)
        assert err<.002
    elif code=='V316':
        fan=points('Left green fan')
        result['leftmost x']=round(min(p.x for p in fan),5)
        for key,z in zip(('hem chord','waist chord'),span('Left green fan')):
            row=[p for p in fan if abs(p.z-z)<.03]
            result[key]=round(max((a-b).length for a in row for b in row),5)
        assert result['hem chord']>result['waist chord']
    else:
        result['ground gap']=round(span('Right trailing mantle')[0],5)
        low=min(p.y for p in points('Right trailing mantle') if p.z<.15)
        result['toe lead']=round(low-span('court shoe',1)[0],5)
    print('CONTACT',json.dumps(result),flush=True)
    return all(v>0 if ' x ' not in k else v==0 for k,v in result.items() if k not in ('id','vertical rim offset'))


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else TESTS
    failed=[code for code in args if not check(code)]
    if failed:
        raise ValueError('Check rest fit on '+', '.join(failed))
