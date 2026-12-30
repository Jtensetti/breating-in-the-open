"""Independent GLB reimport for all frame overlap and action clearance checks."""
import bpy,sys,json
from pathlib import Path
from mathutils import Vector as V,Matrix
from math import radians,atan2,pi,degrees
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from build import setup,render
from check_bear_actions import Frame
from finish_nave_variants import FIT,DUR
SIDES=['Left','Right']
PAIRS={
 'V112':[(a,b) for a in ('front skirt','side gusset','Rear skirt','front zip','back zip') for b in ('trouser','wash boot')]+[('hand','turquoise pockets'),('gauntlet','turquoise waistcoat'),('Carved mask','Rolled hood'),('Left wash boot','Right wash boot')],
 'V212':[(a,b) for a in ('turquoise drops',) for b in ('Raised collar','shoulder','Crimson doublet')]+[(a,b) for a in ('saddle skirt','gold scrolls') for b in ('breeches','trail boot')]+[('hand','saddle skirt'),('Left saddle skirt','Right saddle skirt'),('Left trail boot','Right trail boot')]}
# Zipper edge gauges: identify the matching seam points at the lower hem in
# neutral import, then evaluate the same indices through the clip.
def zip_indexes(f):
    out={};u=FIT['V112'][0]
    for side in SIDES:
        s=1 if side=='Left' else -1
        for which,n1,n2,a in [('front','front skirt','side gusset',1.06),('back','side gusset','Rear skirt',2.077)]:
            z=177;v=(483-z)/391;d=2*__import__('math').sin(8*s*a+v*1.4)+4*v*__import__('math').cos(11*s*a-v)
            x=(83+42*v+d)*__import__('math').sin(s*a);y=-(66+28*v+d)*__import__('math').cos(s*a)
            x*=1.14*1.11;y*=1.24*1.25;y+=(1 if y>0 else -1)*20
            target=V((x,y,z))*u
            name1=side+' '+n1;name2=n2 if n2=='Rear skirt' else side+' '+n2
            a1=f.vertices(name1);a2=f.vertices(name2)
            ix1=sorted(range(len(a1)),key=lambda i:(a1[i]-target).length)[:24]
            ix2=sorted(range(len(a2)),key=lambda i:(a2[i]-target).length)[:24]
            i,j=min(((i,j) for i in ix1 for j in ix2),key=lambda ij:(a1[ij[0]]-a2[ij[1]]).length+.40*((a1[ij[0]]-target).length+(a2[ij[1]]-target).length))
            out[side+' '+which]=[(name1,i),(name2,j)]
    return out

def metric(code,f,zi):
    out={};boot='wash boot' if code=='V112' else 'trail boot'
    for side in SIDES:out[side.lower()+'_sole_mm']=round(min(p.z for p in f.vertices(side+' '+boot))*1000,3)
    if code=='V112':
        for k,((n1,i),(n2,j)) in zi.items():out[k+'_opening_mm']=round((f.vertices(n1)[i]-f.vertices(n2)[j]).length*1000,3)
    else:
        chord=f.bone('beads.L')-f.bone('beads.R');out['head_yaw_deg']=round(degrees(atan2(chord.y,chord.x)),3)
        for side in SIDES:
            h=f.bone('thigh'+('.L' if side=='Left' else '.R'));k=f.bone('shin'+('.L' if side=='Left' else '.R'));direction=(k-h).normalized();s=1 if side=='Left' else -1
            # Ray tests from the knee-side surface toward the joint at 0.25,
            # 0.50 and 0.75 of the thigh. Record true outer panel coverage.
            width=.55;hit=0
            for u in (.25,.5,.75):
                point=h+(k-h)*u
                for ray in (V((s,-.45,0)).normalized(), V((s,-1,0)).normalized()):
                    ray=(f.rig.pose.bones['hips'].matrix.to_quaternion() @ f.rig.pose.bones['hips'].bone.matrix_local.to_quaternion().inverted()) @ ray
                    ray=(ray-f.axis('thigh'+('.L' if side=='Left' else '.R'))*ray.dot(f.axis('thigh'+('.L' if side=='Left' else '.R')))).normalized()
                    q=f.tree(side+' saddle skirt').ray_cast(point+ray*width,-ray,width)
                    hit+=q[0] is not None
            out[side.lower()+'_thigh_rays_covered']=hit
            drop=f.vertices(side+' turquoise drops');out[side.lower()+'_bead_min_gap_mm']=round(min(f.tree('Raised collar').find_nearest(p)[3] for p in drop)*1000,3)
    return out

