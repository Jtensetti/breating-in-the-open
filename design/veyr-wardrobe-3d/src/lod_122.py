"""122 Winter Migration: separately fitted skin LODs from the accepted near GLB.
The pointed cap, paired moving coat panels, horses and plaits identify the Stormkin elf.
The close export is immutable and hash-checked. Blender 5.3.1.
"""
from pathlib import Path
import math,hashlib,json
import bpy,bmesh
from mathutils import Vector
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree

ROOT=Path(__file__).resolve().parents[1]
NEAR=ROOT/'rigged/122.glb'
EXPECTED='4c258bd4e6d2a18cc224e112d8ff535fccac0103724b3d7b4621cfb0f7846c11'
OUT=ROOT/'lod/evidence'
OUT.mkdir(exist_ok=True,parents=True)
MID={
 'Brows and mouth':130,'Cheek paint':30,'Cheeks and nose bridge':235,'Chest toggles':45,
 'Combed hair':75,'Crown locks':75,'Diagonal overlap':130,'Fleece':420,'Fleece collar':54,
 'Inner robe':65,'Joined seat and folded trousers':240,'Moustache and chin':75,'Nape':50,
 'Peaked cap':360,'Riding belt':190,'Sash ends':140,'Shoulders and continuous sleeves':460,
}
for side in ('Left','Right'):
 for part,cap in {'boot piping':74,'felt scroll':105,'hand':105,'long ear':70,'rear plait':100,'rearing horse':82,'shoe':230,'shoulder plait':100,'storm coat':230}.items():
  MID[f'{side} {part}']=cap
FAR={'Cheeks and nose bridge':40,'Chest toggles':12,'Combed hair':18,'Diagonal overlap':18,
 'Fleece':68,'Fleece collar':8,'Inner robe':14,'Joined seat and folded trousers':24,
 'Moustache and chin':8,'Nape':12,'Peaked cap':60,'Riding belt':28,'Sash ends':24,
 'Shoulders and continuous sleeves':106}
for side in ('Left','Right'):
 for part,cap in {'hand':16,'long ear':18,'rear plait':26,'rearing horse':28,'shoe':44,'shoulder plait':26,'storm coat':61}.items():
  FAR[f'{side} {part}']=cap

def components(ob, limit=0, largest_only=False, ranks=None):
    """Weld glTF's UV/normal splits before sorting true connected components."""
    m=ob.data
    bm=bmesh.new();bm.from_mesh(m)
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
        groups.append((len(queue),diag,queue))
    groups.sort(reverse=True,key=lambda g:g[0])
    remove=[v for i,(count,size,verts) in enumerate(groups) if (i not in ranks if ranks is not None else (i>0 and (largest_only or size<limit))) for v in verts]
    bmesh.ops.delete(bm,geom=remove,context='VERTS')
    bm.to_mesh(m);bm.free();m.update();m.calc_loop_triangles()

def reduce(ob,cap):
    ob.data.calc_loop_triangles()
    if len(ob.data.loop_triangles)<=cap:return
    bpy.context.view_layer.objects.active=ob
    mod=ob.modifiers.new('Fitted polygon budget','DECIMATE');mod.ratio=cap/len(ob.data.loop_triangles);mod.use_collapse_triangulate=True
    bpy.ops.object.modifier_move_up(modifier=mod.name)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    ob.data.update();ob.data.calc_loop_triangles()

