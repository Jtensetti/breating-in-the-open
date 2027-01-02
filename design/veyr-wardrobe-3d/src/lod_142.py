"""142 Bells of Remembrance: individually fitted distance skin studies.
The one-shoulder embroidered mantle and long silver plait remain distinct.
Blender 5.3.1; the verified close export is immutable and hash-checked.
"""
from pathlib import Path
import math,hashlib,json
import bpy,bmesh
from mathutils import Vector
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree

ROOT=Path(__file__).resolve().parents[1]
NEAR=ROOT/'rigged/142.glb'
EXPECTED='9490c8b84790b62c44c86606b9459a7ab25825e0712f24e5f1476cdd4bfdf67c'
OUT=ROOT/'lod/evidence'
OUT.mkdir(exist_ok=True,parents=True)
MID={
 'Brows and mouth':130,'Cheek paint':30,'Cheeks and nose bridge':245,
 'Combed hair':150,'Crown locks':265,'Gathered hair':58,'Ivory piping':60,
 'Joined seat and folded trousers':140,'Memorial clasps':100,'Moustache and chin':75,
 'Nape':50,'Pale knot':155,'Shoulders and continuous sleeves':470,
 'Silver plait':300,'Single shoulder mantle':840,'Standing collar':145,
}
for side in ('Left','Right'):
 for part,cap in {'embroidered wrist':70,'hand':110,'lake coat':345,'long ear':70,'shoe':215}.items():
  MID[f'{side} {part}']=cap
FAR={'Cheeks and nose bridge':42,'Combed hair':38,'Gathered hair':12,
 'Ivory piping':12,'Joined seat and folded trousers':30,
 'Memorial clasps':36,'Moustache and chin':8,'Nape':12,'Pale knot':40,
 'Shoulders and continuous sleeves':110,'Silver plait':54,
 'Single shoulder mantle':170,'Standing collar':28}
for side in ('Left','Right'):
 for part,cap in {'hand':16,'lake coat':68,'long ear':18,'shoe':42}.items():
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

def cap_shell(ob,rig):
    # A thin swept-silver scalp shell outside the measured close cranium, so
    # reduction does not create scalp holes around the ceremonial hairstyle.
    n=10;verts=[]
    for j in range(n):
        a=j*2*math.pi/n;front=max(0.,-math.sin(a));back=max(0.,math.sin(a))
        verts.append((.123*math.cos(a),.008+.143*math.sin(a),1.724+.063*front-.067*back))
    for j in range(n):
        a=j*2*math.pi/n
        verts.append((.104*math.cos(a),.008+.116*math.sin(a),1.841+.017*max(0.,-math.sin(a))))
    verts.append((0,.008,1.882))
    faces=[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)]
    faces.extend((n+j,n+(j+1)%n,2*n) for j in range(n))
    faces.append(tuple(reversed(range(n))))
    colors=[(.64,.58,.54,1) if j%2 else (.72,.67,.61,1) for j in range(len(faces))]
    proxy(ob,rig,verts,faces,colors)

def plait_shell(ob,rig):
    # 6 sections follow the measured single braid, narrowing into the
    # nephrite knot and tail. The four named hair joints are independent.
    n=6
    rows=[(1.751,-.002,.137,.027),(1.651,-.014,.196,.041),
        (1.493,-.024,.28,.036),(1.34,-.024,.31,.033),
        (1.25,-.027,.316,.025),(1.13,-.028,.315,.006)]
    verts=[(x+r*math.cos(j*2*math.pi/n),y+r*.83*math.sin(j*2*math.pi/n),z) for z,x,y,r in rows for j in range(n)]
    faces=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(rows)-1) for j in range(n)]
    faces.extend([tuple(reversed(range(n))),tuple((len(rows)-1)*n+j for j in range(n))])
    colors=[(.55,.50,.46,1) if i%2 else (.70,.66,.61,1) for i in range(len(faces))]
    for j in range(18,24):colors[j]=(.34,.40,.25,1)
    proxy(ob,rig,verts,faces,colors)

def merge_left_sash(parts):
    """The actual left skirt shares vertices and exact skin with its inset
    ivory sash panels. Weld those edges together before simplifying so no
    blue/ivory split creates a hole. Both original materials survive as colors."""
    coat=next(o for o in parts if o.name=='Left lake coat')
    sash=next(o for o in parts if o.name=='Sash ends')
    parts.remove(sash)
    bpy.ops.object.select_all(action='DESELECT')
    coat.select_set(True);sash.select_set(True)
    bpy.context.view_layer.objects.active=coat
    bpy.ops.object.join()
    assert coat.find_armature()

