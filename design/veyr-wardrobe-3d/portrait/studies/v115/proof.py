"""Render the embedded viewer shaders on a Mesa GLES 3 pbuffer. CPU posed glTF."""
from inspect_poses import *
import inspect_poses as eg
from viewer import PAGE
import hashlib,sys

def init(width,height):
    eg.W=width;eg.H=height
    _,renderer,target=eg.setup()
    vs,fs=[PAGE.split('const '+k+'=`')[1].split('`')[0] for k in ('vertex','fragment')]
    pg=compile_glsl(vs,fs)
    print(renderer)
    return pg,target
def load(pg,src):
    v,idx,draws,textures=model(src,hashlib.sha256(src.read_bytes()).hexdigest())
    texids={}
    for i,img in textures.items():
        gl('BindTexture',None,U,U)(0xDE1,0)
        bind(pg,'pigment',img,0,True)
        x=U();gl('GetIntegerv',None,U,P)(0x8069,C.byref(x));texids[i]=x.value
    return v,idx,draws,texids
def frame(state,views):
    pg,target=state
    w,h=eg.W,eg.H
    gl('ClearColor',None,F,F,F,F)(.981,.934,.873,1.)
    gl('Clear',None,U)(0x4100)
    for k,(data,theta,phi,pivot,scale) in enumerate(views):
        v,idx,draws,textures=data
        c,s=np.cos(np.deg2rad(theta)),np.sin(np.deg2rad(theta))
        r,t=np.cos(np.deg2rad(phi)),np.sin(np.deg2rad(phi))
        rot=np.array([[c,0,s],[s*t,r,-c*t],[-s*r,t,r*c]],'f4')
        for where,d in [(0x8892,v),(0x8893,idx)]:gl('BufferData',None,U,C.c_ssize_t,P,U)(where,d.nbytes,d.ctypes.data,0x88E0)
        gl('Viewport',None,I,I,I,I)(k*2*w//len(views),0,w*2//len(views),h*2)
        gl('UniformMatrix3fv',None,I,I,U,P)(gl('GetUniformLocation',I,U,S)(pg,b'turn'),1,0,np.ascontiguousarray(rot.T).ctypes.data_as(P))
        setu(pg,'pivot',*pivot);setu(pg,'scale',h*len(views)/w/scale,-1./scale);setu(pg,'offset',0.,0.)
        for off,num,props,tint,texture in draws:
            setu(pg,'properties',*props);setu(pg,'tint',*tint)
            if texture is not None:gl('BindTexture',None,U,U)(0xDE1,textures[texture])
            gl('DrawElements',None,U,I,U,P)(4,num,0x1405,off)
    gl('BindFramebuffer',None,U,U)(0x8CA9,target)
    gl('BlitFramebuffer',None,I,I,I,I,I,I,I,I,U,U)(0,0,w*2,h*2,0,0,w,h,0x4000,0x2601)
    gl('BindFramebuffer',None,U,U)(0x8CA8,target)
    pix=np.empty((h,w,4),np.uint8)
    gl('ReadPixels',None,I,I,I,I,U,U,P)(0,0,w,h,0x1908,0x1401,pix.ctypes.data)
    e=gl('GetError',U)();check(e==0,'GLES error '+hex(e))
    gl('BindFramebuffer',None,U,U)(0x8D40,0)
    return np.ascontiguousarray(pix[:,:,:3])
def face(d,a):
    return (d,a,1.,(.0,1.683,.045),.218)
def body(d,a):
    return (d,a,0,(0,.926,-.064),.993)
if __name__=='__main__':
    src=Path(sys.argv[1]);out=Path(sys.argv[2]);ratio=int(sys.argv[3])
    state=init(1440*ratio,480*ratio)
    d=load(state[0],src)
    Image.fromarray(frame(state,[face(d,a) for a in [0,36,-88]])).save(out)
