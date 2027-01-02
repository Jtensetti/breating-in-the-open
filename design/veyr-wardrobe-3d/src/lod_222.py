"""222 The Herd Counter: fit the winter coat, split tail port and cream trim.

Distance model geometry derived from the exact published close skeleton/mesh.
Independent low-ring cloth trim and large embroidered motifs replace individual
wool tufts and stitches; the split coat and active tail remain weighted.
"""
from pathlib import Path
import math,sys,hashlib
import bpy
from mathutils import Vector,Matrix
from math import sin,cos,pi,tau,sqrt
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from lod_211 import Fitted,color,uv_project
from lod_112 import components,reduce,proxy,hull,normalize
from copy_lod_clips import copy_clips
NEAR=ROOT/'rigged/222.glb'
EXPECTED='45e74bc7d7f495dfaed91564340de125b1754a0c64d320366345d02ee8481d48'
MID={'Bound hem':200,'Brow crowns':40,'Crown embroidery':120,'Crown fleece':120,'Curl':350,'Facing':270,'Hood':270,
'Knot and weights':110,'Mirror sprays':280,'Muzzle and throat':240,'Quilted shoulders':140,'Rear piping':130,'Rope girdle':145,
'Seat and tail root':80,'Smile and eyes':310,'Stamped round clasps':100}
FAR={'Bound hem':28,'Crown embroidery':16,'Crown fleece':16,'Curl':104,'Facing':40,'Hood':42,'Knot and weights':24,
'Mirror sprays':32,'Muzzle and throat':68,'Quilted shoulders':38,'Rear piping':24,'Rope girdle':24,'Seat and tail root':26,
'Smile and eyes':56,'Stamped round clasps':4}
for side in ('Left','Right'):
    for part,cap,far in [('ankle boot',165,26),('fleece cuff',62,12),('grip',70,12),('leg',45,12),('palm',70,8),
        ('shoulder cap',76,0),('skirt',290,76),('sleeve',215,32)]:
        MID[f'{side} {part}']=cap
        FAR[f'{side} {part}']=far
def ease(t):
    t=max(0.,min(1.,t));return t*t*(3-2*t)
rows=[(150,156,132,0,4),(184,151,131,0,4),(256,136,120,0,5),(354,117,103,0,2),
(412,101,96,0,0),(433,99,93,0,0),(454,108,98,0,0),(507,109,102,0,0),
(555,122,98,0,0),(573,118,92,0,0),(593,89,80,0,0),(609,67,65,0,0)]
def body(a,z,h=0):
    for u,v in zip(rows,rows[1:]):
        if z<=v[0]:break
    t=max(0,min(1,(z-u[0])/(v[0]-u[0])))
    w,r,x,y=[p+(q-p)*t for p,q in zip(u[1:],v[1:])]
    h+=1.6*(.7*sin(a*7+.06*z)+.27*sin(a*3-.19*z))
    return Vector((x+(w+h)*sin(a),y-(r+h)*cos(a),z))
def refit(p,side):
    x,y,z=p
    return Vector((x+31*side*ease((y-63)/42)*ease((468-z)/98)*ease((125-abs(x))/77),
                   y,z+49*ease((297-z)/112)))
def gap(z):return .003+.242*sqrt(max(0,1-((z-256)/32)**2))
def wrap(z):return -.775+.0000138*(z-355)**2 if z<420 else -.717+.000039*(z-420)**2
def hem(a):return 157+11*sin(a-.73)+4*sin(3*a)
def panel(s,u,v,h=0):
    z=150+280*v
    a=(wrap(z)+s*.005)*(1-u)+u*s*(pi-gap(z))
    return refit(body(a,z+(hem(a)-150)*max(0,1-(z-150)/65),h),s)
def strip(b,ps,col):
    b.add([p for pair in ps for p in pair],[(j*2,j*2+1,(j+1)*2+1,(j+1)*2) for j in range(len(ps)-1)],col)
