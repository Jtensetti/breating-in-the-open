"""Wind cut. Veyr 711 cel material study using the existing portrait mesh and idle clip.
Run Blender 5.3 with -P cel.py -- /path/to/711.glb /out/image.png [1200] [--save]
"""
from pathlib import Path
import bpy,sys,hashlib,numpy as np
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:]
path=Path(args[0]).resolve();out=Path(args[1]).resolve();res=int(args[2]) if len(args)>2 else 1200
if hashlib.sha256(path.read_bytes()).hexdigest()!='778a5ba7e6ff6912a7c925ba6e365efda6fe68e5b4bb26395d9125a4b566ba7f':
    raise ValueError('This 711 study requires the exact original portrait GLB.')
out.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='CYCLES';s.cycles.samples=8 if res<900 else 24;s.cycles.use_denoising=False
s.cycles.max_bounces=0;s.cycles.use_adaptive_sampling=False
s.render.resolution_x=res;s.render.resolution_y=res;s.render.resolution_percentage=100
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.render.film_transparent=False
bpy.ops.import_scene.gltf(filepath=str(path))
rig=next(o for o in s.objects if o.type=='ARMATURE')
for t in rig.animation_data.nla_tracks:t.mute=True
idle=next(a for a in bpy.data.actions if "idle" in a.name.lower())
rig.animation_data.action=idle
rig.animation_data.action_slot=idle.slots[0]
s.frame_set(int(idle.frame_range[0]+.33*(idle.frame_range[1]-idle.frame_range[0])))
bpy.context.view_layer.update()
objs=[o for o in s.objects if o.type=='MESH' and o.find_armature()==rig]
h=max((o.matrix_world@v.co).z for o in objs for v in o.data.vertices)
deps=bpy.context.evaluated_depsgraph_get()
ev=bpy.data.objects['Gaze'].evaluated_get(deps)
center=ev.matrix_world@(sum([Vector(pt) for pt in ev.bound_box],Vector())/8)
target=Vector((center.x,center.y+.045,center.z-h*.069))
cam=bpy.data.objects.new('Portrait',bpy.data.cameras.new('Portrait'));s.collection.objects.link(cam);s.camera=cam
cam.location=target+Vector((.37,-1.38,.115))*h/1.82
cam.data.lens=72;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
print('View',h,cam.location,target,flush=True)
def rgb(code):
    x=np.array([int(code[i:i+2],16)/255 for i in [0,2,4]])
    return tuple(np.where(x<.04045,x/12.92,((x+.055)/1.055)**2.4))
def rgba(code):return (*rgb(code),1.)
def graph(mat):
    mat.use_nodes=True
    tree=mat.node_tree;tree.nodes.clear()
    def node(t,name,x,y,**settings):
        n=tree.nodes.new('ShaderNode'+t);n.location=(x,y);n.label=name
        for k,v in settings.items():setattr(n,k,v)
        return n
    def connect(start,end):tree.links.new(start,end)
    return node,connect

