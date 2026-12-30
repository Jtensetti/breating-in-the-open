"""Distance studies for 141, The Reed Cutter.

Read only the accepted close export. 40m cuts detailed sections and refits the open wading wrap and mantle; at
120m the long wraps, shoulder cloth, braids and curved sickle are fitted to the verified clip.
"""
from pathlib import Path
import math, sys, hashlib
import bpy, bmesh
from mathutils import Vector, Matrix
from mathutils.kdtree import KDTree

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
NEAR=ROOT/'rigged/141.glb'
EXPECTED='0d59ef592c8fb4c80ff93141da81689bb3541426ef62f3cd4609b1055bbf813c'
UNIT=.002
# Linear colors sampled from the accepted export, not arbitrary faction swatches.
SKIN=(.301,.087,.038); HAIR=(.888,.784,.672); HAIR_SHADE=(.578,.413,.287)
SLATE=(.133,.184,.238); INDIGO=(.030,.028,.095); LINEN=(.863,.708,.479)
LINEN_SHADE=(.672,.558,.376); HIDE=(.184,.056,.025); BORDER=(.784,.509,.235)
SAFFRON=(.863,.301,.018); AMBER=(.687,.223,.018); DARK=(.018,.010,.014)
METAL=(.631,.418,.171)

def weld(ob):
    bm=bmesh.new();bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000015)
    bm.to_mesh(ob.data);bm.free();ob.data.update()

def normal_weights(ob):
    for v in ob.data.vertices:
        values=sorted([(g.group,g.weight) for g in v.groups if g.weight>1e-8],
                      key=lambda x:x[1],reverse=True)[:4]
        assert values,(ob.name,v.index)
        for g in list(v.groups):
            ob.vertex_groups[g.group].remove([v.index])
        total=sum(w for _,w in values)
        for group,w in values:
            ob.vertex_groups[group].add([v.index],w/total,'REPLACE')
    ob.data.update()

def reduce_part(ob,target):
    weld(ob); bcount=len(ob.data.loop_triangles)
    bpy.context.view_layer.objects.active=ob
    if bcount>target:
        mod=ob.modifiers.new('Distance-cut section','DECIMATE')
        mod.ratio=target/bcount;mod.use_collapse_triangulate=True
        bpy.ops.object.modifier_move_up(modifier=mod.name);bpy.ops.object.modifier_apply(modifier=mod.name)
    assert len(ob.data.polygons)>0,ob.name
    print('REDUCE',ob.name,bcount,'->',len(ob.data.loop_triangles))
    normal_weights(ob)

def middle(parts):
    targets={'Blouse tie':145,'Brows and mouth':220,'Cheek paint':36,'Cheeks and nose bridge':250,
             'Combed hair':105,'Crown locks':215,'Hair knot':45,
             'Joined seat and folded trousers':410,'Nape':50,
             'Reed sickle':140,'Saffron waist':210,'Sash ends':125,
             'Shoulders and continuous sleeves':660,'White plaits':430}
    for side in ('Left','Right'):
        targets.update({side+' '+part:n for part,n in {
           'foot binding':100,'hand':125,'long ear':75,'shoe':100}.items()})
    assert set(targets)=={ob.name for ob in parts}
    for ob in parts: reduce_part(ob,targets[ob.name])
    return parts

