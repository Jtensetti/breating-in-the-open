"""421 Relay Courier: tailored two-panel saddle vent and individual swallow insignia.
Preserves the accepted close rig and its exact original motion samplers."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
from math import sin,cos,tau,pi,sqrt,asin
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart
from lod_112 import components,reduce,hull,normalize
from finish_fox import ease, mix
from m421 import profile
from copy_lod_clips import copy_clips
NEAR=ROOT/'rigged/421.glb'
EXPECTED='f4d45bec612c457214586664f6e5eb40a09212b3f90af33e58951e1acc2f9c73'
U=1760/906
GOLD=(.72,.38,.07);SILK=(1,.65,.19);AMBER=(.83,.24,.02);GREEN=(.022,.057,.039);DARK=(.012,.025,.02)
MID={'Belt and keeper loops':110,'Chased belt buckle':110,'Cream saddle breeches':74,
     'Five slanting clasps':195,'Ivory mask with open eye slits':580,'Nape and crown':225,
     'Riding coat':290,'Travel scarf':330,'Violet mask seat':135}
FAR={'Belt and keeper loops':28,'Chased belt buckle':14,'Cream saddle breeches':18,
     'Ivory mask with open eye slits':72,'Nape and crown':38,'Riding coat':50,'Travel scarf':48,'Violet mask seat':16}
for s in ('Left','Right'):
 for sec,k,l in [('boot shaft',120,34),('breeches',145,36),('forearm and moon hand',120,26),('riding shoe',125,28),
   ('riding sleeve',134,36),('split coat skirt',480,88),('sprig cuff',70,18),('uncovered ear',28,0),('embroidered swallow',100,0)]:
    MID[s+' '+sec]=k;FAR[s+' '+sec]=l
    
class CourierFit(Fit):
    def make(self,name,source,coords,faces,col,closed=False,explicit=None):
        if source.endswith('embroidered swallow'):explicit=[{'vent.'+source[0]:1.}]*len(coords)
        return super().make(name,source,coords,faces,col,closed,explicit)

spread=profile([(323,56,51,1),(342,65,57,3),(364,75,67,4),(386,83,74,5),(414,90,81,6),(451,95,84,7),(505,103,88,9),(561,110,93,13),(624,118,98,15),(693,124,101,17)])
def point(s,x,t,h=0):
    # Original embroidered coordinates and exact prior fit from finish_nave_women,
    # including the flight of each rigid bird out from its vent panel.
    a=pi-asin(x/spread(t)[0]);w,q,k,*_=spread(t)
    v=(t-323)/364;h+=1.78+(1.6*v+.33)*sin(9*a+2.6*v)+1.4*v*cos(5*a+2.7*v)
    x=s*(w+h)*sin(a);y=k-(q+h)*cos(a);z=916-t
    f=ease((592-5-z)/103)
    x*=1+.22*f;y*=1+.43*f;y+=9*f*ease(y/37)
    if y>0:y-=.7*(y-135)*ease((y-39)/60)*ease((550-z)/51)*ease((z-345)/41)
    y+=18
    return Vector((x*U,y*U,z*U))

def far_bird(f,s):
    n=('Left' if s>0 else 'Right')+' embroidered swallow'
    # Tapered layered body and clearly forked tail, swept feather silhouettes.
    def poly(name,coords,faces,col,h=1.5):
        f.make(n+' '+name,n,[point(s,x,t,h) for x,t in coords],faces,col)
    poly('body',[(23,451),(31,446),(37,452),(43,464),(55,483),(60,488),(48,485),(38,474),(30,459)],[(0,1,2),(0,2,8),(2,3,7,8),(3,4,6,7),(4,5,6)],GOLD)
    poly('upper wing',[(35,458),(47,439),(75,423),(64,439),(58,450),(46,465)],[(0,1,2),(1,3,2),(1,4,3),(0,5,4,1)],SILK)
    poly('lower wing',[(38,462),(57,465),(86,466),(68,473),(82,481),(53,473)],[(0,1,5),(1,2,3),(1,3,5),(3,4,5)],GOLD)
    poly('fork',[(48,481),(59,485),(80,517),(62,499),(64,523),(52,495)],[(0,1,3,5),(1,2,3),(3,4,5)],SILK)
    
def clasp(f):
    n='Five slanting clasps';src=f.sources[n] if hasattr(f,'sources') else None
    # five individually fitted ovals on original path, not one streak.
    # positions sampled from source geometry, along the descending diagonal.
    for j,(x,y,z,rx,rz) in enumerate([(65,-128,1447,21,14),(28,-151,1397,19,15),(-4,-160,1329,15,19),(-24,-151,1261,14,20),(-28,-126,1190,13,16)]):
        p=[Vector((x+rx*cos(tau*k/5),y-3,z+rz*sin(tau*k/5))) for k in range(5)]
        f.make(n+str(j),n,p,[(0,1,2,3,4)],GOLD)

def leg_shell(f,s,boot):
    side='Left' if s>0 else 'Right';n=side+(' boot shaft' if boot else ' breeches')
    # Rebuild closed low-spoke leg/shaft contours. The earlier uniform collapse
    # reduced calf length into a narrow ankle spike and failed visual review.
    if boot:
        rows=[(681,34,37,51,4),(743,31,36,51,7),(811,21,24,52,1),(887,22,25,52,3)]
        col=(.13,.052,.025)
    else:
        rows=[(345,19,29,30,2),(405,40,58,39,5),(527,33,45,43,-6),(634,25,30,46,-1),(720,26,29,51,6)]
        col=(.70,.47,.25)
    rr=[]
    for t,rx,ry,cx,cy in rows:
        ring=[]
        for j in range(5):
            q=tau*j/5
            x=s*(cx+rx*1.04*sin(q));y=cy-ry*1.04*cos(q);z=916-t
            if not boot:x=s*36+(x-s*36)*.82;y*=.81
            ring.append(Vector((x*U,y*U,z*U)))
        rr.append(ring)
    f.grid(n,n,rr,lambda i,j:col if (i+j)%3 else tuple(v*.86 for v in col),True,True)
    
def cut(d):
    bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    rig.animation_data.action=None
    for b in rig.pose.bones:b.matrix_basis.identity()
    bpy.context.view_layer.update()
    old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    fit=CourierFit(rig,old);parts=fit.parts
    if d==120:
        for s in (-1,1):
            far_bird(fit,s);leg_shell(fit,s,True);leg_shell(fit,s,False)
        clasp(fit)
    caps=MID if d==40 else FAR
    for ob in old:
        name=ob.name
        if not caps.get(name) or (d==120 and name!='Cream saddle breeches' and name.endswith(('boot shaft','breeches'))):
            bpy.data.objects.remove(ob,do_unlink=True);continue
        if name.endswith(('riding shoe','forearm and moon hand')) and d==120:hull(ob,rig)
        elif d==120 and (name in ('Travel scarf','Belt and keeper loops','Chased belt buckle') or name.endswith('sprig cuff')):
            components(ob,largest_only=True)
        elif name.endswith('embroidered swallow'):
            components(ob,limit=.011)
        elif name.endswith('split coat skirt'):
            # Remove individual stitch islands, preserve the complete draped
            # vent and double-sided hem silhouette before constrained reduction.
            components(ob,limit=.021 if d==40 else .075)
        elif name in ('Ivory mask with open eye slits','Five slanting clasps','Travel scarf','Violet mask seat'):
            components(ob,limit=.007 if d==40 else .018)
        else: components(ob,limit=.012 if d==40 else .026)
        reduce(ob,caps[name]);normalize(ob);ob.data.update();ob.data.calc_loop_triangles()
        if name=='Cream saddle breeches':
            # The central cream insert under the coat is rigidly hip-bound.
            # Its coarse corner triangles previously poked the vent.
            inv=ob.matrix_world.inverted()
            for v in ob.data.vertices:
                p=ob.matrix_world@v.co;p.x*=(.88 if d==40 else .65);p.y*=(.82 if d==40 else .66);v.co=inv@p
        if d==120 and name.endswith('split coat skirt'):
            inv=ob.matrix_world.inverted()
            for v in ob.data.vertices:
                p=ob.matrix_world@v.co;z=p.z
                # preserve front edge and flare outward at waist only; don't
                # push the rear vent up into the rigid insignia.
                amp=.024*ease((1.18-z)/.1)*ease((z-.82)/.2)
                if p.y<.10:p.x+=math.copysign(amp,p.x);p.y-=amp*.32
                v.co=inv@p
        ob['source_section']=name;parts.append(ob)
    for o in parts:
        name=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
        if name.endswith('riding shoe'):
            inv=o.matrix_world.inverted()
            floor=min((o.matrix_world@v.co).z for v in o.data.vertices)
            for v in o.data.vertices:
                p=o.matrix_world@v.co;p.z-=floor;v.co=inv@p
        o.data.validate();bounded_uv(o)
        o.data.calc_loop_triangles()
        print('PART',d,name,len(o.data.loop_triangles),flush=True)
    total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True)
    assert total<=(5000 if d==40 else 900),total
    labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))}
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
    bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join()
    mesh=bpy.context.object;mesh.name=f'421 distance {d}m'
    mesh.data.validate(verbose=True)
    mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
    if 'source_section' in mesh:del mesh['source_section']
    bpy.ops.object.select_all(action='DESELECT')
    for o in [rig,mesh]:o.select_set(True)
    for o in scene.objects:
        if o.type=='EMPTY':o.select_set(True)
    bpy.context.view_layer.objects.active=rig
    out=ROOT/'lod'/f'{d}m'/'421.glb';out.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,
     export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,
     export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,
     export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
    copy_clips(NEAR,out)
if __name__=='__main__':
    assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']
    for d in map(int,args):cut(d)
