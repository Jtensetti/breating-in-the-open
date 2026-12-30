"""Gameplay-scale model review, Skeld Watch cableway checkpoint.
All characters imported from the generated portrait GLBs; scenery is an original
temporary 3D set, not a capture of the live game world.
"""
import bpy, math, sys, random, json
from pathlib import Path
from mathutils import Vector
from math import sin, cos, pi
args=sys.argv[sys.argv.index('--')+1:]
root=Path(args[0]); out=Path(args[1]); draft='--draft' in args
random.seed(18)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES'
sc.cycles.samples=10 if draft else 20
sc.cycles.use_denoising=True
sc.cycles.max_bounces=5
sc.cycles.diffuse_bounces=2
sc.cycles.glossy_bounces=2
sc.cycles.transparent_max_bounces=16
sc.render.resolution_x=960 if draft else 1920
sc.render.resolution_y=540 if draft else 1080
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
sc.render.film_transparent=False
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.view_settings.exposure=0.25
sc.render.fps=30

def mat(name,c,rough=.7,metal=0,noise=None):
    m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
    nd=m.node_tree.nodes; lk=m.node_tree.links; bs=nd.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
    if noise:
        tex=nd.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=noise[0];tex.inputs['Detail'].default_value=3.0
        ramp=nd.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.15;ramp.color_ramp.elements[1].position=.85
        ramp.color_ramp.elements[0].color=(*[max(0,k*.72) for k in c],1)
        ramp.color_ramp.elements[1].color=(*[min(1,k*1.22) for k in c],1)
        lk.new(tex.outputs['Fac'],ramp.inputs[0]);lk.new(ramp.outputs[0],bs.inputs['Base Color'])
        bump=nd.new('ShaderNodeBump');bump.inputs['Strength'].default_value=noise[1];bump.inputs['Distance'].default_value=noise[2];lk.new(tex.outputs['Fac'],bump.inputs['Height']);lk.new(bump.outputs['Normal'],bs.inputs['Normal'])
    return m
snow=mat('Packed crystalline snow',(.69,.77,.82),.79,noise=(13,.22,.025))
powder=mat('Powder drift',(.84,.9,.95),.83,noise=(8,.18,.018))
ice=mat('Blue ice',(.24,.43,.56),.27,.12,noise=(10,.12,.02))
stone=mat('Cold slate',(.16,.20,.23),.88,noise=(7,.38,.07))
stone2=mat('Blue basalt',(.10,.15,.19),.8,noise=(6,.3,.06))
pebble=mat('Path gravel',(.23,.27,.29),.9,noise=(30,.4,.035))
iron=mat('Black painted steel',(.075,.10,.12),.55,.65,noise=(6,.12,.024))
red=mat('Weathered Skeld oxide',(.32,.08,.04),.62,.35,noise=(9,.24,.02))
brass=mat('Oxidised warm metal',(.47,.28,.11),.49,.62,noise=(9,.15,.025))
wood=mat('Old pine planks',(.23,.15,.095),.83,noise=(14,.26,.025))
pine=[mat('Needles '+str(i),c,.86) for i,c in enumerate([(.065,.13,.115),(.09,.19,.16),(.12,.22,.19)])]
glass=mat('Warm station windows',(.38,.21,.08),.24,.15)
bs=glass.node_tree.nodes.get('Principled BSDF');bs.inputs['Emission Color'].default_value=(1,.37,.09,1);bs.inputs['Emission Strength'].default_value=2.2
lamp=mat('Beacon warm light',(.94,.48,.12),.25)
bs=lamp.node_tree.nodes.get('Principled BSDF');bs.inputs['Emission Color'].default_value=(1,.37,.07,1);bs.inputs['Emission Strength'].default_value=4.2
farrock=mat('Distant slate',(.18,.27,.33),.91)
farsnow=mat('Distant snow',(.58,.68,.78),.9)

def attach(o,m):
    if m:o.data.materials.append(m)
    return o
