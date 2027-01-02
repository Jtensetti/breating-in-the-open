"""Distance studies for 123, On a Foal’s Back (child).

Read only the accepted close export. 40m cuts the detailed sections separately and refits the jacket hems; at
120m the riding hat, jacket, leg shells and vent are individually fitted.
"""
from pathlib import Path
import math, sys, hashlib
import bpy, bmesh
from mathutils import Vector, Matrix
from mathutils.kdtree import KDTree

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
NEAR=ROOT/'rigged/123.glb'
EXPECTED='467415a8dab271d9bb41a8b656e293e11c9c8559e903c6d5bb41c69b0518fdd6'
UNIT=1.31/910
# Linear colors sampled from the accepted export, not arbitrary faction swatches.
SKIN=(.617,.220,.107); HAIR=(.072,.024,.012); GOLD=(.839,.468,.107)
TEAL=(.020,.122,.114); RED=(.352,.041,.019); FLOWER=(.527,.038,.024)
LINEN=(.815,.584,.352); TROUSER=(.184,.080,.041); BOOT=(.162,.063,.027)
LEATHER=(.188,.068,.032); CORD=(.651,.319,.100); DARK=(.017,.007,.007)
HAT=(.130,.056,.033)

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
    # Preserve the shade-giving hat, small gold closures, tassel, ears and
    # decorated split hem rather than allocating solely by triangle count.
    targets={
        'Cheeks and nose bridge':250,'Braided brim band and tassel':250,
        'Crown and temple locks':125,'Joined seat and gathered legs':410,
        'Joined shoulders sleeves wrists and palms':690,'Loop fastenings':165,
        'Neck':40,'Smile and eyes':230,'Riding hat':260,
        'Stand collar and placket':100,'Tied sash':120
    }
    for side in ('Left','Right'):
        targets.update({side+' '+part:n for part,n in {
           'boot and bindings':210,'fingers':65,'plait and tie':230,
           'soft linen shirttail':95,'poppy at vent':100,'tapered ear':80}.items()})
    assert set(targets)=={ob.name for ob in parts}
    for ob in parts:
        weld(ob); bcount=len(ob.data.loop_triangles)
        bpy.context.view_layer.objects.active=ob
        if bcount>targets[ob.name]:
            mod=ob.modifiers.new('Distance-cut section','DECIMATE')
            mod.ratio=targets[ob.name]/bcount;mod.use_collapse_triangulate=True
            bpy.ops.object.modifier_move_up(modifier=mod.name);bpy.ops.object.modifier_apply(modifier=mod.name)
        assert len(ob.data.polygons)>0,ob.name
        print('40m',ob.name,bcount,'->',len(ob.data.loop_triangles))
        normal_weights(ob)
    return parts

