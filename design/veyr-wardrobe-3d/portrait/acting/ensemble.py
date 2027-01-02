"""Rebuild one cast or independently verify its GLB bytes against the close rigs."""
import argparse
from collections import Counter
import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=Path(os.environ.get('VEYR_ROOT', HERE.parents[1])).resolve()
LIVING=Path(os.environ.get('VEYR_LIVING', ROOT/'portrait/living')).resolve()
sys.path[:0]=[str(HERE),str(LIVING),str(ROOT/'portrait/hero'),str(ROOT/'portrait/studies/v115')]
import actors, pose, expression, cloth, finish, eyes, masks, harbour, relief
from actors import inspect, require
from build import arr,glb_read,pad,pack,acc
from snowdrift import compile_study
from functools import lru_cache

@lru_cache(None)
def read_cast():
    roles=json.loads((HERE/'roles.json').read_text())
    previous=json.loads((LIVING/'build.json').read_text())['models']
    records=finish.tables()[0]
    require(len(roles)==213 and roles.keys()==records.keys()==previous.keys(),'Cast mismatch')
    plates={p['id']:p for p in json.loads((ROOT.parent/'veyr-wardrobe/catalog.json').read_text())['plates']}
    require(plates.keys()==roles.keys(),'Plate set mismatch')
    for code,r in roles.items():
        require(plates[code]['title']==r['title'] and records[code]['people']==r['people'],code+' identity')
        require(previous[code]['source']==records[code]['sha256'],code+' source revision')
    require(Path(pose.__file__).resolve().parent==HERE,'Load acting before living')
    return roles,previous

def measure(path):
    d,b,sha=glb_read(path)
    clip=next(a for a in d['animations'] if a['name']=='idle-loop')
    left=[];right=[];points=[]; closing=[]; modes=set()
    for m in d['meshes']:
        names=m.get('extras',{}).get('targetNames',[])
        if 'Blink' not in names:continue
        for p in m['primitives']:
            x=arr(d,b,p['attributes']['POSITION'])
            close,look,back=[arr(d,b,p['targets'][names.index(k)]['POSITION']) for k in ('Blink','LookLeft','LookRight')]
            region=np.linalg.norm(close,axis=1)>1.e-6
            if region.any():
                points.append(x[region])
                closing.extend(np.linalg.norm(close[region],axis=1).tolist())
            for sign,dest in [(1,left),(-1,right)]:
                q=x[:,0]*sign>.001
                if not q.any():continue
                dest.append([np.linalg.norm(v[q],axis=1).max() for v in (close,look,back)])
    require(left and right and points,'Missing bilateral face '+path.name)
    bounds=np.stack([np.max(left,axis=0),np.max(right,axis=0)])*1000
    require(bounds.min()>.025,'Very small facial displacement '+path.name)
    cloud=np.concatenate(points)
    pivot=(cloud.max(0)+cloud.min(0))*.5
    require(pivot[1]>.44 and np.ptp(cloud[:,1])<.17,'Check face region '+path.name)
    motion=hashlib.sha256()
    for ch in clip['channels']:
        if ch['target']['path']=='weights':
            s=clip['samplers'][ch['sampler']]
            target=d['nodes'][ch['target']['node']]['mesh']
            names=d['meshes'][target]['extras']['targetNames']
            if 'Blink' in names:
                values=arr(d,b,s['output']).reshape(-1,len(names))
                for label in ('Blink','LookLeft','LookRight'):
                    require(values[:,names.index(label)].max()>.01,'Missing '+label+' '+path.name)
                modes.add(target)
            continue
        name=d['nodes'][ch['target']['node']]['name']
        if name.split('.')[0] in ('hips','spine','chest','head','upper_arm','forearm','hand'):
            motion.update(arr(d,b,clip['samplers'][ch['sampler']]['output']).tobytes())
    require(len(modes)>0 and motion.digest()!=hashlib.sha256().digest(),'Missing performance')
    return dict(pivot=np.round(pivot.astype(float),6).tolist(),span_m=round(float(np.ptp(cloud[:,0])),6),
                min_bilateral_delta_mm=round(float(bounds.min()),5),affected_vertices=len(cloud),
                body_fingerprint=motion.hexdigest())

def close_highlights(d,b):
    # The first blink left a white thread along some lids. Let the whites
    # and catchlights recede behind the dark rim as the opening narrows.
    total=0
    for m in d['meshes']:
        names=m.get('extras',{}).get('targetNames',[])
        if 'Blink' not in names:continue
        for p in m['primitives']:
            target=p['targets'][names.index('Blink')]
            colors=arr(d,b,p['attributes']['COLOR_0'])[:,:3].copy()
            delta=arr(d,b,target['POSITION']).copy()
            active=(np.linalg.norm(delta,axis=1)>0.) & (colors.min(1)>.38)
            if not active.any():continue
            delta[active,1]*=1.09
            delta[active,2]-=.0032
            target['POSITION']=acc(d,b,delta,'POSITION')
            total+=int(active.sum())
    return total

