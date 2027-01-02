"""Distance studies for 113, The Road to School (child).

Read only the accepted close export. 40m is a section-aware cut; at 120m
the shape is reconstructed with fitted surface grids and weighted closed
limb/face shells. The hood opening and ear slots remain genuinely open.
"""
from pathlib import Path
import math, sys, hashlib
import bpy, bmesh
from mathutils import Vector, Matrix
from mathutils.kdtree import KDTree

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
NEAR=ROOT/'rigged/113.glb'
EXPECTED='84751a88b0c2d0ccc5a9b638803e1cdcaad3d3138f6fca864d654e93491b7949'
UNIT=1.26/910
# Linear colors sampled from the accepted export, not arbitrary faction swatches.
SKIN=(.539,.195,.080); HAIR=(.030,.014,.016); GOLD=(.839,.468,.107)
OCHRE=(.617,.220,.017); RED=(.352,.041,.019); BLUE=(.036,.056,.127)
LINEN=(.815,.584,.352); TROUSER=(.287,.025,.018); BOOT=(.056,.033,.027)
LEATHER=(.188,.068,.032); CORD=(.651,.319,.100); DARK=(.017,.007,.007)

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

def middle(parts):
    # Allocate explicitly to the cape, gusseted hood, child facial features and
    # pair of articulated braids; each remains recognizably separate.
    targets={
        'Cheeks and nose bridge':250,'Collar pendant':35,'Crown and temple locks':110,
        'Hood with two open side gussets':400,'Joined seat and gathered legs':400,
        'Joined shoulders sleeves wrists and palms':620,'Mittens and safety cords':180,
        'Neck':40,'Smile and eyes':220
    }
    for side in ('Left','Right'):
        targets.update({side+' '+part:n for part,n in {
           'boot and bindings':240,'fingers':70,'plait and tie':270,
           'soft linen shirttail':75,'split coat hem':140,'tapered ear':80}.items()})
    assert set(targets)=={ob.name for ob in parts}
    for ob in parts:
        weld(ob); bcount=len(ob.data.loop_triangles)
        bpy.context.view_layer.objects.active=ob
        if bcount>targets[ob.name]:
            mod=ob.modifiers.new('Distance-cut section','DECIMATE')
            mod.ratio=targets[ob.name]/bcount;mod.use_collapse_triangulate=True
            bpy.ops.object.modifier_move_up(modifier=mod.name)
            bpy.ops.object.modifier_apply(modifier=mod.name)
        assert len(ob.data.polygons)>0,ob.name
        print('40m',ob.name,bcount,'->',len(ob.data.loop_triangles))
        normal_weights(ob)
    return parts