def rank_groups(ob):
    bm=bmesh.new();bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000015)
    seen=set();groups=[]
    for start in bm.verts:
        if start in seen:continue
        queue=[start];seen.add(start)
        for v in queue:
            for e in v.link_edges:
                u=e.other_vert(v)
                if u not in seen:seen.add(u);queue.append(u)
        diag=Vector(tuple(max(v.co[k] for v in queue)-min(v.co[k] for v in queue) for k in range(3))).length
        groups.append((len(queue),diag,[v.co.copy() for v in queue]))
    bm.free()
    return sorted(groups,key=lambda g:g[0],reverse=True)

def align_ribbons(ob,target,offset=.011,side=1):
    """Project actual motif surfaces to their reduced parent and bind to the
    triangle's interpolated weights, keeping embroidery visible in animation."""
    m=target.data;m.calc_loop_triangles()
    faces=[tuple(f.vertices) for f in m.loop_triangles if sum(m.vertices[i].co.y for i in f.vertices)*side/3 > -.06]
    verts=[v.co.copy() for v in m.vertices]
    b=BVHTree.FromPolygons(verts,faces,all_triangles=True)
    for v in ob.data.vertices:
        p,n,i,dist=b.ray_cast((v.co.x,side*.8,v.co.z),(0,-side,0))
        if p is None:p,n,i,dist=b.find_nearest(v.co)
        if p is None:continue
        inds=faces[i];a,c,d=(verts[k] for k in inds)
        u=c-a;w=d-a;q=p-a
        den=u.dot(u)*w.dot(w)-u.dot(w)**2
        if abs(den)<1e-14:bary=(1.,0.,0.)
        else:
            c0=(q.dot(u)*w.dot(w)-q.dot(w)*u.dot(w))/den
            c1=(q.dot(w)*u.dot(u)-q.dot(u)*u.dot(w))/den
            bary=tuple(max(0.,x) for x in (1-c0-c1,c0,c1))
        z=sum(bary);weights={}
        for idx,wgt in zip(inds,bary):
            for g in m.vertices[idx].groups:
                name=target.vertex_groups[g.group].name
                weights[name]=weights.get(name,0.)+g.weight*wgt/z
        for g in list(v.groups):ob.vertex_groups[g.group].remove([v.index])
        ordered=sorted(weights.items(),key=lambda g:g[1],reverse=True)[:4];total=sum(x for _,x in ordered)
        for key,value in ordered:
            if key not in ob.vertex_groups:ob.vertex_groups.new(name=key)
            ob.vertex_groups[key].add([v.index],value/total,'REPLACE')
        n=n if n.y*side>0 else -n
        v.co=p+n*offset
    ob.data.update()

