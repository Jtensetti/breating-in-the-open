"""At the Noonday Well: fitted green split vest, elevated floral work,
turned brim and four independent transparent membranes for the exact 322 rig.
"""
from pathlib import Path
import math,sys,hashlib
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import sin,cos,pi,tau,exp,asin,sqrt,acos
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from lod_231 import Millimetres
from lod_111 import decimate
from lod_112 import components
from copy_lod_clips import copy_clips
from m322 import profile,U as U0
NEAR=ROOT/'rigged/322.glb';EXPECTED='770f8c6449c2049bf678deb5592394d7ebf4cf42d7d36994317fc9078c2046a3'
U=U0*1000
MID={'Eyes and pollen dots':140,'Gathered saddle seat':170,'Ginger beard and hoops':110,'Mouth':60,'Neck and face':275,
   'Sternum and abdomen':240,'Cropped curls':225}
for side in ('Left','Right'):
    MID.update({side+' arm':235,side+' hand':125,side+' ochre flight trousers':255,side+' split vest':420,
        side+' bound edges':90,side+' front lilies':85,side+' saddle lilies':135,side+' wing hinges':45})
SKIN=(.38,.13,.06);DARK=(.075,.029,.012);GINGER=(.44,.079,.014);RUST=(.36,.06,.025)
FELT=(.15,.064,.022);HEMP=(.34,.192,.066);GOLD=(.66,.35,.095);BRONZE=(.41,.2,.04)
GREEN=(.034,.065,.037);LINING=(.018,.032,.016);LEAF=(.47,.26,.075);PETAL=(.63,.085,.023)
OCHRE=(.61,.39,.18);TAN=(.47,.27,.11);BROWN=(.11,.048,.025);LEATHER=(.18,.084,.045)
PUPIL=(.034,.012,.008);WHITE=(.88,.75,.60)
def p(v):return Vector((v[0]*U,v[1]*U,(926-v[2])*U))
def film(f,o,d):
    uv=o.data.uv_layers.active;grid={}
    for l in o.data.loops:
        u,v=uv.data[l.index].uv;q=o.data.vertices[l.vertex_index]
        grid[round(v*18),round(u*4)]=(o.matrix_world@q.co,{o.vertex_groups[x.group].name:x.weight for x in q.groups if x.weight>1e-8})
    assert len(grid)==95
    spans=(0,1,3,5,7,9,11,13,16,18) if d==40 else ((0,4,7,12,16,18) if 'long' in o.name else (0,1,4,6,13,18));width=(0,2,4)
    coords=[];weights=[]
    for i in spans:
        for j in width:
            q,w=grid[i,j];coords.append(q*1000);weights.append(w)
    faces=[(i*3+j,i*3+j+1,(i+1)*3+j+1,(i+1)*3+j) for i in range(len(spans)-1) for j in range(2)]
    if o.name.startswith('Right'):faces=[x[::-1] for x in faces]
    new=f.make(o.name+' membrane',o.name,coords,faces,(1,1,1),explicit=weights)
    for attr in list(new.data.color_attributes):new.data.color_attributes.remove(attr)
    new.data.materials.clear();new.data.materials.append(bpy.data.materials['Amber membrane'])
    for l in new.data.loops:
        i,j=divmod(l.vertex_index,3);new.data.uv_layers.active.data[l.index].uv=(width[j]/4,spans[i]/18)
    return new
def brim(a,t,d=0):
    notch=22*exp(-((acos(cos(a))-.995)/.246)**2)*max(0,1-t*3)
    x=(42+notch+t*66)*sin(a);y=5-(52+t*64)*cos(a)
    return p((x,y,72+.41*y+7*sin(3*a+.3)-27*t**4*sin(a)**6+6*t*t+d))
