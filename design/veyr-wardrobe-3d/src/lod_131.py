"""Individually fitted animated LODs for the Harvest Dance, plate 131.

Keep the accepted close GLB and the original source studies untouched.
The distant skirt and striped apron are deliberate resamplings of the
painted pattern, not arbitrary holes produced by aggressive decimation.
"""
from pathlib import Path
import math,sys,hashlib
from collections import defaultdict
import bpy,bmesh
from mathutils import Vector,Matrix,kdtree
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from lod_111 import decimate
NEAR=ROOT/'rigged/131.glb'
EXPECTED='db4d236b6fc27898c104fb34c8db7e37c9eaa011700c5404973f10c94ee8b6a0'
U=.00196
BUDGET40={'Brows and mouth':190,'Cheek paint':36,'Cheeks and nose bridge':365,
'Combed hair':100,'Copper fall':480,'Crown locks':220,'Hair knot':50,'Harvest apron':375,
'Joined seat and folded trousers':280,'Left hip knot':72,'Moss binding':270,'Nape':50,
'Shoulders and continuous sleeves':700,'Wine skirt':810}
for s in ('Left','Right'):
    BUDGET40.update({s+' foot binding':85,s+' gathered cuff':100,s+' hand':100,
                     s+' long ear':100,s+' shoe':100})
KEEP120={'Shoulders and continuous sleeves':208,'Joined seat and folded trousers':96,
         'Cheeks and nose bridge':48,'Nape':8}