def review(code,sheet=True):
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(ROOT/'rigged'/(code+'.glb')))
    rig=next(o for o in sc.objects if o.type=='ARMATURE');objects=[o for o in sc.objects if o.type=='MESH' and o.find_armature()==rig]
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    clips=list(DUR.items())+[('action_'+code+'_'+FIT[code][-1],64)];report={};snap=[];zi={}
    if code=='V112':
        rig.animation_data.action=None
        for b in rig.pose.bones:b.matrix_basis.identity()
        zi=zip_indexes(Frame(rig,objects,0))
    for clip,n in clips:
        a=next(a for a in bpy.data.actions if a.name.startswith(clip));rig.animation_data.action=a;rig.animation_data.action_slot=a.slots[0]
        hits={a+' / '+b:[] for a,b in PAIRS[code]};rows=[];chosen=round(n*(.28 if clip.startswith('action') else .32))
        for i in range(n+1):
            f=Frame(rig,objects,i)
            if code=='V112' and not zi:zi=zip_indexes(f)
            for a,b in PAIRS[code]:
                h=len(f.tree(a).overlap(f.tree(b)))
                if h:hits[a+' / '+b].append((i,h))
            rows.append(metric(code,f,zi))
            if sheet and i in ([chosen,52] if clip.startswith('action') else [chosen]):
                graph=bpy.context.evaluated_depsgraph_get();snap.append([(bpy.data.meshes.new_from_object(o,depsgraph=graph),o.matrix_world.copy()) for o in f.mesh.values()])
        report[clip]=dict(last_frame=n,render_frame=chosen,lowest_sole_m=[min(min(r['left_sole_mm'],r['right_sole_mm']) for r in rows)/1000,max(min(r['left_sole_mm'],r['right_sole_mm']) for r in rows)/1000],crossings=hits,measurements=rows)
        print('POSE',code,clip,{k:len(v) for k,v in hits.items() if v},'ranges',{k:[min(r[k] for r in rows),max(r[k] for r in rows)] for k in rows[0]},flush=True)
    dest=ROOT/'production'/'poses';(dest/(code+'.json')).write_text(json.dumps(report,indent=2)+'\n')
    if not sheet:return
    for o in list(sc.objects):bpy.data.objects.remove(o,do_unlink=True)
    snap.append(snap[-2]);snap.append(snap[-3]);count=len(snap)
    spacing=1.83 if code=="V212" else 1.65
    for i,(snapshot,angle) in enumerate(zip(snap,[-18,-55,75,-18,0,20,90,180])):
        m=Matrix.Translation(((i-(count-1)/2)*spacing,0,0))@Matrix.Rotation(radians(angle),4,'Z')
        for data,world in snapshot:
            o=bpy.data.objects.new('Review',data);sc.collection.objects.link(o);o.matrix_world=m@world
    if code=="V212":
        setup(2832,448,count*spacing,.95,.045,16)
        sc.cycles.samples=3
    else:
        setup(2760,534,count*spacing,1.05,.045,16)
        sc.cycles.samples=4
    sc.cycles.max_bounces=2
    if code=='V112':
        from form import _material
        # The final action sample has both feet on the rise. Show the top at
        # 207.68mm and the isolated step footprint, not an asserted world prop.
        i=5;angle=20;tr=Matrix.Translation(((i-(count-1)/2)*spacing,0,0))@Matrix.Rotation(radians(angle),4,'Z')
        bpy.ops.mesh.primitive_cube_add(size=1,location=tr@V((0,-.31,.1025)))
        block=bpy.context.object;block.rotation_euler.z=radians(angle);block.scale=(.61,.52,.205);block.data.materials.append(_material('8f8683'))
    render(dest/(code+'.png'))
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    for code in args:
        if code.startswith('V'):review(code,'--measure' not in args)
