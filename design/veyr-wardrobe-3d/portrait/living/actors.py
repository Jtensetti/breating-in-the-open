"""Rebuild or independently inspect the Veyr living close variants."""
from pathlib import Path
import argparse, concurrent.futures, hashlib, json, os, sys, tempfile
from collections import Counter
import numpy as np
ROOT=Path(os.environ.get('VEYR_ROOT',Path(__file__).resolve().parents[2])).resolve()
sys.path.extend(str(ROOT/p) for p in ('portrait/hero','portrait/studies/v115'))
from build import arr,glb_read,pad,pack
from snowdrift import compile_study
import expression, pose, cloth, finish

def require(test,reason):
    if not test:raise ValueError(reason)

def base_hash(d,b,original):
    h=hashlib.sha256()
    for skin in d['skins']:
        h.update(arr(d,b,skin['inverseBindMatrices']).tobytes())
        h.update(str(skin['joints']).encode())
    for a in d['animations']:
        if a['name']=='idle-loop':continue
        old=next(v for v in original['animations'] if v['name']==a['name'])
        count=len(old['channels'])
        h.update(a['name'].encode()); h.update(json.dumps(a['channels'][:count],sort_keys=True).encode())
        for ch in a['channels'][count:]:
            sample=a['samplers'][ch['sampler']]
            require(ch['target']['path']=='weights' and not arr(d,b,sample['output']).any(),'non-neutral action')
        for s in a['samplers'][:len(old['samplers'])]:
            h.update(s.get('interpolation','LINEAR').encode())
            for kind in ('input','output'):h.update(arr(d,b,s[kind]).tobytes())
    return h.hexdigest()

def inspect(source,path,code):
    initial,raw,s1=glb_read(source)
    record=finish.tables()[0][code]
    require(s1==record['sha256'],'source revision '+code)
    d,b,s2=glb_read(path)
    require(initial['nodes']==d['nodes'] and base_hash(initial,raw,initial)==base_hash(d,b,initial),'skeleton or non-idle motion changed')
    require([a['name'] for a in initial['animations']]==[a['name'] for a in d['animations']] and len(d['animations'])==5,'clip list')
    require(len(d['skins'])==1,'one rig')
    bones=len(d['skins'][0]['joints'])
    tri=vert=surfaces=morphs=0
    for mi,m in enumerate(d['meshes']):
        for pi,p in enumerate(m['primitives']):
            a={k:arr(d,b,v) for k,v in p['attributes'].items()}
            x=a['POSITION']; faces=arr(d,b,p['indices']).reshape(-1,3)
            require(all(len(v)==len(x) and np.isfinite(v).all() for v in a.values()),'attribute')
            require(faces.max()<len(x) and a['JOINTS_0'].max()<bones,'indices')
            require(np.min(a['WEIGHTS_0'])>=0 and np.abs(a['WEIGHTS_0'].sum(1)-1).max()<2e-5,'weight')
            require(np.abs(np.linalg.norm(a['NORMAL'],axis=1)-1).max()<.01,'normal')
            l,r,t=x[faces.T]
            require(np.linalg.norm(np.cross(r-l,t-l),axis=1).min()>1e-14,'degenerate '+m['name'])
            tri+=len(faces);vert+=len(x);surfaces+=1
            targets=p.get('targets',[])
            if targets:
                require(len(targets)==len(m['weights'])==len(m['extras']['targetNames']),'shape list')
                for ti,target in enumerate(targets):
                    delta=arr(d,b,target['POSITION'])
                    require(delta.shape==x.shape and np.isfinite(delta).all(),'shape format')
                    if 'targets' in initial['meshes'][mi]['primitives'][pi]:
                        # Hood clearance can span much more than a face. It must remain identical.
                        prev=initial['meshes'][mi]['primitives'][pi]['targets'][ti]
                        require(prev.keys()==target.keys() and all(np.array_equal(arr(initial,raw,prev[k]),arr(d,b,v)) for k,v in target.items()),'authored shape')
                    else:require(np.abs(delta).max()<.05,'face shape')
                morphs+=len(targets)
    require(tri<=18000,'over 18k')
    clip=next(a for a in d['animations'] if a['name']=='idle-loop')
    tracks=0
    for ch in clip['channels']:
        sampler=clip['samplers'][ch['sampler']]
        times=arr(d,b,sampler['input']).ravel();keys=arr(d,b,sampler['output']).reshape(len(times),-1)
        require(np.isfinite(keys).all() and np.isfinite(times).all() and np.all(np.diff(times)>0),'key data')
        if ch['target']['path']=='weights':
            m=d['meshes'][d['nodes'][ch['target']['node']]['mesh']]
            if 'Blink' not in m['extras']['targetNames'] and 'HalfSmile' not in m['extras']['targetNames']:continue
            tracks+=1
            require(len(m['weights'])==keys.shape[1] and np.array_equal(keys[0],keys[-1]),'shape loop')
            require(keys.min()>=0 and keys.max()<=1.00001 and np.ptp(keys,axis=0).min()>.01 and np.ptp(keys,axis=0).max()>.4,'flat expression')
            if 'Blink' in m['extras']['targetNames']:require(keys[:,0].max()>.99,'blink')
        if ch['target']['path']=='rotation':
            require(np.abs(np.linalg.norm(keys,axis=1)-1).max()<.001,'rotation')
    for a in d['animations']:
        if a['name']=='idle-loop':continue
        origin=next(v for v in initial['animations'] if v['name']==a['name'])
        require(len(a['channels'])==len(origin['channels'])+tracks,'face reset count')
    require(s1!=s2,'unchanged variant')
    return dict(code=code,people=record['people'],faction=record['faction'],sha256=s2,source=s1,
                vertices=vert,triangles=tri,surfaces=surfaces,bones=bones,morphs=morphs,
                expression_tracks=tracks,bytes=path.stat().st_size)

