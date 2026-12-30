"""Look development for Veyr plate 711. Host code runs in Blender 5.3."""
from pathlib import Path
import numpy as np
import sys, os, math, hashlib
try:
    import bpy,bmesh
    from mathutils import Vector,Matrix
except ModuleNotFoundError:
    pass
unit=1.81/910
rng=np.random.default_rng(90711)
def norm(x):return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-10)
def sat(x):return np.clip(x,0.,1.)
def ramp(x,lo,hi):
    a=sat((x-lo)/(hi-lo))
    return a*a*(3-2*a)
def mix(a,b,t):
    f=np.array(t)[...,None]
    return np.array(a)*(1-f)+np.array(b)*f
def sm(a,b,k):
    return np.minimum(a,b)-.25/k*np.maximum(k-abs(a-b),0)**2
def shape(x,y,z):
    # Source profile from m711. Join the lower cheek, jaw and muzzle before grooming.
    a=abs(x)
    def ell(xx,yy,zz,rx,ry,rz):
        return (np.sqrt(((a-xx)/rx)**2+((y-yy)/ry)**2+((z-zz)/rz)**2)-1)*np.minimum(np.minimum(rx,ry),rz)
    face=ell(0,1.5,820.0,46.6,49.5,48.5)
    face=sm(face,ell(24,-7,807,29,39,23.5),12.)
    face=sm(face,ell(23,-34,798,17,15.2,12.2),9)
    face=sm(face,ell(0,0,771,32,31,43),11)
    # Taper about the bridge and round the whisker pads.
    bridge=ell(0,-50,802+.235*(y+50),22.0+(.23*(y+50)).clip(-12,10),36,17+(.19*(y+50)).clip(-8,8))
    face=sm(face,bridge,9)
    face=sm(face,ell(0,-60,785.2,15,23,8.3),5)
    face=sm(face,ell(9.5+.205*(y+66),-66,793,10.8,21,7.6),4.3)
    socket=np.exp(-((a-20)/13.5)**2-((z-822-.15*(a-19))/8.5)**2)*ramp(y,-20,-35)
    return face+3.1*socket

def hull():
    # Place a vertex in each cell crossed by the smooth implicit surface.
    step=1.
    origin=np.array([-67.34,-100.37,721.61])
    values=np.empty((135,162,165),'f4')
    x,y,z=[a+np.arange(k,dtype='f4')*step for a,k in zip(origin,values.shape)]
    for i in range(0,len(z),10):
        values[:,:,i:i+10]=shape(x[:,None,None],y[None,:,None],z[None,None,i:i+10])
    inside=values<0
    assert all(not np.take(inside,[0,-1],axis=i).any() for i in range(3))
    points=np.zeros((values.size,3),'f4');cnt=np.zeros(values.size,'i4')
    offsets=np.asarray(values.strides)//values.itemsize
    quads=[]
    for i in range(3):
        xyz=np.column_stack(np.where(np.diff(inside,axis=i)))
        a=xyz@offsets;b=a+offsets[i]
        val=values.ravel()[a]; other=values.ravel()[b]
        q=xyz.astype('f4');q[:,i]+=val/(val-other)
        j,k=offsets[(i+1)%3],offsets[(i+2)%3]
        corners=np.stack([a-j-k,a-k,a,a-j],1)
        for group in corners.T:points[group]+=q;cnt[group]+=1
        corners[val>0]=corners[val>0,::-1]
        quads.append(corners)
    used=cnt>0
    p=origin+points[used]*step/cnt[used,None]
    idx=(used.cumsum()-1)[np.concatenate(quads)]
    # Relax vertices to remove grid bias.
    a=idx.ravel();b=np.roll(idx,1,1).ravel()
    for _ in range(3):
        p=p*.43+.57*np.stack([np.bincount(a,v[b])/np.bincount(a) for v in p.T],1)
    n=norm(np.stack([shape(*(p+.35*e).T)-shape(*(p-.35*e).T) for e in np.eye(3)],1))
    return p,n,idx