def far_proxies(rig,parts):
    sources={o.name:o for o in parts}
    cloth=bpy.data.materials['Dyed surfaces']
    skin=(.672,.279,.13); copper=(.468,.087,.024); brown=(.309,.041,.011)
    wine=(.231,.019,.031); shade=(.175,.017,.023); hem=(.12,.01,.019)
    moss=(.060,.061,.015); cream=(.863,.578,.319); gold=(.708,.371,.084)
    ochre=(.694,.258,.032); apron_red=(.381,.040,.022); leather=(.184,.056,.025)
    weights={}
    for name in set(sources)-set(KEEP120):
        old=sources[name]
        kd=kdtree.KDTree(len(old.data.vertices));samples=[]
        for i,v in enumerate(old.data.vertices):
            p=old.matrix_world @ v.co / U;kd.insert(p,i)
            samples.append({old.vertex_groups[g.group].name:g.weight for g in v.groups if g.weight>1e-7})
        kd.balance();weights[name]=(kd,samples)
        parts.remove(old);bpy.data.objects.remove(old,do_unlink=True)
    def replace(name,target,verts,faces,col,closed=True):
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata([Vector(p)*U for p in verts],[],faces);mesh.update()
        bm=bmesh.new();bm.from_mesh(mesh)
        if closed:
            assert all(e.is_manifold for e in bm.edges),name
            bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(mesh);bm.free()
        mesh.materials.append(cloth)
        attr=mesh.color_attributes.new(name='Color',type='BYTE_COLOR',domain='CORNER')
        uv=mesh.uv_layers.new(name='UVMap')
        for face in mesh.polygons:
            face.use_smooth=True
            ax=max(range(3),key=lambda k:abs(face.normal[k]))
            a,b=[i for i in range(3) if i!=ax]
            color=col(face.index) if callable(col) else col
            for loop in face.loop_indices:
                p=mesh.vertices[mesh.loops[loop].vertex_index].co/U
                attr.data[loop].color=(*color,1)
                uv.data[loop].uv=((p[a]+250)/1200,(p[b]+250)/1200)
        ob=bpy.data.objects.new(name,mesh);bpy.context.scene.collection.objects.link(ob)
        ob.parent=rig;ob.matrix_world=Matrix.Identity(4)
        groups={};kd,samples=weights[target]
        for v in mesh.vertices:
            near=kd.find_n(v.co/U,3)
            blend=defaultdict(float)
            for _,idx,dist in near:
                for key,w in samples[idx].items():blend[key]+=w/max(.01,dist)**2
            weights4=sorted(blend.items(),key=lambda x:x[1],reverse=True)[:4];total=sum(w for _,w in weights4)
            assert total>0
            for key,w in weights4:
                if key not in groups:groups[key]=ob.vertex_groups.new(name=key)
                groups[key].add([v.index],w/total,'REPLACE')
        ob.modifiers.new('Skin','ARMATURE').object=rig
        parts.append(ob)
    def loft(name,target,rows,n,col):
        verts=[(x+rx*math.cos(j*2*math.pi/n),y+ry*math.sin(j*2*math.pi/n),z) for z,rx,ry,x,y in rows for j in range(n)]
        faces=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(rows)-1) for j in range(n)]
        faces.extend([tuple(reversed(range(n))),tuple((len(rows)-1)*n+j for j in range(n))])
        replace(name,target,verts,faces,col)
    def tube(name,target,rows,n,col):
        verts=[]
        for i,(p,w,d) in enumerate(rows):
            p=Vector(p)
            tangent=(Vector(rows[min(i+1,len(rows)-1)][0])-Vector(rows[max(0,i-1)][0])).normalized()
            a=tangent.cross(Vector((0,1,0)))
            if a.length<.05:a=tangent.cross(Vector((1,0,0)))
            a.normalize();b=tangent.cross(a).normalized()
            verts.extend(p+w*a*math.cos(j*math.tau/n)+d*b*math.sin(j*math.tau/n) for j in range(n))
        faces=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(rows)-1) for j in range(n)]
        faces.extend([tuple(reversed(range(n))),tuple((len(rows)-1)*n+j for j in range(n))])
        replace(name,target,verts,faces,col)
    # Reuse the fitted source construction of the open hem and asymmetrical apron.
    # This is the same fit transformation as finish_willow_women.harvest.
    from finish_fox import ease
    import form,m131
    form.reset();m131.build()
    patterns=form._parts
    def fit(p):
        x,y,z=Vector(p)/U
        f=ease((580-z)/114)
        return Vector((x*(1+.18*f),y*(1+.21*f),z-35*ease((z-345)/245)))
    skirt=patterns['Wine skirt'][0]
    # Explicitly retain the gathered angle (columns 14 and 21), its transitions,
    # and the full rear hem. No bridging across the open space below the skirt.
    ring_indices=(0,7,14,20,27,36,45,54,63,73,84,95,105,116)
    rows=[[fit(skirt[i*126+j]) for j in ring_indices] for i in (0,10,19,32,44)]
    # Narrow inward return around the hem; no cap or skirt interior obstruction.
    rows.append([Vector((p.x*.982,p.y*.982,p.z+4)) for p in rows[-1]])
    n=len(ring_indices);verts=[p for row in rows for p in row]
    faces=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(rows)-1) for j in range(n)]
    replace('Wine skirt','Wine skirt',verts,faces,lambda i:hem if i>=n*(len(rows)-2) else (shade if i%n%3==1 else wine),False)
    apron=patterns['Ochre striped apron'][0]
    rows=[]
    for i in (0,10,20,30):
        row=[]
        for j in range(0,57,8):
            x,y,z=fit(apron[i*57+j])
            row.append(Vector((x*1.07,y*1.09-10,z-11*ease((z-491)/58))))
        rows.append(row)
    n=len(rows[0]);f=[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(len(rows)-1) for j in range(n-1)]
    replace('Harvest apron','Harvest apron',[p for row in rows for p in row],f,lambda i:ochre if i%(n-1)%2 else apron_red,False)
    form.reset()
    loft('Copper crown cap','Combed hair',[(802,40,41,0,20),(864,46,61,0,3),(889,23,30,0,3)],6,lambda i:brown if i%3==0 else copper)
    # Full flowing fall, tapered toward the lower curls. This follows all four
    # actual hair controls and is intentionally placed clear of the left hand.
    loft('Copper fall','Copper fall',[(575,13,9,0,97),(639,42,19,0,88),
            (718,46,28,0,80),(798,38,28,0,64),(860,26,26,0,47)],6,
            lambda i:brown if i%3==1 else copper)
    for sg,side in ((1,'Left'),(-1,'Right')):
        # Two long, independent wavy side locks preserve the original broad
        # copper-curled silhouette rather than collapsing it to a solid ponytail.
        tube(side+' copper lock','Copper fall',[((sg*32,57,852),13,13),
            ((sg*58,84,748),21,16),((sg*50,100,667),17,14),
            ((sg*30,106,599+sg*9),4,5)],3,lambda i:brown if i%3==1 else copper)
        tube(side+' ear',side+' long ear',[((sg*38,0,810),10,8),((sg*67,11,817),7,5),((sg*104,33,823),.8,.7)],4,skin)
        loft(side+' hand proxy',side+' hand',[(370,9,13,sg*165,-24),(432,15,21,sg*164,-20),
              (470,12,15,sg*161,-19)],4,skin)
        loft(side+' sandal',side+' shoe',[(0,25,62,sg*54,-32),(16,28,58,sg*53,-30),
              (45,19,23,sg*48,0)],5,lambda i:leather if i<5 else skin)
        # One wrap band at the ankle; the rest of the sandals merges into the feet.
        loft(side+' ankle binding',side+' foot binding',[(42,19,22,sg*48,0),(83,19,22,sg*48,0)],4,leather)
        tube(side+' bodice strap','Moss binding',[((sg*52,-64,638),6,4),
            ((sg*52,-53,701),6,4),((sg*55,-8,744),5,4),((sg*50,50,680),5,4)],3,moss)
    loft('Moss waist edge','Moss binding',[(536,83,74,0,0),(553,83,74,0,0)],5,moss)
    # The tied gather is part of the silhouette, not a generic circular belt.
    tube('Left gathered knot','Left hip knot',[((115,-120,415),11,9),
        ((116,-132,382),5,4),((116,-135,344),4,3)],4,gold)