def hats(f,d):
    n=14 if d==40 else 10
    rs=[(0,-2),(.55,-2),(.92,-2),(1,0),(.92,2),(.55,2),(0,2)] if d==40 else [(0,0),(.91,0),(1,0)]
    f.grid('Wind-curled brim','Wind-curled brim',[[brim(i*tau/n,t,h) for i in range(n)] for t,h in rs],lambda i,j:HEMP if i in (2,3) and d==40 or i==1 and d==120 else FELT,True)
    n=10 if d==40 else 5
    rs=[(15,15,19),(27,29,36),(43,33,45),(55,39,48),(73,45,54)] if d==40 else [(15,15,19),(32,30,39),(72,45,54)]
    def c(a,t,x,y,h=0):
        v=.9*cos(5*a+.03*t)
        Y=5-(y+v+h)*cos(a)
        return p(((x+v+h)*sin(a),Y,t+.38*Y+3*sin(3*a+.3)))
    f.grid('Pinched felt crown','Pinched felt crown',[[c(i*tau/n,t,w,h) for i in range(n)] for t,w,h in rs],FELT,True,True)
    src='Madder hat cord';rows=[(53,38,47),(59,41,50),(66,43,52)] if d==40 else [(55,39,48),(68,44,53)]
    f.grid(src,src,[[c(i*tau/n,t,w,h,4) for i in range(n)] for t,w,h in rows],lambda i,j:RUST if i==0 else GINGER,True)
    src='Pollen feelers'
    for s,k in ((1,'L'),(-1,'R')):
        for j,(x,z) in enumerate([(74,13),(96,26),(74,41)]):
            path=[(s*43,-22,69),(s*45,-25,43+4*j),(s*58,-34,25+7*j),(s*(x-13),-32,z-5),(s*x,-30,z+2*s)] if d==40 else [(s*43,-22,69),(s*x,-30,z+2*s)]
            f.grid(src+k+str(j),src,[[p((X,Y,Z+h)) for h in (-1.5,1.5)] for X,Y,Z in path],GOLD)
def boots(f,d):
    for s,side in ((1,'Left'),(-1,'Right')):
        src=side+' tall boot and turned cuff'
        rows=[(699,36,-39,41),(714,37,-40,40),(741,33,-35,37),(758,26,-29,30),(800,21,-24,24),(832,21,-24,28),(862,23,-32,27),(884,24,-54,31),(903,29,-112,31),(914,29,-112,31),(926,27,-112,29)] if d==40 else [(699,36,-39,41),(745,32,-33,34),(805,21,-24,24),(862,23,-33,27),(895,28,-108,32),(926,27,-112,29)]
        n=6 if d==40 else 4
        f.grid(src,src,[[p((s*(64+w*sin(a)-.179*dy),dy+.116*w*sin(a),t)) for a in [(pi/8 if d==40 else pi/4)+j*tau/n for j in range(n)] for dy in [((lo+hi)/2+(hi-lo)/2*cos(a))]] for t,w,lo,hi in rows],lambda i,j:LEATHER if i==0 else DARK if i>=len(rows)-3 else BROWN,True,True)
        if d==40:
            f.grid(src+' binding',src,[[p((s*(64+(w+1)*sin(a)),1-(h+1)*cos(a),t-7*cos(a)+6*sin(2*a))) for a in [j*tau/n for j in range(n)]] for t,w,h in [(708,37,42),(738,33,36)]],LEATHER,True)
DIM=profile([(157,49,46),(164,48,46),(175,56,48),(183,76,51),(191,96,60),(204,107,69),(218,111,72),(237,104,78),(258,98,75),(278,91,70),(298,86,69),(317,83,67),(346,83,68),(365,91,78),(390,98,84),(419,107,91),(467,118,99),(512,129,109),(550,135,111),(605,145,111),(665,149,112)])
FRONT=profile([(157,39),(177,34),(193,37),(234,42),(277,44),(317,48),(365,55),(410,62),(507,68),(665,72)])
def slit(t):return min(.314,max(0,(t-414)*.00123))
def facing(t):return asin(FRONT(t)[0]/DIM(t)[0])
def layout(t):
    arm=.125+.544*max(0,1-((t-237)/48)**2)**.52
    root=.052+.065*sqrt(max(0,1-((t-215)/22)**2))
    return [facing(t),pi/2-arm,pi/2+arm,2.68-root,2.68+root,pi-.003-slit(t)]
def cut(s,a,t,d=0):
    drop=max(0,(t-430)/235);rear=max(0,cos(a-2.22))
    z=t-drop*(159-107*rear**2-10*max(0,sin(a-.7)))
    rx,ry=DIM(z)[:2];flounce=1.6*sin(a*8-t*.023)+drop*2.7*sin(a*12+t*.012);chest=exp(-((z-239)/35)**2)
    return p((s*(rx+d+flounce)*sin(a),2-ry*cos(a)-(d+flounce+19*chest*max(0,cos(a)))*cos(a),z))
