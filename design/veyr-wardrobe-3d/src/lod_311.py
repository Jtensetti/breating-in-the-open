"""In the Rope Workshop — distance geometry for the exact accepted 311 rig.
Keep four independent, UV-parametrised amber membranes. Replace rope coils,
antenna curves and the blouse cut deliberately at low density rather than
dropping them as tiny islands. The close source is immutable.
"""
from pathlib import Path
import math,sys,hashlib
import bpy
from mathutils import Vector,Matrix
from math import sin,cos,pi,tau,exp,asin,sqrt
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from lod_231 import Millimetres
from lod_111 import decimate
from lod_112 import components
from copy_lod_clips import copy_clips
from m311 import profile
NEAR=ROOT/'rigged/311.glb'
EXPECTED='81449b5b12bd6f008246629a6986ed54b117e735f3a74f0b97cfffcc49a918c5'
U=1740/919
MID={'Eyes and pollen dots':210,'Front knot and ties':90,'Left arm and hand':300,'Right arm and hand':300,
'Left trouser leg':335,'Right trouser leg':335,
'Load bearing harness':175,'Neck and face':290,'Saddle reinforcement':100,'Side lacing':70,
'Slate work trousers':190,'Smile':40,'Torso':270,'Wing sockets':80,'Wrap blouse':370}
# Every colour here is in linear light.
SKIN=(.325,.106,.031);LIP=(.19,.033,.019);COFFEE=(.038,.009,.006)
SLATE=(.119,.104,.094);DARK=(.042,.031,.028);PATCH=(.054,.043,.039)
LEATHER=(.075,.037,.021);RIM=(.229,.115,.045);FLAX=(.71,.404,.17)
COPPER=(.51,.091,.012);ORANGE=(.69,.176,.027);GOLD=(.70,.374,.105)
SILVER=(.69,.60,.49);ASH=(.42,.34,.27);HIGHLIGHT=(.86,.75,.61);WHITE=(.88,.75,.61)
def p(v):return Vector((v[0]*U,v[1]*U,(926-v[2])*U))
def tube(f,name,src,rows,n,col):
    rs=[]
    for i,(q,r) in enumerate(rows):
        q=Vector(q);t=(Vector(rows[min(i+1,len(rows)-1)][0])-Vector(rows[max(i-1,0)][0])).normalized()
        a=t.cross(Vector((0,1,0)))
        if a.length<.05:a=t.cross(Vector((1,0,0)))
        a.normalize();b=t.cross(a).normalized()
        rs.append([q+r*(a*cos(j*tau/n)+b*sin(j*tau/n)) for j in range(n)])
    return f.grid(name,src,rs,col,True,True)
def film(f,o,distance):
    # The exact fitted close grid has five columns and nineteen rows. Pick
    # actual UV-grid vertices (not guessed points), keeping each sampled
    # position, skin weights and texture coordinate. 3x10 or 3x6 grids.
    uv=o.data.uv_layers.active;grid={}
    for l in o.data.loops:
        u,v=uv.data[l.index].uv
        key=(round(v*18),round(u*4));q=o.data.vertices[l.vertex_index]
        grid[key]=(o.matrix_world@q.co,{o.vertex_groups[x.group].name:x.weight for x in q.groups if x.weight>1e-8})
    assert len(grid)==95
    spans=(0,1,3,5,7,9,11,13,16,18) if distance==40 else (0,3,6,9,13,18)
    width=(0,2,4)
    coords=[];weights=[]
    for i in spans:
        for j in width:
            q,w=grid[i,j];coords.append(q*1000);weights.append(w)
    n=len(width);faces=[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(len(spans)-1) for j in range(n-1)]
    if o.name.startswith('Right'):faces=[x[::-1] for x in faces]
    new=f.make(o.name+' membrane',o.name,coords,faces,(1,1,1),explicit=weights)
    for attr in list(new.data.color_attributes):new.data.color_attributes.remove(attr)
    new.data.materials.clear();new.data.materials.append(bpy.data.materials['Amber membrane'])
    for l in new.data.loops:
        i,j=divmod(l.vertex_index,n)
        new.data.uv_layers.active.data[l.index].uv=(width[j]/4,spans[i]/18)
    return new