def proxy(ob,rig,verts,faces,face_colors=None):
    """Build fitted closed primitives and transfer nearest 3 source weight/colour samples."""
    old=ob.data
    group_names=[g.name for g in ob.vertex_groups]
    kd=KDTree(len(old.vertices)); source={}
    colors=old.color_attributes.get('Color')
    olduv=old.uv_layers.active
    for v in old.vertices:
        kd.insert(v.co,v.index)
    kd.balance()
    for loop in old.loops:
        if loop.vertex_index not in source:
            source[loop.vertex_index]=(
                tuple(colors.data[loop.index].color if colors and colors.domain=='CORNER' else colors.data[loop.vertex_index].color if colors else (.5,.5,.5,1)),
                tuple(olduv.data[loop.index].uv) if olduv else (0.,0.))
    m=bpy.data.meshes.new(ob.name+' fitted')
    m.from_pydata(verts,[],faces);m.update()
    bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free();m.update()
    for mat in old.materials:m.materials.append(mat)
    col=m.color_attributes.new(name='Color',type='BYTE_COLOR',domain='CORNER')
    uv=m.uv_layers.new(name='UVMap')
    wt={};cl={};tex={}
    for v in m.vertices:
        matches=kd.find_n(v.co,3)
        mass=sum(1/(d+.001)**2 for _,i,d in matches)
        weights={};c=[0.]*4;t=[0.]*2
        for _,i,d in matches:
            p=1/(d+.001)**2/mass
            for g in old.vertices[i].groups:
                weights[g.group]=weights.get(g.group,0.)+p*g.weight
            for k,val in enumerate(source[i][0]):c[k]+=p*val
            for k,val in enumerate(source[i][1]):t[k]+=p*val
        wt[v.index]=weights;cl[v.index]=c;tex[v.index]=t
    for f in m.polygons:
        f.use_smooth=True
        for li in f.loop_indices:
            i=m.loops[li].vertex_index
            col.data[li].color=face_colors[f.index] if face_colors else cl[i];uv.data[li].uv=tex[i]
    ob.data=m
    for name in group_names:ob.vertex_groups.new(name=name)
    for i,weights in wt.items():
        w=sorted(weights.items(),key=lambda g:g[1],reverse=True)[:4]
        z=sum(val for _,val in w)
        for idx,val in w:ob.vertex_groups[idx].add([i],val/z,'REPLACE')
    m.calc_loop_triangles()

def hull(ob,rig):
    """Fuse only closely adjacent contours from one named object; no hull across limbs."""
    bm=bmesh.new()
    for v in ob.data.vertices:bm.verts.new(v.co)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000015)
    ret=bmesh.ops.convex_hull(bm,input=list(bm.verts),use_existing_faces=False)
    gone=set(ret['geom_interior'])|set(ret['geom_unused'])
    bmesh.ops.delete(bm,geom=[v for v in gone if isinstance(v,bmesh.types.BMVert) and v.is_valid and not v.link_faces],context='VERTS')
    bm.verts.ensure_lookup_table();bm.verts.index_update()
    verts=[tuple(v.co) for v in bm.verts]
    faces=[tuple(v.index for v in f.verts) for f in bm.faces]
    bm.free()
    proxy(ob,rig,verts,faces)

def normalize(ob):
    for v in ob.data.vertices:
        w=sorted([(g.group,g.weight) for g in v.groups if g.weight>1e-8],key=lambda t:t[1],reverse=True)[:4]
        assert w,(ob.name,v.index)
        for g in list(v.groups):ob.vertex_groups[g.group].remove([v.index])
        norm=sum(x for _,x in w)
        for i,x in w:ob.vertex_groups[i].add([v.index],x/norm,'REPLACE')

def split_components(ob,capset):
    """Dedicate triangle budgets to named physical shapes before joining.
    The two biggest cap components are the blue peaked dome and pale fur rim;
    the fleece's two biggest are the cape and continuous fleece edge.
    """
    scene=bpy.context.scene
    result=[]
    for rank,cap in enumerate(capset):
        clone=ob.copy();clone.data=ob.data.copy()
        scene.collection.objects.link(clone)
        components(clone,ranks={rank});reduce(clone,cap)
        assert len(clone.data.polygons)>0
        result.append(clone)
    bpy.data.objects.remove(ob,do_unlink=True)
    return result

