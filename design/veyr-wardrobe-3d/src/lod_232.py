"""232 At the Apple Scales: individual Hearthbound distance cuts.

Source-shaped crop jacket, broad muzzle and exposed shins, separately skinned
striped apron panels and side knot; preserve the accepted action's crate fit.
"""
from pathlib import Path
import math,sys,hashlib
import bpy
from mathutils import Matrix,Vector
from math import sin,cos,pi,tau,exp
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from lod_211 import Fitted,color,uv_project,U
from lod_112 import components,reduce,hull,normalize
from copy_lod_clips import copy_clips
NEAR=ROOT/'rigged/232.glb'
EXPECTED='314e3f06ead4a31ec617a706717b7b3f889129be7e33645f435adb1526da258e'
MID={'Clove seat':70,'Cropped red coat':180,'Front diagonal apron':360,'Rear diagonal apron':360,
     'Linen blouse':170,'Muzzle and throat':240,'Neck scales':120,'Nuchal knobs':100,
     'Quay spiral':350,'Right hip knot':150,'Seven ears of grain':190,'Shirt cord':50,
     'Smile and eyes':300,'Wound apple sash':155}
FAR={'Clove seat':16,'Cropped red coat':40,'Front diagonal apron':96,'Rear diagonal apron':74,
     'Linen blouse':24,'Muzzle and throat':62,'Neck scales':12,'Nuchal knobs':16,
     'Quay spiral':90,'Right hip knot':36,'Seven ears of grain':36,'Shirt cord':0,
     'Smile and eyes':56,'Wound apple sash':24}
for side in ('Left','Right'):
    for part,cap,far in [('front wheat',70,8),('full sleeve',205,22),('gathered cuff',55,0),
         ('gathered trouser leg',190,28),('grip',105,32),('pebbled arm',90,12),
         ('shin',55,12),('short jacket sleeve',100,20),('tied walking shoe',135,26)]:
        MID[f'{side} {part}']=cap
        FAR[f'{side} {part}']=far
def adapt(p):
    x,y,z=p
    return (x*(1.169+.026*exp(-((z-744)/38)**2)),1.076*y+7,682+.89*(z-683))
def strip(b,ps,col):
    b.add([p for pair in ps for p in pair],[(j*2,j*2+1,(j+1)*2+1,(j+1)*2) for j in range(len(ps)-1)],col)
def head(ob,rig):
    b=Fitted();n=8
    ringdata=[(688,48,-72,35),(719,88,-118,82),(750,97,-125,94),(798,88,-83,90),(858,55,-48,60),(873,3,-3,4)]
    b.rings([[adapt((w*sin(a),lo*cos(a) if cos(a)>0 else -hi*cos(a),z)) for a in [j*tau/n for j in range(n)]]
             for z,w,lo,hi in ringdata],n,lambda i:'e4c28a' if i<2*n and i%n in (0,1,6,7) else '849337')
    b.apply(ob,rig)
def eyes(ob,rig):
    b=Fitted()
    for s in (-1,1):
        p=Vector((s*51,-78,788));yaw=Matrix.Rotation(s*.54,3,'Z')
        def t(x,y,z):return adapt(p+yaw@Vector((s*x*.89,y,z)))
        n=6
        v=[t(0,8,0)]+[t(cos(j*tau/n)*25,-10,sin(j*tau/n)*24) for j in range(n)]
        v+=[t(-5+cos(j*tau/n)*8,-28,sin(j*tau/n)*14) for j in range(n)]+[t(-5,-30,0)]
        f=[(0,1+(j+1)%n,1+j) for j in range(n)]
        f.extend((1+j,1+(j+1)%n,1+n+(j+1)%n,1+n+j) for j in range(n))
        f.extend((1+n+j,1+n+(j+1)%n,1+2*n) for j in range(n))
        b.add(v,f,lambda i:'61622b' if i<n else ('f5ae23' if i<2*n else '382318'))
    strip(b,[(adapt((x,y,z-2)),adapt((x,y,z+2))) for x,y,z in
       [(-78,-69,743),(-52,-108,738),(0,-127,737),(52,-108,738),(78,-69,743)]],'6b3424')
    b.apply(ob,rig)