def cube(n,p,d,m,bevel=0,rot=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.name=n;o.dimensions=d
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if rot:o.rotation_euler=rot
    if bevel:
        b=o.modifiers.new('Worn edges','BEVEL');b.width=bevel;b.segments=2
        o.modifiers.new('Normals','WEIGHTED_NORMAL')
    return attach(o,m)
def ico(n,p,scales,m,sub=2):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=1,location=p);o=bpy.context.object;o.name=n;o.scale=scales
    o.rotation_euler=(random.random(),random.random(),random.random()*6.28)
    return attach(o,m)
def cyl(n,a,b,r,m,vertices=12,r2=None):
    a=Vector(a);b=Vector(b);delta=b-a
    bpy.ops.mesh.primitive_cone_add(vertices=vertices,radius1=r,radius2=r if r2 is None else r2,depth=delta.length,location=(a+b)/2)
    o=bpy.context.object;o.name=n;o.rotation_euler=delta.to_track_quat('Z','Y').to_euler();return attach(o,m)
def cable(n,points,r,m):
    c=bpy.data.curves.new(n,'CURVE');c.dimensions='3D';c.resolution_u=1;c.bevel_depth=r;c.bevel_resolution=1
    s=c.splines.new('POLY');s.points.add(len(points)-1)
    for a,p in zip(s.points,points):a.co=(*p,1)
    o=bpy.data.objects.new(n,c);sc.collection.objects.link(o);return attach(o,m)
def mesh(n,verts,faces,materials,indices=None):
    me=bpy.data.meshes.new(n);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(n,me);sc.collection.objects.link(o)
    for m in materials:me.materials.append(m)
    if indices:
        for p,i in zip(me.polygons,indices):p.material_index=i
    return o

# Shovelled path and frozen ledges: flat at the character gathering, uneven away from it.
def terrain_height(x,y):
    # walkable central shelf
    edge=max(abs(x)-5.2,0)+max(y-2.7,0)*.62+max(-y-4.8,0)*.5
    noise=.11*sin(x*.82)+.12*sin(y*.66)+.07*sin(x*.53+y*1.42)
    return -.018 + min(edge*.25,1.9)*(.28+noise)+.07*max(-x-6,0)
verts=[];faces=[];indices=[]
nx=90;ny=90
for j in range(ny+1):
    y=-14+j*.48
    for i in range(nx+1):
        x=-21+i*.48
        verts.append((x,y,terrain_height(x,y)))
for j in range(ny):
    for i in range(nx):
        a=j*(nx+1)+i;faces.append((a,a+1,a+nx+2,a+nx+1))
        x=-21+(i+.5)*.48;y=-14+(j+.5)*.48
        # weathered road fades to snow
        path=abs(x+0.33*sin(y*.35))<4.2 and y<5.5
        indices.append(0)
road=mat('Packed snowy trail',(.73,.79,.84),.85,noise=(18,.26,.025))
nd=road.node_tree.nodes;lk=road.node_tree.links;bs=nd.get('Principled BSDF')
geo=nd.new('ShaderNodeNewGeometry'); sep=nd.new('ShaderNodeSeparateXYZ');lk.new(geo.outputs['Position'],sep.inputs[0])
absx=nd.new('ShaderNodeMath');absx.operation='ABSOLUTE';lk.new(sep.outputs['X'],absx.inputs[0])
tex=nd.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=2.5;tex.inputs['Detail'].default_value=5;lk.new(geo.outputs['Position'],tex.inputs['Vector'])
wiggle=nd.new('ShaderNodeMath');wiggle.operation='MULTIPLY';wiggle.inputs[1].default_value=2.7;lk.new(tex.outputs['Fac'],wiggle.inputs[0])
summ=nd.new('ShaderNodeMath');summ.operation='ADD';lk.new(absx.outputs[0],summ.inputs[0]);lk.new(wiggle.outputs[0],summ.inputs[1])
ramp=nd.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.0;ramp.color_ramp.elements[1].position=1
ramp.color_ramp.elements[0].color=(.19,.25,.29,1);ramp.color_ramp.elements[1].color=(.80,.87,.94,1)
mapr=nd.new('ShaderNodeMapRange');mapr.inputs['From Min'].default_value=2.6;mapr.inputs['From Max'].default_value=5.8;lk.new(summ.outputs[0],mapr.inputs['Value'])
lk.new(mapr.outputs[0],ramp.inputs[0]);lk.new(ramp.outputs[0],bs.inputs['Base Color'])
ground=mesh('Snowy pass, compacted road',verts,faces,[road],indices)
for p in ground.data.polygons:p.use_smooth=True
# A low patchy ice field and scattered pebbles, clear of the characters.
for i in range(110):
    x=random.uniform(-11,11);y=random.uniform(-7,12)
    if abs(x)<4.6 and -.6<y<2.1:continue
    z=terrain_height(x,y)
    s=random.uniform(.045,.17)
    ico('Loose road stone',(x,y,z+.035),(s,s*random.uniform(.6,1.1),s*.32),stone,1)