def mantle_decoration(source,main,rig):
    """The atlas' pale leaf-stem motif must remain readable from the rear.
    Trace it over the actual reduced rear mantle, not a floating flat decal.
    """
    parts=[]
    for side,stems in (
       (1,[[(-.15,1.52),(-.17,1.38),(-.19,1.23),(-.21,1.08),(-.23,.93),(-.25,.78),(-.26,.62),(-.28,.49)],
           [(-.25,1.48),(-.275,1.33),(-.30,1.17),(-.33,1.02),(-.35,.86),(-.37,.70),(-.37,.56)]]),
       (-1,[[(-.12,1.58),(-.20,1.55),(-.28,1.52),(-.37,1.48),(-.43,1.43)]])):
        outv=[];outf=[]
        def add(pts,faces):
            k=len(outv);outv.extend((x,side*.25,z) for x,z in pts)
            outf.extend(tuple(k+j for j in f) for f in faces)
        for rows in stems:
            strips=[]
            for i,(x,z) in enumerate(rows):
                ax,az=rows[max(0,i-1)];bx,bz=rows[min(len(rows)-1,i+1)]
                dx,dz=bx-ax,bz-az;L=math.hypot(dx,dz)
                strips.extend([(x+dz/L*.008,z-dx/L*.008),(x-dz/L*.008,z+dx/L*.008)])
            add(strips,[(i*2,i*2+1,i*2+3,i*2+2) for i in range(len(rows)-1)])
            for i in range(1,len(rows)-1):
                x,z=rows[i];sign=(-1)**i
                if side==1:
                    tip=(x+sign*.055,z+.067)
                    pts=[(x,z),(x+sign*.043,z+.020),tip,(x+sign*.014,z+.038)]
                else:
                    tip=(x-.065,z-.020*sign)
                    pts=[(x,z),(x-.035,z+.014*sign),tip,(x-.026,z-.020*sign)]
                add(pts,[(0,1,2,3)])
        ob=source.copy();ob.data=source.data.copy()
        ob.name='Single shoulder mantle distant embroidery'
        bpy.context.scene.collection.objects.link(ob)
        proxy(ob,rig,outv,outf,[(.75,.61,.41,1)]*len(outf))
        align_ribbons(ob,main,offset=.012,side=side)
        parts.append(ob)
    # Main long central and lower edge uses a thin pale border on actual
    # boundary edge triangles; keep only the rear and lower outer edge.
    m=main.data;incidence={}
    for f in m.polygons:
        for i in f.edge_keys:incidence.setdefault(i,[]).append(f)
    borders=[]
    for edge,fs in incidence.items():
        if len(fs)!=1:continue
        a,c=[m.vertices[i].co.copy() for i in edge]
        if max(a.z,c.z)<.51 or (min(a.y,c.y)>.16 and max(a.x,c.x)>-.145):
            borders.append((a,c,fs[0],edge))
    borders=sorted(borders,key=lambda x:(x[0]-x[1]).length,reverse=True)[:10]
    outv=[];outf=[]
    for a,c,f,edge in borders:
        w=next((m.vertices[i].co.copy() for i in f.vertices if i not in edge),None)
        if w is None:continue
        t=max(.03,min(.20,.015/max(.002,(w-(a+c)/2).length)))
        n=f.normal.copy();p=(a+c+w)/3
        if n.dot(Vector((p.x,p.y,0)))<0:n=-n
        k=len(outv);delta=n*.004
        outv.extend([a+delta,c+delta,c.lerp(w,t)+delta,a.lerp(w,t)+delta])
        outf.append((k,k+1,k+2,k+3))
    if outf:
        ob=main.copy();ob.data=main.data.copy();ob.name='Single shoulder mantle pale hem'
        bpy.context.scene.collection.objects.link(ob)
        proxy(ob,rig,outv,outf,[(.75,.61,.41,1)]*len(outf));parts.append(ob)
    print('MANTLE_ORNAMENT',sum(len(o.data.loop_triangles) for o in parts),flush=True)
    return parts

def pale_sash_shell(ob,rig):
    n=10
    rows=[(1.102,.178,.150),(1.142,.187,.166),(1.178,.181,.160)]
    verts=[(rx*math.cos(j*2*math.pi/n),ry*math.sin(j*2*math.pi/n),z) for z,rx,ry in rows for j in range(n)]
    faces=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(2) for j in range(n)]
    proxy(ob,rig,verts,faces,[(.75,.64,.49,1)]*len(faces))

def collar_shell(ob,rig):
    # Preserve tall standing collar and its light edge at distance.
    n=6
    rows=[(1.516,.100,.09),(1.569,.093,.092),(1.607,.101,.098)]
    verts=[(rx*math.cos(j*2*math.pi/n),ry*math.sin(j*2*math.pi/n),z) for z,rx,ry in rows for j in range(n)]
    faces=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(2) for j in range(n)]
    # Open neck tube; no top face over the skin.
    colors=[(.045,.085,.17,1)]*6+[(.60,.53,.42,1)]*6
    proxy(ob,rig,verts,faces,colors)

def clasps_proxy(ob,rig):
    # Five horizontal pale bars precisely positioned at close clasp levels.
    groups=rank_groups(ob)[:5]
    pts=[];faces=[]
    for _,_,vs in groups:
        x0=min(v.x for v in vs);x1=max(v.x for v in vs)
        y=min(v.y for v in vs)-.002
        z=sum(v.z for v in vs)/len(vs)
        base=len(pts)
        pts.extend([(x0,y,z-.007),(x1,y,z-.007),(x1,y,z+.007),(x0,y,z+.007)])
        faces.append((base,base+1,base+2,base+3))
        # Diamond end ornaments retain the rich clasp pattern at far distances.
        for x in (x0,x1):
            i=len(pts)
            pts.extend([(x-.009,y-.001,z),(x,y-.001,z-.011),(x+.009,y-.001,z),(x,y-.001,z+.011)])
            faces.append((i,i+1,i+2,i+3))
    proxy(ob,rig,pts,faces,[(.72,.62,.47,1)]*len(faces))

def evaluated(ob,graph):
    e=ob.evaluated_get(graph);m=e.to_mesh();m.calc_loop_triangles()
    verts=[e.matrix_world@v.co for v in m.vertices];faces=[tuple(f.vertices) for f in m.loop_triangles]
    e.to_mesh_clear()
    return verts,faces