def garment(f,d):
    for s,side in ((1,'Left'),(-1,'Right')):
        vest=side+' split vest'
        if d==120:
            ts=(157,189,237,285,346,414,540,665)
            coords=[cut(s,a,t) for t in ts for a in layout(t)]
            faces=[];colors=[]
            for j,t in enumerate(ts[:-1]):
                for i in range(5):
                    if (189<=t<285 and i==1) or (189<=t<237 and i==3):continue
                    a=j*6+i;faces.append((a,a+1,a+7,a+6));colors.append(GREEN)
            obj=f.make(vest,vest,coords,faces,lambda i:colors[i])
            # Bind the long pointed front and rear split with low-profile
            # metallic strips; never bridge the original armholes or sockets.
            src=side+' bound edges'
            for q in (0,-1):
                f.grid(src+str(q),src,[[cut(s,layout(t)[q]+(0.021 if q==0 else -.022)*h,t,1.5) for h in (0,1)] for t in (157,346,665)],LEAF)
            tree=BVHTree.FromPolygons([v.co*1000 for v in obj.data.vertices],[tuple(q.vertices) for q in obj.data.polygons])
            def fit(q,front):
                hit,no,_,_=tree.find_nearest(q)
                if no.y*( -1 if front else 1)<0:no=-no
                return hit+no*3.1
            # The front flower was lowered on the close rig; use its
            # measured region around elevation 243–285, not the original
            # high embroidery placement. Red lilies remain recognizable.
            for label,front,centres in [('front lilies',True,[263]),('saddle lilies',False,[319,430])]:
                src=side+' '+label
                def flower(x,z):
                    a=facing(z)+.185+x/115 if front else pi-slit(z)-.29-x/DIM(z)[0]
                    return fit(cut(s,a,z,1.2),front)
                for k,ct in enumerate(centres):
                    r=12 if front else 17
                    verts=[flower(0,ct)]+[flower(r*sin(i*tau/6)*(1 if i%2==0 else .30),ct+r*cos(i*tau/6)*(1 if i%2==0 else .30)) for i in range(6)]
                    f.make(src+str(k),src,verts,[(0,i+1,(i+1)%6+1) for i in range(6)],lambda i:PETAL if i%2 else RUST)
                f.grid(src+' runner',src,[[flower(w,z) for w in (-1.7,1.7)] for z in [(251 if front else 301), (282 if front else 415),(297 if front else 605)]],LEAF)
        # 7 individually measured closure rows. Keep original angular path;
        # at far use a flat gold stripe with fused bronze terminal dots.
        name=side+' side fastenings';d_far=d==120
        for j,t in enumerate((302,338,376,412,469,515,564)):
            def closure(u,v,d=0):
                q=cut(s,1.05+(.8 if j<4 else .61)*u,t+v*5.1+(u-.5)*(3 if j<4 else -15),3+d)
                if d_far:
                    # Use a side-directed ray rather than the nearest face:
                    # nearest projection had jumped behind the rear edge on
                    # the long hem, creating a gold slash. The middle sample
                    # follows the actual side panel instead of bridging it.
                    hit,no,_,_=tree.ray_cast(Vector((s*500,q.y,q.z)),Vector((-s,0,0)))
                    if hit is None:
                        hit,no,_,_=tree.find_nearest(q)
                    return hit+Vector((s*8.5,0,0))
                return q
            us=(0,.33,.67,1) if d==40 else (0,.5,1)
            f.grid(name+str(j),name,[[closure(u,v) for u in us] for v in ((-.68,.68) if d==40 else (-1.2,1.2))],LEAF)
            if d==40:
                for k in (0,1):
                    q=closure(k,0,1.6);a=1.05+(.8 if j<4 else .61)*k
                    tangent=Vector((s*cos(a),sin(a),0)).normalized();v=Vector((0,0,1))
                    f.make(name+str(j)+' button'+str(k),name,[q]+[q+6.9*U*(tangent*cos(i*tau/6)+v*sin(i*tau/6)) for i in range(6)],[(0,i+1,(i+1)%6+1) for i in range(6)],GOLD)