for x,y,s in [(-6,-1,1.0),(-5.3,1.8,.85),(5.5,1.9,1.05),(-9,6,3),(8,7.9,2.1),(-7,4.8,1.45),(7.2,-2.5,1.7)]:
    z=terrain_height(x,y)
    ico('Wind-carved rock',(x,y,z+s*.24),(s*1.25,s*.7,s*.65),stone2,2)
    ico('Rock snow cap',(x,y,z+s*.58),(s*1.20,s*.7,s*.33),powder,2)

# Jagged distant mountain ridgelines: deliberately actual mesh, not a painted backdrop.
def mountain(n,cx,cy,width,height,depth,seed):
    rr=random.Random(seed);vv=[];ff=[];mm=[]
    N=46;M=20
    ridge=[height*(.10+.90*(sin(pi*(i/(N-1)))**.70))*(.82+.14*sin(i*.36+seed)+.08*sin(i*.93)) for i in range(N)]
    for j in range(M):
        t=j/(M-1)
        for i in range(N):
            u=i/(N-1);x=cx+(u-.5)*width
            z=max(-.5,ridge[i]*sin(pi*t)**.88 + height*.045*(sin(i*.67+j*.74)+sin(i*1.56-j*.47)*.34))
            y=cy+(t-.5)*depth
            vv.append((x,y,z))
    for j in range(M-1):
        for i in range(N-1):
            a=j*N+i
            for f in [(a,a+1,a+N),(a+1,a+N+1,a+N)]:
                ff.append(f);z=sum(vv[k][2] for k in f)/3
                mm.append(1 if z>height*(.48+.12*sin(i*.37+j*.8)) else 0)
    mountain=mesh(n,vv,ff,[farrock,farsnow],mm)
    for poly in mountain.data.polygons:poly.use_smooth=True
mountain('West knife ridge',-24,42,46,9.5,23,425)
mountain('Eastern snow face',25,58,50,13,25,426)
mountain('Far high glacier',0,86,67,16,30,427)
# Lower outcrops and spruce trees.
def spruce(x,y,h):
    z=terrain_height(x,y)-.05
    cyl('Pine trunk',(x,y,z),(x,y,z+h*.88),.09*h/3,wood,7)
    for i in range(4):
        base=z+h*(.15+i*.16);r=h*(.26-i*.049);tip=base+h*(.49-i*.03)
        cyl('Spruce whorl',(x,y,base),(x,y,tip),r,pine[i%3],10,0)
        cyl('Snow on bough',(x,y,base+.14),(x,y,tip+.04),r*.84,powder,10,0)
for i in range(35):
    x=random.choice([-1,1])*random.uniform(7.5,20);y=random.uniform(3.0,23)
    spruce(x,y,random.uniform(2.4,6.2))
for x,y,h in [(-6.8,5.6,4.7),(-8.1,8.0,5.6),(10,9,5.2)]:spruce(x,y,h)

