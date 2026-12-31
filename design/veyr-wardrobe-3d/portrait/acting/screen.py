"""Render the performance encoded in each exported GLB at native clip timing."""
from ensemble import *
from review import Actor, init, frame, picture
from PIL import Image
import math
import subprocess
import itertools

def live_frame(state, v, views):
    """Draw the same posed mesh twice, directly into two native-resolution panels."""
    from test_egl import gl, I,U,F,P,S, setu
    import ctypes as C
    program=state[0]
    vertices,idx,draws,textures=v
    w,h=800,480
    gl('ClearColor',None,F,F,F,F)(.981,.934,.873,1.)
    gl('Clear',None,U)(0x4100)
    for where,data in ((0x8892,vertices),(0x8893,idx)):
        gl('BufferData',None,U,C.c_ssize_t,P,U)(where,data.nbytes,data.ctypes.data,0x88E0)
    begin=gl('DrawElements',None,U,I,U,P)
    use=gl('BindTexture',None,U,U)
    uniforms={k:gl('GetUniformLocation',I,U,S)(program,k.encode()) for k in ('properties','tint','turn')}
    prop=gl('Uniform4f',None,I,F,F,F,F)
    for panel,(_,theta,phi,pivot,scale) in enumerate(views):
        c,s=np.cos(np.deg2rad(theta)),np.sin(np.deg2rad(theta))
        r,t=np.cos(np.deg2rad(phi)),np.sin(np.deg2rad(phi))
        rot=np.array([[c,0,s],[s*t,r,-c*t],[-s*r,t,r*c]],'f4')
        gl('Viewport',None,I,I,I,I)(panel*w//2,0,w//2,h)
        gl('UniformMatrix3fv',None,I,I,U,P)(uniforms['turn'],1,0,np.ascontiguousarray(rot.T).ctypes.data_as(P))
        setu(program,'pivot',*pivot)
        setu(program,'scale',2*h/w/scale,-1./scale)
        setu(program,'offset',0.,0.)
        for off,num,props,tint,texture in draws:
            prop(uniforms['properties'],*props)
            prop(uniforms['tint'],*tint)
            if texture is not None:use(0x0DE1,textures[texture])
            begin(4,num,0x1405,off)
    pix=np.empty((h,w,4),np.uint8)
    gl('ReadPixels',None,I,I,I,I,U,U,P)(0,0,w,h,0x1908,0x1401,pix.ctypes.data)
    require(gl('GetError',U)()==0,'GL movie error')
    return pix

class Take:
    def __init__(self,state,path):
        self.actor=a=Actor(state,path)
        self.code=path.stem
        self.eyes=[]
        for node,part,targets in a.morphs:
            names=a.d['meshes'][a.d['nodes'][node]['mesh']]['extras']['targetNames']
            if 'Blink' not in names:continue
            affected=np.where(np.linalg.norm(targets[names.index('Blink')],axis=1)>.00001)[0]
            self.eyes.extend((part.start+affected).tolist())
            keys,vs=a.weights[node]
            self.blink=float(keys[vs[:,names.index('Blink')].argmax()])/a.period
        require(len(self.eyes)>0,self.code+' missing lids')
        centre=[];limits=[]
        for u in range(8):
            v=a.view(u/8.)[0][:,:3]
            q=v[self.eyes]
            centre.append(.5*(q.max(0)+q.min(0)))
            limits.extend([v.min(0),v.max(0)])
        self.pivot=np.mean(centre,axis=0)
        self.eye_span=float(np.ptp(a.x[self.eyes,0]))
        self.lo=np.min(limits,axis=0);self.hi=np.max(limits,axis=0)
        self.pivot[1]-=.12*self.eye_span
    def face(self,data,yaw=0,zoom=1):
        radius=max(.128,1.30*self.eye_span,.079*(self.hi[1]-self.lo[1]))
        if self.code=='V115':radius=.229
        if self.code=='V108':radius=.221
        return (data,yaw,2,self.pivot,radius*zoom)
    def full(self,data,yaw=-9,aspect=400/480):
        w,h,z=self.hi-self.lo
        rad=np.deg2rad(yaw)
        scale=max(h*.541,(abs(np.cos(rad))*w+abs(np.sin(rad))*z)*.523/aspect)
        return (data,yaw,1,(self.hi+self.lo)*.5,scale)
    def release(self):
        self.actor.release()

def render(state,folder,code,movies):
    take=Take(state,folder/'rigged'/(code+'.glb'))
    record=dict(source=take.actor.sha)
    if movies:
        dest=folder/'clips'/(code+'.mp4')
        length=take.actor.period
        n=round(length*20)
        cmd=['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgba',
             '-s','800x480','-r',str(n/length),'-i','-','-an','-vcodec','libx264','-threads','2',
             '-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart',str(dest)]
        proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        try:
            for k in range(n):
                v=take.actor.view((k/n+take.blink+.5)%1)
                proc.stdin.write(live_frame(state,v,[take.face(v),take.full(v)]).tobytes())
        finally:
            proc.stdin.close()
            require(proc.wait()==0,'ffmpeg '+code)
        record.update(duration=round(length,5),frames=n,clip=hashlib.sha256(dest.read_bytes()).hexdigest())
    else:
        dest=folder/'views'/(code+'.jpg')
        views=[take.full(take.actor.view(p),a,320/610.) for p,a in [(.33,1),(.68,158)]]
        picture(state,views,dest)
        record.update(sheet=hashlib.sha256(dest.read_bytes()).hexdigest())
    take.release()
    return code,record

def batch(args):
    folder,codes,movies=args
    state=init(*( (800,480) if movies else (640,610) ))
    return [render(state,folder,code,movies) for code in codes]

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('mode',choices=('clips','views'))
    parser.add_argument('--jobs',type=int,default=3)
    args=parser.parse_args()
    folder=args.folder
    models=json.loads((folder/'build.json').read_text())['models']
    dest=folder/args.mode
    dest.mkdir(exist_ok=True)
    codes=sorted(models)
    groups=[codes[k::args.jobs] for k in range(args.jobs)]
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.jobs) as ex:
        data=dict(itertools.chain.from_iterable(ex.map(batch,[(folder,g,args.mode=='clips') for g in groups if g])))
    require(data.keys()==models.keys() and all(data[k]['source']==models[k]['sha256'] for k in codes),'Stale evidence')
    (dest/(args.mode+'.json')).write_text(json.dumps(data,indent=1,sort_keys=True)+'\n')
    print(len(data),args.mode)
if __name__=='__main__':main()