def coils(f,d):
    src='Hip rings and line coils'
    for s,side in ((1,'L'),(-1,'R')):
        def line(t,k):
            a=.65+t*1.59;z=404-11*t+(43+34*k)*sin(pi*t)**.8
            return p((s*(91+(18+3*k)*sin(pi*t)**.65)*sin(a),7-(85+8*sin(pi*t))*cos(a),z))
        for k in range(3 if d==40 else 2):
            # Each catenary is separate; keep its silhouette and colour. At
            # 120m use flat, narrow bands in the plane of the hip rope coils.
            kk=k if d==40 else k*2
            n=11 if d==40 else 5
            ts=[i/(n-1) for i in range(n)]
            if d==40:
                tube(f,src+side+str(k),src,[(line(t,kk),4.8*U) for t in ts],5,
                     lambda i,j:FLAX if (i+j)%3!=0 else (.49,.245,.09))
            else:
                f.grid(src+side+str(k),src,[[line(t,kk)+Vector((0,0,h*4.8*U)) for h in (-1,1)] for t in ts],FLAX)
        # Brass hanging ring in the original oblique plane.
        q=Vector((s*53,-60,389)); u=Vector((s*.78,.64,0));v=Vector((0,0,1))
        n=10 if d==40 else 6
        f.grid(src+side+' ring',src,[[p(q+u*(13+h)*sin(i*tau/n)+v*(14+h)*cos(i*tau/n)) for i in range(n)] for h in (-2.6,2.6)],GOLD,True)
def feelers(f,d):
    src='Antennae and drop earrings'
    for s,side in ((1,'L'),(-1,'R')):
        path=[(s*25,-34,45),(s*46,-51,28),(s*66,-65,21),(s*82,-74,24),(s*87,-78,33)]
        if d==40:tube(f,src+side,src,[(p(q),r*U) for q,r in zip(path,[1.9,1.26,1.05,.86,.62])],5,GOLD)
        else:
            f.grid(src+side,src,[[p(q)+Vector((0,0,r)) for r in (-2,2)] for q in path],GOLD)
        q=p((s*40,-19,120))
        if d==40:
            f.grid(src+side+' earring',src,[[q+Vector((w*cos(i*pi/4),0,(12*U+(w-4.1*U)*.74)*sin(i*pi/4))) for i in range(8)] for w in (3.2*U,5.1*U)],GOLD,True)
def profile_pt(rows,a,t):
    w,h,x,y,_=profile(rows)(t)
    return (x+w*sin(a),y-h*cos(a),t)
BODY=[(138,22,22,0,2),(148,30,27,0,2),(158,47,34,0,2),(165,67,39,0,1),(177,82,45,0,1),(190,81,48,0,0),(208,75,54,0,-1),(223,73,58,0,-1),(239,71,59,0,-1),(255,67,56,0,1),(277,61,51,0,0),(296,57,47,0,0),(312,54,47,0,1),(327,57,49,0,1),(341,62,54,0,2),(361,70,62,0,4),(382,73,65,0,5)]
def torso(a,t,h=0):
    x,y,t=profile_pt(BODY,a,t)
    xa=abs(x)
    def hill(u,v,w,h):return exp(-((xa-u)/w)**2-((t-v)/h)**2)
    relief=(31*hill(33,230,30,35)+6*hill(30,242,22,24)+3*hill(6,310,17,33)+2.4*hill(28,303,18,25)-3*hill(0,337,3,5)+1.8*hill(31,168,24,3))*max(0,cos(a))**.35
    return (x+h*sin(a),y-relief-h*cos(a),t)