# Cableway approach station. The oxblood cladding and brass repairs follow Skeld material logic.
# Lower masonry and upper metal shed, roof overhang, station windows.
sx,sy=5.8,5.8
cube('Station foundation',(sx,sy,.47),(5.7,3.6,.95),stone,.08)
cube('Maintenance hall',(sx,sy,2.13),(5.15,3.45,3.0),iron,.08)
for k in range(7):
    cube('Oxide red wall panel',(sx-2.13+k*.71,sy-1.74,2.23),(.62,.10,2.32),red,.025)
# windows three on left and warm opening
for x in [sx-1.7,sx-.47,sx+.8]:
    cube('Brass window frame',(x,sy-1.82,2.61),(.89,.15,1.25),brass,.025)
    cube('Warm glazed window',(x,sy-1.91,2.61),(.74,.04,1.07),glass,.02)
    for dx in [-.24,0,.24]:
        cube('Window mullion',(x+dx,sy-1.95,2.61),(.038,.06,1.09),iron)
    cube('Sill',(x,sy-1.97,2.03),(.93,.22,.08),iron)
cube('Loading door',(sx+1.88,sy-1.91,1.82),(1.05,.14,1.98),wood,.03)
for i in range(5):cube('Door strap',(sx+1.88,sy-2.01,.99+i*.39),(1.04,.05,.07),iron)
# sloping metal roof, snow overlay
for s in (-1,1):
    cube('Pitch roof',(sx+s*1.48,sy,3.95),(3.25,4.15,.22),iron,.06,rot=(0,s*.25,0))
    cube('Roof snow',(sx+s*1.48,sy,4.105),(3.19,4.05,.115),powder,.04,rot=(0,s*.25,0))
for i in range(20):
    y=sy-1.72+i*.18
    cube('Corrugated roof seam',(sx-.01,y,4.37),(5.72,.035,.06),iron,.01)
for x in (sx-2.46,sx+2.46):
    cube('Station steel post',(x,sy-1.86,2.27),(.17,.18,2.75),iron,.02)
# open metal platforms and weathered railings
cube('Approach deck',(sx,sy-2.7,.32),(5.6,1.8,.15),wood,.04)
for i in range(5):cube('Station steps',(sx+1.7,sy-3.82-i*.28,.075-i*.018),(1.5,.32,.13),stone,.023)
for x in [sx-2.75,sx+2.75]:
    for y in [sy-3.5,sy-2.6,sy-1.8]:cyl('Deck post',(x,y,.39),(x,y,1.5),.05,iron)
    cyl('Deck rail',(x,sy-3.5,1.42),(x,sy-1.8,1.42),.047,iron)
# Tower behind to left, rigging and suspended cable.
def tower(x,y,h):
    for dx in (-.6,.6):
        for dy in (-.6,.6):
            cyl('Riveted tower leg',(x+dx,y+dy,terrain_height(x+dx,y+dy)),(x+dx*.53,y+dy*.53,h),.095,iron,8)
    for z in [1.5,3.3,5.1]:
        if z>h-1:continue
        for sign in (-1,1):
            cyl('Tower diagonal',(x-.56,y+sign*.56,z),(x+.48,y+sign*.48,z+1.3),.045,iron,8)
            cyl('Horizontal tie',(x-.56,y+sign*.56,z),(x+.56,y+sign*.56,z),.045,iron,8)
    cube('Cablewheel yoke',(x,y,h),(2.5,.65,.34),iron,.04)
    for dx in (-.8,.8):
        cyl('Cablewheel',(x+dx,y-.23,h+.10),(x+dx,y+.23,h+.10),.28,brass,16)
    return (x,y,h+.12)
p=tower(-5.1,8.6,7.4)
q=tower(4.0,16.0,8.8)
for offset in [-.62,.62]:
    cable('Sagging haul cable',[(p[0]+offset+(q[0]-p[0])*i/20,p[1]+(q[1]-p[1])*i/20,p[2]+(q[2]-p[2])*i/20-.65*sin(pi*i/20)) for i in range(21)],.024,iron)
    cable('Cable to high station',[(q[0]+offset+11*i/20,q[1]+17*i/20,q[2]+4*i/20-.85*sin(pi*i/20)) for i in range(21)],.024,iron)