def build_job(job):
    source,out,code,check=job
    original=source/(code+'.glb')
    final=out/(code+'.glb')
    if check:return inspect(original,final,code)
    require(original.resolve()!=final.resolve(),'never overwrite a source')
    d,b,sha=glb_read(original)
    require(sha==finish.tables()[0][code]['sha256'],'source digest '+code)
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        path=Path(tmp)/final.name
        if code=='V115':
            compile_study(original,path)
            d,b,_=glb_read(path)
        buf=bytearray(pad(b))
        body=pose.apply(d,buf,code)
        garment=cloth.apply(d,buf,code,ROOT)
        face=expression.apply(d,buf,code)
        paint=finish.apply(d,buf,code) if code!='V115' else dict(driver=True,tiles=4,tail_cutouts=314)
        d['asset']['generator']='Veyr / Living wardrobe 1'
        pack(d,buf,path)
        report=inspect(original,path,code)
        require(report['expression_tracks']==face['tracks'],'expression channels')
        report.update(pose=body,cloth=garment,face=face,finish=paint)
        path.replace(final)
    return report

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=('build','check'))
    parser.add_argument('out',type=Path)
    parser.add_argument('ids',nargs='*')
    parser.add_argument('--source',type=Path,default=ROOT/'rigged')
    parser.add_argument('--jobs',type=int,default=4)
    args=parser.parse_args()
    require(__debug__,'run with assertions enabled')
    records=finish.tables()[0]
    codes=sorted(args.ids or records)
    require(len(set(codes))==len(codes) and set(codes)<=set(records),'invalid or duplicate ID')
    require(len(records)==213 and len(set(x['people'] for x in records.values()))==8,'roster')
    folder=args.out/'rigged'
    require(not args.out.resolve().is_relative_to((ROOT/'rigged').resolve()) and folder.resolve()!=args.source.resolve(),'choose a separate output directory')
    folder.mkdir(parents=True,exist_ok=True)
    jobs=[(args.source,folder,k,args.mode=='check') for k in codes]
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.jobs) as ex:
        data=list(ex.map(build_job,jobs,chunksize=3))
    stats=dict(count=len(data),min_triangles=min(r['triangles'] for r in data),
               max_triangles=max(r['triangles'] for r in data),expressions=sum(bool(r['expression_tracks']) for r in data),
               people=dict(Counter(r['people'] for r in data)),factions=dict(Counter(r['faction'] for r in data)))
    if args.mode=='build':
        stats.update(cloth=dict(Counter(r['cloth']['mode'] for r in data)),bakes=sum(r['cloth']['bakes'] for r in data),
                     faces=dict(Counter(r['face']['face'] for r in data)),stances=dict(Counter(r['pose']['weight_side'] for r in data)))
    else:
        manifest=json.loads((args.out/'build.json').read_text())['models']
        require(all(all(manifest[r['code']][k]==v for k,v in r.items()) for r in data),'manifest mismatch')
    total={'summary':stats,'models':{r['code']:r for r in data}}
    report=args.out/(args.mode+'.json')
    report.write_text(json.dumps(total,sort_keys=True,allow_nan=False,separators=(',',':'))+'\n')
    print(json.dumps(stats))
if __name__=='__main__':main()