def knobs(ob,rig):
    b=Fitted()
    for z,y,x in [(865,20,0),(852,57,0),(830,82,0),(801,95,0),(838,67,-62),(838,67,62)]:
        p=Vector(adapt((x,y,z)));v=[p+Vector((dx,dy,dz)) for dx,dy,dz in [(-8,-6,0),(8,-6,0),(8,6,0),(-8,6,0),(0,4,11)]]
        b.add(v,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],'a6a637')
    b.apply(ob,rig)
def shoe(ob,rig,s,mid):
    b=Fitted()
    # Coherent foot profile with forward projecting toe; avoid disconnected eyelets.
    def foot(x,y,z):return (s*(81+x-y*.153),y+x*.15,z)
    rows=[(-115,9,23),(-99,34,41),(-58,38,47),(-25,32,63),(9,32,68),(39,25,66),(44,12,53)]
    if not mid:rows=[(-112,20,28),(-58,38,47),(8,31,72),(40,22,65)]
    n=6 if mid else 4
    b.rings([[foot(w*cos(a),y, (top+sin(a)*top)/2) for a in [j*tau/n for j in range(n)]]
             for y,w,top in rows],n,lambda i:'4b2b1b' if (i%n>=n//2) else '6a3b22')
    if mid:
        for i in range(3):
            y=-20-i*12;z=60-i*5
            strip(b,[(foot(-14,y-2,z),foot(-14,y+2,z)),(foot(14,y+8,z-1),foot(14,y+12,z-1))],'bf7b40')
    b.apply(ob,rig)
def sleeve(ob,rig,s):
    b=Fitted()
    b.loft([(438,28,33,170*s,-9),(484,43,47,160*s,-2),(563,37,42,128*s,2),(610,19,23,111*s,3)],4,
      lambda i:'c89c69' if i<4 else 'f6dab4')
    b.apply(ob,rig)
def sash(ob,rig,mid):
    b=Fitted()
    if mid:
        b.loft([(432,108,102,0,0),(445,111,105,0,0),(469,110,104,0,1),(492,108,101,0,1)],10,
          lambda i:'4d582e' if i//10%2 else '344028',.75)
    else:
        b.loft([(432,113,106,0,0),(493,113,107,0,1)],6,'344028',.58)
    b.apply(ob,rig)
def apron(ob,rig,rear,mid):
    # Rebuild a sparse panel in original plate coordinates. Actual colored
    # vertical woven stripes replace collapsed sliver geometry.
    b=Fitted()
    def panel(u,v,h=0):
        a=(u-.5)*pi
        slit=80*exp(-abs((u-.338)/.126)**1.73)*min(1,u*7,(1-u)*7) if rear else 0
        hem=376-175*u+28*sin((u-.27)*pi)**2+slit
        z=448+(hem-448)*v
        w=99+40*sin(v*pi*.56)**.72;d=95+20*sin(v*pi*.58)
        r=h+3.13*sin(21*a-.01*z)+1.42*sin(16*a-.14*v)
        line=.26+.21*u
        ridge=(7.11*exp(-((v-line)/.078)**2)-3.4*exp(-((v-line-.094)/.073)**2))
        r+=sin(v*3*pi+.96*a)*sin(pi*v)*5.14+ridge
        z-=10*sin(pi*v)*sin(pi*u)*sin(v*pi*2.7+.51*a)
        return Vector(((w+r)*sin(a),(d+r)*cos(a)*(1 if rear else -1),z))
    n=24 if mid else 12;vs=(0,.2,.4,.6,.8,1) if mid else (0,.35,.72,1)
    cols=('7b8548','e1b06b','f6dab4','be562a','e1b06b','f6dab4')
    verts=[panel(i/n,v) for v in vs for i in range(n+1)]
    f=[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(len(vs)-1) for i in range(n)]
    b.add(verts,f,lambda i:cols[i%n%6])
    strip(b,[(panel(i/n,1,2),panel(i/n,1,2)+Vector((0,2 if rear else -2,-14 if mid else -11)))
       for i in range(n+1)],'d3a66d')
    if mid:
        for i in range(1,n):
            if rear and (.14<i/n<.48):continue
            p=panel(i/n,1,3)
            b.add([p+Vector((-1.6,0,-8)),p+Vector((1.6,0,-8)),p+Vector((1.8,0,-23)),p+Vector((-1.4,0,-23))],[(0,1,2,3)],'fff0d6')
    b.apply(ob,rig)
def wheat(ob,rig,rear):
    # Golden ears have readable leaf pairs on the rear, not merely yellow pixels.
    b=Fitted()
    if rear:
        for x,z,dx,dz in [(0,550,0,94),(-8,551,-37,87),(8,551,37,87),(-15,550,-66,57),(15,550,66,57)]:
            def at(t,off=0):return (x+t*dx+off,97-abs(x+t*dx)*.14,z+t*dz)
            strip(b,[(at(t,-2),at(t,2)) for t in (0,1)],'f4ba48')
            for k in (.45,.7):
                for s in (-1,1):
                    a=Vector(at(k));q=Vector(at(k+.18,s*14))
                    p=(a+q)/2
                    b.add([a,p+Vector((0,0,-3)),q,p+Vector((0,0,3))],[(0,1,2,3)],'f4ba48')
    else:
        s=1 if ob.name.startswith('Left') else -1
        for k in (0,1,2):
            z=554+k*25;p=Vector((s*70,-84+k*3,z))
            b.add([p,p+Vector((s*10,0,8)),p+Vector((s*12,0,22)),p+Vector((0,0,14))],[(0,1,2,3)],'f4ba48')
            b.add([p,p+Vector((-s*10,0,8)),p+Vector((-s*12,0,22)),p+Vector((0,0,14))],[(0,1,2,3)],'f4ba48')
    b.apply(ob,rig)
def knot(ob,rig,mid=False):
    b=Fitted()
    for j in (0,1,2):
        ps=[]
        for t in ((0,.22,.46,.74,1) if mid else (0,.45,1)):
            x=-111-t*(32+6*j);y=-62-27*sin(t*1.83)-11*j
            z=435-t*(187-38*j)
            ps.append((Vector((x-(14+7*t),y,z+5)),Vector((x+(14+7*t),y+8,z-5))))
        strip(b,ps,'344028' if j%2==0 else '52633a')
        if mid:
            q,r=ps[-1]
            for i in range(5):
                p=q.lerp(r,(i+.5)/5)
                b.add([p+Vector((-1.5,0,0)),p+Vector((1.5,0,0)),p+Vector((1.7,-2,-18)),p+Vector((-1.2,-2,-18))],[(0,1,2,3)],'52633a')
    b.loft([(423,18,14,-112,-56),(456,17,13,-111,-56)],5,'344028')
    b.apply(ob,rig)
def fit_contact(ob,rig,name,distance):
    # Tight plate fixture: move the nearest original surface sample along the
    # shortest box clearance direction, preserving all skin weights/animation.
    scene=bpy.context.scene
    action=bpy.data.actions['action_232_carry']
    lo=Vector((-.157,-.347,.454));hi=Vector((.157,-.149,.532))
    centre=(lo+hi)/2
    target=.0035 if distance==120 and name.endswith('grip') else .0022
    def clear(p):
        q=Vector(tuple(max(lo[i],min(hi[i],p[i])) for i in range(3)))
        d=p-q
        if d.length>1e-8:return d.length,d.normalized()
        opts=[(p[i]-lo[i],i,-1) for i in range(3)]+[(hi[i]-p[i],i,1) for i in range(3)]
        gap,i,s=min(opts);d=Vector();d[i]=s;return -gap,d
    rig.animation_data.action=action;rig.animation_data.action_slot=action.slots[0]
    scene.frame_set(32)
    for it in range(4):
        ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
        samples=[(clear(ev.matrix_world@v.co),v.index) for v in ev.data.vertices]
        (gap,n),idx=min(samples,key=lambda v:v[0][0])
        if abs(target-gap)<.00015:break
        v=ob.data.vertices[idx]
        mat=Matrix(((0,0,0),(0,0,0),(0,0,0)))
        for g in v.groups:
            if g.weight<=1e-8:continue
            pb=rig.pose.bones[ob.vertex_groups[g.group].name]
            m=(rig.matrix_world@pb.matrix@pb.bone.matrix_local.inverted()@rig.matrix_world.inverted()).to_3x3()
            mat+=m*g.weight
        step=mat.inverted()@(n*(target-gap));p=v.co.copy()
        for w in ob.data.vertices:
            f=max(0.,1-(w.co-p).length/.035)
            w.co+=step*(f*f)
        ob.data.update();bpy.context.view_layer.update()
    if distance==120 and name=='Front diagonal apron':
        # The coarse panels can bridge a crate corner even where all vertices
        # are individually outside the box. Refit the entire face to the same
        # near-face plane across the carry cycle, including triangle endpoints.
        for iteration in range(2):
            for frame in range(65):
                scene.frame_set(frame)
                ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
                updates=[]
                for v in ev.data.vertices:
                    p=ev.matrix_world@v.co
                    if p.y>-.1469:continue
                    src=ob.data.vertices[v.index];mat=Matrix(((0,0,0),(0,0,0),(0,0,0)))
                    for g in src.groups:
                        if g.weight<=1e-8:continue
                        pb=rig.pose.bones[ob.vertex_groups[g.group].name]
                        mat+=(rig.matrix_world@pb.matrix@pb.bone.matrix_local.inverted()@rig.matrix_world.inverted()).to_3x3()*g.weight
                    updates.append((src.index,mat.inverted()@Vector((0,-.1469-p.y,0))))
                for i,step in updates:ob.data.vertices[i].co+=step
                if updates:ob.data.update();bpy.context.view_layer.update()
    print('CONTACT',name,'initial/revised',gap,idx,flush=True)
    rig.animation_data.action=None
    for pb in rig.pose.bones:pb.matrix_basis.identity()
    scene.frame_set(0);bpy.context.view_layer.update()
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
        if name.endswith('diagonal apron'):apron(ob,rig,name.startswith('Rear'),distance==40)
        elif name.endswith('tied walking shoe'):shoe(ob,rig,1 if name.startswith('Left') else -1,distance==40)
        elif name=='Wound apple sash':sash(ob,rig,distance==40)
        elif name=='Right hip knot':knot(ob,rig,distance==40)
        elif distance==40:
            components(ob,limit=.011 if name in ('Smile and eyes','Seven ears of grain','Left front wheat','Right front wheat') else .022)
        else:
            if name=='Muzzle and throat':head(ob,rig)
            elif name=='Smile and eyes':eyes(ob,rig)
            elif name=='Nuchal knobs':knobs(ob,rig)
            elif name=='Wound apple sash':sash(ob,rig,False)
            elif name=='Right hip knot':knot(ob,rig)
            elif name=='Seven ears of grain' or name.endswith('front wheat'):wheat(ob,rig,name=='Seven ears of grain')
            elif name.endswith('full sleeve'):sleeve(ob,rig,1 if name.startswith('Left') else -1)
            elif name.endswith('grip'):hull(ob,rig)
            else:components(ob,largest_only=True)
        reduce(ob,caps[name]);normalize(ob);ob.data.validate()
        if name.endswith('tied walking shoe'):
            zmin=min(v.co.z for v in ob.data.vertices)
            for v in ob.data.vertices:
                if v.co.z<.014:v.co.z=max(0.,v.co.z-zmin*max(0.,1-(v.co.z-zmin)/.014))
            ob.data.update()
        if name in ('Left grip','Right grip','Front diagonal apron'):fit_contact(ob,rig,name,distance)
        ob.data.calc_loop_triangles();uv_project(ob)
        assert len(ob.data.polygons)>0,name
        if distance==120:
            ob.data.materials.clear();ob.data.materials.append(bpy.data.materials['Dyed surfaces'])
            for f in ob.data.polygons:f.material_index=0
        print('PART',distance,name,len(ob.data.loop_triangles),flush=True)
    count=sum(len(o.data.loop_triangles) for o in parts)
    print('LOD',distance,count,flush=True)
    assert count<=(5000 if distance==40 else 900),count
    # Preserve named source sections as an explicit audit attribute after joining.
    # This is not a render material or additional draw call.
    labels={i+1:n for i,n in enumerate(sorted(o.name for o in parts))}
    for ob in parts:
        tag=ob.data.attributes.new('_SECTION','FLOAT','POINT')
        tag.data.foreach_set('value',[float(next(k for k,n in labels.items() if n==ob.name))]*len(tag.data))
        ob.select_set(True)
    bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join()
    mesh=bpy.context.object;mesh.name=f'232 distance {distance}m';assert mesh.find_armature()==rig
    import json
    mesh['source_sections']=json.dumps(labels)
    bpy.ops.object.select_all(action='DESELECT')
    for o in (mesh,rig):o.select_set(True)
    for o in scene.objects:
        if o.type=='EMPTY':o.select_set(True)
    bpy.context.view_layer.objects.active=rig
    out=ROOT/'lod'/f'{distance}m'/'232.glb';out.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,
        export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,
        export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,
        export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
    copy_clips(NEAR,out)
if __name__=='__main__':
    assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']
    for distance in map(int,args):cut(distance)