# An unloaded red personnel cage under the cable, gives the post a purpose.
cx,cy,cz=-.3,12.5,5.75
cyl('Cable trolley hanger',(cx,cy,cz+1.0),(cx,cy,cz-0.1),.065,iron)
cube('Suspended personnel cage',(cx,cy,cz-.65),(1.2,.92,1.02),red,.05)
cube('Cage roof',(cx,cy,cz-.07),(1.34,1.04,.12),iron,.035)
for dx in [-.34,.34]:
    cube('Cage window',(cx+dx,cy-.47,cz-.48),(.47,.045,.53),glass,.02)
cube('Cage floor',(cx,cy,cz-1.21),(1.23,.95,.1),iron,.035)
# small industrial lamps and repair crates
for x,y in [(-5.25,2.5),(5.36,2.7),(sx-2.6,sy-3.1)]:
    cyl('Lamp post',(x,y,terrain_height(x,y)),(x,y,2.0),.062,iron)
    cube('Warm lamp housing',(x,y,2.09),(.22,.22,.25),iron,.025)
    cube('Amber lamp lens',(x,y-.128,2.09),(.15,.03,.16),lamp,.018)
    li=bpy.data.lights.new('Local warm fixture','POINT');li.energy=26;li.color=(1,.46,.17);li.shadow_soft_size=.4
    o=bpy.data.objects.new('Local warm fixture',li);sc.collection.objects.link(o);o.location=(x,y-.25,2.08)
for x,y in [(4.75,3.0),(5.5,3.2),(-5.2,3.3)]:
    cube('Repair crate',(x,y,.29),(.62,.55,.57),wood,.045)
    for dx in (-.24,.24):cube('Crate steel band',(x+dx,y-.285,.29),(.075,.04,.5),iron,.01)
    cube('Crate lid',(x,y,.59),(.67,.6,.06),wood,.02)
# A low safety fence to border the road on the foreground flanks.
for side in [-1,1]:
    x=side*5.1
    for y in [-4.25,-2.8,-1.3]:
        z=terrain_height(x,y)
        cube('Fence post',(x,y,z+.58),(.12,.12,1.16),wood,.015)
    for z in [.48,.91]:cyl('Guard rope',(x,-4.25,z),(x,-1.3,z),.028,iron,8)

# Import portrait GLBs. Sample actual baked animation poses.
# Eight different peoples of Skeld Watch; the Knytling is naturally small.
entries=[('311', -3.74, 0.65, 26, 'walk-loop', 0.18), ('212', -2.64, -0.49, 18, 'walk-loop', 0.71), ('111', -1.53, -0.01, -8, 'walk-loop', 0.21), ('411', -0.56, 0.32, 13, 'idle-loop', 0.62), ('512', 0.47, 0.64, -13, 'action_512_collar', 0.48), ('711', 1.35, -0.58, -16, 'walk-loop', 0.16), ('611', 2.58, 0.75, -24, 'idle-loop', 0.53), ('V116', 3.90, 0.30, -7, 'idle-loop', 0.33)]
imported=[]
for code,x,y,az,clip,phase in entries:
    path=root/f'{code}.glb'
    before=set(bpy.data.objects);old_actions=set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=str(path))
    new=set(bpy.data.objects)-before
    rigs=[a for a in new if a.type=='ARMATURE']
    assert len(rigs)==1,code
    rig=rigs[0]
    actions=list(set(bpy.data.actions)-old_actions)
    match=[a for a in actions if a.name.startswith(clip)]
    if not match:
        match=[a for a in actions if clip in a.name]
    assert match,(code,[a.name for a in actions])
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    rig.animation_data.action=match[0]
    rig.animation_data.action_slot=match[0].slots[0]
    # individually freeze the actual evaluated pose as a static review object
    sc.frame_set(round(match[0].frame_range[0]+(match[0].frame_range[1]-match[0].frame_range[0])*phase))
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    members=[o for o in new if o.type=='MESH' and o.find_armature()==rig]
    parent=bpy.data.objects.new('Preview '+code,None);sc.collection.objects.link(parent)
    zs=[]
    for o in members:
        ev=o.evaluated_get(deps)
        me=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=deps)
        cp=bpy.data.objects.new(code+' '+o.name,me);sc.collection.objects.link(cp)
        cp.matrix_world=ev.matrix_world.copy();cp.parent=parent
        for v in me.vertices:zs.append((cp.matrix_world@v.co).z)
    parent.location=(x,y,-min(zs)+.012);parent.rotation_euler.z=math.radians(az)
    imported.append({'id':code,'clip':match[0].name,'phase':phase,'x_m':x,'y_m':y,'yaw_deg':az,'source':path.name})
    # Remove original import objects only; the rendered copies retain real deformed geometry.
    for o in new:bpy.data.objects.remove(o,do_unlink=True)
    print('CHAR',code,'at',x,y,'height',max(zs)-min(zs),flush=True)

