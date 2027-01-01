"""Resample exported animation channels in world space and inspect actual rendered masks."""
import json, hashlib, sys
from pathlib import Path
import cv2
import numpy as np
from scipy.spatial.transform import Rotation, Slerp
from skin import HERE,unpack
from field import ACTIONS,rebind

NAMES=set(ACTIONS)|{'Orrek','Knellworm','Stifling','Gallopenny'}
NONLOOPS={'SetDown','Claw'}
HOVERS={'Whifflet','Wickmoth','Vaskyr','CradleRay','Ferryback','Siltwhale'}

def require(ok,where):
    if not ok: raise ValueError(where)

def sample(d,read,clip,steps):
    nodes=d['nodes']
    channels={}
    if clip:
        for c in clip['channels']:
            s=clip['samplers'][c['sampler']]
            target=c['target']
            key=(target['node'],target['path'])
            require(key not in channels and s.get('interpolation','LINEAR') in ('LINEAR','STEP'),key)
            x=read(s['input'])[:,0]
            y=read(s['output'])
            require(np.all(np.diff(x)>0) and len(x)==len(y) and np.isfinite(y).all(),key)
            if s.get('interpolation')=='STEP':
                y=y[np.clip(np.searchsorted(x,steps,side='right')-1,0,len(x)-1)]
            elif key[1]=='rotation':
                require(np.max(abs(np.linalg.norm(y,axis=1)-1))<.0005,key)
                if len(x)>1:
                    y=Slerp(x,Rotation.from_quat(y))(steps.clip(x[0],x[-1])).as_quat()
            else:
                y=np.stack([np.interp(steps,x,v) for v in y.T],axis=-1)
            channels[key]=y
    poses={}
    def visit(i,parent):
        obj=nodes[i]
        require(i not in poses and 'matrix' not in obj,obj.get('name'))
        def field(name,default):return channels.get((i,name),np.asarray(obj.get(name,default)))
        a=np.tile(np.eye(4),(len(steps),1,1))
        a[:,:3,3]=field('translation',[0]*3)
        a[:,:3,:3]=Rotation.from_quat(field('rotation',[0,0,0,1])).as_matrix()*field('scale',[1]*3)[...,None,:]
        poses[i]=parent@a
        for child in obj.get('children',[]):visit(child,poses[i])
    for i in d['scenes'][d.get('scene',0)]['nodes']:visit(i,np.eye(4))
    return np.stack([poses[i] for i in range(len(nodes))],axis=1)

def check_walk(name,clip,nodes,poses,time):
    speed=clip['extras']['stride_m']/time[-1]
    require(speed>0 and clip['extras']['stance_fraction']==.6,name)
    result={}
    for key,offset in [('HindL',0),('ForeL',.25),('HindR',.5),('ForeR',.75)]:
        track=poses[:,nodes.index(key+'Hoof'),:3,3].copy()
        track[:,2]+=time*speed
        phase=(time/time[-1]-offset)%1.
        planted=(phase<=.6000001)
        # Compare each sample to an ideal stationary foot in its own stance interval.
        expected=clip['extras']['stride_m']*(np.floor(time/time[-1]-offset)+offset+.30)
        slip=np.ptp((track[:,2]-expected)[planted])
        peak=np.ptp(track[planted,1])
        require(max(slip,peak)<.00025,(name,key,slip,peak))
        result[key]=dict(slip_mm=round(float(slip)*1000,4),vertical_mm=round(float(peak)*1000,4))
    return result

def visual(folder,name):
    masks=[]
    for tag in ('rest','key0','key1','key2','key3'):
        img=cv2.imread(str(folder/(name+'-'+tag+'.png')),cv2.IMREAD_UNCHANGED)
        require(img is not None and img.shape[2]==4,(name,tag))
        mask=cv2.threshold(img[:,:,3],127,255,cv2.THRESH_BINARY)[1]
        x,y,w,h=cv2.boundingRect(mask)
        H,W=mask.shape
        require(min(x,y,W-x-w,H-y-h)>1 and cv2.countNonZero(mask)>.025*W*H,(name,tag,x,y,w,h))
        masks.append(mask)
    area=cv2.countNonZero(masks[0])
    diff=max(cv2.countNonZero(cv2.bitwise_xor(mask,masks[0])) for mask in masks[1:])
    require(diff/area>.002,(name,'no visible silhouette response'))
    return round(float(diff/area),4)

