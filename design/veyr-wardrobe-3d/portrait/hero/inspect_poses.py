"""Orthographic inspection of the exported wardrobe in idle. Mesa GLES 3 on Linux.
Rasterizes actual skinned meshes directly into the inspection views. Diffuse and
specular studio lights with dye, roughness, metal and base colour texture where
available. No screen effects, normal maps, secondary motion or game lighting.
"""
import ctypes as C
from pathlib import Path
import numpy as np
from PIL import Image
import io, argparse, json, math
from build import arr,glb_read
from test_egl import gl,egl,attrs,check,compile_glsl,setu,bind,I,U,F,P,S
W,H=416,576

def setup():
    d=egl('GetPlatformDisplay',P,U,P,P)(0x31DD,None,None)
    check(d and egl('Initialize',U,P,P,P)(d,None,None),'EGL')
    c=P();n=I()
    desc=attrs(0x3033,1,0x3040,0x40,0x3024,8,0x3023,8,0x3022,8,0x3021,8,0x3025,24,0x3031,0)
    check(egl('ChooseConfig',U,P,P,P,I,P)(d,desc,C.byref(c),1,C.byref(n)),'Bad EGL configuration')
    check(n.value,'No EGL surface')
    surf=egl('CreatePbufferSurface',P,P,P,P)(d,c,attrs(0x3057,W*2,0x3056,H*2))
    ctx=egl('CreateContext',P,P,P,P,P)(d,c,None,attrs(0x3098,3))
    check(ctx and surf and egl('MakeCurrent',U,P,P,P,P)(d,surf,surf,ctx),'No GLES context')
    gl('Enable',None,U)(0x0B71)
    gl('Viewport',None,I,I,I,I)(0,0,W*2,H*2)
    # Resolve each 2x2 square of the colour buffer by linear filtering.
    target=U()
    gl('GenFramebuffers',None,I,P)(1,C.byref(target))
    gl('BindFramebuffer',None,U,U)(0x8D40,target)
    color=U()
    gl('GenRenderbuffers',None,I,P)(1,C.byref(color))
    gl('BindRenderbuffer',None,U,U)(0x8D41,color)
    gl('RenderbufferStorage',None,U,U,I,I)(0x8D41,0x8058,W,H)
    gl('FramebufferRenderbuffer',None,U,U,U,U)(0x8D40,0x8CE0,0x8D41,color)
    check(gl('CheckFramebufferStatus',U,U)(0x8D40)==0x8CD5,'Missing resolve target')
    gl('BindFramebuffer',None,U,U)(0x8D40,0)
    buf=(U*2)()
    gl('GenBuffers',None,I,P)(2,buf)
    gl('BindBuffer',None,U,U)(0x8892,buf[0])
    gl('BindBuffer',None,U,U)(0x8893,buf[1])
    for i,(sz,offset) in enumerate([(3,0),(3,3),(4,6),(2,10)]):
        gl('EnableVertexAttribArray',None,U)(i)
        gl('VertexAttribPointer',None,U,I,U,U,I,P)(i,sz,0x1406,0,48,offset*4)
    head='#version 300 es\nprecision highp float;\n'
    program=compile_glsl(head+"""
layout(location=0) in vec3 point;
layout(location=1) in vec3 normal;
layout(location=2) in vec4 dye;
layout(location=3) in vec2 st;
out vec3 N;
out vec4 col;
out vec2 uv;
uniform vec3 frame;
void main(){
    N=normal;col=dye;uv=st;
    vec2 p=(point.xy-frame.xy)/frame.z;
    gl_Position=vec4(p.x*(576./416.),-p.y,-point.z*.2,1.);
}""",head+"""
in vec3 N;
in vec4 col;
in vec2 uv;
uniform vec4 properties;
uniform vec4 tint;
uniform sampler2D diffuse;
out vec4 rgba;
void main(){
    vec4 pigment=col*tint;
    if(properties.w>0.)pigment*=texture(diffuse,uv);
    if(pigment.a<properties.z)discard;
    vec3 n=normalize(N);
    if(n.z<0.)n=-n;
    vec3 light=normalize(vec3(-.72,.88,.84));
    vec3 view=vec3(0.,0.,1.);
    float metal=properties.x;
    float rough=clamp(properties.y,.12,.98);
    float lit=max(dot(n,light),0.);
    float soft=max(dot(n,normalize(vec3(.86,.06,.36))),0.);
    float rim=max(dot(n,normalize(vec3(.9,.6,-.46))),0.);
    float fres=pow(max(0.,1.-n.z),3.);
    vec3 spec=mix(vec3(.04),pigment.rgb,metal);
    float shine=pow(max(dot(n,normalize(view+light)),0.),mix(135.,5.,rough*rough));
    vec3 ambient=vec3(.29,.335,.415)*(.88+.42*n.y);
    vec3 direct=vec3(1.37,1.17,.98)*lit+vec3(.24,.34,.49)*soft;
    vec3 rgb=pigment.rgb*(ambient+direct)*(1.-metal*.65);
    rgb+=spec*(shine*(2.5-2.*rough)+metal*(.38+.17*n.y));
    rgb+=vec3(1.10,.81,.62)*(rim*rim)*(.26+.72*fres)+fres*vec3(.055,.085,.11);
    rgb=(rgb*(2.51*rgb+.03))/(rgb*(2.43*rgb+.59)+.14);
    rgba=vec4(pow(clamp(rgb,0.,1.),vec3(.4545)),1.);
}""")
    bind(program,'diffuse',np.full((2,2,4),255,'u1'),0,True)
    e=gl('GetError',U)();check(e==0, 'GLES initialization '+hex(e))
    return program,gl('GetString',S,U)(0x1F01).decode(),target