# Game-scale perspective: see full feet and silhouettes, not a studio turnaround.
world=bpy.data.worlds.new('Cold mountain atmospheric sky');sc.world=world;world.use_nodes=True
nd=world.node_tree.nodes;bg=nd.get('Background');bg.inputs['Color'].default_value=(.36,.51,.73,1);bg.inputs['Strength'].default_value=.32
# gradient environment made using sky/background direction
tex=nd.new('ShaderNodeTexCoord');sep=nd.new('ShaderNodeSeparateXYZ');ramp=nd.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].position=.0;ramp.color_ramp.elements[0].color=(.54,.70,.85,1)
ramp.color_ramp.elements[1].position=.78;ramp.color_ramp.elements[1].color=(.17,.29,.49,1)
world.node_tree.links.new(tex.outputs['Normal'],sep.inputs[0]);world.node_tree.links.new(sep.outputs['Z'],ramp.inputs[0]);world.node_tree.links.new(ramp.outputs[0],bg.inputs['Color'])
def light(name,kind,p,energy,color,target=None,size=1):
    d=bpy.data.lights.new(name,kind);d.energy=energy;d.color=color
    if kind=='AREA':d.shape='DISK';d.size=size
    if kind=='SUN':d.angle=math.radians(9)
    o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.location=p
    if target:o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
    return o
light('Low winter sun','SUN',(-9,-4,5),3.4,(1,.73,.47),(0,0,0))
light('Cool sky fill','AREA',(3,-5,7),480,(.60,.75,1),(0,0,1),10)
light('Warm rim from station','AREA',(6,5,4),1250,(1,.64,.36),(0,0,1),5)
# Slight haze, atmospheric depth via a world-sized, very low density fog box.
fog=mat('Mountain mist',(.7,.82,.95));nodes=fog.node_tree.nodes
nodes.clear(); o=nodes.new('ShaderNodeOutputMaterial');v=nodes.new('ShaderNodeVolumePrincipled');v.inputs['Density'].default_value=.0028;v.inputs['Color'].default_value=(.75,.85,1,1);fog.node_tree.links.new(v.outputs['Volume'],o.inputs['Volume'])
cube('Atmosphere',(0,30,10),(120,125,43),fog)
camdata=bpy.data.cameras.new('Gameplay review camera');cam=bpy.data.objects.new('Gameplay review camera',camdata);sc.collection.objects.link(cam);sc.camera=cam
cam.location=(.0,-10.7,2.02);cam.rotation_euler=(Vector((0,.68,1.43))-cam.location).to_track_quat('-Z','Y').to_euler()
camdata.lens=42;camdata.clip_end=160
# No UI or post-generated edits.
sc.render.filepath=str(out)
bpy.context.view_layer.update()
bpy.ops.render.render(write_still=True)
print('OUTPUT',out,flush=True)
(out.parent/'group-manifest.json').write_text(json.dumps({'scene':'Skeld Watch, mountain cableway checkpoint','characters':imported,'scene_status':'Original temporary 3D review set, not live client','camera':'gameplay-scale perspective'},indent=2))
if not draft:
    bpy.ops.wm.save_as_mainfile(filepath=str(out.parent/'skeld-group-scene.blend'),compress=True)