def far_body(f):
    # Retain exact neck/torso intersections and waist. Under the wrap, reduce
    # hidden skin by 1.7% to avoid flat low-polygon spans piercing the blouse.
    def pt(a,t):
        x,y,z=torso(a,t);fac=.97 if t<295 else 1
        return p((x*fac,y*fac,z))
    f.grid('Torso','Torso',[[pt(j*tau/6,t) for j in range(6)] for t in (138,166,210,246,298,356)],SKIN,True,True)
    # The angled wrap panel is re-cut from 311's open neckline and stitched armhole.
    line=profile([(149,1.09,1.52),(161,.79,1.24),(180,.56,.95),(200,.46,.99),(226,.27,1.16),(243,.14,1.58),(259,.005,1.61),(278,-.02,1.57),(295,.24,1.51)])
    for s,side in ((1,'L'),(-1,'R')):
        def front(u,v):
            t=149+v*146;lo,hi,*_=line(t);a=lo+u*(hi-lo)
            x,y,z=torso(s*a,t,5.2)
            return p((x,y-1.6,z-13*max(0,(v-.83)/.17)**2*(1-u)))
        f.grid('Wrap blouse front '+side,'Wrap blouse',[[front(u,v) for u in (0,.5,1)] for v in (0,.2,.52,.78,1)],lambda i,j:ORANGE if i==3 else COPPER)
        def back(u,v):
            t=149+146*v; a=pi-u*(1.46-.61*exp(-((t-179)/43)**2))
            if t<169:a-=u*(169-t)*.033
            return p(torso(s*a,t,5.5))
        f.grid('Wrap blouse back '+side,'Wrap blouse',[[back(u,v) for u in (0,.5,1)] for v in (0,.35,.7,1)],COPPER)
        f.grid('Wrap blouse shoulder '+side,'Wrap blouse',[[p((s*(x+w),y,z)) for w in (-7.5,7.5)] for x,y,z in [(40,-29,162),(31,0,143),(41,29,164)]],COPPER)
        def tie(u,v):
            w=10*sin(pi*v)**.57+3*(1-v)
            return p((s*(5+14*v+w*(u*2-1)),-79+11*v-4*sin(v*6+u*2),267+57*v-7*sin(pi*v)*u))
        f.grid('Front knot and ties '+side,'Front knot and ties',[[tie(u,v) for u in (0,1)] for v in (0,.5,1)],COPPER)
        # Arms and mittlike digits are shaped as one rest-space shell, with
        # ring-centre geometry and transferred elbow/wrist skin weights.
        name=('Left' if s>0 else 'Right')+' arm and hand'
        rows=[(174,19,24,72,1),(220,26,28,80,1),(269,21,24,91,1),(305,17,20,99,4),(357,20,21,117,-2),(420,13,14,137,-16),(458,13,15,142,-25),(531,10,7,147,-34)]
        f.grid(name,name,[[p((s*(x+w*sin(a)),y-h*cos(a),t)) for a in [j*tau/4 for j in range(4)]] for t,w,h,x,y in rows],SKIN,True,True)