def belt(f,d):
    src='Broad belt';n=10 if d==40 else 6
    f.grid(src,src,[[p((w*sin(i*tau/n),2-h*cos(i*tau/n),t)) for i in range(n)] for t,w,h in [(366,80,69),(407,88,75)]],BROWN,True)
    n=14 if d==40 else 8;src='Chased sun oval'
    q=p((0,-84,390));f.make(src,src,[q+Vector((0,-3*U,0))]+[p((37*cos(i*tau/n),-80,390+26*sin(i*tau/n))) for i in range(n)],[(0,i+1,(i+1)%n+1) for i in range(n)],lambda i:GOLD if i%3 else BRONZE)
    if d==40:
        for s in (-1,1):
            f.grid(src+' branch'+str(s),src,[[p((s*x+w,-89,z)) for w in (-1.1,1.1)] for x,z in [(0,412),(7,397),(20,386),(24,374)]],HEMP)
def far_body(f):
    def shell(name,rows,n,col):
        return f.grid(name,name.replace(' neck','') if name=='Neck and face neck' else name,[[p((x+w*sin(a),y-h*cos(a),t)) for a in [j*tau/n for j in range(n)]] for t,w,h,x,y in rows],col,True,True)
    shell('Sternum and abdomen',[(158,25,29,0,0),(191,85,54,0,0),(235,92,70,0,-8),(304,74,56,0,-1),(397,76,58,0,0)],6,SKIN)
    # Angular but individual brow/jaw and neck, with readable moustache/goatee.
    shell('Neck and face',[(49,30,42,0,1),(82,41,51,0,0),(106,40,47,0,-5),(132,30,35,0,-10),(155,24,28,0,0)],5,SKIN)
    for s,side in ((1,'Left'),(-1,'Right')):
        f.make('Eyes and pollen dots '+side,'Eyes and pollen dots',[p((s*x,y,z)) for x,y,z in [(7,-49,92),(17,-51,87),(28,-41,90),(17,-50,95)]],[(0,1,2,3)],PUPIL)
        f.make('Ginger beard and hoops '+side,'Ginger beard and hoops',[p((s*x,y,z)) for x,y,z in [(0,-63,114),(15,-55,114),(23,-42,123),(8,-57,119),(0,-64,118)]],[(0,1,3,4),(1,2,3)],DARK)
        f.make('Ginger beard and hoops tip '+side,'Ginger beard and hoops',[p((x*s,y,z)) for x,y,z in [(0,-49,135),(7,-42,131),(9,-39,145),(0,-41,149)]],[(0,1,2,3)],GINGER)
        arm=side+' arm'
        shell(arm,[(203,22,25,s*92,1),(244,28,34,s*98,2),(301,22,27,s*126,7),(385,20,23,s*141,-12),(472,13.2,15,s*157,-34)],4,SKIN)
        src=side+' hand';shell(src,[(467,13,15,s*157,-34),(550,9,7,s*156,-36)],4,SKIN)
        src=side+' ochre flight trousers'
        # Match the inward ease in finish_glade_men.py while keeping a gap
        # at the inner seam during the turn.
        from finish_fox import ease
        rows=[(410,40,56,46,7),(469,50,68,50,8),(543,55,71,55,5),(610,55,66,64,1),(665,54,63,64,-2),(718,25,30,62,1)]
        coords=[]
        for t,w,h,x,y in rows:
            row=[]
            for i in range(4):
                a=(i+.5)*tau/4;X=s*max(9.5,x+1.26*w*sin(a));Y=y-1.30*h*cos(a);z=926-t
                E=ease((545-z)/76)*ease((z-175)/89);X+=(s*65-X)*.18*E;Y*=1-.09*E
                row.append(p((X,Y,t)))
            coords.append(row)
        f.grid(src,src,coords,OCHRE,True,True)
    shell('Gathered saddle seat',[(377,68,56,0,3),(469,91,70,0,6),(557,26,30,0,3)],5,TAN)
    shell('Cropped curls',[(45,29,35,0,13),(80,46,46,0,14),(113,43,39,0,29)],6,GINGER)
    for side,s in (('Left',1),('Right',-1)):
        src=side+' wing hinges'
        for key in ('fore_root','hind_root'):
            root=1000*(f.rig.matrix_world@f.rig.data.bones[key+('.L' if s>0 else '.R')].head_local)
            # Tiny gold socket open patch directly on each actual hinge,
            # extending inward to the vest (never a shared root plate).
            x=Vector((s*10,0,0));z=Vector((0,0,13));y=Vector((0,-20,0))
            f.make(src+key,src,[root,root+x+y+z,root+x+y-z,root-x+y-z,root-x+y+z],[(0,1,2),(0,2,3),(0,3,4)],GOLD,
                explicit=[{'chest':1}]*5)