def groomfield(p,ear=False):
    x,y,z=p.T;a=abs(x);s=np.tanh(.105*x)
    if ear:
        centre=np.interp(z,[834,847,861,875,892,908,910],[35,35,37,42,48,52,52])
        width=np.interp(z,[834,847,861,875,892,908,910],[18,23,21,16,9.5,3,1])
        u=(a-centre)/width
        inner=ramp(y-5*u,0,-8)*ramp(abs(u),.88,.5)*ramp(z,904,880)*ramp(z,844,855)
        color=mix([.35,.067,.017],[.029,.014,.017],ramp(z,843,885))
        color=mix(color,[.9,.55,.31],inner)
        le=2.3+inner*(8+5*ramp(z,886,845))+3*ramp(z,876,840)
        return color,le,np.stack((s*(.25-u*.75),-.34+0*z,1+0*z),1),.23+inner*.20
    # Cheek flame, pale lower jaw, russet mask, smoked tear lines and short guard hair.
    face=ramp(y,7,-24)
    cheek=ramp(z,773,802)*ramp(z,820,804)*ramp(a,14,39)
    neck=ramp(z,795,762)
    muzzle=ramp(y,-48,-75)
    brow=ramp(z,830,855)
    orbit=np.sqrt(((a-19)/14.6)**2+((z-822-.145*(a-19))/9.65)**2)
    socket=ramp(orbit,1.55,.76)*ramp(y,-19,-36)
    blaze=805+3.0*ramp(a,21,44)-6.3*ramp(a,25,11)+1.2*np.sin(.2*a+.19*y)
    ivory=ramp(z,blaze+2.3,blaze-1.6)*ramp(y,18,-8)
    ivory=np.maximum(ivory,ramp(z,787,768)*ramp(y,30,10))
    back=ramp(y,-18,39)
    color=mix([.63,.085,.014],[.37,.038,.009],back*.76 + .2*ramp(z,811,859))
    color=mix(color,[.96,.29,.047],ramp(z,841,809)*.37)
    color=mix(color,[.097,.014,.006],socket)
    color=mix(color,[.89,.8,.69],ivory)
    color=mix(color,[.97,.83,.62],ivory*muzzle)
    direction=np.stack((s*(1.16+.42*cheek-.71*neck),-.76*neck+.85*brow+.66*face+.1, .95*ramp(z,807,843)-.17-1.2*neck-.36*cheek),1)
    direction[:,2]-=back*1.35
    direction[:,1]+=muzzle*.28
    le=4.85+8.8*cheek+6.6*neck+2.9*back+2*brow
    le=(le*(1-.83*socket)*(1-.83*muzzle))
    le*=1-.79*ramp(y,-33,-56)*ramp(z,799,792)*ramp(z,780,786)
    le+=1.2*ramp(z,786,779)*ramp(y,-36,-57)
    le=np.where((y<-53)&(z<794),np.minimum(le,1.48+1.12*ramp(z,785,780)),le)
    lift=.23+.17*cheek+.17*neck+.06*brow
    return color,le,direction,lift

def newmat(name,col,rough=.64):
    m=bpy.data.materials.new(name);m.use_nodes=True
    b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Roughness'].default_value=rough
    b.inputs['Base Color'].default_value=(*col,1.)
    b.inputs['Specular IOR Level'].default_value=.21
    return m,b
def painted(name,mesh,rgb):
    c=mesh.color_attributes.new(name='Base',type='FLOAT_COLOR',domain='POINT')
    c.data.foreach_set('color',np.ascontiguousarray(np.column_stack([rgb,np.ones(len(rgb))]),'f4').ravel())
    m,b=newmat(name,(.4,.1,.016),.8)
    t=m.node_tree;n=t.nodes.new('ShaderNodeVertexColor');n.layer_name='Base'
    t.links.new(n.outputs['Color'],b.inputs['Base Color']);mesh.materials.append(m)