def far_face(f):
    rows=[(30,15,28,0,2),(39,29,41,0,2),(52,38,47,0,1),(67,42,49,0,0),(78,42,50,0,-1),(86,41.5,50,0,-1),(94,41,50,0,-1),(101,40.5,49,0,-2),(108,39,48,0,-3),(115,36.5,47,0,-4),(122,33.5,43,0,-7),(130,28.5,37,0,-12),(136,21,30,0,-18),(140,13,22,0,-23),(142,5,9,0,-29),(142.7,1,3,0,-28)]
    def off(v):return p((v[0]*.94,v[1]*.94,v[2]-16))
    def face(a,t,h=0):
        x,y,z=profile_pt(rows,a,t);X=abs(x)
        def hill(u,v,w,h):return exp(-((X-u)/w)**2-((z-v)/h)**2)
        relief=(3.1*hill(19,80,14,5)-2.9*hill(17,89,10,6)+4.7*hill(24,100,11,8)+1.7*hill(19,108,9,7)+7*hill(0,95,5.9,14)+7.5*hill(0,103,6.5,5.3)+8.1*hill(7,104,4.4,3.4)+2*hill(6,114,10,4)+2.36*hill(0,120,14,5)+2.45*hill(0,133,12,6))
        return off((x,y-relief*max(0,cos(a))**.35-h,z))
    f.grid('Neck and face skull','Neck and face',[[face(j*tau/6,t) for j in range(6)] for t in (43,78,101,125,141)],SKIN,True,True)
    f.grid('Neck and face neck','Neck and face',[[off((w*sin(a),y-d*cos(a),t)) for a in (0,pi/2,pi,1.5*pi)] for t,w,d,y in [(98,25,24,3),(138,24,24,1),(176,30,31,0)]],SKIN,True,True)
    def surface(x,z,h=1.5):
        w,*_=profile(rows)(z);return face(asin(max(-1,min(1,x/w))),z,h)
    for s,side in ((1,'L'),(-1,'R')):
        f.make('Eyes and pollen dots '+side,'Eyes and pollen dots',[surface(s*x,z,7) for x,z in [(8,91.4),(17,87.6),(27,89.3),(17,94.1),(17,91)]],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],lambda i:WHITE if i==0 else COFFEE)
        f.make('Eyes and pollen dots brow'+side,'Eyes and pollen dots',[surface(s*x,z,4.5) for x,z in [(8,81),(21,77),(29,81),(21,80)]],[(0,1,2,3)],COFFEE)
    f.make('Smile','Smile',[surface(x,z,3) for x,z in [(-15,117),(0,115),(15,117),(0,120)]],[(0,1,2,3)],LIP)
def hair(f,d):
    # Individually drawn silver locks curve over a darker core. Unlike
    # reducing the old 80+ islands globally this retains their root to tip
    # colour direction and a broken curl silhouette.
    src='Silver locks';n=10 if d==40 else 6
    f.grid(src+' skull',src,[[p((w*sin(a),17-h*cos(a),t)) for a in [i*tau/n for i in range(n)]]
       for t,w,h in [(13,12,16),(28,35,34),(68,47,45),(104,42,37)]],lambda i,j:ASH if j%2==0 else SILVER,True,True)
    N=20 if d==40 else 6
    for i in range(N):
        a=.95+(tau-1.9)*i/(N-1)
        end=103+8*sin(i*1.35)+(1-cos(a))*4
        def q(r,z,angle):return Vector((r*sin(angle),9-r*1.28*cos(angle),z))
        rzs=[(9,17),(39,29),(54,58),(55,76),(52,end-9),(48,end)] if d==40 else [(11,17),(43,38),(54,75),(49,end)]
        qs=[q(r,z,a+.29*(1-j/(len(rzs)-1))) for j,(r,z) in enumerate(rzs)]
        rows=[[p(x+Vector((w*cos(a),1.28*w*sin(a),0))) for w in (-5.8,0,5.8)] for x in qs] if d==40 else [[p(x+Vector((w*cos(a),1.28*w*sin(a),0))) for w in (-6,6)] for x in qs]
        if d==40:
            for j,row in enumerate(rows):
                row[1]+=Vector((3.1*U*sin(a),-3.1*1.28*U*cos(a),0))
            f.grid(src+' curl'+str(i),src,rows,lambda k,j:SILVER if j==0 else HIGHLIGHT if i%4!=0 else ASH)
        else:f.grid(src+' curl'+str(i),src,rows,HIGHLIGHT if i%3 else SILVER)
    for s,side in ((1,'L'),(-1,'R')):
        for j in range(3 if d==40 else 1):
            path=[p((s*x,y,z)) for x,y,z in [(8+8*j,-21+j*5,18),(27+9*j,-37+j*6,33),(40+7*j,-29+j*12,56),(45+4*j,-23+j*12,78),(42+4*j,-17+j*15,103)]] if d==40 else [p((s*x,y,z)) for x,y,z in [(10,-21,18),(29,-37,33),(44,-29,66),(44,-17,103)]]
            f.grid(src+' fringe '+side+str(j),src,[[q+Vector((s*r,0,0)) for r in (-6.5,6.5)] for q in path],HIGHLIGHT)