def cuts(distance):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(NEAR))
    scene=bpy.context.scene
    rig,=[o for o in scene.objects if o.type=='ARMATURE']
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    rig.animation_data.action=None
    for pb in rig.pose.bones:pb.matrix_basis.identity()
    bpy.context.view_layer.update()
    parts=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    for ob in list(parts):
        if distance==120 and ob.name not in KEEP120:continue
        decimate(ob,BUDGET40[ob.name] if distance==40 else KEEP120[ob.name])
        # Collapse interpolation can exceed the valid UV interval by < 2e-5.
        # Clamp that small numerical extrapolation; no face UV is zero-area.
        for layer in ob.data.uv_layers:
            for corner in layer.data:
                corner.uv=tuple(min(1.,max(0.,q)) for q in corner.uv)
    if distance==120:far_proxies(rig,parts)
    count=sum(len(o.data.loop_triangles) for o in parts)
    print('LOD',distance,count,flush=True)
    assert count <= (5000 if distance==40 else 900),(distance,count)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in parts:ob.select_set(True)
    bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join()
    merged=bpy.context.object;merged.name=f'131 distance {distance}m'
    assert merged.find_armature()==rig
    out=ROOT/'lod'/f'{distance}m';out.mkdir(parents=True,exist_ok=True)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in (merged,rig):ob.select_set(True)
    for ob in scene.objects:
        if ob.type=='EMPTY':ob.select_set(True)
    bpy.context.view_layer.objects.active=rig
    bpy.ops.export_scene.gltf(filepath=str(out/'131.glb'),export_format='GLB',use_selection=True,
        export_yup=True,export_extras=True,export_skins=True,export_animations=True,
        export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,
        export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
if __name__=='__main__':
    assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']
    for d in map(int,args):cuts(d)