def braid_shell(ob,rig):
    """One closed tapered plait along the individually fitted 4-joint chain.
    At far distances individual overlapping hair strands merge but the four
    separate shoulder/rear chain controls remain.
    """
    side='.L' if ob.name.startswith('Left') else '.R'
    chain='plait' if 'rear' in ob.name else 'lock'
    path=[rig.data.bones[chain+str(i)+side].head_local.copy() for i in range(4)]
    path.append(rig.data.bones[chain+'3'+side].tail_local.copy())
    n=4;verts=[];faces=[]
    for i,pt in enumerate(path):
        axis=(path[min(i+1,4)]-path[max(0,i-1)]).normalized()
        u=axis.cross(Vector((0,1,0))).normalized();v=axis.cross(u).normalized()
        rad=[.025,.032,.031,.023,.008][i]
        verts.extend(tuple(pt+rad*(math.cos(k*2*math.pi/n)*u+math.sin(k*2*math.pi/n)*v)) for k in range(n))
    faces=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(4) for j in range(n)]
    faces.extend([tuple(reversed(range(n))),tuple(4*n+j for j in range(n))])
    colors=[(.28,.25,.23,1) if i%2 else (.44,.40,.37,1) for i in range(len(faces))]
    colors[12:16]=[(.57,.35,.13,1)]*4
    proxy(ob,rig,verts,faces,colors)

def coat_fit_horse(horse,coat,offset=.003,rear=True):
    """Bind the reduced horse stitches to the actual reduced coat rear facets.
    Project at bind pose then interpolate exactly the four largest panel weights.
    This keeps each emblem on its own independent animated fall/back panel.
    """
    m=coat.data;m.calc_loop_triangles()
    faces=[tuple(f.vertices) for f in m.loop_triangles if (sum(m.vertices[i].co.y for i in f.vertices)/3 > .04 if rear else sum(m.vertices[i].co.y for i in f.vertices)/3 < -.025)]
    verts=[v.co.copy() for v in m.vertices]
    b=BVHTree.FromPolygons(verts,faces,all_triangles=True)
    data=horse.data
    offsets=[];normals=[]
    for v in data.vertices:
        original=v.co.copy()
        p,n,i,dist=b.ray_cast((v.co.x,.65 if rear else -.65,v.co.z),(0,-1 if rear else 1,0))
        if p is None:
            p,n,i,dist=b.find_nearest(v.co)
        assert p is not None,(horse.name,v.index)
        inds=faces[i]
        a,c,d=(verts[k] for k in inds)
        u=c-a;w=d-a;q=p-a
        den=u.dot(u)*w.dot(w)-u.dot(w)**2
        if abs(den)<1e-14:
            bary=(1.,0.,0.)
        else:
            c0=(q.dot(u)*w.dot(w)-q.dot(w)*u.dot(w))/den
            c1=(q.dot(w)*u.dot(u)-q.dot(u)*u.dot(w))/den
            bary=tuple(max(0.,x) for x in (1-c0-c1,c0,c1))
        z=sum(bary)
        weights={}
        for idx,wgt in zip(inds,bary):
            for g in m.vertices[idx].groups:
                name=coat.vertex_groups[g.group].name
                weights[name]=weights.get(name,0.)+g.weight*wgt/z
        for g in list(v.groups):horse.vertex_groups[g.group].remove([v.index])
        ordered=sorted(weights.items(),key=lambda g:g[1],reverse=True)[:4];norm=sum(x for _,x in ordered)
        for key,value in ordered:
            if key not in horse.vertex_groups:horse.vertex_groups.new(name=key)
            horse.vertex_groups[key].add([v.index],value/norm,'REPLACE')
        # Keep a raised thread on the rear, not a flapping unbound decal.
        n=n if (n.y>0)==rear else -n
        v.co=p+n*offset
        normals.append(n.copy())
        offsets.append((v.co-original).length)
    data.update()
    return {'vertices':len(data.vertices),'max_refit_m':round(max(offsets),6),'mean_refit_m':round(sum(offsets)/len(offsets),6)},normals