def produce(source,final,code,role,old):
    d,b,sha=glb_read(source)
    require(sha==old['source'],'Source digest '+code)
    require(any(a['name'].lower().endswith('_'+role['action'].lower()) for a in d['animations']),code+' action')
    if code=='V115':
        compile_study(source,final)
        d,b,_=glb_read(final)
    buf=bytearray(pad(b))
    stance=pose.apply(d,buf,code)
    garment=cloth.apply(d,buf,code,ROOT)
    face=expression.apply(d,buf,code)
    if face['face']=='paired':
        face['receding_highlights']=close_highlights(d,buf)
    paint=finish.apply(d,buf,code) if code!='V115' else dict(driver=True,tiles=4,tail_cutouts=314)
    if not old['expression_tracks']:
        require(face['tracks']==0,code+' would receive two acting layers')
        if code=='V108':face=harbour.apply(d,buf,code)
        elif role['people']=='Shadowfolk':face=masks.apply(d,buf,code)
        else:
            relief.apply(d,buf,code)
            face=eyes.apply(d,buf,code)
            if code in relief.CODES:
                face['fitted_relief']=True
            face['face']='landmarks'
    require(face['tracks']>0,code+' unresolved')
    d['asset']['generator']='Veyr / Character acting 2'
    d['asset'].setdefault('extras',{})['veyr_acting']={'id':code,**role}
    pack(d,buf,final)
    report=inspect(source,final,code)
    require(report['expression_tracks']==face['tracks'],code+' channel count')
    report.update(pose=stance,cloth=garment,face=face,finish=paint,direction=role,
        prior=old['sha256'],new_face=not old['expression_tracks'],acting=measure(final))
    return report

def job(args):
    folder,code,check=args
    roles,old=read_cast()
    src=ROOT/'rigged'/(code+'.glb')
    dst=folder/'rigged'/src.name
    require(not dst.is_symlink() and src.resolve()!=dst.resolve(),'Unsafe output')
    if check:
        r=inspect(src,dst,code)
        r.update(acting=measure(dst),direction=roles[code])
        return r
    with tempfile.TemporaryDirectory(dir=folder) as scratch:
        tmp=Path(scratch)/src.name
        r=produce(src,tmp,code,roles[code],old[code])
        tmp.replace(dst)
        return r

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=('build','check'))
    parser.add_argument('folder',type=Path)
    parser.add_argument('codes',nargs='*')
    parser.add_argument('--jobs',type=int,default=4)
    args=parser.parse_args()
    require(__debug__,'Assertions are required')
    folder=args.folder.resolve()
    require(not folder.is_relative_to(ROOT) and not (folder/'rigged').is_symlink(),'Use an external build folder')
    roles,old=read_cast()
    codes=sorted(args.codes or roles)
    require(len(set(codes))==len(codes) and set(codes)<=set(roles),'Check actor list')
    (folder/'rigged').mkdir(exist_ok=True,parents=True)
    require(not [p for p in (folder/'rigged').glob('*.glb') if p.stem not in codes],'Unused exports, use a fresh folder')
    check=args.mode=='check'
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.jobs) as ex:
        rows=list(ex.map(job,[(folder,k,check) for k in codes]))
    if check:
        manifest=json.loads((folder/'build.json').read_text())['models']
        require(set(manifest)==set(codes),'Cast differs from build')
        for r in rows:require(all(manifest[r['code']][k]==v for k,v in r.items()),'Reinspection '+r['code'])
    fingerprints={r['acting']['body_fingerprint'] for r in rows}
    require(len(fingerprints)==len(codes),'Duplicate body motion')
    stats=dict(count=len(rows),expressions=sum(bool(r['expression_tracks']) for r in rows),
               unique_motion=len(fingerprints),min_triangles=min(r['triangles'] for r in rows),
               max_triangles=max(r['triangles'] for r in rows),
               people=dict(Counter(r['people'] for r in rows)),factions=dict(Counter(r['faction'] for r in rows)),
               stances=dict(Counter(r['direction']['stance'] for r in rows)))
    if not check:
        stats.update(faces=dict(Counter(r['face']['face'] for r in rows)),new_faces=sum(r['new_face'] for r in rows),
                     bakes=sum(r['cloth']['bakes'] for r in rows),cloth=dict(Counter(r['cloth']['mode'] for r in rows)))
    dst=folder/(args.mode+'.json')
    dst.write_text(json.dumps(dict(summary=stats,models={r['code']:r for r in rows}),allow_nan=False,sort_keys=True,separators=(',',':'))+'\n')
    print(json.dumps(stats))
if __name__=='__main__':main()