def joint_matrices(d,b,fraction):
    nodes=[dict(n) for n in d['nodes']]
    anim=next(a for a in d['animations'] if a['name'].lower().startswith('idle'))
    data=[]
    for ch in anim['channels']:
        sampler=anim['samplers'][ch['sampler']]
        t=arr(d,b,sampler['input'])[:,0]
        val=arr(d,b,sampler['output']).astype(float)
        data.append((ch['target'],t,val,sampler.get('interpolation','LINEAR')))
    clock=max(t[-1] for _,t,v,m in data)*fraction
    for target,t,v,mode in data:
        k=max(0,int(np.searchsorted(t,clock,'right'))-1)
        p=v[k]
        if mode=='LINEAR' and k+1<len(t):
            r=float(np.clip((clock-t[k])/(t[k+1]-t[k]),0,1))
            q=v[k+1]
            if target['path']=='rotation':
                a=np.dot(p,q)
                if a<0:q=-q
                theta=math.acos(min(1.,abs(a)))
                if theta>.00001:p=(math.sin((1-r)*theta)*p+math.sin(r*theta)*q)/math.sin(theta)
                else:p=p*(1-r)+q*r
            else:p=p*(1-r)+q*r
        else:check(mode in ('STEP','LINEAR'),'Unsupported sampler')
        nodes[target['node']][target['path']]=p
    world={}
    def visit(i,parent):
        n=nodes[i]
        if 'matrix'in n:local=np.reshape(n['matrix'],(4,4)).T
        else:
            rot=np.array(n.get('rotation',[0,0,0,1]),float)
            x,y,z,w=rot/np.linalg.norm(rot)
            local=np.eye(4)
            local[:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
             [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])*n.get('scale',[1,1,1])
            local[:3,3]=n.get('translation',[0,0,0])
        world[i]=parent@local
        for c in n.get('children',[]):visit(c,world[i])
    for i in d['scenes'][d.get('scene',0)]['nodes']:visit(i,np.eye(4))
    return [(np.stack([world[j] for j in sk['joints']])@arr(d,b,sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)).astype('f4') for sk in d['skins']]

def model(path,sha):
    d,b,digest=glb_read(path)
    check(sha==digest,'Wrong source '+path.stem)
    joints=joint_matrices(d,b,.33)
    vertices=[];triangles=[];draws=[];textures={};count=0;offset=0
    for node in d['nodes']:
        if 'mesh'not in node:continue
        bones=joints[node['skin']]
        for prim in d['meshes'][node['mesh']]['primitives']:
            a={k:arr(d,b,i) for k,i in prim['attributes'].items()}
            xyz=a['POSITION']
            m=np.zeros((len(xyz),3,4),'f4')
            for j in range(4):m+=bones[a['JOINTS_0'][:,j],:3]*a['WEIGHTS_0'][:,j,None,None]
            v=np.ones((len(xyz),12),'f4')
            v[:,:3]=np.einsum('ijk,ik->ij',m[:,:,:3],xyz)+m[:,:,3]
            v[:,3:6]=np.einsum('ijk,ik->ij',m[:,:,:3],a['NORMAL'])
            if 'COLOR_0' in a:
                c=a['COLOR_0']
                v[:,6:6+c.shape[1]]=c if c.dtype.kind=='f' else c/np.iinfo(c.dtype).max
            if 'TEXCOORD_0' in a:v[:,10:]=a['TEXCOORD_0']
            vertices.append(v)
            idx=arr(d,b,prim['indices']).ravel().astype('u4')+count
            triangles.append(idx)
            mat=d['materials'][prim['material']]
            pbr=mat.get('pbrMetallicRoughness',{})
            tint=pbr.get('baseColorFactor',[1.,1.,1.,1.])
            texture=pbr.get('baseColorTexture',{}).get('index')
            if texture is not None and texture not in textures:
                im=d['images'][d['textures'][texture]['source']]
                bv=d['bufferViews'][im['bufferView']];o=bv.get('byteOffset',0)
                textures[texture]=np.asarray(Image.open(io.BytesIO(b[o:o+bv['byteLength']])).convert('RGBA'))
            cutoff=mat.get('alphaCutoff',.5) if mat.get('alphaMode')=='MASK' else .01
            draws.append((offset,len(idx),[float(pbr.get('metallicFactor',1)),float(pbr.get('roughnessFactor',1)),float(cutoff),float(texture is not None)],tint,texture))
            count+=len(v);offset+=idx.nbytes
    return np.concatenate(vertices),np.concatenate(triangles),draws,textures