def head(ob,rig):
    b=Fitted();n=8
    ringdata=[(615,48,-72,35),(646,88,-118,82),(677,97,-125,94),(719,91,-89,94),(783,51,-47,59)]
    b.rings([[(w*1.022*sin(a),lo*cos(a) if cos(a)>0 else -hi*cos(a),z) for a in [j*tau/n for j in range(n)]]
             for z,w,lo,hi in ringdata],n,lambda i:'e4c28a' if i<2*n and i%n in (0,1,6,7) else '849337')
    b.loft([(545,46,54,0,0),(633,62,69,0,0)],4,'ddbe8a',.74);b.apply(ob,rig)
def eyes(ob,rig):
    b=Fitted()
    for s in (-1,1):
        p=Vector((s*55,-77,712));yaw=Matrix.Rotation(s*.56,3,'Z')
        def t(x,y,z):return p+yaw@Vector((s*x*.89,y,z))
        n=6
        v=[t(0,8,0)]+[t(cos(j*tau/n)*25,-10,sin(j*tau/n)*24) for j in range(n)]
        v+=[t(-5+cos(j*tau/n)*11,-28,sin(j*tau/n)*12) for j in range(n)]+[t(-5,-30,0)]
        f=[(0,1+(j+1)%n,1+j) for j in range(n)]
        f.extend((1+j,1+(j+1)%n,1+n+(j+1)%n,1+n+j) for j in range(n))
        f.extend((1+n+j,1+n+(j+1)%n,1+2*n) for j in range(n))
        b.add(v,f,lambda i:'61622b' if i<n else ('f5ae23' if i<2*n else '382318'))
    strip(b,[((x,y,z-2),(x,y,z+2)) for x,y,z in [(-78,-69,670),(-52,-108,665),(0,-127,664),(52,-108,665),(78,-69,670)]],'6b3424')
    b.apply(ob,rig)
def trim(ob,rig,name):
    b=Fitted()
    if name=='Bound hem':
        # Wide cuff follows each asymmetric hem separately, not a joined cone.
        for s in (-1,1):
            strip(b,[(panel(s,j/9,0,9)+Vector((0,0,-12)), panel(s,j/9,.06,12)+Vector((0,0,2))) for j in range(10)],'f3d9b1')
    elif name=='Facing':
        strip(b,[(refit(body(wrap(z)-.085,z,9),-1),refit(body(wrap(z)+.095,z,9),-1)) for z in (148,190,255,320,390,454,510,550)],'f3d9b1')
        for s in (-1,1):
            strip(b,[(body(.025+s*i*.25,554+44*sin(i*pi/12)-11,9),body(.025+s*i*.25,554+44*sin(i*pi/12)+11,10))
             for i in range(7)],'f3d9b1')
        strip(b,[(body(a,598-16*cos(a)-12,8),body(a,598-16*cos(a)+12,10)) for a in [1.46+(tau-2.92)*i/6 for i in range(7)]],'f3d9b1')
    elif name.endswith('fleece cuff'):
        s=1 if name.startswith('Left') else -1
        b.loft([(369,53,55,179*s,-12),(396,51,54,176*s,-10)],5,'f3d9b1')
    elif name=='Crown fleece':
        strip(b,[((105*sin(a),5-108*cos(a),724+56*cos(a)-9),(105*sin(a),5-108*cos(a),724+50*cos(a)+9)) for a in [tau*i/10 for i in range(11)]],'efcc9d')
    b.apply(ob,rig)
def far_piping(ob,rig):
    b=Fitted()
    for s in (-1,1):
        strip(b,[(refit(body(s*(pi-gap(z)-.01),z,2),s),refit(body(s*(pi-gap(z)-.057),z,3),s))
                for z in (166,221,238,256,281,300,450)],'b58a57')
    b.apply(ob,rig)