def furmat():
    m=bpy.data.materials.new('Fox | copper undercoat and longer guard hairs');m.use_nodes=True
    t=m.node_tree;t.nodes.clear()
    out=t.nodes.new('ShaderNodeOutputMaterial')
    b=t.nodes.new('ShaderNodeBsdfHairPrincipled');b.parametrization='COLOR'
    b.inputs['Roughness'].default_value=.48;b.inputs['Radial Roughness'].default_value=.58
    b.inputs['IOR'].default_value=1.45;b.inputs['Random Roughness'].default_value=.14
    tint=t.nodes.new('ShaderNodeAttribute');tint.attribute_name='Fibre'
    tint.location=(-500,0);b.location=(-220,0)
    t.links.new(tint.outputs['Color'],b.inputs['Color']);t.links.new(b.outputs[0],out.inputs[0])
    return m
def curves(name,pts,rad,rgb,material,M):
    count,size=pts.shape[:2]
    data=bpy.data.hair_curves.new(name)
    data.add_curves([size]*count)
    data.attributes.new('radius','FLOAT','POINT')
    data.attributes.new('Fibre','FLOAT_COLOR','CURVE')
    def put(key,col,arr):
        data.attributes[key].data.foreach_set(col,np.ascontiguousarray(arr,dtype='f4').ravel())
    put('position','vector',pts*unit)
    put('radius','value',rad*unit)
    put('Fibre','color',np.column_stack([rgb,np.ones(count)]))
    data.materials.append(material)
    ob=bpy.data.objects.new(name,data);bpy.context.scene.collection.objects.link(ob)
    ob.matrix_world=M
    print(name,len(data.curves),len(data.points),flush=True)
    return ob
def coat(name,p,n,tr,material,M,count,ear=False):
    a,b,c=p[tr.T]
    areas=np.linalg.norm(np.cross(b-a,c-a),axis=1)
    weight=areas*np.where(a[:,1]>18,.39,1)
    sel=tr[rng.choice(len(tr),count,p=weight/weight.sum())]
    bc=rng.dirichlet([1.,1.,1.],count)
    roots=(p[sel]*bc[:,:,None]).sum(1)
    normals=norm((n[sel]*bc[:,:,None]).sum(1))
    color,le,direction,lift=groomfield(roots,ear)
    x,y,z=roots.T
    noise=.12*np.sin(.45*x+.25*z+.12*y)+.06*np.cos(z*.99-.3*x)
    direction[:,2]+=noise
    direction+=rng.normal(0,.12,direction.shape)
    side=norm(np.cross(normals,direction))
    along=norm(np.cross(side,normals))
    guard=rng.random(count)<.08
    le=le*rng.uniform(.72,1.24,count)*np.where(guard,1.37,1.)
    lift=lift*rng.uniform(.69,1.55,count)
    lift+=guard*.16
    curl=rng.normal(.0,.072,count)
    widths=rng.uniform(.038,.065,count)*np.where(guard,.86,1.)*np.clip(le/2.,.61,1)
    t=np.array([0.,.26,.55,.81,1.])[None,:,None]
    pos=roots[:,None,:]+le[:,None,None]*(t*along[:,None,:]+(t*(1.6-.61*t)*lift[:,None,None]-.013)*normals[:,None,:]+(t*t*curl[:,None,None])*side[:,None,:])
    color=np.clip(color*np.array([.83,.56,.47])*rng.lognormal(0,.26,count)[:,None]*np.where(guard,.87,1.)[:,None],.003,.98)
    return curves(name,pos,widths[:,None]*[1.,.94,.76,.44,.045],color,material,M)
def trim(ob,ranges):
    bm=bmesh.new();bm.from_mesh(ob.data);bm.faces.ensure_lookup_table()
    remove=[f for f in bm.faces if not any(a<=f.index<b for a,b in ranges)]
    bmesh.ops.delete(bm,geom=remove,context='FACES');bm.to_mesh(ob.data);bm.free()
    ob.data.update()

