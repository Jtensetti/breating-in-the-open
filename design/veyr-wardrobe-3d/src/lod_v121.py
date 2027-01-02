"""Generate V121 skinned distance cuts from the accepted animated GLB.

Usage: blender -b --python-exit-code 1 -P src/lod_v121.py
The near GLB and static Blender study are read-only.
"""
from pathlib import Path
import math,sys,hashlib
import bpy,bmesh
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
NEAR=ROOT/'rigged/V121.glb'
EXPECTED='f9f1c9f839a1cc9fcae50c0e43916c383847135e501c69ac4e0ba272371d5d37'

# Trim embellishment at increasingly distant displays. Keep the principal silhouette.
def components(ob,limit):
    bm=bmesh.new();bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000015)
    seen=set();groups=[]
    for v in bm.verts:
        if v in seen:continue
        queue=[v];seen.add(v)
        for q in queue:
            for e in q.link_edges:
                u=e.other_vert(q)
                if u not in seen:seen.add(u);queue.append(u)
        diag=Vector(tuple(max(u.co[k] for u in queue)-min(u.co[k] for u in queue) for k in range(3))).length
        groups.append((diag,queue))
    groups.sort(reverse=True,key=lambda item:item[0])
    # Never erase the main component. Small embroidery, studs and flecks read as color at a distance.
    remove=[v for size,verts in groups[1:] if size<limit for v in verts]
    bmesh.ops.delete(bm,geom=remove,context='VERTS')
    bm.to_mesh(ob.data);bm.free();ob.data.update()

def distance_proxies(rig,parts):
    """Replace the 120m body with coherent closed shells, not torn decimated ornament islands."""
    from finish_v121 import Operator
    unit=.002082128503611032
    cloth=bpy.data.materials['Dyed surfaces'];metal=bpy.data.materials['Hardware']
    skin=(.041,.022,.054);orange=(.839,.141,.015);dark=(.034,.022,.025);silver=(.708,.617,.521)
    def replace(name,verts,faces,color,mat=cloth):
        old=bpy.data.objects.get(name)
        if old is not None:
            parts.remove(old);bpy.data.objects.remove(old,do_unlink=True)
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata([Vector(p)*unit for p in verts],[],faces);mesh.update()
        mesh.materials.append(mat)
        attr=mesh.color_attributes.new(name='Color',type='BYTE_COLOR',domain='CORNER')
        uv=mesh.uv_layers.new(name='UVMap')
        for face in mesh.polygons:
            face.use_smooth=True
            for loop in face.loop_indices:
                p=mesh.vertices[mesh.loops[loop].vertex_index].co/unit
                attr.data[loop].color=(*color,1)
                uv.data[loop].uv=(min(1,max(0,(p.x+230)/460)),min(1,max(0,p.z/901)))
        ob=bpy.data.objects.new(name,mesh)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent=rig;ob.matrix_world=Matrix.Identity(4)
        groups={}
        for v in mesh.vertices:
            weights=Operator.weights(None,name,v.co/unit)
            for k,w in weights.items():
                if k not in groups:groups[k]=ob.vertex_groups.new(name=k)
                groups[k].add([v.index],w,'REPLACE')
        ob.modifiers.new('Skin','ARMATURE').object=rig
        parts.append(ob)
    def loft(name,rows,n,color,mat=cloth):
        verts=[(x+rx*math.cos(j*2*math.pi/n),y+ry*math.sin(j*2*math.pi/n),z) for z,rx,ry,x,y in rows for j in range(n)]
        faces=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(rows)-1) for j in range(n)]
        faces.extend([tuple(reversed(range(n))),tuple((len(rows)-1)*n+j for j in range(n))])
        replace(name,verts,faces,color,mat)
    from mathutils import Matrix
    loft('Rib knit',[(527,69,55,0,0),(582,68,55,0,0),(646,75,59,0,-1),(711,89,55,0,0),(751,36,32,0,0)],8,dark)
    loft('Seat',[(407,72,61,0,0),(460,90,67,0,0),(528,74,56,0,0)],8,orange)
    loft('Nape and speckled head',[(757,21,24,0,0),(795,26,26,0,0),(855,36,42,0,-2),(899,10,12,0,-15)],8,skin)
    loft('Lead coil',[(515,82,72,0,0),(541,92,79,0,0),(570,85,76,0,0)],8,(.025,.018,.024))
    loft('Elbow pivot',[(560,21,22,121,-1),(602,24,26,116,0)],6,silver,metal)
    for sg,side in [(1,'Left'),(-1,'Right')]:
        def rows(data):return [(z,rx,ry,sg*x,y) for z,rx,ry,x,y in data]
        loft(side+' culotte',rows([(226,45,57,68,1),(296,49,56,63,1),(397,46,53,56,0),(502,35,43,47,0)]),8,orange)
        loft(side+' stocking',rows([(66,18,22,68,0),(173,21,25,66,2),(280,26,32,61,-1)]),6,(.09,.053,.045))
        loft(side+' boot',rows([(0,29,60,72,-31),(16,33,66,72,-31),(42,28,47,70,-13),(98,27,27,68,0)]),6,(.73,.62,.47))
        loft(side+' shoulder',rows([(573,18,20,120,0),(642,24,28,106,1),(697,30,31,89,0)]),6,skin)
        loft(side+' forearm',rows([(453,15,16,158,-35),(523,22,23,140,-15),(578,17,19,120,0)]),6,silver if sg==1 else skin,metal if sg==1 else cloth)
        loft(side+' palm',rows([(364,9,10,161,-50),(410,22,15,162,-41),(454,15,15,158,-35)]),6,silver if sg==1 else skin,metal if sg==1 else cloth)
        old=bpy.data.objects[side+' digits'];parts.remove(old);bpy.data.objects.remove(old,do_unlink=True)
        for pocket,z,x in [('lower pocket',314,97),('upper pocket',418,86)]:
            if sg==1 and pocket=='upper pocket':continue
            loft(side+' '+pocket,rows([(z-36,31,13,x,-42),(z+35,35,15,x,-43)]),4,(.10,.067,.053))
    # Keep a box-shaped open bag at 120 m, and its hinged lid as actual weighted shell.
    # The existing original lid and bag retain their animated hinge, as well as the mask/cowl.