def fit_measurements(parts,rig):
    braid=next(o for o in parts if o.name=='Silver plait')
    capes=[o for o in parts if o.name.startswith('Single shoulder mantle')]
    actions={}
    for action,frames in [('idle-loop',72),('walk-loop',30),('run-loop',20),('turn',36),('action_142_memorial_bow',64)]:
        a=bpy.data.actions[action];rig.animation_data.action=a;rig.animation_data.action_slot=a.slots[0]
        rows=[]
        for frame in sorted(set(range(0,frames+1,2))|{frames}):
            bpy.context.scene.frame_set(frame)
            graph=bpy.context.evaluated_depsgraph_get()
            pb,pf=evaluated(braid,graph)
            b=BVHTree.FromPolygons(pb,pf,all_triangles=True)
            count=0;distance=float('inf')
            for cape in capes:
                v,f=evaluated(cape,graph)
                c=BVHTree.FromPolygons(v,f,all_triangles=True)
                count+=len(c.overlap(b));distance=min(distance,min(c.find_nearest(p)[3] for p in pb))
            rows.append({'frame':frame,'triangle_pairs':count,'min_braid_vertex_gap_mm':round(distance*1000,3)})
        actions[action]=rows
    rig.animation_data.action=None
    for pb in rig.pose.bones:pb.matrix_basis.identity()
    bpy.context.scene.frame_set(0)
    bpy.context.view_layer.update()
    return actions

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
    original_sash=None
    if distance==120:
        s=next(o for o in parts if o.name=='Sash ends')
        original_sash=s.copy();original_sash.data=s.data.copy()
        original_sash.name='Sash ends distance overlay'
        scene.collection.objects.link(original_sash)
    merge_left_sash(parts)
    caps=MID if distance==40 else FAR
    bpy.ops.object.select_all(action='DESELECT')
    for ob in list(parts):
        if ob.name not in caps:
            parts.remove(ob);bpy.data.objects.remove(ob,do_unlink=True);continue
        if distance==40:
            components(ob,limit=.014 if ob.name not in ('Brows and mouth','Cheek paint','Memorial clasps') else .004)
        else:
            if ob.name=='Silver plait':plait_shell(ob,rig)
            elif ob.name=='Combed hair':cap_shell(ob,rig)
            elif ob.name=='Memorial clasps':clasps_proxy(ob,rig)
            elif ob.name=='Standing collar':collar_shell(ob,rig)
            elif ob.name=='Pale knot':pale_sash_shell(ob,rig)
            elif ' hand' in ob.name:hull(ob,rig)
            elif ob.name=='Single shoulder mantle':
                original=ob.copy();original.data=ob.data.copy()
                scene.collection.objects.link(original)
                components(ob,largest_only=True);reduce(ob,94)
                decor=mantle_decoration(original,ob,rig);parts.extend(decor)
                bpy.data.objects.remove(original,do_unlink=True)
                continue
            elif ob.name in ('Pale knot','Gathered hair') or any(s in ob.name for s in (' shoe','long ear')):components(ob,largest_only=True)
            elif ob.name=='Moustache and chin':components(ob,largest_only=True)
            elif ob.name=='Ivory piping':components(ob,largest_only=True)
            else:components(ob,limit=.017)
        reduce(ob,caps[ob.name])
    if original_sash is not None:
        components(original_sash,limit=.01);reduce(original_sash,14)
        coat=next(o for o in parts if o.name=='Left lake coat')
        align_ribbons(original_sash,coat,offset=.012,side=-1)
        parts.append(original_sash)
    for ob in parts:
        normalize(ob);ob.data.validate();ob.data.calc_loop_triangles()
        print('PART',distance,ob.name,len(ob.data.loop_triangles),flush=True)
        assert len(ob.data.polygons)>0
    evidence={'braid_vs_mantle':fit_measurements(parts,rig)}
    count=sum(len(o.data.loop_triangles) for o in parts)
    print('LOD',distance,count,flush=True)
    assert count <= (5000 if distance==40 else 900),count
    for ob in parts:ob.select_set(True)
    bpy.context.view_layer.objects.active=parts[0]
    bpy.ops.object.join()
    merged=bpy.context.object;merged.name=f'142 distance {distance}m'
    assert merged.find_armature()==rig
    bpy.ops.object.select_all(action='DESELECT')
    for ob in (merged,rig):ob.select_set(True)
    for ob in scene.objects:
        if ob.type=='EMPTY':ob.select_set(True)
    bpy.context.view_layer.objects.active=rig
    out=ROOT/'lod'/f'{distance}m'/'142.glb'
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
    (OUT/'142-fitting.json').write_text(json.dumps(data,indent=2)+'\n')