def scene(s,rig,cam,target,out,src):
    if hashlib.sha256(Path(src).read_bytes()).hexdigest()!='778a5ba7e6ff6912a7c925ba6e365efda6fe68e5b4bb26395d9125a4b566ba7f':
        raise ValueError('Please use the original 711 portrait export')
    def setting(key,default):return int(os.environ.get(key,default))
    obj=s.objects
    M=rig.matrix_world@rig.pose.bones['head'].matrix@rig.data.bones['head'].matrix_local.inverted()
    face=obj['Mask and ruff'];ear=obj['Tufted ears'];scarf=obj['Throat wrap']
    assert [len(o.data.polygons) for o in (face,ear,scarf)]==[15108,2304,1196]
    trim(obj['Portrait fibres'],[(52464,65464)])
    trim(scarf,[(0,380)])
    trim(ear,[(0,276),(1184,1460)])
    for ob in (face,obj['Gaze']):
        ob.hide_render=True;ob.hide_set(True)
    imported=set(s.objects)
    expression(s,M)
    folds(s,rig,scarf)
    p,n,q=hull()
    me=bpy.data.meshes.new('711 | continuous scalp')
    me.from_pydata((p*unit).tolist(),[],q.tolist());me.update();me.shade_smooth()
    ob=bpy.data.objects.new('711 | continuous scalp',me);s.collection.objects.link(ob)
    ob.matrix_world=M
    painted('Soft russet',me,groomfield(p)[0]*.78)
    mat=furmat()
    count=setting('HAIRS',155000)
    coat('711 | brushed coat',p,n,np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]),mat,M,count)
    # Match the animated external ear shell.
    deps=bpy.context.evaluated_depsgraph_get();bpy.context.view_layer.update()
    ev=ear.evaluated_get(deps)
    vs=np.array([v.co[:] for v in ear.data.vertices])/unit
    ep=np.array([(M.inverted()@ev.matrix_world@v.co)[:]for v in ev.data.vertices])/unit
    ep[vs[:,2]>833,1]-=1.2
    tr=np.array([f.vertices[:] for f in ear.data.polygons])
    tr=tr[np.min(vs[tr,2],axis=1)>833]
    a,b,c=ep[tr.T];N=np.cross(b-a,c-a)
    nn=np.zeros_like(ep)
    for ind in tr.T:np.add.at(nn,ind,N)
    nn=norm(nn)
    ear.data.materials.clear()
    ec=groomfield(ep,True)[0]*.86
    ec[vs[:,2]<820]=[.009,.004,.004]
    painted('Russet ear',ear.data,ec)
    ear.data.shade_smooth()
    coat('711 | ear lining',ep,nn,tr,mat,M,int(count*.19),True)
    # Keep the new head in the designed pose when attaching it to the existing skeleton.
    bpy.context.view_layer.update()
    for item in set(s.objects)-imported:
        w=item.matrix_world.copy()
        item.parent=rig
        item.parent_type='BONE'
        item.parent_bone='chest' if item.name.startswith(('Scarf','Wind scarf','Woven selv','Cross stitch')) else 'head'
        item.matrix_world=w
    bpy.context.view_layer.update()
    if setting('TIGHT',0):
        cam.data.lens=107
        tgt=target+Vector((0,-.038,.106))
        cam.rotation_euler=(tgt-cam.location).to_track_quat('-Z','Y').to_euler()
    s.render.resolution_x=s.render.resolution_y=setting('SIZE',720)
    s.cycles.samples=setting('SPP',7)
    s.cycles.max_bounces=6;s.cycles.glossy_bounces=4
    s.cycles_curves.shape='RIBBONS';s.cycles_curves.subdivisions=1
    if setting('SAVE',0):
        s.frame_start=s.frame_end=s.frame_current
        s.render.filepath='//Veyr-711-Studio.png'
        bpy.context.view_layer.update()
        for screen in bpy.data.screens:
            for area in screen.areas:
                if area.type=='VIEW_3D':
                    area.spaces.active.region_3d.view_perspective='CAMERA'
                    area.spaces.active.overlay.show_overlays=False
                    area.spaces.active.shading.color_type='VERTEX'

        bpy.ops.file.pack_all()
        bpy.ops.wm.save_as_mainfile(filepath=str(out/'Veyr-711-Studio.blend'),compress=True)
        s.render.filepath=str(out/'711.png')