def render(program,target_fb,data,angle,out):
    v,idx,draws,textures=data
    theta=math.radians(angle)
    c,s=math.cos(theta),math.sin(theta)
    rot=np.asarray([[c,0,s],[0,1,0],[-s,0,c]],'f4')
    r=v.copy();r[:,:3]=v[:,:3]@rot.T;r[:,3:6]=v[:,3:6]@rot.T
    z=r[:,:3]
    check(np.isfinite(z).all() and np.max(np.abs(z[:,2]))<4.99,'Bad depth')
    mid=(z.max(0)+z.min(0))*.5
    scale=max(float(np.ptp(z[:,0]))*H/W,float(np.ptp(z[:,1])))*.546
    setu(program,'frame',float(mid[0]),float(mid[1]),float(scale))
    gl('ClearColor',None,F,F,F,F)(.153,.208,.243,1.)
    gl('Clear',None,U)(0x4100)
    for target,d in [(0x8892,r),(0x8893,idx)]:gl('BufferData',None,U,C.c_ssize_t,P,U)(target,d.nbytes,d.ctypes.data,0x88E0)
    e=gl('GetError',U)();check(e==0, 'GLES geometry upload '+hex(e))
    for offset,num,params,tint,texture in draws:
        setu(program,'properties',*params);setu(program,'tint',*tint)
        e=gl('GetError',U)();check(e==0, 'GLES material uniforms '+hex(e))
        if texture is not None:bind(program,'diffuse',textures[texture],0,True)
        e=gl('GetError',U)();check(e==0, 'GLES material texture '+hex(e))
        gl('DrawElements',None,U,I,U,P)(4,num,0x1405,offset)
    e=gl('GetError',U)();check(e==0, 'GLES draw '+hex(e))
    gl('BindFramebuffer',None,U,U)(0x8CA9,target_fb)
    gl('BlitFramebuffer',None,I,I,I,I,I,I,I,I,U,U)(0,0,W*2,H*2,0,0,W,H,0x4000,0x2601)
    gl('BindFramebuffer',None,U,U)(0x8CA8,target_fb)
    pix=np.empty((H,W,4),np.uint8)
    gl('ReadPixels',None,I,I,I,I,U,U,P)(0,0,W,H,0x1908,0x1401,pix.ctypes.data)
    e=gl('GetError',U)();check(e==0, 'GLES resolve and read '+hex(e))
    gl('BindFramebuffer',None,U,U)(0x8D40,0)
    mask=(np.abs(pix[:,:,:3].astype(int)-pix[0,0,:3]).max(2)>4)
    check(.01<mask.mean()<.85 and not (mask[[0,-1]].any() or mask[:,[0,-1]].any()),'Empty or clipped view')
    Image.fromarray(np.ascontiguousarray(pix[:,:,:3])).save(out,quality=92,subsampling=0)
    return round(float(mask.mean()),5)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('folder',type=Path);parser.add_argument('output',type=Path);parser.add_argument('ids',nargs='*')
    opt=parser.parse_args();opt.output.mkdir(parents=True,exist_ok=True)
    records=json.loads((opt.folder/'portrait.json').read_text())['models']
    prog,backend,target_fb=setup()
    views={}
    for m in records:
        name=m['code']
        if opt.ids and name not in opt.ids:continue
        data=model(opt.folder/(name+'.glb'),m['sha256'])
        check(len(data[1])==m['portrait_triangles']*3,'Triangle count '+name)
        views[name]=[render(prog,target_fb,data,angle,opt.output/(name+suffix+'.jpg')) for angle,suffix in [(14,''),(162,'-back')]]
        print(name,views[name],flush=True)
    if not opt.ids:check(len(views)==213,'Incomplete roster')
    (opt.output/'views.json').write_text(json.dumps(dict(backend=backend,samples=4,size=[W,H],idle_fraction=.33,angles=[14,162],foreground_fraction=views),indent=1)+'\n')

if __name__=='__main__':main()
