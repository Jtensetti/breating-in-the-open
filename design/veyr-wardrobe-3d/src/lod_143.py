"""At the Lock Gate: fitted rainwear distance cuts, preserving the original 53-joint motion.

The cape and ear-gusseted hood are separately drafted rather than allowing a
generic mesh collapse to bridge the front opening or blunt the asymmetric hem.
No modification to the accepted close export or its source.
"""
from pathlib import Path
import math,sys,hashlib
import bpy,bmesh
from mathutils import Vector,Matrix
from mathutils.kdtree import KDTree
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from lod_111 import decimate,normalize
from finish_elf import ease
from copy_lod_clips import copy_clips
NEAR=ROOT/'rigged/143.glb'
EXPECTED='5ec0c322b8189668695f1b0503c522a3b302db7e7390bc14a07c71e7c6534b62'
UNIT=1.29/910
# Sampled linear vertex colors from the accepted export.
SKIN=(.314,.080,.033);HAIR=(.031,.010,.009);HAIR2=(.125,.036,.015)
SUN=(.815,.356,.030);GOLD=(.839,.468,.107);AQUA=(.246,.485,.638)
BLUE=(.030,.041,.087);TRIM=(.604,.413,.175);LINEN=(.815,.584,.352)
TROUSER=(.220,.112,.054);BOOT=(.056,.033,.027);HIDE=(.188,.068,.032)
CORD=(.651,.319,.100);DARK=(.017,.007,.007);METAL=(.665,.366,.105)
MID={'Cape pin':86,'Cheeks and nose bridge':280,'Crown and temple locks':150,
     'Hood with two open side gussets':470,'Joined seat and gathered legs':370,
     'Joined shoulders sleeves wrists and palms':620,'Loop fastenings':145,'Neck':40,
     'Smile and eyes':216,'Stand collar and placket':100,'Tied sash':210}
for s in ('Left','Right'):
    MID.update({s+' boot and bindings':230,s+' fingers':100,s+' plait and tie':275,s+' tapered ear':100})
KEEP_FAR={'Joined shoulders sleeves wrists and palms':160,'Joined seat and gathered legs':100,
          'Cheeks and nose bridge':48,'Neck':6,'Left fingers':18,'Right fingers':18}