def foreground(x,z):
    # Find the front-most crossing, including the projecting snout.
    x,z=np.broadcast_arrays(x,z)
    a=np.full_like(x,-101.,dtype=float)
    b=a.copy()
    for _ in range(26):
        b=np.where(shape(x,b,z)>0,b+4,b)
    a=b-4.
    for _ in range(12):
        c=(a+b)*.5
        a,b=np.where(shape(x,c,z)>0,c,a),np.where(shape(x,c,z)>0,b,c)
    return b
def object_grid(name,coords,pose,rgb=None,mat=None,flip=False):
    m,n=coords.shape[:2]
    q=np.arange(m*n).reshape(m,n)[:-1,:-1].ravel()
    faces=np.stack([q,q+1,q+1+n,q+n],1)
    if flip:faces=faces[:,::-1]
    me=bpy.data.meshes.new(name)
    me.from_pydata((coords.reshape(-1,3)*unit).tolist(),[],faces.tolist())
    me.update();me.shade_smooth()
    ob=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(ob)
    ob.matrix_world=pose
    if mat:me.materials.append(mat)
    if rgb is not None:painted(name+' | dye',me,rgb.reshape(-1,3))
    return ob
def thread(name,points,width,mat,pose):
    cu=bpy.data.curves.new(name,'CURVE')
    cu.dimensions='3D';cu.resolution_u=3;cu.bevel_depth=unit;cu.bevel_resolution=3
    cu.use_fill_caps=True
    line=cu.splines.new('POLY');line.points.add(len(points)-1)
    for pt,p,r in zip(line.points,points,np.broadcast_to(width,len(points))):
        pt.co=(*tuple(np.array(p)*unit),1.);pt.radius=float(max(.002,r))
    ob=bpy.data.objects.new(name,cu);bpy.context.scene.collection.objects.link(ob)
    ob.matrix_world=pose;cu.materials.append(mat);return ob
def ball(name,location,sizes,material,pose):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=28,ring_count=14,radius=1.)
    ob=bpy.context.object;ob.name=name;ob.data.shade_smooth()
    ob.matrix_world=pose@Matrix.Translation(Vector(location)*unit)@Matrix.Diagonal(Vector((*[v*unit for v in sizes],1.)))
    ob.data.materials.append(material)
    return ob