def cuts(distance):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(NEAR))
    scene=bpy.context.scene
    rig,=[o for o in scene.objects if o.type=='ARMATURE']
    for track in rig.animation_data.nla_tracks:track.mute=True
    rig.animation_data.action=None
    for pb in rig.pose.bones:pb.matrix_basis.identity()
    bpy.context.view_layer.update()
    parts=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    drop40={'Pocket lid stud'}
    drop120=drop40|{'Reinforced crossing','Visor gasket'}
    for ob in list(parts):
        if ob.name in (drop40 if distance==40 else drop120):
            parts.remove(ob);bpy.data.objects.remove(ob,do_unlink=True)
            continue
        components(ob,.022 if distance==40 else .055)
    if distance==120:distance_proxies(rig,parts)
    # Weight a larger share of the budget to head, jointed arm, cowl and feet.
    # Preserve the left working pocket as a true opening in the 40m cut.
    priorities={'Ivory shell':1.8,'Sight strip':1.6,'Cowl':1.7,'Nape and speckled head':1.1,
                'Left forearm':1.6,'Elbow pivot':1.3,'Left digits':1.25,'Lead coil':1.35,
                'Left open upper pocket':2.0,'Left pocket lid':2.1,'Left palm':1.5}
    counts={ob.name:len(ob.data.loop_triangles) for ob in parts}
    total=4800 if distance==40 else 620
    keep120={'Rib knit','Seat','Nape and speckled head','Lead coil','Elbow pivot'}|{side+' '+part for side in ('Left','Right') for part in ('culotte','stocking','boot','shoulder','forearm','palm','lower pocket','upper pocket')}
    scores={ob.name:(counts[ob.name]**(.80 if distance==40 else .70))*priorities.get(ob.name,1.) for ob in parts}
    unit=sum(scores.values())
    bpy.ops.object.select_all(action='DESELECT')
    for ob in parts:
        bpy.context.view_layer.objects.active=ob
        count=counts[ob.name]
        allotted=max(4,math.floor(total*scores[ob.name]/unit))
        ratio=min(1.,allotted/max(1,count))
        if distance==120:
            if ob.name in keep120:ratio=1
            else:
                far={'Cowl':64,'Ivory shell':52,'Left lens':6,'Right lens':6,'Left open upper pocket':10,'Left pocket lid':5,'Sight strip':9}
                ratio=min(1.,far.get(ob.name,5)/count)
        if ratio<1:
            mod=ob.modifiers.new('Distance mesh reduction','DECIMATE');mod.ratio=ratio;mod.use_collapse_triangulate=True
            bpy.ops.object.modifier_move_up(modifier=mod.name)
            bpy.ops.object.modifier_apply(modifier=mod.name)
        ob.data.validate();ob.data.update()
        assert len(ob.data.polygons)>0,ob.name
        # The reduction interpolates weights. Explicitly normalize the actual surviving vertices.
        weights={v.index:[(g.group,g.weight) for g in v.groups if g.weight>1e-8] for v in ob.data.vertices}
        for v in ob.data.vertices:
            w=sorted(weights[v.index],key=lambda t:t[1],reverse=True)[:4]
            assert w,(ob.name,v.index)
            for g in list(v.groups):ob.vertex_groups[g.group].remove([v.index])
            norm=sum(x for _,x in w)
            for i,x in w:ob.vertex_groups[i].add([v.index],x/norm,'REPLACE')
        print('PART',distance,ob.name,count,'->',len(ob.data.loop_triangles),flush=True)
    count=sum(len(o.data.loop_triangles) for o in parts)
    print('LOD',distance,count,flush=True)
    # Consolidate distance pieces into one draw mesh with the two existing materials.
    # This preserves their common named skeleton groups and distinct local skin weights.
    bpy.ops.object.select_all(action='DESELECT')
    for ob in parts:ob.select_set(True)
    bpy.context.view_layer.objects.active=parts[0]
    bpy.ops.object.join()
    merged=bpy.context.object
    merged.name=f'V121 distance {distance}m'
    parts=[merged]
    assert merged.find_armature()==rig
    out=ROOT/'lod'/f'{distance}m';out.mkdir(parents=True,exist_ok=True)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in parts+[rig]:ob.select_set(True)
    # select the imported scene-label root too
    for ob in scene.objects:
        if ob.type=='EMPTY':ob.select_set(True)
    bpy.context.view_layer.objects.active=rig
    # Export action assets, including those imported from NLA.
    bpy.ops.export_scene.gltf(filepath=str(out/'V121.glb'),export_format='GLB',use_selection=True,
         export_yup=True,export_extras=True,export_skins=True,export_animations=True,
         export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,
         export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
if __name__=='__main__':
    assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
    for d in (40,120):cuts(d)