def boots(f,distance):
    # A closed shaft-to-toe surface with continuous, colour-marked sole,
    # measured from the boot and sole profiles of m311. Prevent detached
    # stacked sole islands from independently reduced leather and tread.
    for s,side in ((1,'Left'),(-1,'Right')):
        name=side+' scuffed boot'
        rows=[(782,29,-29,31),(795,27,-30,29),(815,23,-25,26),(840,23,-29,27),(867,23,-35,27),(879,24,-47,30),(889,26,-76,32),(901,27,-103,31),(912,28,-103,31),(922,27,-103,29),(925,25,-103,27)] if distance==40 else [(784,29,-29,31),(816,23,-25,26),(854,24,-31,30),(878,25,-55,31),(898,26,-100,32),(925,26,-102,26)]
        n=8 if distance==40 else 4
        f.grid(name,name,[[p((s*(55+w*sin(a)-.117*dy),dy+.116*w*sin(a),t)) for a in [(pi/8 if distance==40 else pi/4)+j*tau/n for j in range(n)] for dy in [((lo+hi)/2+(hi-lo)/2*cos(a))]] for t,w,lo,hi in rows],lambda i,j:DARK if i>=len(rows)-3 else RIM if distance==40 and i==0 else LEATHER,True,True)
def far_trousers(f):
    # Full separate legs with dark coloured knee rings and a continuous seat.
    f.grid('Slate work trousers','Slate work trousers',[[p((w*sin(a),y-d*cos(a),t)) for a in [j*tau/6 for j in range(6)]] for t,w,d,y in [(340,67,58,2),(376,84,70,6),(432,99,81,11),(505,82,66,8)]],SLATE,True,True)
    for s,side in ((1,'Left'),(-1,'Right')):
        name=side+' trouser leg'
        rows=[(414,41,54,46,6),(492,55,74,51,6),(620,60,67,61,-1),(671,48,57,59,-3),(724,54,57,62,2),(776,36,38,56,1),(802,20,24,55,1)]
        f.grid(name,name,[[p((s*(x+w*sin(a)),y-d*cos(a),t)) for a in [j*tau/5 for j in range(5)]] for t,w,d,x,y in rows],lambda i,j:PATCH if i in (3,4) and j in (0,4) else SLATE,True,True)
    f.grid('Saddle reinforcement','Saddle reinforcement',[[p((x,y,z)) for x,y,z in row] for row in [
       [(-65,58,367),(0,78,371),(65,58,367)],[(-73,72,418),(0,95,422),(73,72,418)],[(-48,65,461),(0,84,465),(48,65,461)]]],DARK)
    # Belt from the actual high hip circle, and a contrasting V over the
    # seat/front for the load-bearing waist harness.
    src='Load bearing harness'
    f.grid(src+' belt',src,[[p((w*sin(a),3-d*cos(a),t)) for a in [j*tau/8 for j in range(8)]] for t,w,d in [(337,70,60),(366,80,67)]],DARK,True)
    for s in (-1,1):
        for rear in (False,True):
            rows=[(53,44,357),(35,61,405),(0,76,455)] if not rear else [(34,67,349),(21,79,389),(0,92,428)]
            f.grid(src+str(s)+str(rear),src,[[p((s*x+h,y if rear else -y,t)) for h in (-3.5,3.5)] for x,y,t in rows],LEATHER)
