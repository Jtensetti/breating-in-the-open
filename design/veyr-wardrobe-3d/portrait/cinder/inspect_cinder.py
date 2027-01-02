"""Non-destructive checks on the GLB and registered Blender close-up renders."""
from pathlib import Path
from collections import Counter
import hashlib
import json
import sys
import cv2 as cv
import numpy as np
from scipy.spatial.transform import Rotation
from cinder import CROWN, HEM, SOURCE_SHA, load

def compare_plates(plate,folder):
    def measure(path,box,concept):
        x,y,w,h=box
        image=cv.imread(str(path))
        assert image is not None, path
        hsv=cv.cvtColor(image[y:y+h,x:x+w],cv.COLOR_BGR2HSV)
        # Exclude dark green fabric, brown antlers and the sketch background.
        mask=cv.inRange(hsv,(1,135,118) if concept else (0,100,98),(24,255,255))
        if not concept:
            mask=cv.morphologyEx(mask,cv.MORPH_CLOSE,np.ones((5,5),np.uint8))
        contours,_=cv.findContours(mask,cv.RETR_EXTERNAL,cv.CHAIN_APPROX_NONE)
        ratios=[]
        for c in sorted(contours,key=cv.contourArea,reverse=True):
            area=cv.contourArea(c)
            if area<=60 or len(c)<5:
                continue
            if concept:
                left,top,width,height=cv.boundingRect(c)
                if left*top==0 or left+width==w or top+height==h:
                    continue
                if area/cv.contourArea(cv.convexHull(c))<.70:
                    continue
            else:
                assert area>2400, (path,area)
            a,b=cv.fitEllipse(c)[1]
            ratios.append(min(a,b)/max(a,b))
            if not concept:
                break
        assert ratios
        return float(np.median(ratios)),len(ratios)
    result={}
    for region,ref,close in [('crown',(110,0,235,83),(130,40,130,130)),
                             ('hem',(33,755,380,92),(299,110,145,204))]:
        target,n=measure(plate,ref,True)
        source,current=[measure(folder/(k+'-'+region+'.png'),close,False)[0]
                        for k in ('motion','cinder')]
        result[region]=dict(reference_contours=n,reference_median=round(target,4),
                            motion=round(source,4),cinder=round(current,4))
    return result

def costs(r):
    surfaces=[p for m in r.d['meshes'] for p in m['primitives']]
    return dict(surfaces=len(surfaces),vertices=len(r.vertices),
                triangles=sum(len(r.get(p['indices']))//3 for p in surfaces),
                used_materials=len({p['material'] for p in surfaces}))

def verify(source,model,root,folder):
    assert source.name==model.name=='V417'
    for k in ('animations','nodes','skins','scenes','asset'):
        assert source.d[k]==model.d[k],k
    changed=set()
    assert len(source.d['meshes'])==len(model.d['meshes'])
    for i,m in enumerate(model.d['meshes']):
        if i not in CROWN+HEM:
            assert m==source.d['meshes'][i]
            continue
        p=m['primitives'][0]; s=model.slices[i,0]
        changed.update(p['attributes'].values())
        changed.add(p['indices'])
        tri=model.get(p['indices']).reshape(-1,3)
        v=model.vertices[s].astype(float)
        assert np.isfinite(v).all() and tri.max()<len(v)
        a,b,c=v[tri].transpose(1,0,2)
        assert np.linalg.norm(np.cross(b-a,c-a),axis=1).min()>1e-10
        assert np.all(model.weights[s][:,0]==1) and not model.weights[s][:,1:].any()
        assert np.all(model.indices[s]<len(model.joints))
        assert set(model.primary[s])==set(source.primary[source.slices[i,0]])
        assert np.all(model.primary[s][tri]==model.primary[s][tri[:,:1]])
        uv=model.get(p['attributes']['TEXCOORD_0'])
        assert uv.min()>0 and uv.max()<1
        n=model.get(p['attributes']['NORMAL'])
        assert np.allclose(np.linalg.norm(n,axis=1),1)
        if i in HEM:
            # Weld only for edge tests, keeping UV and hard-normal splits in the GLB.
            inv=np.unique(v,axis=0,return_inverse=True)[1]
            e=Counter((a,b) for face in inv[tri] for a,b in zip(face,np.roll(face,1)))
            assert all(count==e[b,a]==1 for (a,b),count in e.items())
        else:
            for name in set(model.primary[s]):
                points=v[model.primary[s]==name]
                old=source.vertices[source.primary==name]
                for point in (model.rest[name][:3,3], old[np.linalg.norm(old-model.rest[name][:3,3],axis=1).argmax()]):
                    assert np.linalg.norm(points-point,axis=1).min()<1.e-6
    for i,a in enumerate(source.d['accessors']):
        if i not in changed:
            assert model.d['accessors'][i]==a and np.array_equal(source.get(i),model.get(i)),i
    assert len(source.d['accessors'])==len(model.d['accessors'])
    assert len(model.actions)==10 and len(model.joints)==66
    action='action_V417_breeze'
    transforms=model.local(action,np.linspace(0,1,129))
    peaks={}
    for family,count in [('leaf_',14),('hem',11)]:
        angles=[]
        for name,m in transforms.items():
            if name.startswith(family):
                rot=Rotation.from_matrix(np.linalg.inv(m[0,:3,:3])@m[:,:3,:3])
                angles.append(float(np.degrees(rot.magnitude()).max()))
        assert len(angles)==count and min(angles)>0
        peaks[family]=[round(min(angles),3),round(max(angles),3)]
    assert peaks['leaf_'][0]>peaks['hem'][1]
    plate=root.parent/'veyr-wardrobe/images/merefolk/V417.png'
    assert hashlib.sha256(plate.read_bytes()).hexdigest()=='75fc73a5be216401c0cdae3be0b75e2d54da9248dedb1defe19cbf868f1e3688'
    return dict(id='V417',before=costs(source),after=costs(model),source_sha256=SOURCE_SHA,
                untouched_accessors=len(source.d['accessors'])-len(changed),
                preserved_bones=len(model.joints),preserved_clips=len(model.actions),
                action=action,local_peak_rotation_ranges_deg=peaks,phases=129,
                opencv=cv.__version__,ellipse_minor_over_major=compare_plates(plate,folder))

if __name__=='__main__':
    root,glb,folder=map(Path,sys.argv[1:])
    source=load(root)
    raw=glb.read_bytes()
    report=verify(source,type(source)(raw),root,folder)
    report.update(candidate_sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw))
    print(json.dumps(report,indent=2))