def check(f,folder):
    name=f.stem
    d,read=unpack(f)
    require(len(d['skins'])==len(d['meshes'])==1,name)
    skin=d['skins'][0]
    j=skin['joints']
    bind=read(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    nodes=[obj['name'] for obj in d['nodes']]
    require(len(nodes)==len(set(nodes)),name)
    poses=sample(d,read,None,np.array([0.]))[0]
    require(np.max(abs(poses[j]@bind-np.eye(4)))<1e-5,(name,'bind'))
    if name in ACTIONS:
        baseline=rebind(name)
        for key,(parent,at) in baseline.sockets.items():
            idx=nodes.index(key)
            require(np.linalg.norm(poses[idx,:3,3]-at)<1e-5 and idx in d['nodes'][nodes.index(parent)]['children'],(name,key))
    expected={'Orrek':{'Idle','Draw','Pour'},'Knellworm':{'Idle','Bore','Crawl'},
              'Stifling':{'Idle','Claw','Rush'},'Gallopenny':{'Idle','Listen','Walk'}}
    if name in ACTIONS:
        expected[name]={'Idle',ACTIONS[name][0]}
        if name in ('Bellowram','Brindlehorn'):expected[name].add('Walk')
    require({c['name'] for c in d['animations']}==expected[name] and
            len(d['animations'])==len(expected[name]),name)
    sockets={'Orrek':['LockL','LockR','GripL','GripR'],'Stifling':['ClawTipL','ClawTipR'],
             'Gallopenny':['Seat1'],'Pibble':['StoneGrip']}
    for socket in sockets.get(name,[]):
        require(socket in nodes and nodes.index(socket) not in j,(name,socket))
        if socket.endswith(('L','R')):
            direction=1 if socket.endswith('L') else -1
            require(direction*poses[nodes.index(socket),0,3]>0,(name,socket,'side'))
    geo=[]
    tris=0
    for prim in d['meshes'][0]['primitives']:
        attrs=prim['attributes']
        p,n,c,w,b=[read(attrs[a]) for a in ('POSITION','NORMAL','COLOR_0','WEIGHTS_0','JOINTS_0')]
        t=read(prim['indices']).reshape(-1,3)
        require(len(p)==len(w)==len(b)==len(n)==len(c) and t.max()<len(p),name)
        require(np.isfinite(p).all() and np.isfinite(c).all() and np.max(abs(np.linalg.norm(n,axis=1)-1))<.0005,name)
        require(np.min(w)>=0 and np.max(abs(w.sum(axis=1)-1))<.0001 and b.max()<len(j),(name,'weights'))
        a,h,k=p[t].transpose(1,0,2)
        require(np.min(np.linalg.norm(np.cross(h-a,k-a),axis=1))>1.e-11,(name,'zero area'))
        geo.append((p,w,b))
        tris+=len(t)
    low=min(p[:,1].min() for p,w,b in geo)
    high=max(p[:,1].max() for p,w,b in geo)
    require(abs(low)<.001 and high>0,(name,low,high))
    result=dict(sha256=hashlib.sha256(f.read_bytes()).hexdigest(),height_m=round(float(high),4),triangles=tris,
                joints=len(j),primitives=len(geo),clips={})
    if folder:result['peak_mask_xor_over_initial_area']=visual(folder,name)
    for clip in d['animations']:
        label=clip['name']
        duration=max(float(read(s['input'])[-1,0]) for s in clip['samplers'])
        times=np.linspace(0,duration,round(duration*120)+1)
        poses=sample(d,read,clip,times)
        matrices=poses[:,j]@bind
        require(np.isfinite(matrices).all(),(name,label))
        if label not in NONLOOPS:
            require(abs(matrices[0]-matrices[-1]).max()<2e-5,(name,label,'open loop'))
        if label=='Walk' and name in ('Bellowram','Brindlehorn','Gallopenny'):
            result['hoof_stance']=check_walk(name,clip,nodes,poses,times)
        floor=1e6
        motion=0
        # A regular 25-pose sample of the actual weighted vertices, including both ends.
        for p,w,b in geo:
            rest=None
            for mats in matrices[np.round(np.linspace(0,len(times)-1,25)).astype(int)]:
                q=np.zeros_like(p)
                for k in range(4):
                    active=w[:,k]>0
                    if not active.any():continue
                    m=mats[b[active,k],:3,:]
                    q[active]+=(np.einsum('ijk,ik->ij',m[:,:,:3],p[active])+m[:,:,3])*w[active,k,None]
                if rest is None:rest=q
                floor=min(floor,q[:,1].min())
                motion=max(motion,np.linalg.norm(q-rest,axis=1).max())
        if name not in HOVERS:
            require(floor>-.0005,(name,label,'below ground',floor))
        if name=='Pibble' and label=='SetDown':
            stone=poses[:,nodes.index('Stone'),:3,3]
            require(abs(stone[-1,1]-.05)<.0001 and abs(stone[-1,2]-.261)<.0001 and
                    np.max(np.ptp(stone[int(.65*len(stone)):],axis=0))<.0001,'stone drift')
        if name=='Stifling' and label=='Claw':
            strike=round(clip['extras']['contact_s']*120)
            require(strike==54 and poses[strike,nodes.index('ClawTipL'),2,3]>1.1,'claw timing')
        require(motion>.001,(name,label,'static skin'))
        result['clips'][label]={'s':round(duration,4),'min_y_mm':round(1000*float(floor),3),
                                'max_displacement_m':round(float(motion),5)}
    print(name,result.get('hoof_stance',''),{k:c['min_y_mm'] for k,c in result['clips'].items()},flush=True)
    return result

if __name__=='__main__':
    folder=Path(sys.argv[1]) if len(sys.argv)>1 else None
    results={p.stem:check(p,folder) for p in sorted(HERE.glob('*.glb'))}
    if folder:
        require(set(results)==NAMES,set(results)^NAMES)
        data=dict(opencv=cv2.__version__,figures=len(results),clips=sum(len(x['clips']) for x in results.values()),
                  models=results)
        (HERE/'audit.json').write_text(json.dumps(data,indent=2)+'\n')