# Three swatches per material and a sliver of reflected light on back-facing edges.
def paint(name,low,mid,high,edge,lo=.215,hi=.83):
    mat=bpy.data.materials.new(name)
    node,link=graph(mat)
    geom=node('NewGeometry','Surface',0,120)
    light=node('VectorMath','North window',220,60,operation='DOT_PRODUCT')
    light.inputs[1].default_value=Vector((-.5,-.74,.56)).normalized()
    link(geom.outputs['Normal'],light.inputs[0])
    val=node('ValToRGB','Light planes',420,120)
    link(light.outputs['Value'],val.inputs[0])
    r=val.color_ramp;r.interpolation='CONSTANT'
    r.elements[0].position=0;r.elements[0].color=(*low,1.)
    r.elements[1].position=hi;r.elements[1].color=(*high,1.)
    r.elements.new(lo).color=(*mid,1.)
    base=node('VertexColor','Hand palette',440,340,layer_name='Gouache')
    mix=node('MixRGB','Dye and shade',750,180,blend_type='MULTIPLY')
    mix.inputs[0].default_value=1
    if name=='Winter fur':
        loc=node('VertexColor','Mask ridge',-430,700,layer_name='Mask')
        separate=node('SeparateXYZ','Patch and line',-180,700)
        link(loc.outputs['Color'],separate.inputs[0])
        mark=node('ValToRGB','Ivory and rust',60,700);link(separate.outputs[0],mark.inputs[0])
        mark.color_ramp.interpolation='CONSTANT'
        mark.color_ramp.elements[0].color=rgba('FFF0C8')
        mark.color_ramp.elements[1].position=.5
        mark.color_ramp.elements[1].color=rgba('DA5927')
        use=node('MixRGB','Map',550,710)
        link(separate.outputs[1],use.inputs[0])
        link(base.outputs['Color'],use.inputs[1])
        link(mark.outputs[0],use.inputs[2])
        link(use.outputs[0],mix.inputs[1])
    else:
        link(base.outputs['Color'],mix.inputs[1])
    link(val.outputs[0],mix.inputs[2])
    edgekey=node('VectorMath','Snow bounce',210,-180,operation='DOT_PRODUCT')
    edgekey.inputs[1].default_value=Vector((.88,.5,.5)).normalized()
    link(geom.outputs['Normal'],edgekey.inputs[0])
    edgecut=node('Math','Light edge',470,-200,operation='GREATER_THAN')
    link(edgekey.outputs['Value'],edgecut.inputs[0]);edgecut.inputs[1].default_value=.796
    m=node('MixRGB','Rim',980,100,blend_type='ADD')
    link(edgecut.outputs[0],m.inputs[0]);link(mix.outputs[0],m.inputs[1]);m.inputs[2].default_value=(*edge,1.)
    em=node('Emission','Unlit ink',1210,130);link(m.outputs[0],em.inputs[0])
    end=node('OutputMaterial','',1440,100);link(em.outputs[0],end.inputs[0])
    return mat
coat=paint('Vermilion coat',(.39,.35,.72),(.85,.76,.95),(1.33,1.23,1.13),(.35,.16,.09),.32,.8)
gold=paint('Stitch and brass',(.43,.39,.45),(1.13,.97,.76),(1.7,1.78,1.67),(.46,.29,.15),.12,.73)
fox=paint('Winter fur',(.58,.46,.59),(.98,.94,.92),(1.28,1.38,1.19),(.59,.31,.16),.24,.84)
eyes=paint('Gaze',(.77,.74,.92),(1,1,1),(1.07,1.08,1.12),(.04,.04,.05),.06,.80)
scarf=paint('Wind wrap',(.39,.46,.64),(.74,.82,1.14),(.95,1.04,1.3),(.11,.095,.13),.18,.74)
def get(group,key,n,dtype=np.float32):
    v=np.empty(len(group)*n,dtype=dtype);group.foreach_get(key,v);return v.reshape((-1,n))