def fitted(rig,original,distance):
    parts=[];cloth=bpy.data.materials['Dyed surfaces']
    byname={ob.name:ob for ob in original}
    nearest={}
    # Transfer weights from the same fitted garment section, not from unrelated
    # nearby body parts. Source-weight interpolation preserves individual wrap panels,
    # shoulder mantle, braids, saffron waistband and the rigid tool.
    def weight_source(name):
        if name not in nearest:
            old=byname[name];k=KDTree(len(old.data.vertices));ww=[]
            for v in old.data.vertices:
                k.insert(old.matrix_world@v.co,v.index)
                ww.append({old.vertex_groups[g.group].name:g.weight for g in v.groups if g.weight>1e-8})
            k.balance(); nearest[name]=(k,ww)
        return nearest[name]
    def add(name,source,coords,faces,colors,material=None):
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata([Vector(p)*UNIT for p in coords],[],faces);mesh.update()
        mesh.materials.append(material or cloth)
        attr=mesh.color_attributes.new(name='Color',type='BYTE_COLOR',domain='CORNER')
        uv=mesh.uv_layers.new(name='UVMap')
        for face in mesh.polygons:
            face.use_smooth=True
            color=colors(face.index) if callable(colors) else colors
            for loop in face.loop_indices:
                p=mesh.vertices[mesh.loops[loop].vertex_index].co/UNIT
                ax=max(range(3),key=lambda k:abs(face.normal[k]))
                a,b=[i for i in range(3) if i!=ax]
                uv.data[loop].uv=((p[a]+250)/1200,(p[b]+250)/1200)
                attr.data[loop].color=(*color,1)
        ob=bpy.data.objects.new(name,mesh);bpy.context.scene.collection.objects.link(ob)
        ob.parent=rig;ob.matrix_world=Matrix.Identity(4)
        groups={};k,ww=weight_source(source)
        for v in mesh.vertices:
            weights={}
            for _,index,dist in k.find_n(v.co,3):
                factor=1/(.001+dist)**2
                for j,w in ww[index].items():
                    weights[j]=weights.get(j,0)+w*factor
            ranked=sorted(weights.items(),key=lambda x:x[1],reverse=True)[:4]
            norm=sum(w for _,w in ranked)
            for j,w in ranked:
                if j not in groups: groups[j]=ob.vertex_groups.new(name=j)
                groups[j].add([v.index],w/norm,'REPLACE')
        ob.modifiers.new('Skin','ARMATURE').object=rig
        parts.append(ob)
    def grid(name,source,rows,colors,closed=True,cap=False,skip=()):
        n=len(rows[0]);quads=[];cols=[]
        for i in range(len(rows)-1):
            for j in range(n if closed else n-1):
                if (i,j) in skip:continue
                k=(j+1)%n
                quads.append((i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j))
                cols.append(colors(i,j) if callable(colors) else colors)
        if cap:
            quads += [tuple(reversed(range(n))),tuple((len(rows)-1)*n+j for j in range(n))]
            cols += [cols[0],cols[-1]]
        add(name,source,sum(rows,[]),quads,lambda i:cols[i])
    def loft(name,source,rows,n,col):
        # z, centre x, centre y, half width, half depth
        grid(name,source,[[(x+(w*1.12 if n==6 else w)*math.sin(math.tau*j/n),y-d*math.cos(math.tau*j/n),z)
                          for j in range(n)] for z,x,y,w,d in rows],col,cap=True)
    # Resample the actual construction loops underlying the two large cloth
    # pieces. The two sides of the wrap never connect across the slit.
    import form,m141
    from finish_fox import ease
    form.reset();m141.build()
    pattern=form._parts
    skirt=pattern['Open wading wrap'][0]
    def wrap_pt(i,j):
        x,y,z=Vector(skirt[i*121+j])/UNIT
        a=ease((534-z)/109)
        return (x*(1.09+.13*a),y*(1.15+.28*a),z)
    sr=(0,1,3,5,8,11,14,18,21,23) if distance==40 else (0,5,11,18,23)
    sc=(0,2,*range(6,120,6),118,120) if distance==40 else (0,3,*range(12,120,12),117,120)
    grid('Open fitted wading wrap','Wading wrap',[[wrap_pt(i,j) for j in sc] for i in sr],
         lambda i,j:HIDE if j in (0,len(sc)-2) else LINEN_SHADE if j%4==0 else LINEN,closed=False)
    mantle=pattern['Indigo mantle'][0]
    def drape_pt(i,j):
        x,y,z=Vector(mantle[i*41+j])/UNIT
        f=ease((765-z)/170)
        return (x*(1+.18*f),y+17*ease((i-12)/9),z)
    mr=tuple(range(0,37,2)) if distance==40 else (0,5,10,15,20,26,31,36)
    mc=(0,1,4,8,12,16,20,24,28,32,36,39,40) if distance==40 else (0,2,12,20,30,38,40)
    grid('Indigo mantle continuous panel','Indigo mantle',[[drape_pt(i,j) for j in mc] for i in mr],
         lambda i,j:BORDER if j in (0,len(mc)-2) or (i==len(mr)-2 and distance==40) else INDIGO,closed=False)
    if distance==40:
        # Pale stylised leaf stitching follows its sloping right edge; this
        # keeps the distinctive decoration readable instead of torn colour
        # fragments from the independent old embroidery geometry.
        for i in range(2,34,4):
            p=Vector(drape_pt(i,34))+Vector((3,-4 if i<12 else 4,0))
            tip=p+Vector((7 if i%8 else -8,3,12))
            coords=[p,p+Vector((3,0,6)),tip,p+Vector((-3,0,6))]
            add('Mantle leaf motif '+str(i),'Indigo mantle',coords,[(0,1,2,3)],BORDER)
        for name in ('Wading wrap','Indigo mantle'):
            bpy.data.objects.remove(byname[name],do_unlink=True)
        form.reset()
        return parts
    form.reset()
    # Keep the continuous body and lower shell, not separate severed limbs.
    # Preserve the wider visible knee and ankle at the wading slit.
    retain={'Shoulders and continuous sleeves':180,'Joined seat and folded trousers':110,
            'Cheeks and nose bridge':42,'Nape':14}
    for name,budget in retain.items():
        ob=byname[name];reduce_part(ob,budget);parts.append(ob)
    # White plaits, crown and ears. Four simplified tapered rope shapes
    # remain sufficient to read the swept long hairstyle at distance.
    # A swept irregular hairline: high at forehead, low at nape. Wider
    # fitted crown covers the face shell without replacing the forehead.
    crown=[]
    for z,x,y,w,d in ((810,0,13,51,54),(855,0,8,55,61),(888,0,3,28,37)):
        ring=[]
        for j in range(6):
            a=math.tau*j/6
            zz=z+(26*math.cos(a) if z==810 else 8*math.cos(a) if z==855 else 0)
            ring.append((x+w*math.sin(a)*1.12,y-d*math.cos(a),zz))
        crown.append(ring)
    grid('White swept cap','Combed hair',crown,HAIR,cap=True)
    for k in (-2,-.66,.66,2):
        ps=[(k*(8+10*math.sin(t*2.7))+6*math.sin(t*8+k*2),
             72+8*math.cos(k*2)+84*math.sin(t*math.pi*.8),
             841-(271-28*abs(k))*t) for t in (0,.4,.7,1)]
        grid('White plait mass '+str(k),'White plaits',[
             [(x+r*math.sin(j*math.tau/3),y-r*math.cos(j*math.tau/3),z) for j in range(3)]
             for (x,y,z),r in zip(ps,(8,8,6,2))],HAIR if k>0 else HAIR_SHADE,cap=True)
    for sign,side in ((1,'Left'),(-1,'Right')):
        rows=[(35,0,10,12,810),(56,5,11,12,815),(94,28,5,4,822),(105,49,.55,.65,825)]
        grid(side+' pointed ear',side+' long ear',[[(sign*x,(y-d*math.cos(j*math.tau/4))*.68,
             816+(z+h*math.sin(j*math.tau/4)-816)*.83) for j in range(4)] for x,y,d,h,z in rows],
             SKIN,cap=True)
        # Real closed low-poly foot and hand shells retain the bone-bound
        # stance and asymmetric sickle grip. Hands use near bounds.
        if sign>0:
            hand_rows=[(375,156,-22,13,16),(430,164,-22,14,19),(471,162,-19,11,12)]
        else:
            hand_rows=[(405,-149,-22,13,16),(430,-164,-22,14,19),(471,-162,-19,11,12)]
        loft(side+' hand proxy',side+' hand',hand_rows,4,SKIN)
        loft(side+' wading shoe',side+' shoe',[(0,sign*52,-32,23,61),
             (17,sign*54,-32,27,62),(41,sign*48,-6,20,31),(48,sign*48,0,20,23)],4,
             lambda i,j:SLATE if i else DARK)
    # The saffron waist is bone-rigid; the loose two ends bend separately.
    loft('Saffron gathered waist','Saffron waist',[(475,0,0,93,76),
         (510,0,0,97,80),(550,0,0,75,60)],8,lambda i,j:SAFFRON if i else AMBER)
    for k in range(2):
        def sash(t,j):return (55+19*k+18*t+7*j,-82-55*t-12*math.sin(math.pi*t)+4*math.sin(j*4+t),
                              511-(193-54*k)*t-4*j)
        grid('Saffron loose end '+str(k),'Sash ends',
             [[sash(t,j) for j in (-2,0,2)] for t in (0,.55,1)],
             lambda i,j:SAFFRON if j else AMBER,closed=False)
    # Actual rigid hook remains in right hand. Blade's curved profile follows
    # the verified 17-row drafting curve with fewer rings. Keep the handle
    # physically closed; the metal blade shares the original sickle joint.
    hmat=bpy.data.materials['Hardware']
    coords=[(-155+6*math.cos(j*math.tau/4),y,411+6*math.sin(j*math.tau/4))
            for y in (18,-95) for j in range(4)]
    add('Reed sickle handle','Reed sickle',coords,[(j,(j+1)%4,(j+1)%4+4,j+4) for j in range(4)]
        +[(3,2,1,0),(4,5,6,7)],HIDE)
    rows=[]
    for i in range(5):
        a=i*2.67/4;width=9*(1-(i/4)**4)+.4
        rows.append([(-155+s,-98-(61+w)*math.sin(a),472-(61+w)*math.cos(a)) for w,s in [(width,0),(0,3),(-width,0),(0,-3)]])
    flat=[p for row in rows for p in row]
    faces=[(i*4+j,i*4+(j+1)%4,(i+1)*4+(j+1)%4,(i+1)*4+j) for i in range(len(rows)-1) for j in range(4)]
    faces += [(3,2,1,0),(16,17,18,19)]
    add('Reed sickle curved metal edge','Reed sickle',flat,faces,METAL,hmat)
    for ob in original:
        if ob.name not in retain:bpy.data.objects.remove(ob,do_unlink=True)
    return parts

