"""Render actual GLB animation channels on the same Mesa GLES lights as V115."""
import argparse, sys, os, subprocess, hashlib, math, json, tempfile
from pathlib import Path
import numpy as np
from PIL import Image
from actors import ROOT
from build import arr,glb_read
from proof import init,load,frame
from inspect_poses import joint_matrices
from snowdrift import compile_study
from test_egl import gl,U,P
import ctypes

class Actor:
    def __init__(self,state,path):
        self.data=load(state[0],path)
        self.d,self.b,self.sha=glb_read(path)
        doc=self.d; blob=self.b
        self.idle=next(v for v in doc['animations'] if v['name']=='idle-loop')
        self.period=max(float(arr(doc,blob,a['input'])[-1,0]) for a in self.idle['samplers'])
        self.morphs=[]; self.weights={}
        for channel in self.idle['channels']:
            target=channel['target']
            if target['path']!='weights':continue
            s=self.idle['samplers'][channel['sampler']]
            t=arr(doc,blob,s['input']).ravel()
            values=arr(doc,blob,s['output']).reshape(len(t),-1)
            assert s.get('interpolation','LINEAR')=='LINEAR'
            self.weights[target['node']]=(t,values)
        at=[];start=0
        for index,node in enumerate(doc['nodes']):
            if 'mesh' not in node:continue
            for p in doc['meshes'][node['mesh']]['primitives']:
                attrs={k:arr(doc,blob,i) for k,i in p['attributes'].items()}
                n=len(attrs['POSITION'])
                if p.get('targets') and index in self.weights:
                    delta=np.stack([arr(doc,blob,v['POSITION']) for v in p['targets']])
                    self.morphs.append((index,slice(start,start+n),delta))
                at.append(attrs);start+=n
        self.j,self.w,self.x,self.n=[np.concatenate([a[k] for a in at]) for k in ('JOINTS_0','WEIGHTS_0','POSITION','NORMAL')]
    def view(self,phase):
        position=self.x.copy()
        for index,section,delta in self.morphs:
            t,values=self.weights[index]
            weights=np.array([np.interp(phase*self.period,t,axis) for axis in values.T])
            position[section]+=np.einsum('k,kij->ij',weights,delta)
        transforms=joint_matrices(self.d,self.b,phase)[0][:,:3]
        transform=np.zeros((len(self.x),3,4),'f4')
        for col in range(4):transform+=transforms[self.j[:,col]]*self.w[:,col,None,None]
        v=self.data[0].copy()
        v[:,:3]=np.einsum('ijk,ik->ij',transform[:,:,:3],position)+transform[:,:,3]
        v[:,3:6]=np.einsum('ijk,ik->ij',transform[:,:,:3],self.n)
        return (v,*self.data[1:])
    def release(self):
        for i in self.data[3].values():
            x=U(i);gl('DeleteTextures',None,ctypes.c_int,P)(1,ctypes.byref(x))

def level(v,theta=5,pitch=2):
    xyz=v[0][:,:3];mid=(xyz.min(0)+xyz.max(0))*.5
    scale=max(np.ptp(xyz[:,1])*.543,np.ptp(xyz[:,0])*.65)
    return (v,theta,pitch,(0.,mid[1],mid[2]),scale)

def bust(v,theta=0):
    return (v,theta,2,(.005,1.661,.04),.243)
def full(v,theta=0):
    return (v,theta,1,(0,.938,-.03),1.015)
def picture(state,views,out):
    pixels=frame(state,views)
    assert np.isfinite(pixels).all() and np.std(pixels)>10
    Image.fromarray(pixels).save(out,quality=90,subsampling=0)

def render_pair(current,base,out,scale,body):
    state=init((1200 if body else 1548)*scale,(840 if body else 528)*scale)
    a=Actor(state,base);b=Actor(state,current)
    old=a.view(.33);now=b.view(.33)
    if body:views=[full(old),full(now),full(b.view(.68),-18)]
    else:views=[bust(old),bust(now),bust(b.view(.68),17)]
    picture(state,views,out)

def film(current,out):
    w,h=1728,972
    state=init(w,h)
    driver=Actor(state,current)
    fps=30;frames=round(fps*driver.period*5)
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}',
        '-r',str(fps),'-i','-','-an','-vcodec','libx264','-threads','4','-preset','fast',
        '-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',str(out)]
    ff=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    for k in range(frames):
        t=k/frames
        v=driver.view((t*5+.29)%1.)
        angle=12-20*math.cos(2*math.pi*t)
        ff.stdin.write(frame(state,[bust(v,angle),full(v,-.85*angle)]).tobytes())
    ff.stdin.close();assert ff.wait()==0

def gallery(folder,ids,out,scale):
    state=init(len(ids)*315*scale,600*scale)
    actors=[Actor(state,folder/(code+'.glb')) for code in ids]
    picture(state,[level(actor.view(.33)) for actor in actors],out)

def review_all(folder,out):
    state=init(640,610);out.mkdir(parents=True,exist_ok=True)
    records={}
    for path in sorted(folder.glob('*.glb')):
        actor=Actor(state,path)
        dst=out/(path.stem+'.jpg')
        picture(state,[level(actor.view(.33),1),level(actor.view(.68),157)],dst)
        records[path.stem]={'source':actor.sha,'sheet':hashlib.sha256(dst.read_bytes()).hexdigest()}
        actor.release()
    (out/'views.json').write_text(json.dumps(records,indent=1)+'\n')
    print(len(records),'rendered pairs')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=['face','body','movie','gallery','all'])
    parser.add_argument('folder',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('ids',nargs='*')
    parser.add_argument('--base',type=Path)
    parser.add_argument('--scale',type=int,default=1)
    args=parser.parse_args()
    current=args.folder/'V115.glb'
    if args.mode=='all':review_all(args.folder,args.out)
    elif args.mode=='movie':film(current,args.out)
    elif args.mode=='gallery':gallery(args.folder,args.ids or ['111','211','311','411','511','611','V115','811'],args.out,args.scale)
    else:
        with tempfile.TemporaryDirectory() as tmp:
            base=args.base
            if not base:
                base=Path(tmp)/'V115.glb';compile_study(ROOT/'rigged/V115.glb',base)
            render_pair(current,base,args.out,args.scale,args.mode=='body')
if __name__=='__main__':main()