def hem_strip(ob,rig):
    # Reintroduce a narrow red material strip on the actual reduced hem facets.
    # A vertex color gradient alone bled too far up the blue outer panel.
    m=ob.data
    incidence={}
    for f in m.polygons:
        for i in f.edge_keys:incidence.setdefault(i,[]).append(f)
    verts=[];faces=[]
    for edge,fs in incidence.items():
        if len(fs)!=1 or max(m.vertices[i].co.z for i in edge)>=.49:continue
        f=fs[0]
        if len(f.vertices)!=3:continue
        a,b=[m.vertices[i].co.copy() for i in edge]
        c=next(m.vertices[i].co.copy() for i in f.vertices if i not in edge)
        n=f.normal.copy();p=(a+b+c)/3
        if n.dot(Vector((p.x,p.y,0)))<0:n=-n
        t=max(.045,min(.24,.023/max(.001,(c-(a+b)/2).length)))
        base=len(verts);delta=n*.002
        verts.extend([a+delta,b+delta,b.lerp(c,t)+delta,a.lerp(c,t)+delta])
        faces.append((base,base+1,base+2,base+3))
    assert faces,ob.name
    clone=ob.copy();clone.data=ob.data.copy()
    clone.name=ob.name+' narrow hem';bpy.context.scene.collection.objects.link(clone)
    proxy(clone,rig,verts,faces,[(.42,.09,.032,1.)]*len(faces))
    normalize(clone)
    return clone

def evaluated_matrix(ob,graph):
    e=ob.evaluated_get(graph);m=e.to_mesh();m.calc_loop_triangles()
    verts=[e.matrix_world@v.co for v in m.vertices];faces=[tuple(f.vertices) for f in m.loop_triangles]
    e.to_mesh_clear()
    return verts,faces

