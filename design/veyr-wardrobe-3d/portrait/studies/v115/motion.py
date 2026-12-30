"""Rig sampling, validation and a silent orbit of the animated GLB.
Use the same skinning as the full catalogue inspector, without resending the
four texture maps to GL on every frame.
"""
from pathlib import Path
import numpy as np
from build import arr,glb_read
from inspect_poses import joint_matrices
import json,sys,hashlib,subprocess
from math import cos,pi

def signature(d,b):
    h=hashlib.sha256()
    for skin in d['skins']:
        h.update(arr(d,b,skin['inverseBindMatrices']).tobytes())
        h.update(str(skin['joints']).encode())
    for a in d['animations']:
        h.update(a['name'].encode())
        h.update(json.dumps(a['channels'],sort_keys=True).encode())
        for s in a['samplers']:
            h.update(s.get('interpolation','LINEAR').encode())
            for k in ('input','output'):h.update(arr(d,b,s[k]).tobytes())
    return h.hexdigest()
class Motion:
    def __init__(self,src):
        d,b,digest=glb_read(src)
        self.d=d;self.b=b;self.sha=digest
        assert len(d['skins'])==1 and len(d['skins'][0]['joints'])==45
        self.clips={a['name']:dict(d,animations=[dict(a,name='idle-test')]) for a in d['animations']}
        self.lengths={a['name']:float(max(arr(d,b,s['input'])[-1,0] for s in a['samplers'])) for a in d['animations']}
        data=[];tri=[];nv=0;zones=[]
        for n in d['nodes']:
            if 'mesh' not in n:continue
            for p in d['meshes'][n['mesh']]['primitives']:
                attrs={k:arr(d,b,v) for k,v in p['attributes'].items()}
                assert all(np.isfinite(v).all() for v in attrs.values())
                js=attrs['JOINTS_0'];ws=attrs['WEIGHTS_0']
                assert js.max()<45 and ws.min()>=0 and np.abs(ws.sum(1)-1).max()<2e-5
                assert np.abs(np.linalg.norm(attrs['NORMAL'],axis=1)-1).max()<.01
                faces=arr(d,b,p['indices']).reshape(-1,3)
                assert faces.max()<len(js)
                tri.append(faces.astype(int)+nv);nv+=len(js)
                name=d['materials'][p['material']]['name']
                zones.extend([name]*len(faces))
                data.append(attrs)
        self.draws=len(data)
        self.faces=np.concatenate(tri);self.zones=np.asarray(zones)
        self.j,self.w,self.p,self.n=[np.concatenate([v[k]for v in data]) for k in ('JOINTS_0','WEIGHTS_0','POSITION','NORMAL')]
    def pose(self,clip,fraction):
        matrices=joint_matrices(self.clips[clip],self.b,fraction)[0][:,:3]
        m=np.zeros((len(self.p),3,4),'f4')
        for k in range(4):m+=matrices[self.j[:,k]]*self.w[:,k,None,None]
        return np.einsum('ijk,ik->ij',m[:,:,:3],self.p)+m[:,:,3],np.einsum('ijk,ik->ij',m[:,:,:3],self.n)
    def area(self,p):
        a,b,c=p[self.faces.T]
        return np.linalg.norm(np.cross(b-a,c-a),axis=1)*.5
    def verify(self,src):
        d,b,digest=glb_read(src)
        assert signature(d,b)==signature(self.d,self.b)
        assert self.d['nodes']==d['nodes'] and len(self.clips)==5
        a=self.area(self.p)
        assert a.min()>0 and len(a)<=18000
        clipinfo={};zoneinfo={}
        for clip in self.clips:
            ratio=[];shift=[]
            first=self.pose(clip,0)[0]
            for t in np.arange(25)/25:
                p,n=self.pose(clip,t)
                assert np.isfinite(p).all() and np.isfinite(n).all()
                ratio.append(self.area(p)/a)
                shift.append(float(np.max(np.linalg.norm(p-first,axis=1))))
            assert np.min(ratio)>0 and max(shift)>.001
            for material in sorted(set(self.zones.tolist())):
                sel=self.zones==material
                vals=np.array(ratio)[:,sel]
                stats=zoneinfo.setdefault(material,dict(triangles=int(sel.sum()),min_area_ratio=1,max_area_ratio=1))
                stats['min_area_ratio']=round(min(stats['min_area_ratio'],float(vals.min())),5)
                stats['max_area_ratio']=round(max(stats['max_area_ratio'],float(vals.max())),5)
            clipinfo[clip]=dict(seconds=round(self.lengths[clip],4),min_area_ratio=round(float(np.min(ratio)),6),max_area_ratio=round(float(np.max(ratio)),6))
        return dict(source=digest,sha256=self.sha,vertices=len(self.p),triangles=len(a),primitives=self.draws,skin_and_clip_sha256=signature(d,b),joints=45,samples_per_clip=25,poses=clipinfo,materials=zoneinfo)
def video(src,out,width=1600,height=900):
    from proof import init,load,frame
    rig=Motion(src)
    state=init(width,height)
    data=load(state[0],src)
    fps=30
    ff=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{width}x{height}','-r',str(fps),'-i','-','-an','-vcodec','libx264','-threads','4','-preset','fast','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',str(out)],stdin=subprocess.PIPE)
    # Continuous sampling through idle, a complete orbit of the walk loop, and the rear brush.
    for name,length,center,scale,start,end,pitch in [
      ('idle-loop',6,(.007,1.646,.048),.273,-52,75,3.8),
      ('walk-loop',7,(0,.936,-.058),1.038,10,370,3.2),
      ('walk-loop',4,(0,.633,-.23),.53,-130,-222,1.)]:
        for f in range(length*fps):
            u=f/(length*fps-1)
            phase=(f/fps/rig.lengths[name]+.16)%1
            p,n=rig.pose(name,phase)
            data[0][:,:3]=p;data[0][:,3:6]=n
            theta=start+(end-start)*(.5-.5*cos(u*pi))
            pixels=frame(state,[(data,theta,pitch,center,scale)])
            ff.stdin.write(pixels.tobytes())
    ff.stdin.close();assert ff.wait()==0
if __name__=='__main__':
    if sys.argv[1]=='verify':print(json.dumps(Motion(Path(sys.argv[2])).verify(Path(sys.argv[3])),indent=2))
    if sys.argv[1]=='video':video(Path(sys.argv[2]),Path(sys.argv[3]))