def belt(ob,rig,name):
    b=Fitted()
    if name=='Rope girdle':
        strip(b,[(body(a,411+5*sin(a-.23),15),body(a,433+5*sin(a-.23),15))
                 for a in [tau*i/8 for i in range(9)]], 'af2e21')
        strip(b,[(body(a,420,17),body(a,424,17)) for a in [tau*i/8 for i in range(9)]], '6f261f')
    else:
        p=body(.64,425,29)
        for s in (-1,1):
            h=77 if s<0 else 116
            ps=[p+Vector((s*16*t+sin(t*3)*s*5,-3-26*t+4*s*t,-h*t)) for t in (0,.5,1)]
            strip(b,[(v+Vector((-5,0,0)),v+Vector((5,0,0))) for v in ps],'bc3622')
            q=ps[-1];b.loft([(q.z-50,15,12,q.x,q.y-7),(q.z-6,9,10,q.x,q.y)],5,'aa2c1e')
    b.apply(ob,rig)
def motifs(ob,rig,crown=False):
    b=Fitted()
    def leaf(fn,x,z,dx,dz,col):
        b.add([fn(x,z),fn(x+dx*.5-5,z+dz*.5),fn(x+dx,z+dz),fn(x+dx*.5+5,z+dz*.5)],[(0,1,2,3)],col)
    if crown:
        def hood(a,t):
            w=102*(1-t**1.95)+7;r=103*(1-t*t)+7
            return (w*sin(a),5+49*t**1.56-r*cos(a),724+171*t+(1-t)*(50*cos(a)+6*max(0,cos(a))))
        for side in (-1,1):
            for a in (side*.39,side*(pi-.38)):
                fn=lambda x,z:hood(a+x/98,.16+z/141)
                for k,c in enumerate(('bc4b32','555879')):
                    for s in (-1,1):leaf(fn,0,5+18*k,s*26,25,c)
    else:
        for side in (-1,1):
            for base,z0,w in ((pi-.585,206,45),(pi-.47,455,36),(1.55,205,28)):
                fn=lambda x,z:refit(body(side*(base+x/129),z0+z,9),side)
                for k,c in enumerate(('dca566','bc4b32','9b9f82')):
                    for s in (-1,1):leaf(fn,0,18+30*k,s*w*(1-.18*k),28,c)
    b.apply(ob,rig)
def clasps(ob,rig):
    b=Fitted()
    for z in (228,296,365,421,475,525):
        p=body(wrap(z)+.237,z,14+(15 if z==421 else 0))
        v=[p+Vector((x,-4,z)) for x,z in [(-12,0),(0,12),(12,0),(0,-12)]]
        b.add(v,[(0,1,2,3)],'d6a461')
    b.apply(ob,rig)
def fitted_hat(ob,rig,mid):
    # A closed conical crown follows the source's higher frontal opening,
    # slanted cap peak and cream lower panel. It cannot collapse into lining holes.
    b=Fitted()
    n=14 if mid else 6
    ts=(0,.22,.46,.66,.80,.93) if mid else (0,.48,.72)
    r=[]
    for t in ts:
        w=102*(1-t**1.95)+2;d=103*(1-t*t)+2
        r.append([(w*sin(a),5+49*t**1.56-d*cos(a),724+171*t+(1-t)*(50*cos(a)+6*max(0,cos(a))))
          for a in [tau*j/n for j in range(n)]])
    r.append([(3*sin(a),54-3*cos(a),894) for a in [tau*j/n for j in range(n)]])
    b.rings(r,n,lambda i:'28233d' if i >= (len(r)-2)*n and i<(len(r)-1)*n else 'efcc9d')
    b.apply(ob,rig)
def fitted_boot(ob,rig,s,mid):
    # Foot and shaft join in space but use the accepted nearest foot/shin
    # weighting. The two closed components preserve the heel and projecting toe.
    b=Fitted()
    if mid:
        foot=[(0,35,57,84*s,-52),(7,38,77,84*s,-46),(24,38,75,84*s,-43),(43,36,66,84*s,-38),
              (65,32,36,84*s,-9)]
        shaft=[(27,34,35,84*s,0),(66,41,43,84*s,0),(80,38,38,84*s,0),
               (116,44,47,79*s,0),(132,47,51,79*s,0),(172,48,55,77*s,0)]
        b.loft(foot,7,lambda i:'3b221d' if i<7 else '89502e',.70)
        b.loft(shaft,7,lambda i:'3b221d' if 7<=i<14 or 21<=i<28 else '633b2d',.70)
    else:
        def ring(z,w,d,x,y):
            # Inset rear medial heel beside the stool gauge; toe remains wide.
            return [(x+dx*w,y+dy*d,z) for dx,dy in ((1,1),(1,-1),(-1,-1),(-1,1))]
        b.rings([ring(0,27,67,86*s,-47),ring(38,28,63,86*s,-47)],4,'89502e')
        b.rings([ring(28,27,35,86*s,-3),ring(172,46,53,77*s,0)],4,'633b2d')
    b.apply(ob,rig)