def fitted(rig,original,distance):
    parts=[];cloth=bpy.data.materials['Dyed surfaces']
    byname={ob.name:ob for ob in original}
    nearest={}
    # Transfer weights from the same fitted garment section, not from unrelated
    # nearby body parts. Source-weight interpolation preserves independent coat panels,
    # shirt tails, ear, braid, sash and boot controls.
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
        grid(name,source,[[(x+(w*1.12 if n==6 else w)*math.sin(math.tau*j/n),y-d*math.cos(math.tau*j/n),z)
                          for j in range(n)] for z,x,y,w,d in rows],col,cap=True)
    # The actual split riding coat pattern has a high front, low back,
    # open front and back vent and an independently folding linen layer.
    def panel(s,a,t,radius,depth,top,bottom,opening):
        back=(math.pi-a)<.9
        if back:
            a-=.19*t*t*max(0,1-(math.pi-a)/.9)
        else:
            a+=opening*t*t*max(0,1-a/.9)
        ripple=2.8*math.sin(12*a+t)
        return (s*(75+(radius-75)*t+ripple)*math.sin(a),
                -(61+(depth-61)*t+ripple)*math.cos(a),
                top+(bottom-top)*t+4*math.sin(5*a)*t)
    def hems():
        for s,side in ((1,'Left'),(-1,'Right')):
            n=14 if distance==40 else 8
            cuts=(0,.24,.48,.72,.93,.97,1) if distance==40 else (0,.87,1)
            rows=[]
            for t in cuts:
                rows.append([panel(s,a,t,128,112,551,429+41*math.cos(a),.2)
                             for a in [j*math.pi/n for j in range(n+1)]])
            grid(side+' fitted riding coat hem',side+' split coat hem',rows,
                 lambda i,j:GOLD if i==len(cuts)-2 else TEAL,closed=False)
            if distance==40:
                # Fine front and back binding follow the cut; not a merged
                # gold wedge from decimation.
                for k,angle in ((0,0),(1,math.pi)):
                    grid(side+f' edge binding {k}',side+' split coat hem',
                         [[panel(s,angle+(1 if k==0 else -1)*da,t,130,114,551,429+41*math.cos(angle),.2)
                           for da in (0,.025)] for t in cuts],
                           GOLD,closed=False)
            if distance==120:
                grid(side+' independent shirt tail',side+' soft linen shirttail',
                     [[panel(s,a,t,118,102,510,354+max(math.cos(a),0)*62,.04)
                       for a in [j*math.pi/6 for j in range(7)]] for t in (0,1)],LINEN,closed=False)
    hems()
    if distance==40:
        for sign,side in ((1,'Left'),(-1,'Right')):
            for k,(z,x,w,d,tilt) in enumerate([(493,139,36,38,9),(476,141,37,39,9)]):
                def cuff(a,off):
                    h=z+off;q=1+.05*math.cos(6*a+.05*h)
                    return (sign*(x+(w+2)*math.sin(a)*q),-max(0,565-h)*.13-(d+2)*math.cos(a)*q,
                            h+tilt*math.sin(a))
                grid(side+f' continuous sleeve binding {k}','Joined shoulders sleeves wrists and palms',
                     [[cuff(j*math.tau/12,off) for j in range(12)] for off in (-1.5,2.5)],
                     GOLD)
        for side in ('Left','Right'):
            bpy.data.objects.remove(byname[side+' split coat hem'],do_unlink=True)
        return parts
    # Dense riding hat silhouette with raised frontal brim and a single
    # broader band of braid colour replacing the separate woven curls.
    hrows=[(126,128,853,24),(81,85,856,14),(79,83,866,13),
            (65,69,889,8),(26,29,907,3)]
    hcoords=[(w*math.sin(j*math.tau/10),-d*math.cos(j*math.tau/10),z+k*math.cos(j*math.tau/10))
             for w,d,z,k in hrows for j in range(10)]
    hfaces=[(i*10+j,i*10+(j+1)%10,(i+1)*10+(j+1)%10,(i+1)*10+j)
            for i in range(len(hrows)-1) for j in range(10)]+[tuple(range(40,50))]
    add('Broad tilted riding hat','Riding hat',hcoords,hfaces,lambda i:GOLD if i//10==1 else HAT)
    for k in range(2):
        grid(f'Hat tassel ribbon {k}','Braided brim band and tassel',
             [[(x+3*i,y,z) for i in (-1,1)] for x,y,z in
              [(-50,66,858),(-65+3*k,98,840),(-76+6*k,112,783+k*8)]],
             RED if k else GOLD,closed=False)
    loft('Round face','Cheeks and nose bridge',[(758,0,-24,14,24),
         (790,0,-7,47,59),(825,0,-4,49,61),(867,0,1,42,47),(885,0,2,10,12)],8,SKIN)
    # Hair cap under the brim, followed by two independently weighted plaits.
    angles=[math.tau*j/8 for j in range(8)]
    def hair_pt(a,t):
        b=.1+(1.98-.93*math.cos(a)-.1)*t
        return (58*math.sin(a)*math.sin(b),3-70*math.cos(a)*math.sin(b),818+76*math.cos(b))
    grid('Hair under brim','Crown and temple locks',[[hair_pt(a,t) for a in angles] for t in (0,.55,1)],HAIR)
    for s,side in ((1,'Left'),(-1,'Right')):
        rows=[(43,10,14,805),(75,9,12,812),(122,4,4,819),(136,1,1,820)]
        def ear_y(x):return 4+53*(max(0,x-66)/70)**2.5
        grid(side+' tapered ear',side+' tapered ear',[[(s*x,ear_y(x)-d*math.cos(j*math.tau/4),z+h*math.sin(j*math.tau/4))
                for j in range(4)] for x,d,h,z in rows],SKIN,cap=True)
        path=[(46,7,791,8),(63,-52,718,12),(68,-68,646,12),(70,-79,580,12),(66,-87,519,1)]
        grid(side+' woven hair silhouette',side+' plait and tie',[
             [(s*x+r*math.sin(j*math.tau/4),y-r*math.cos(j*math.tau/4),z) for j in range(4)]
             for x,y,z,r in path],lambda i,j:RED if i==3 and j==0 else HAIR,cap=True)
    # Continuous torso and closed sleeves: broad shape and separate elbow/
    # wrist bands, narrow palmar tips, intentionally fused distal fingers.
    loft('Teal jacket torso','Joined shoulders sleeves wrists and palms',[(529,0,0,75,60),
          (695,0,0,87,59),(724,0,0,34,34)],8,TEAL)
    loft('Skin neck','Neck',[(731,0,0,28,29),(779,0,0,29,31)],4,SKIN)
    loft('Cream stand collar','Stand collar and placket',[(712,0,0,44,40),(736,0,0,38,38)],6,LINEN)
    for s,side in ((1,'Left'),(-1,'Right')):
        loft(side+' shoulder, sleeve and hand','Joined shoulders sleeves wrists and palms',
             [(700,s*81,0,31,34),(560,s*129,0,33,36),(476,s*141,-12,37,39),
              (461,s*142,-13,27,29),(428,s*145,-18,14,15),(350,s*149,-24,8,10)],
             6,lambda i,j:(TEAL,TEAL,GOLD,LINEN,SKIN)[i])
        loft(side+' gathered trouser leg','Joined seat and gathered legs',
             [(158,s*55,0,30,34),(206,s*54,0,49,53),(285,s*57,0,51,58),
              (376,s*52,0,51,60),(475,s*48,0,46,71)],6,TROUSER)
        loft(side+' soft riding boot',side+' boot and bindings',
             [(0,s*55,-38,30,69),(21,s*55,-38,36,74),(69,s*55,-2,26,30),
              (137,s*55,0,33,36),(164,s*55,0,37,39)],6,
             lambda i,j:(LEATHER,LEATHER,BOOT,RED)[i])
        # Five red petals are read at distance as a single faceted flower.
        # Each follows the same vent section's final approved weights.
        a=15*math.pi/18
        x,y,z=panel(s,a,.61,128,112,551,429+41*math.cos(a),.2)
        y+=12
        coords=[(x,y+1,z)]+[(x+(18 if j%2==0 else 10)*math.cos(j*math.tau/10),
               y-5*s*math.cos(j*math.tau/10),z+(18 if j%2==0 else 10)*math.sin(j*math.tau/10))
               for j in range(10)]
        add(side+' red poppy',side+' poppy at vent',coords,
            [(0,1+j,1+(j+1)%10) for j in range(10)],FLOWER)
        add(side+' eye mark','Smile and eyes',[(s*14,-65,817),(s*30,-65,817),
            (s*30,-65,822),(s*14,-65,822)],[(0,1,2,3)],DARK)
    # Three tilted metal loops with broad ochre highlights; the metal is
    # retained as a distinct primitive to preserve the closure cues.
    for i,(x,y,z) in enumerate([(0,-77,662),(-16,-83,608),(-21,-83,558)]):
        add('Gold fastening '+str(i),'Loop fastenings',
            [(x-22,y,z-8),(x-22,y,z-1),(x+22,y,z+8),(x+22,y,z+1)],
            [(0,1,2,3)],GOLD,bpy.data.materials['Hardware'])
    for k in range(2):
        grid('Sash fall '+str(k),'Tied sash',
             [[(-20+u*13+(k*20-10)*t,-85-35*t-4*k,544-(163+19*k)*t+4*u)
               for u in (-1,1)] for t in (0,.5,1)],RED,closed=False)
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
    merged=bpy.context.object;merged.name=f'123 distance {distance}m'
    assert merged.find_armature()==rig
    bpy.ops.object.select_all(action='DESELECT')
    merged.select_set(True);rig.select_set(True)
    for o in scene.objects:
        if o.type=='EMPTY':o.select_set(True)
    bpy.context.view_layer.objects.active=rig
    out=ROOT/'lod'/f'{distance}m'/'123.glb'
    out.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,
         export_yup=True,export_extras=True,export_skins=True,export_animations=True,
         export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,
         export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)

if __name__=='__main__':
    assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
    for d in (40,120):make(d)