def build_parts(d):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(NEAR));scene=bpy.context.scene
    rig,=[o for o in scene.objects if o.type=='ARMATURE']
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    rig.animation_data.action=None
    for pb in rig.pose.bones:pb.matrix_basis.identity()
    bpy.context.view_layer.update()
    old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Millimetres(rig,old);wings=[]
    for o in old:
        if o.name.endswith(' wing'):wings.append(film(f,o,d))
    hats(f,d);boots(f,d);garment(f,d);belt(f,d)
    if d==120:far_body(f)
    parts=f.parts
    for o in old:
        if d!=40 or o.name not in MID:
            bpy.data.objects.remove(o,do_unlink=True);continue
        if not o.name.endswith('split vest') and o.name not in ('Sternum and abdomen','Gathered saddle seat'):
            components(o,limit=.008 if o.name in ('Eyes and pollen dots','Mouth','Ginger beard and hoops') or 'lilies' in o.name else .013)
        decimate(o,MID[o.name]);parts.append(o)
    for o in parts:
        if 'boot' in o.name:
            inv=o.matrix_world.inverted()
            for v in o.data.vertices:
                q=o.matrix_world@v.co
                if q.z<.00005:q.z=.00005;v.co=inv@q
            o.data.update()
        if o not in wings:
            uv=o.data.uv_layers.active
            for poly in o.data.polygons:
                if o not in old or len({tuple(uv.data[i].uv) for i in poly.loop_indices})<3:
                    normal=o.matrix_world.to_3x3()@poly.normal
                    axes=[j for j in range(3) if j!=max(range(3),key=lambda j:abs(normal[j]))]
                    for i in poly.loop_indices:
                        q=o.matrix_world@o.data.vertices[o.data.loops[i].vertex_index].co
                        uv.data[i].uv=tuple((q[j]+(.16 if j==2 else 1.1))/2.2 for j in axes)
                    if len(poly.loop_indices)==4 and len({tuple(uv.data[i].uv) for i in poly.loop_indices})<4:
                        for i,q in zip(poly.loop_indices,((.35,.35),(.65,.35),(.65,.65),(.35,.65))):uv.data[i].uv=q
            o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
            for q in o.data.polygons:q.material_index=0
        for layer in o.data.uv_layers:
            for u in layer.data:u.uv=tuple(min(1.,max(0.,q)) for q in u.uv)
        o.data.calc_loop_triangles();print('PART',d,o.name,len(o.data.loop_triangles))
    n=sum(len(o.data.loop_triangles) for o in parts);print('TOTAL',d,n,flush=True)
    assert n<=(5000 if d==40 else 900),n
    return rig,parts,wings
def export(d):
    rig,parts,wings=build_parts(d)
    scene=bpy.context.scene;bpy.ops.object.select_all(action='DESELECT')
    solid=[o for o in parts if o not in wings]
    for o in solid:o.select_set(True)
    bpy.context.view_layer.objects.active=solid[0];bpy.ops.object.join()
    merged=bpy.context.object;merged.name=f'322 distance {d}m';assert merged.find_armature()==rig
    bpy.ops.object.select_all(action='DESELECT')
    for o in (merged,rig,*wings):o.select_set(True)
    for o in scene.objects:
        if o.type=='EMPTY':o.select_set(True)
    bpy.context.view_layer.objects.active=rig
    dest=ROOT/'lod'/f'{d}m'/'322.glb'
    bpy.ops.export_scene.gltf(filepath=str(dest),export_format='GLB',use_selection=True,
        export_yup=True,export_extras=True,export_skins=True,export_animations=True,
        export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,
        export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
    copy_clips(NEAR,dest)
if __name__=='__main__':
    assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
    for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):export(d)