def make(distance):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(NEAR))
    scene=bpy.context.scene
    rig,=[o for o in scene.objects if o.type=='ARMATURE']
    for track in rig.animation_data.nla_tracks:track.mute=True
    rig.animation_data.action=None
    for b in rig.pose.bones:b.matrix_basis.identity()
    bpy.context.view_layer.update()
    original=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    if distance==40:
        rebuilt=fitted(rig,original,distance)
        remaining=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig and o not in rebuilt]
        parts=middle(remaining)+rebuilt
    else:
        parts=fitted(rig,original,distance)
    for ob in parts:
        ob.data.validate();normal_weights(ob)
        ob.data.calc_loop_triangles()
        print('PART',distance,ob.name,len(ob.data.loop_triangles),flush=True)
    count=sum(len(o.data.loop_triangles) for o in parts)
    print('TOTAL',distance,count,flush=True)
    assert count <= (5000 if distance==40 else 900),count
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:o.select_set(True)
    bpy.context.view_layer.objects.active=parts[0]
    bpy.ops.object.join()
    merged=bpy.context.object;merged.name=f'141 distance {distance}m'
    assert merged.find_armature()==rig
    bpy.ops.object.select_all(action='DESELECT')
    merged.select_set(True);rig.select_set(True)
    for o in scene.objects:
        if o.type=='EMPTY':o.select_set(True)
    bpy.context.view_layer.objects.active=rig
    out=ROOT/'lod'/f'{distance}m'/'141.glb'
    out.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,
         export_yup=True,export_extras=True,export_skins=True,export_animations=True,
         export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,
         export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)

if __name__=='__main__':
    assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
    for d in (40,120):make(d)