def normalize(v):return v/np.maximum(np.linalg.norm(v,axis=1,keepdims=True),.00001)
def apply(o):
    mesh=o.data
    coord=get(mesh.vertices,'co',3)/(.001989010989)
    idx=get(mesh.loops,'vertex_index',1,np.int32).ravel()
    tri=np.arange(len(idx))//3
    c=get(mesh.color_attributes['Color'].data,'color',4)[:,:3].copy()
    norm=get(mesh.corner_normals,'vector',3)
    x,y,z=coord[idx].T
    r,g,b=c.T.copy()
    face=o.name=='Mask and ruff'
    ear=o.name=='Tufted ears'
    if face or ear:
        col=(g/r.clip(.001))>.4
        low=r<.052
        c[:]=rgb('DA5927')
        c[col]=rgb('FFEDC3')
        c[low]=rgb('31172A')
        if face:
            assert len(mesh.polygons)==15108
            c[tri<276]=rgb('E7BB94')
            leaves=(tri>=992)&(tri<12248)
            # Flatten shading across the individual fan leaves and keep a clean graphic ruff.
            clump=(tri-992)//56
            crown=leaves&(clump<115)
            chin=leaves&(clump>=115)&(clump<153)&((clump-115)%2==1)
            fore=leaves&(clump>=115)&(clump<153)&~chin
            cheeks=leaves&(clump>=153)
            c[crown]=rgb('DA5927')
            c[cheeks&((clump-153)%24//4<2)]=rgb('DA5927')
            c[cheeks&((clump-153)%24//4>=2)]=rgb('FFF1C9')
            c[fore]=rgb('DA5927')
            c[fore&np.isin(clump,[123])]=rgb('ED6F2B')
            c[crown&(clump//23>=3)]=rgb('FFEDC3')
            c[chin]=rgb('FFF1C9')
            c[(tri>=276)&(tri<992)&(z<801)]=rgb('FFF1C9')
            shade=normalize((coord[idx]-[0,3,818])/[46,43,59])
            upper=(tri>=276)&(tri<12248)
            norm[upper]=shade[upper]
            norm[chin]=normalize(np.stack((x/65,y*0.-1.,(z-779)/68),1))[chin]
            norm[cheeks]=normalize(np.stack((x/69,y*0.-.86,(z-809)/39),1))[cheeks]
            c[(tri>=12248)&(tri<12628)&~col]=rgb('E66530')
            c[(tri>=12628)&(tri<12916)]=rgb('F4CAA4')
            c[(tri>=13336)&(tri<13514)|(tri>=14300)&(tri<14478)]=rgb('371930')
            dark=(tri>=14844)&(tri<15020)
            c[dark]=rgb('302035')
            c[dark&(z>800)&(x<0)]=rgb('54405C')
            c[tri>=15044]=rgb('201529')
            # Simplify the lower ruff silhouette, minimize exposed cast shadow seams.
            earline=np.zeros(len(coord),bool)
            earline[idx[crown&(clump//23>=3)]]=True
            coord[earline,:2]*=[.79,.9]
            coord[earline,2]=790+(coord[earline,2]-790)*.48
            # Group the outline into graphic wedges: a swept brow, two cheek fans
            # and a zigzag along the bib. Leave skin indices and weights intact.
            def patch(mask):
                v=np.zeros(len(coord),bool);v[idx[mask]]=True
                return v
            for i,dx,dz in [(121,10,5),(123,12,10),(125,14,13),(127,16,8),(129,12,5)]:
                a=patch(fore&(clump==i))
                u=np.clip((coord[a,2]-843)/25.,0.,1.)**2
                coord[a,0]+=dx*u;coord[a,2]+=dz*u
            for j in range(6):
                a=patch(cheeks&(((clump-153)%24)//4==j))
                u=np.clip((np.abs(coord[a,0])-30)/36,0.,1.)**2
                coord[a,0]+=np.sign(coord[a,0])*u*[3,-2,3,-4,-1,-5][j]
                coord[a,2]+=u*[5,1,1,-1,-3,-5][j]
            for j in range(19):
                a=patch(chin&(clump==116+2*j))
                u=np.clip((777-coord[a,2])/30.,0.,1.)
                coord[a,2]+=u*([2,5,-2,7,3,4][j%6])
                coord[a,0]+=u*(1+3*np.cos(.91*j))
            # The muzzle's graphic centre follows the nose line.
            mask=patch((tri>=14844)&(tri<15020))
            coord[mask,0]*=1.05
            mesh.vertices.foreach_set('co',np.ascontiguousarray(coord*(.001989010989),dtype='f4').ravel())
            c[(tri>=13140)&(tri<13336)|(tri>=14104)&(tri<14300)]=rgb('FFF0C6')
            c[(tri>=13514)&(tri<13880)|(tri>=14478)&(tri<14844)]=rgb('87493C')
            
        if ear:
            c[(tri%1184<728)&(g/r.clip(.001)<.29)&~low]=rgb('BF5242')
            c[low]=rgb('391B2B')
            t=(tri>=372)&(tri<728)|(tri>=1556)&(tri<1912)
            norm[t]=normalize(np.stack((x/67,y*0.-.9,(z-864)/130),1))[t]
            c[t]=rgb('401D31')
            t=(tri>=728)&(tri<1120)|(tri>=1912)
            norm[t]=normalize(np.stack((x/98,y*0.-.94,(z-857)/82),1))[t]
            c[t]=rgb('FFDE99')
            c[t&((tri%1184-728)//56%3==0)]=rgb('FFD28E')
            c[(tri>=276)&(tri<372)|(tri>=1460)&(tri<1556)]=rgb('C95C45')
        field=np.zeros((len(idx),4),dtype='f4');field[:,3]=1
        if face:
            x,y,z=coord[idx].T
            ridge=791.0+13.3*np.clip((np.abs(x)-1)/23,0,1)+.09*(np.abs(x)-24)
            ridge=np.where(np.abs(x)<4,790.8,ridge)
            ridge+=np.where(y<-45,np.clip((-y-45)/35,0,1)*2.5,0)
            field[:,0]=np.clip(.5+(z-ridge)/55,0,1)
            field[:,1]=(tri>=276)&(tri<12628)
            field[(tri>=12628)&(tri<13336)|(tri>=13880)&(tri<14300),1]=1.
        attr=mesh.color_attributes.new(name='Mask',type='FLOAT_COLOR',domain='CORNER')
        attr.data.foreach_set('color',field.ravel())
        mesh.normals_split_custom_set(norm)
        mats=[fox]
    elif o.name=='Gaze':
        # Treat the socket, eyelid, sclera, iris and two glints separately.
        f=tri%1894
        c[:]=rgb('28142B')
        c[f<256]=rgb('9C3326')
        c[(f>=512)&(f<768)]=rgb('FFE5B5')
        iris=(f>=768)&(f<1024)
        t=np.clip((825.-z)/7.6,0.,1.)
        color=(1.-t[:,None])*rgb('612135')+t[:,None]*rgb('FFAF26')
        c[iris]=color[iris]
        c[(f>=1280)&(f<1380)]=rgb('FFFFFA')
        c[(f>=1380)&(f<1444)]=rgb('FFE786')
        c[(f>=1622)&(f<1758)]=rgb('571E21')
        c[f>=1758]=rgb('742326')
        # Open the socket along its existing oblique local axis.
        sign=np.sign(coord[:,0])
        base=np.stack([19*sign,-45+sign*0.,822+sign*0.],1)
        u=coord-base
        u[:,:2]*=[1.17,1.08]
        u[:,2]*=1.22
        u[:,1]-=.86
        lift=np.zeros(len(coord),bool);lift[idx[(f>=1622)&(f<1758)]]=True
        u[lift,2]+=1.7+.23*(-np.abs(coord[lift,0])+19)
        u[lift&(sign<0),2]+=.75-.32*(-np.abs(coord[lift&(sign<0),0])+19)
        u[lift,1]-=.3
        mesh.vertices.foreach_set('co',np.ascontiguousarray((base+u)*(.001989010989),dtype='f4').ravel())
        mats=[eyes]
    elif o.name=='Throat wrap':
        c[:]=rgb('352A3E');c[r>.078]=rgb('503849')
        mats=[scarf]
    else:
        mats=[gold if 'metal' in m.name else coat for m in mesh.materials]
        c=c*[1.26,1.17,1.08]+[.008,.003,.01]
        c[(g<r*.186)&(r>.12)]=rgb('B93226')
        c[(g<r*.186)&(r<=.12)]=rgb('812938')
        c[(g>r*.46)&(r>.43)]=rgb('FFDB9A')
    paint=mesh.color_attributes.new(name='Gouache',type='FLOAT_COLOR',domain='CORNER')
    rgba=np.ones((len(c),4),'f4');rgba[:,:3]=np.clip(c,0.,1.)
    paint.data.foreach_set('color',rgba.ravel())
    for i,m in enumerate(mats):mesh.materials[i]=m
    mesh.update()
for o in objs:
    if o.name=='Portrait fibres':o.hide_render=True;o.hide_set(True)
    else:apply(o)
# Two-colour studio paper.
world=bpy.data.worlds.new('Slate paper');s.world=world
node,link=graph(world)
geo=node('TexCoord','',0,0)
sep=node('SeparateXYZ','',200,0);link(geo.outputs['Normal'],sep.inputs[0])
r=node('MapRange','Sky',400,0);link(sep.outputs['Z'],r.inputs[0]);r.inputs[1].default_value=-.165;r.inputs[2].default_value=.325
m=node('MixRGB','',620,0);link(r.outputs[0],m.inputs[0]);m.inputs[1].default_value=rgba('273A53');m.inputs[2].default_value=rgba('A5CED0')
bg=node('Background','',820,0);link(m.outputs[0],bg.inputs[0]);link(bg.outputs[0],node('OutputWorld','',1020,0).inputs[0])
s.render.filepath=str(out);s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
if '--save' in args:
    s['study']='Wind cut · 711, flat material exploration. The 3D base retains its source pose and rig.'
    s['source_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_perspective='CAMERA'
            area.spaces.active.overlay.show_overlays=False
            area.spaces.active.shading.type='SOLID'
            area.spaces.active.shading.color_type='VERTEX'
    for o in objs:
        if 'Gouache' in o.data.color_attributes:
            o.data.color_attributes.active_color=o.data.color_attributes['Gouache']
    for i in range(3):bpy.data.orphans_purge(do_recursive=True)
    s.render.filepath='//Veyr-711-Cel.png'
    bpy.ops.wm.save_as_mainfile(filepath=str(out.with_suffix('.blend')),compress=True)
    s.render.filepath=str(out)
bpy.ops.render.render(write_still=True)