def build_parts(distance):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(NEAR));scene=bpy.context.scene
    rig,=[o for o in scene.objects if o.type=='ARMATURE']
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    rig.animation_data.action=None
    for pb in rig.pose.bones:pb.matrix_basis.identity()
    bpy.context.view_layer.update()
    old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    f=Millimetres(rig,old);wings=[]
    for o in old:
        if o.name.endswith(' wing'):wings.append(film(f,o,distance))
    coils(f,distance);feelers(f,distance);boots(f,distance);hair(f,distance)
    if distance==120:
        far_body(f);far_face(f);far_trousers(f)
    parts=f.parts
    for o in old:
        if distance!=40 or o.name not in MID:
            bpy.data.objects.remove(o,do_unlink=True);continue
        if o.name in ('Eyes and pollen dots','Silver locks','Smile','Side lacing','Neck and face','Front knot and ties','Wing sockets'):
            components(o,limit=.008 if o.name in ('Eyes and pollen dots','Smile') else .017)
        elif o.name.endswith('boot') or o.name.endswith('trouser leg'):
            components(o,limit=.018)
        elif o.name in ('Wrap blouse','Load bearing harness','Saddle reinforcement'):
            components(o,limit=.02)
        decimate(o,MID[o.name]);parts.append(o)
    for o in parts:
        if 'boot' in o.name:
            inv=o.matrix_world.inverted()
            for v in o.data.vertices:
                q=o.matrix_world@v.co
                if q.z<.00005:q.z=.00005;v.co=inv@q
            o.data.update()
        # These newly fitted opaque patches have no authored image; use
        # model-scale projections rather than clipping the generic fitting
        # helper's coordinates above 1.0 at the tall Wingfolk's shoulders.
        # Preserve the actual membrane mapping and usable close UVs.
        if o not in wings:
            uv=o.data.uv_layers.active
            for poly in o.data.polygons:
                assert len(poly.loop_indices)>=3
                coords=[o.matrix_world@o.data.vertices[o.data.loops[i].vertex_index].co for i in poly.loop_indices]
                if o not in old or len({tuple(uv.data[i].uv) for i in poly.loop_indices})<3:
                    normal=o.matrix_world.to_3x3()@poly.normal
                    axes=[j for j in range(3) if j!=max(range(3),key=lambda j:abs(normal[j]))]
                    for i,q in zip(poly.loop_indices,coords):
                        uv.data[i].uv=tuple((q[j]+(.16 if j==2 else 1.1))/2.2 for j in axes)
                    if len(poly.loop_indices)==4 and len({tuple(uv.data[i].uv) for i in poly.loop_indices})<4:
                        for i,q in zip(poly.loop_indices,((.35,.35),(.65,.35),(.65,.65),(.35,.65))):uv.data[i].uv=q
        for layer in o.data.uv_layers:
            for uv in layer.data:uv.uv=tuple(min(1.,max(0.,q)) for q in uv.uv)
        if o not in wings:
            o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
            for q in o.data.polygons:q.material_index=0
        o.data.calc_loop_triangles();print('PART',distance,o.name,len(o.data.loop_triangles))
    n=sum(len(o.data.loop_triangles) for o in parts)
    print('TOTAL',distance,n,flush=True);assert n<=(5000 if distance==40 else 900),n
    return rig,parts,wings
def export(distance):
    rig,parts,wings=build_parts(distance)
    scene=bpy.context.scene;bpy.ops.object.select_all(action='DESELECT')
    solid=[o for o in parts if o not in wings]
    for o in solid:o.select_set(True)
    bpy.context.view_layer.objects.active=solid[0];bpy.ops.object.join()
    merged=bpy.context.object;merged.name=f'311 distance {distance}m';assert merged.find_armature()==rig
    bpy.ops.object.select_all(action='DESELECT')
    for o in (merged,rig,*wings):o.select_set(True)
    for o in scene.objects:
        if o.type=='EMPTY':o.select_set(True)
    bpy.context.view_layer.objects.active=rig
    dest=ROOT/'lod'/f'{distance}m'/'311.glb';dest.parent.mkdir(exist_ok=True,parents=True)
    bpy.ops.export_scene.gltf(filepath=str(dest),export_format='GLB',use_selection=True,
        export_yup=True,export_extras=True,export_skins=True,export_animations=True,
        export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,
        export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
    copy_clips(NEAR,dest)
if __name__=='__main__':
    assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
    for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):export(d)
