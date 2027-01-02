"""Confirm the gallery resolves all eight sculpts, either linked or local."""
from pathlib import Path
import bpy,json,math,sys
path=Path(__file__).resolve().parents[1]
local='standalone' in sys.argv
scene=path.parent/'work'/'Veyr-Collection.blend' if local else path/'Veyr.blend'
bpy.ops.wm.open_mainfile(filepath=str(scene),load_ui=False)
if local:
    assert not bpy.data.libraries and not any(bpy.utils.blend_paths(absolute=True, packed=True))
else:
    assert len(bpy.data.libraries)==8
    for lib in bpy.data.libraries:
        assert lib.filepath.startswith('//blend/') and not lib.is_missing
sc=bpy.context.scene
assert sc.camera is not None
assert len([o for o in sc.objects if o.type=='EMPTY'])==8
for item in json.loads((path/'catalog.json').read_text(encoding='utf-8')):
    if local:
        root=sc.objects[item['code']]
    else:
        inst=sc.objects[item['code']+' '+item['people']]
        root=inst.instance_collection.objects[item['code']]
        assert all(math.isclose(k,1.0) for k in inst.scale)
    assert root['title']==item['title']
    assert len(root.children)==len(item['sections'])
    assert all(o.type=='MESH' and (not local or (o.is_editable and o.data.is_editable)) for o in root.children)
    assert sum(len(o.data.loop_triangles) for o in root.children)==item['triangles']
    assert sum(len(o.data.vertices) for o in root.children)==item['vertices']
    assert all(math.isclose(k,1.0) for k in root.scale)
    print('PASS',root.name,len(root.children),'sections')
print('Display scene passed.')
