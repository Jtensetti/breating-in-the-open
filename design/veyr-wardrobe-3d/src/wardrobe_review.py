"""Measure four-view silhouettes and render a matched dye/shape review from Blender pose buffers."""
import ctypes,sys,math,json,subprocess
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[1]
def view(model,key,angle,res=0,d=40,framing=None):
    if res:
        w,h=480,600;scale=min(441/framing[0],543/framing[1]);cx,cy=framing[2:]
    else:
        scale=1080/(2*d*math.tan(math.radians(37/2)))
        w,h=math.ceil(6*scale),math.ceil(4*scale);cx=0;cy=1
    x,y,z=model[key].T;u,v=[(x,y),(-y,x),(-x,-y),(y,-x)][angle//90]
    p=np.ascontiguousarray(np.column_stack([w*.5+(u-cx)*scale,h*.5-(z-cy)*scale,v*scale]),dtype='f')
    faces=model['faces'];depth=np.full((h,w),np.inf,'f')
    rgb=np.ascontiguousarray(model['rgb'],dtype='f');out=np.full((h,w,3),[207,213,216],np.uint8) if res else None
    ptr=lambda x:ctypes.c_void_p(x.ctypes.data) if x is not None else None
    lib.draw(w,h,len(faces),ptr(p),ptr(faces),ptr(rgb),ptr(depth),ptr(out))
    if not res:
        assert p[:,0].min()>0 and p[:,0].max()<w and p[:,1].min()>0 and p[:,1].max()<h
        return np.isfinite(depth)
    return Image.fromarray(out).resize((240,300),Image.Resampling.LANCZOS)
def render(k):
    tiers=['10m','40m','120m'];models=[];evidence={}
    for t in tiers:
        z=np.load(folder/f'{k}-{t}.npz');models.append({n:np.ascontiguousarray(z[n]) for n in z.files})
        evidence[t]=json.loads((folder/f'{k}-{t}.json').read_text())
    near=models[0];keys=list(near)[2:]
    for d,index in [(40,1),(120,2)]:
        scores={}
        for key in keys:
            for angle in (0,90,180,270):
                a=view(near,key,angle,d=d);b=view(models[index],key,angle,d=d)
                scores[key+':'+str(angle)]=round(float((a&b).sum()/(a|b).sum()),6)
        evidence[tiers[index]]['silhouette']={'minimum':min(scores.values()),'mean':round(float(np.mean(list(scores.values()))),6),'views':scores}
    label=next(a for a in keys if a.startswith('action_')).split('@')[0]
    idle=next(a for a in keys if a.startswith('idle'))
    checks=json.loads((root/'production/poses'/(k+'.json')).read_text())
    action=label+'@'+str(checks[label]['render_frame'])
    pic=Image.new('RGB',(3*242+2,4*302+72),'#202936');draw=ImageDraw.Draw(pic)
    draw.text((12,8),k+'    /    '+label.replace('_',' '),font=ImageFont.load_default(size=20),fill='white')
    for j,t in enumerate(tiers):draw.text((j*242+14,38),t+'     '+str(len(models[j]['faces']))+' triangles',fill='#C6D9E5',font=ImageFont.load_default(size=16))
    for i,(key,angle) in enumerate([(idle,0),(idle,180),(action,90),(action,0)]):
        p=near[key];a={0:p[:,0],90:-p[:,1],180:-p[:,0]}[angle];z=p[:,2]
        framing=(np.ptp(a),np.ptp(z),.5*(a.max()+a.min()),.5*(z.max()+z.min()))
        for j,model in enumerate(models):
            pic.paste(view(model,key,angle,res=1,framing=framing),(2+242*j,70+302*i))
    pic.save(folder/(k+'.jpg'),quality=92,subsampling=0)
    (folder/(k+'.json')).write_text(json.dumps(evidence,indent=1)+'\n')
    print(k,*[round(evidence[t]['silhouette'][b],3) for t in tiers[1:] for b in ('mean','minimum')],flush=True)
if __name__=='__main__':
    lib=ctypes.CDLL(sys.argv[1]);folder=Path(sys.argv[2])
    for k in sys.argv[3:]:render(k)