def cut(distance):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(NEAR))
    scene=bpy.context.scene;rig,=[o for o in scene.objects if o.type=='ARMATURE']
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    rig.animation_data.action=None
    for pb in rig.pose.bones:pb.matrix_basis.identity()
    bpy.context.view_layer.update()
    parts=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    caps=MID if distance==40 else FAR
    bpy.ops.object.select_all(action='DESELECT')
    for ob in list(parts):
        name=ob.name
        if not caps.get(name):
            parts.remove(ob);bpy.data.objects.remove(ob,do_unlink=True);continue
        if distance==40:
            # Keep principal wool and embroidery masses; detached stitch detail is filtered by size.
            if name.endswith('ankle boot'):fitted_boot(ob,rig,1 if name.startswith('Left') else -1,True)
            elif name=='Hood':fitted_hat(ob,rig,True)
            else:components(ob,limit=.012 if name in ('Crown embroidery','Mirror sprays','Smile and eyes') else .022)
        else:
            if name in ('Bound hem','Facing','Crown fleece') or name.endswith('fleece cuff'):trim(ob,rig,name)
            elif name=='Muzzle and throat':head(ob,rig)
            elif name=='Smile and eyes':eyes(ob,rig)
            elif name=='Rear piping':far_piping(ob,rig)
            elif name in ('Rope girdle','Knot and weights'):belt(ob,rig,name)
            elif name in ('Mirror sprays','Crown embroidery'):motifs(ob,rig,name=='Crown embroidery')
            elif name=='Stamped round clasps':clasps(ob,rig)
            elif name.endswith('ankle boot'):fitted_boot(ob,rig,1 if name.startswith('Left') else -1,False)
            elif name=='Hood':fitted_hat(ob,rig,False)
            elif name.endswith('grip'):hull(ob,rig)
            else:components(ob,largest_only=True)
        reduce(ob,caps[name]);normalize(ob);ob.data.validate()
        if name.endswith('ankle boot'):
            for v in ob.data.vertices:
                if v.co.z<0:v.co.z=0
            ob.data.update()
        if distance==120 and name.endswith('skirt'):
            c=ob.data.color_attributes.get('Color')
            for f in ob.data.polygons:
                for li in f.loop_indices:c.data[li].color=color('453752' if name.startswith('Right') else '342d49')
        ob.data.calc_loop_triangles();uv_project(ob)
        assert len(ob.data.polygons)>0,name
        if distance==120:
            ob.data.materials.clear();ob.data.materials.append(bpy.data.materials['Dyed surfaces'])
            for f in ob.data.polygons:f.material_index=0
        print('PART',distance,name,len(ob.data.loop_triangles),flush=True)
    count=sum(len(o.data.loop_triangles) for o in parts)
    print('LOD',distance,count,flush=True)
    assert count<=(5000 if distance==40 else 900),count
    for ob in parts:ob.select_set(True)
    bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join()
    mesh=bpy.context.object;mesh.name=f'222 distance {distance}m';assert mesh.find_armature()==rig
    bpy.ops.object.select_all(action='DESELECT')
    for o in (mesh,rig):o.select_set(True)
    for o in scene.objects:
        if o.type=='EMPTY':o.select_set(True)
    bpy.context.view_layer.objects.active=rig
    out=ROOT/'lod'/f'{distance}m'/'222.glb';out.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,
        export_yup=True,export_extras=True,export_skins=True,export_animations=True,
        export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,
        export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
    copy_clips(NEAR,out)
if __name__=='__main__':
    assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']
    for distance in map(int,args):cut(distance)