def action_fitting(parts,rig):
    """Measure five actual headwind deformation samples, either half separately."""
    action=bpy.data.actions['action_122_headwind']
    rig.animation_data.action=action;rig.animation_data.action_slot=action.slots[0]
    rows=[];orientation={};minimum={}
    for frame in (0,16,32,48,64):
        bpy.context.scene.frame_set(frame)
        graph=bpy.context.evaluated_depsgraph_get()
        row={'frame':frame}
        for side in ('Left','Right'):
            coat=next(o for o in parts if o.name==side+' storm coat')
            horse=next(o for o in parts if o.name==side+' rearing horse')
            verts,faces=evaluated_matrix(coat,graph)
            b=BVHTree.FromPolygons(verts,faces,all_triangles=True)
            points,_=evaluated_matrix(horse,graph)
            hits=[b.find_nearest(v) for v in points]
            dist=[h[3] for h in hits]
            raw=[(v-h[0]).dot(h[1]) for v,h in zip(points,hits)]
            if frame==0:orientation[side]=1 if sum(raw)>=0 else -1
            signed=[x*orientation[side] for x in raw]
            if side not in minimum:minimum[side]=signed.copy()
            else:minimum[side]=[min(a,b) for a,b in zip(minimum[side],signed)]
            row[side]={'max_gap_mm':round(max(dist)*1000,3),'mean_gap_mm':round(sum(dist)/len(dist)*1000,3),'samples':len(dist),'signed_min_mm':round(min(signed)*1000,3),'behind_gt_1mm':sum(i<-.001 for i in signed)}
        rows.append(row)
    rig.animation_data.action=None
    for pb in rig.pose.bones:pb.matrix_basis.identity()
    bpy.context.scene.frame_set(0)
    bpy.context.view_layer.update()
    return rows,minimum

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
    caps=MID if distance==40 else FAR
    bpy.ops.object.select_all(action='DESELECT')
    for ob in list(parts):
        if ob.name not in caps:
            parts.remove(ob);bpy.data.objects.remove(ob,do_unlink=True);continue
        if distance==40:
            components(ob,limit=.018 if ob.name not in ('Brows and mouth','Cheek paint','Chest toggles') else .004)
        else:
            if ob.name=='Fleece':
                parts.remove(ob);parts.extend(split_components(ob,[40,16]));continue
            if ob.name=='Peaked cap':
                parts.remove(ob);parts.extend(split_components(ob,[26,28]));continue
            if 'plait' in ob.name:braid_shell(ob,rig)
            elif ' hand' in ob.name:hull(ob,rig)
            elif ' shoe' in ob.name:components(ob,largest_only=True)
            elif 'storm coat' in ob.name:
                # The largest component is the complete tessellated garment panel,
                # with the original baked indigo and red hem colors.
                components(ob,largest_only=True)
            elif 'rearing horse' in ob.name:components(ob,largest_only=True)
            elif ob.name=='Combed hair' or 'long ear' in ob.name:components(ob,largest_only=True)
            elif ob.name=='Riding belt':components(ob,largest_only=True)
            elif ob.name=='Sash ends':components(ob,ranks={0,1})
            elif ob.name=='Diagonal overlap':components(ob,largest_only=True)
            elif ob.name=='Moustache and chin':components(ob,largest_only=True)
            else:components(ob,limit=.018)
        reduce(ob,caps[ob.name])
    for ob in parts:
        normalize(ob);ob.data.validate();ob.data.calc_loop_triangles()
        print('PART',distance,ob.name,len(ob.data.loop_triangles),flush=True)
        assert len(ob.data.polygons)>0
    fits={};directions={}
    for side in ('Left','Right'):
        h=next(o for o in parts if o.name==side+' rearing horse')
        c=next(o for o in parts if o.name==side+' storm coat')
        fits[side],directions[side]=coat_fit_horse(h,c,offset=.008 if distance==40 else .012)
    if distance==120:
        overlap=next(o for o in parts if o.name=='Diagonal overlap')
        torso=next(o for o in parts if o.name=='Shoulders and continuous sleeves')
        fits['diagonal_overlap'],_=coat_fit_horse(overlap,torso,offset=.011,rear=False)
        parts.extend(hem_strip(ob,rig) for ob in list(parts) if ob.name.endswith('storm coat'))
    # Correct only vertices observed behind the moving cloth, in the bind
    # surface-outward direction. Preserve the rest of the individually fitted
    # thread and remeasure rather than loosening the whole garment.
    measurements,minimum=action_fitting(parts,rig)
    cumulative={side:[0.]*len(gaps) for side,gaps in minimum.items()}
    for attempt in range(3):
        changed=False
        for side,gaps in minimum.items():
            h=next(o for o in parts if o.name==side+' rearing horse')
            for i,gap in enumerate(gaps):
                shift=min(.016-cumulative[side][i],max(0.,.001-gap))
                if shift>.0001:
                    h.data.vertices[i].co+=directions[side][i]*shift
                    cumulative[side][i]+=shift;changed=True
            h.data.update()
        if not changed:break
        measurements,minimum=action_fitting(parts,rig)
    evidence={'rest_refits':fits,'adaptive_nudges_mm':{
        side:{'max':round(max(val)*1000,3),'count':sum(v>.0001 for v in val)} for side,val in cumulative.items()},
        'headwind_action_samples':measurements}
    count=sum(len(o.data.loop_triangles) for o in parts)
    print('LOD',distance,count,flush=True)
    assert count <= (5000 if distance==40 else 900),count
    for ob in parts:ob.select_set(True)
    bpy.context.view_layer.objects.active=parts[0]
    bpy.ops.object.join()
    merged=bpy.context.object;merged.name=f'122 distance {distance}m'
    assert merged.find_armature()==rig
    bpy.ops.object.select_all(action='DESELECT')
    for ob in (merged,rig):ob.select_set(True)
    for ob in scene.objects:
        if ob.type=='EMPTY':ob.select_set(True)
    bpy.context.view_layer.objects.active=rig
    out=ROOT/'lod'/f'{distance}m'/'122.glb'
    out.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,
         export_yup=True,export_extras=True,export_skins=True,export_animations=True,
         export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,
         export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
    evidence['sha256']=hashlib.sha256(out.read_bytes()).hexdigest()
    return evidence

if __name__=='__main__':
    assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
    data={str(d)+'m':cuts(d) for d in (40,120)}
    (OUT/'122-fitting.json').write_text(json.dumps(data,indent=2)+'\n')