def fitted(rig,original,distance):
    byname={ob.name:ob for ob in original}
    pieces=[];cloth=bpy.data.materials['Dyed surfaces']
    weight_cache={}
    def source(name):
        if name not in weight_cache:
            o=byname[name];k=KDTree(len(o.data.vertices));ww=[]
            for v in o.data.vertices:
                k.insert(o.matrix_world@v.co,v.index)
                ww.append({o.vertex_groups[g.group].name:g.weight for g in v.groups if g.weight>1e-8})
            k.balance();weight_cache[name]=(k,ww)
        return weight_cache[name]
    def make(name,target,verts,faces,colors,closed=False):
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata([Vector(p)*UNIT for p in verts],[],faces);mesh.update()
        if closed:
            bm=bmesh.new();bm.from_mesh(mesh)
            assert all(e.is_manifold for e in bm.edges),name
            bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free()
        mesh.materials.append(cloth)
        attr=mesh.color_attributes.new(name='Color',type='BYTE_COLOR',domain='CORNER')
        uv=mesh.uv_layers.new(name='UVMap')
        for face in mesh.polygons:
            face.use_smooth=True
            col=colors(face.index) if callable(colors) else colors
            ax=max(range(3),key=lambda k:abs(face.normal[k]));u,v=[i for i in range(3) if i!=ax]
            for li in face.loop_indices:
                p=mesh.vertices[mesh.loops[li].vertex_index].co/UNIT
                attr.data[li].color=(*col,1)
                uv.data[li].uv=((p[u]+250)/1200,(p[v]+250)/1200)
        ob=bpy.data.objects.new(name,mesh);bpy.context.scene.collection.objects.link(ob)
        ob.parent=rig;ob.matrix_world=Matrix.Identity(4)
        groups={};kd,ww=source(target)
        for v in mesh.vertices:
            blend={}
            for _,i,d in kd.find_n(v.co,3):
                for key,w in ww[i].items():blend[key]=blend.get(key,0)+w/max(.0001,d)**2
            ranked=sorted(blend.items(),key=lambda x:x[1],reverse=True)[:4];total=sum(w for _,w in ranked)
            for key,w in ranked:
                if key not in groups:groups[key]=ob.vertex_groups.new(name=key)
                groups[key].add([v.index],w/total,'REPLACE')
        ob.modifiers.new('Skin','ARMATURE').object=rig
        # A labeled section persists as a distinct mesh so the actual exported
        # contact checks need no guesses about vertex ownership. Mesh primitives
        # are merged later with explicit material-equivalent grouping.
        pieces.append(ob)
    def grid(name,target,rows,colors,closed=False,cap=False,skip=()):
        n=len(rows[0]);faces=[];cols=[]
        for i in range(len(rows)-1):
            for j in range(n if closed else n-1):
                if (i,j) in skip:continue
                k=(j+1)%n;faces.append((i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j))
                cols.append(colors(i,j) if callable(colors) else colors)
        if cap:
            faces += [tuple(reversed(range(n))),tuple((len(rows)-1)*n+j for j in range(n))]
            cols += [cols[0],cols[-1]]
        make(name,target,sum(rows,[]),faces,lambda i:cols[i],closed and cap)
    def loft(name,target,rows,n,col):
        grid(name,target,[[(x+w*math.sin(math.tau*j/n),y-d*math.cos(math.tau*j/n),z) for j in range(n)]
                         for z,x,y,w,d in rows],col,True,True)
    # Exact bias cut from the plate-specific rain cape draft. Allow the same
    # shoulder ease as finish_elf; retain both separate front edges.
    def cape_at(a,t,extra=0):
        side=abs(math.sin(a));front=math.cos(a)
        low=556+144*max(0,front)**3-242*max(0,-front)**1.35+180*math.sin(a)*max(0,-front)
        drop=739-low;x=47+68*min(1,t*3.4)+68*t;y=49+40*min(1,t*3.1)+41*t
        q=1+.019*math.cos(10*a+2*t)
        if front>0:y-=36*front*t
        shoulder=min(28,drop*.5);fall=shoulder*(t/.3)**1.5 if t<.3 else shoulder+(drop-shoulder)*(t-.3)/.7
        px=(x*q+extra)*math.sin(a);py=-(y*q+extra)*math.cos(a);pz=739-fall+3*t*math.sin(9*a)
        margin=ease((abs(px)-58)/84)*ease((724-pz)/92)
        return (px*(1+.04*margin),py*(1+.20*margin),pz)
    # Embed an aqua ribbon in the cape surface's continuous topology; the band
    # at .84-.88 is flanked by gold edging. No unattached thread fragments.
    n=28 if distance==40 else 14
    angles=[.105+(math.tau-.21)*i/n for i in range(n+1)]
    cuts=(0,.10,.20,.30,.48,.68,.80,.85,.88,.94,.96,1) if distance==40 else (0,.30,.84,.91,1)
    def cape_color(i,j):
        if distance==40:
            if i==7:return AQUA
            if i in (9,10):return GOLD
        elif i==2:return AQUA
        elif i==3:return GOLD
        return SUN
    grid('Diagonal rain cape','Diagonal rain cape',[[cape_at(a,t) for a in angles] for t in cuts],cape_color)
    if distance==40:
        for i in range(1,n-1,2):
            a=angles[i];b=angles[i+1]
            make('Reed leaf %02d'%i,'Reed embroidery',
                 [cape_at(a,.85,3),cape_at((a+b)/2,.77,4),cape_at(b,.85,3),cape_at((a+b)/2,.82,4)],
                 [(0,1,2,3)],AQUA)
    # Keep both real open coat panels and a continuous hem color in the lower
    # rows. Their vent, hip and knee weights come from the matching panel.
    for s,side in ((1,'Left'),(-1,'Right')):
        def tail(a,t):
            a0=a
            if math.pi-a>=.9:a+=.10*t*t*max(0,1-a/.9)
            r=2.8*math.sin(12*a+t)
            return (s*(75+61*t+r)*math.sin(a),-(61+66*t+r)*math.cos(a),551-293*t+4*math.sin(5*a)*t)
        tc=(0,.24,.48,.72,.92,.97,1) if distance==40 else (0,.52,.94,1)
        m=10 if distance==40 else 5
        grid(side+' split coat hem',side+' split coat hem',
             [[tail(math.pi*j/m,t) for j in range(m+1)] for t in tc],
             lambda i,j:TRIM if i==len(tc)-2 else BLUE)
    if distance==40:return pieces
    # Far hood: retain the rows around each side gusset, with actual omitted
    # cells in the opening. The front opening and its gold face edge stay open.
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
    hr=[0,2,4,6,8,11];ha=[0,3,5,8,12,16,19,21,24]
    grid('Hood with two open side gussets','Hood with two open side gussets',
         [[hood_at(i,j) for j in ha] for i in hr],lambda i,j:GOLD if j in (0,len(ha)-2) else SUN,
         skip={(2,1),(2,6)})
    # A cap frames the face inside the rain hood.
    ar=[math.tau*j/8 for j in range(8)]
    def hair_pt(a,t):
        b=.1+(1.98-.93*math.cos(a)-.1)*t
        return (60*math.sin(a)*math.sin(b),3-70*math.cos(a)*math.sin(b),818+76*math.cos(b))
    grid('Crown and temple locks','Crown and temple locks',[[hair_pt(a,t) for a in ar] for t in (.15,1)],HAIR,True)
    for s,side in ((1,'Left'),(-1,'Right')):
        er=[(43,10,14,805),(75,9,12,812),(112,4,4,819),(122,1,1,820)]
        grid(side+' tapered ear',side+' tapered ear',
             [[(s*x,4+53*(max(0,x-66)/56)**2.5-d*math.cos(j*math.tau/4),z+h*math.sin(j*math.tau/4))
               for j in range(4)] for x,d,h,z in er],SKIN,True,True)
        path=[(46,-10,788,8),(48,-53,748,12),(51,-108,713,12),(54,-133,694,12),
              (57,-120,651,12),(61,-104,585,12),(57,-112,524,1)]
        grid(side+' plait and tie',side+' plait and tie',
             [[(s*x+r*math.sin(j*math.tau/4),y-13*ease((698-z)/55)-r*math.cos(j*math.tau/4),z)
               for j in range(4)] for x,y,z,r in path],
             lambda i,j:GOLD if i==5 and j==0 else HAIR2 if j==1 else HAIR,True,True)
        def boot_point(x,y,z):return (s*(54+x-y*.12),y+x*.12,z)
        rows=[(0,30,69,-38),(20,36,74,-38),(58,27,34,-5),(172,37,39,0)]
        grid(side+' boot and bindings',side+' boot and bindings',
             [[boot_point(w*math.sin(j*math.tau/6),y-d*math.cos(j*math.tau/6),z)
               for j in range(6)] for z,w,d,y in rows],
             lambda i,j:HIDE if i==0 else BOOT,True,True)
        make(side+' eye mark','Smile and eyes',
             [(s*14,-65,817),(s*29,-65,817),(s*29,-65,822),(s*14,-65,822)],[(0,1,2,3)],DARK)
    loft('Pale waist sash','Tied sash',[(531,0,0,90,77),(569,0,0,88,77)],6,LINEN)
    grid('Tied sash falls','Tied sash',
         [[(56+u*16+8*t,-80-35*t,544-195*t+5*u) for u in (-1,1)] for t in (0,.72,.88,1)],
         lambda i,j:BLUE if i==1 else LINEN)
    for z,y in ((642,-81),(600,-83),(501,-89),(450,-99)):
        make('Toggle %d'%z,'Loop fastenings',[(-23,y,z-4),(23,y,z-4),(23,y,z+4),(-23,y,z+4)],[(0,1,2,3)],METAL)
    make('Cape pin','Cape pin',[(-32,-102,691),(32,-102,691),(32,-102,700),(-32,-102,700)],[(0,1,2,3)],METAL)
    return pieces