def fitted(rig,original,distance):
    parts=[];cloth=bpy.data.materials['Dyed surfaces']
    byname={ob.name:ob for ob in original}
    nearest={}
    # Transfer weights from the same fitted garment section, not from unrelated
    # nearby body parts. Source-weight interpolation preserves independent cape,
    # ear, braid, mitten and boot controls.
    def weight_source(name):
        if name not in nearest:
            old=byname[name];k=KDTree(len(old.data.vertices));ww=[]
            for v in old.data.vertices:
                k.insert(old.matrix_world@v.co,v.index)
                ww.append({old.vertex_groups[g.group].name:g.weight for g in v.groups if g.weight>1e-8})
            k.balance(); nearest[name]=(k,ww)
        return nearest[name]
    def add(name,source,coords,faces,colors):
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata([Vector(p)*UNIT for p in coords],[],faces);mesh.update()
        mesh.materials.append(cloth)
        attr=mesh.color_attributes.new(name='Color',type='BYTE_COLOR',domain='CORNER')
        uv=mesh.uv_layers.new(name='UVMap')
        for face in mesh.polygons:
            face.use_smooth=True
            color=colors(face.index) if callable(colors) else colors
            for loop in face.loop_indices:
                p=mesh.vertices[mesh.loops[loop].vertex_index].co/UNIT
                uv.data[loop].uv=((p.x+200)/400,max(0,min(1,p.z/910)))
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
        grid(name,source,[[(x+w*math.sin(math.tau*j/n),y-d*math.cos(math.tau*j/n),z)
                          for j in range(n)] for z,x,y,w,d in rows],col,cap=True)
    def cape():
        # Both tier patterns retain a continuous red-gold edge. Automatic
        # collapsing of the original multi-colour triangles produced torn,
        # irregular wedges in the middle tier and was rejected.
        def at(a,t,extra=0):
            side=abs(math.sin(a));low=559-220*(1-side)**1.68;drop=739-low
            x=47+68*min(1,t*3.4)+68*t; y=49+40*min(1,t*3.1)+41*t
            q=1+.019*math.cos(10*a+2*t);sd=min(28,drop*.5)
            fall=sd*(t/.3)**1.5 if t<.3 else sd+(drop-sd)*(t-.3)/.7
            pt=Vector(((x*q+extra)*math.sin(a),-(y*q+extra)*math.cos(a),739-fall+3*t*math.sin(9*a)))
            margin=ease((abs(pt.x)-58)/84)*ease((724-pt.z)/92)
            pt.x*=1+.04*margin;pt.y*=1+.20*margin
            return tuple(pt)
        n=32 if distance==40 else 16
        cuts=(0,.18,.30,.51,.74,.80,.83,.94,.96,1) if distance==40 else (0,.30,.80,.94,1)
        colors=[OCHRE]*5+[GOLD,RED,GOLD,OCHRE] if distance==40 else [OCHRE,OCHRE,RED,GOLD]
        grid('Continuous school cape','Pointed school cape',
             [[at(math.tau*j/n,t) for j in range(n)] for t in cuts],lambda i,j:colors[i])
        if distance==40:
            # Thin cream broken-chevron marks read as enlarged cloth motifs,
            # rather than separate cylindrical threads.
            for j in range(n):
                a=j*math.tau/n;b=(j+1)*math.tau/n
                add('Woven chevron %02d'%j,'Pointed school cape',
                    [at(a,.86,5),at((a+b)/2,.91,5),at(b,.86,5),
                     at(b,.88,5),at((a+b)/2,.93,5),at(a,.88,5)],
                    [(0,1,4,5),(1,2,3,4)],LINEN)
        # Refit webbing to the adjusted cape; share its motion weights.
        # This prevents the trimmed cape swallowing the front Y in the run.
        tcount=6 if distance==40 else 3
        extra=13 if distance==40 else 20
        for d,face in ((0,'front'),(math.pi,'rear')):
            for sign in (-1,1):
                grid(face+str(sign)+' diagonal strap','Pointed school cape',
                     [[at(d+sign*.87*(1-k)+u*.078,.10+k*.432,extra) for u in (-1,1)]
                      for k in [i/(tcount-1) for i in range(tcount)]],BLUE,closed=False)
            grid(face+' central strap','Pointed school cape',
                 [[at(d+u*.077,t,extra) for u in (-1,1)]
                  for t in [.51+i*.34/(tcount-1) for i in range(tcount)]],BLUE,closed=False)
            if distance==40:
                grid(face+' bronze harness ring','Pointed school cape',
                    [[at(d+r*.12*math.sin(j*math.tau/8),.55+r*.033*math.cos(j*math.tau/8),extra+3)
                      for j in range(8)] for r in (.64,1)],CORD)
    from finish_elf import ease
    cape()
    if distance==40:
        for name in ('Pointed school cape','Y harness with paired falls'):
            bpy.data.objects.remove(byname[name],do_unlink=True)
        return parts
    # Face, ears and cap. The face remains rounded and child-sized, with the
    # nose ring slightly forward. Ears are per-ear closed tapered sections.
    loft('Round face','Cheeks and nose bridge',[(758,0,-24,14,24),
         (790,0,-7,51,59),(825,0,-4,52,61),(867,0,1,44,47),(885,0,2,10,12)],8,SKIN)
    # One low hair shell framing the forehead under the hood.
    angles=[math.tau*j/8 for j in range(8)]
    def hair_pt(a,t):
        b=.1+(1.98-.93*math.cos(a)-.1)*t
        return (61*math.sin(a)*math.sin(b),3-70*math.cos(a)*math.sin(b),818+76*math.cos(b))
    grid('Hair cap','Crown and temple locks',[[hair_pt(a,t) for a in angles] for t in (0,.55,1)],HAIR)
    for s,side in ((1,'Left'),(-1,'Right')):
        rows=[(43,10,14,805),(75,9,12,812),(121,4,4,819),(134,1,1,820)]
        def ear_y(x):return 4+53*(max(0,x-66)/68)**2.5
        grid(side+' pointed ear',side+' tapered ear',[[(s*x,ear_y(x)-d*math.cos(j*math.tau/4),z+h*math.sin(j*math.tau/4))
                for j in range(4)] for x,d,h,z in rows],SKIN,cap=True)
        from finish_elf import ease
        path=[(45,-6,793,8),(52,-58,733,12),(58,-99,668,13),(63,-115,593,12),(59,-123,532,1)]
        grid(side+' single woven silhouette',side+' plait and tie',[
            [(s*x+r*math.sin(j*math.tau/4),y-45*ease((775-z)/50)+23*ease((694-z)/109)-r*math.cos(j*math.tau/4),z)
             for j in range(4)] for x,y,z,r in path],lambda i,j:GOLD if i==3 and j==0 else HAIR,cap=True)
    # Hood: use the actual tailoring draft, preserving the front opening
    # and both side channels around the pointed ears.
    hrows=[(702,72,76,.70),(725,93,91,.62),(747,98,94,.76),(772,87,94,.79),
            (789,81,91,.79),(812,79,91,.78),(836,79,91,.72),(853,74,89,.63),
            (875,66,79,.46),(891,49,59,.27),(901,29,40,.16),(909,4,8,.06)]
    def hood_at(i,j):
        z,w,d,gap=hrows[i];k=abs(12-j)
        a=math.pi-k*math.pi/16 if k<=8 else (math.pi/2-(k-8)*(math.pi/2-gap)/4)
        a=a if j<=12 else math.tau-a
        q=1+.035*math.sin(a*8+z*.03)
        if 4<=i<=6 and 7<=k<=9:
            corner=k!=8 and i!=5
            y=6+(8-k)*(15 if corner else 20)
            return w*math.sin(a)*q,y,813+(i-5)*(16 if corner else 20)
        return w*math.sin(a)*q,4-d*math.cos(a)*q,z+3*math.cos(a*5)
    hr=[0,2,4,6,8,11];ha=[0,2,3,5,8,12,16,19,21,22,24]
    grid('Open hood with two ear channels','Hood with two open side gussets',
         [[hood_at(i,j) for j in ha] for i in hr],OCHRE,closed=False,skip={(2,2),(2,7)})
    # Torso hidden by cape, arms nonetheless form closed sleeves with
    # enough rows to bend at shoulder, elbow and wrist. Far palms are fused.
    loft('Under cape body','Joined shoulders sleeves wrists and palms',[(470,0,0,101,80),
         (722,0,0,34,34)],6,LINEN)
    for s,side in ((1,'Left'),(-1,'Right')):
        loft(side+' sleeve and mitten-shaped palm','Joined shoulders sleeves wrists and palms',
             [(680,s*95,0,32,36),(560,s*129,0,33,36),(476,s*141,-12,37,39),
              (432,s*153,-17,21,21),(393,s*156,-22,14,19),(350,s*152,-24,7,10)],
             6,lambda i,j:SKIN if i>=4 else RED if i==2 else LINEN)
        loft(side+' loose trouser leg','Joined seat and gathered legs',
             [(205,s*50,0,28,30),(250,s*57,0,52,60),(350,s*52,0,50,59),
              (475,s*48,0,47,70)],6,TROUSER)
        loft(side+' broad school boot',''+side+' boot and bindings',
             [(0,s*50,-38,30,69),(21,s*50,-38,36,74),(57,s*50,-7,29,36),
              (214,s*50,0,37,39)],6,
             lambda i,j:(LEATHER,CORD,BOOT)[i])
        # Each hem has its own cloth bones and remains distinct in a gust.
        for name,src,up,lo,w,d,c in [
            ('linen hem','soft linen shirttail',510,354,118,102,LINEN),
            ('blue coat hem','split coat hem',551,391,128,112,BLUE)]:
            grid(side+' '+name,side+' '+src,
                 [[(s*(75+(w-75)*t)*math.sin(a),-(61+(d-61)*t)*math.cos(a),up+(lo-up)*t)
                   for a in (0,math.pi/4,math.pi/2,3*math.pi/4,math.pi)] for t in (0,1)],c,closed=False)
        # Hanging mittens stay recognizable as separate cream masses.
        loft(side+' hanging mitten','Mittens and safety cords',
             [(397,s*76,-146,6,7),(423,s*72,-143,19,14),(462,s*67,-140,14,11)],4,LINEN)
        # Safety cord as a narrow strip projected in front of the cape.
        grid(side+' safety cord','Mittens and safety cords',
             [[(s*x+dx,y,z) for dx in (-3,3)] for x,y,z in [(12,-129,557),(41,-128,509),(67,-140,461)]],
             LINEN,closed=False)
    # Give the miniature face a readable eye line, two independent dark quads.
    for s,side in ((1,'Left'),(-1,'Right')):
        add(side+' eye mark','Smile and eyes',[(s*14,-65,817),(s*30,-65,817),(s*30,-65,822),(s*14,-65,822)],[(0,1,2,3)],DARK)
    for ob in original:bpy.data.objects.remove(ob,do_unlink=True)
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
    merged=bpy.context.object;merged.name=f'113 distance {distance}m'
    assert merged.find_armature()==rig
    bpy.ops.object.select_all(action='DESELECT')
    merged.select_set(True);rig.select_set(True)
    for o in scene.objects:
        if o.type=='EMPTY':o.select_set(True)
    bpy.context.view_layer.objects.active=rig
    out=ROOT/'lod'/f'{distance}m'/'113.glb'
    out.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,
         export_yup=True,export_extras=True,export_skins=True,export_animations=True,
         export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,
         export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)

if __name__=='__main__':
    assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
    for d in (40,120):make(d)