def expression(s,M):
    line,_=newmat('Clove | lids',(.017,.005,.006),.44)
    brow,_=newmat('Sable brows',(.093,.016,.005),.76)
    lip,_=newmat('Inner lip',(.026,.006,.007),.69)
    lower,_=newmat('Lower lid',(.26,.061,.019),.61)
    root,_=newmat('Whisker root',(.145,.044,.013),.7)
    white,b=newmat('Catchlight',(.97,.896,.81),.14)
    b.inputs['Emission Color'].default_value=(1,.94,.87,1)
    b.inputs['Emission Strength'].default_value=1.6
    whisk,_=newmat('Whisker',(.63,.39,.2),.65)
    for side in (-1,1):
        def eye(t,v):
            x=side*(20.5+14*t)
            r=np.sqrt(sat(1-t*t))
            z=822.0+1.43*t+.24*side+(5.95*v-.93-.47*t*t)*r+.63*side*r*(v+1)*.5
            y=foreground(x,z)-1.12-(1.-t*t)*(1.-v*v)*4.35
            return np.stack((x,y,z),-1)
        t,v=np.meshgrid(np.linspace(-1,1,159),np.linspace(-1,1,89))
        P=eye(t,v);x,y,z=np.moveaxis(P,-1,0)
        u=(x-side*19.4-2.8)/6.85;w=(z-821.96-side*.24)/7.06
        radius=np.hypot(u,w)
        angle=np.arctan2(w,u)
        golden=sat(.56-.46*w+.070*np.sin(29*angle+radius*7)+.043*np.cos(71*angle-3*radius)+.074*np.sin(128*angle))
        iris=mix([.11,.029,.005],[.94,.45,.047],golden)
        iris=mix(iris,[.024,.007,.004],ramp(radius,.83,.94))
        iris=mix([.004,.003,.006],iris,ramp(np.hypot(u*1.08,w),.67,.72))
        sclera=mix([.82,.74,.61],[.36,.18,.095],.55*abs(t)**3+.25*ramp(v,.0,1.))
        rgb=mix(iris,sclera,ramp(radius,.987,1.019))
        rgb*=1-.71*ramp(v,.16,1)[...,None]
        ob=object_grid('Honey amber | iris and sclera',P,M,rgb=rgb,flip=side<0)
        bs=ob.data.materials[0].node_tree.nodes.get('Principled BSDF')
        bs.inputs['Specular IOR Level'].default_value=.065;bs.inputs['Roughness'].default_value=.15
        bs.inputs['Coat Weight'].default_value=.05;bs.inputs['Coat Roughness'].default_value=.11
        for delta,h,r in [(-2.17,1.65,.99),(1.72,-2.16,.41)]:
            k=(side*(side*19.4+2.8+delta)-20.5)/14
            f=((h-.04-1.43*k)/np.sqrt(1-k*k)+.93+.47*k*k-.315*side)/(5.95+.315*side)
            l=eye(np.array(k),np.array(f))
            ball('Amber | reflection',l+[0,-.18,0],(r,.53*r,r),white,M)
        k=np.linspace(-1,1,110)
        for top in [-1,1]:
            pts=eye(k,top)
            rad=.23+(.96 if top==1 else .17)*np.sqrt(sat(1-k*k))
            trans=pts.copy()
            trans[:,2]+=top*rad*1.48
            trans[:,1]+=.55
            thread('Upper fold' if top==1 else 'Lower fold',trans,rad*1.44,lower,M)
            pts[:,1]-=.43
            thread('Lid | ink',pts,rad,line if top==1 else lip,M)
        t=np.linspace(0,1,60);x=side*(8.4+24.5*t)
        z=833.6+3.4*side*(1-t)+3.6*np.sin(3.43*t)-2*t
        y=foreground(x,z)-1.8
        pts=np.stack([x,y,z],1)
        thick=1.44*np.sin(np.pi*t)**.52*(1.34-.72*t)
        thread('Eyebrow',pts,thick,brow,M)
        for j in range(26):
            f=rng.uniform(-1,1)
            pp=pts.copy();pp[:,2]+=thick*f*1.44+.14*np.sin(t*5+j*.35)
            pp[:,1]-=thick*(1-f*f)**.5
            thread('Eyebrow | feather',pp,thick*.084,brow,M)
        # One unbroken surface-following smile with a lifted far corner.
        t=np.linspace(0,1,146)
        x=side*27*t
        z=789.3-3.0*np.sin(np.pi*t*.95)+(6.6+side*1.75)*t**3
        y=foreground(x,z)-.9
        thread('Smile',np.stack([x,y,z],1),(.39+.22*np.sin(t*np.pi))*(1-ramp(t,.78,1)),lip,M)
        for j in range(6):
            x=side*(9+(j%3)*3.9+1.35*(j//3))
            z=794.5-2.8*(j//3)+.29*(j%3)
            y=float(foreground(x,z))-.62
            ball('Follicle',(x,y,z),(.39,.5,.42),root,M)
            u=np.linspace(0.,1.,40)
            end=(26+2*j) if j>=2 else 17+4*j
            if j in (0,2,4,5):
                pp=np.stack([x+side*u*end,y+u*(-7+j)-np.sin(u*math.pi)*2.5,z+u*(8-j*2.7)+np.sin(u*math.pi)*2.5],1)
                thread('Vibrissa',pp,.12*(1-u)**.69,whisk,M)
    z=np.linspace(796,789.3,25);x=np.zeros_like(z)
    thread('Philtrum',np.stack([x,foreground(x,z)-.78,z],1),.40,lip,M)
    # Rounded nose with paired inset nostrils and a micro-grain surface.
    nose,bs=newmat('Graphite | leather nose',(.024,.012,.014),.47)
    bs.inputs['Specular IOR Level'].default_value=.43
    nt=nose.node_tree;noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=31
    noise.inputs['Detail'].default_value=2.3
    bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.37;bump.inputs['Distance'].default_value=.00036
    nt.links.new(noise.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs[0],bs.inputs['Normal'])
    a,h=np.meshgrid(np.linspace(0,np.pi*2,111),np.linspace(-np.pi/2,np.pi/2,73))
    x=9.35*np.sin(a)*np.cos(h)*(1+.39*np.sin(h))
    z=798.9+6.6*np.sin(h)
    recess=np.exp(-((abs(x)-5.2)/2.3)**2-((z-798.5-.48*(abs(x)-5))/1.18)**2)*sat(np.cos(a)*1.5)
    y=-87-6.55*np.cos(a)*np.cos(h)+2.5*recess
    object_grid('Nose | winter graphite',np.stack((x,y,z),2),M,mat=nose)
    for side in [-1,1]:
        t=np.linspace(-1,1,45);x=side*(5.2+2*t);z=798.5+.84*t+.41*(1-t*t)
        y=-90.9+1.0*t
        thread('Nostril',np.stack((x,y,z),1),.9*np.sqrt(sat(1-t*t)),line,M)

def folds(s,rig,scarf):
    # A continuous loop of flannel with diagonal gathers, with selvedge knitted into the surface.
    scarf.hide_render=True;scarf.hide_set(True)
    M=rig.matrix_world@rig.pose.bones['chest'].matrix@rig.data.bones['chest'].matrix_local.inverted()
    a,t=np.meshgrid(np.linspace(-math.pi,math.pi,224),np.linspace(0,1,206))
    z=673+111*t+12*np.sin(a+.3)*np.sin(t*math.pi)+t*5*np.sin(a-.3)
    k=3.1*t+.11*np.sin(a*3+2*t)+.18*np.sin(a*1.6-.7)*np.sin(math.pi*t)
    ribs=.54*np.sin(2*math.pi*k)+.33*np.sin(4*math.pi*k+.38)+.117*np.sin(6*math.pi*k+.5)
    bias=np.sin(math.pi*t)
    fold=2.1*np.sin(4*a+5*t)+.27*np.sin(14*a-t*15)
    width=38+4*bias+fold-(7*ramp(t,.7,1))
    depth=45+8*bias+fold+6*ribs*bias-11*ramp(t,.57,1)
    x=width*np.sin(a)
    y=-4.-depth*np.cos(a)
    mat,b=newmat('Loom | slate merino',(.037,.035,.05),.86)
    b.inputs['Sheen Weight'].default_value=.31
    tree=mat.node_tree
    tex=tree.nodes.new('ShaderNodeTexCoord');noise=tree.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value=173;noise.inputs['Detail'].default_value=3.0
    bump=tree.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.62;bump.inputs['Distance'].default_value=.001
    tree.links.new(tex.outputs['Generated'],noise.inputs['Vector']);tree.links.new(noise.outputs['Fac'],bump.inputs['Height']);tree.links.new(bump.outputs[0],b.inputs['Normal'])
    coords=np.stack([x,y,z],2)
    object_grid('Wind scarf | double tuck',coords,M,mat=mat)
    border,_=newmat('Braid | faded heather',(.134,.086,.055),.8)
    for row in (125,130):
        thread('Woven selvedge',coords[row]+np.array([0,-.16,0]),.21 if row==130 else .13,border,M)
    for col in range(66,160,2):
        thread('Cross stitch',coords[[126,128,129],[col,col+1,col+2]]+[0,-.18,0],.115,border,M)