def build_parts(distance):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(NEAR))
    scene=bpy.context.scene;rig,=[o for o in scene.objects if o.type=='ARMATURE']
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    rig.animation_data.action=None
    for pb in rig.pose.bones:pb.matrix_basis.identity()
    bpy.context.view_layer.update()
    old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    parts=fitted(rig,old,distance)
    budgets=MID if distance==40 else KEEP_FAR
    for o in old:
        if o.name not in budgets:bpy.data.objects.remove(o,do_unlink=True);continue
        decimate(o,budgets[o.name]);parts.append(o)
    for o in parts:
        for layer in o.data.uv_layers:
            for c in layer.data:c.uv=tuple(min(1.,max(0.,q)) for q in c.uv)
        o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
        for p in o.data.polygons:p.material_index=0
        # Avoid Blender's duplicate name suffix for rebuilt parts.
        if o.name.endswith('.001'):o.name=o.name[:-4]
        o.data.calc_loop_triangles()
        print('PART',distance,o.name,len(o.data.loop_triangles))
    count=sum(len(o.data.loop_triangles) for o in parts)
    print('TOTAL',distance,count,flush=True)
    assert count <= (5000 if distance==40 else 900),count
    return rig,parts

def export(distance):
    rig,parts=build_parts(distance)
    scene=bpy.context.scene
    # Consolidate the fitted parts into one skinned vertex-colour draw.
    dest=ROOT/'lod'/f'{distance}m'/'143.glb';dest.parent.mkdir(exist_ok=True,parents=True)
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:o.select_set(True)
    bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join()
    merged=bpy.context.object;merged.name=f'143 distance {distance}m'
    assert merged.find_armature()==rig
    bpy.ops.object.select_all(action='DESELECT')
    merged.select_set(True);rig.select_set(True)
    for o in scene.objects:
        if o.type=='EMPTY':o.select_set(True)
    bpy.context.view_layer.objects.active=rig
    bpy.ops.export_scene.gltf(filepath=str(dest),export_format='GLB',use_selection=True,
         export_yup=True,export_extras=True,export_skins=True,export_animations=True,
         export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,
         export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
    copy_clips(NEAR,dest)
if __name__=='__main__':
    assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']
    for d in map(int,args):export(d)
