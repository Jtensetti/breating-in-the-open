"""Cross-check the exported performance, the earlier study and all review media."""
import argparse
import concurrent.futures
import json
import subprocess
from collections import Counter
from pathlib import Path
from ensemble import ROOT, LIVING, require, read_cast, glb_read, arr, np
from verify import verify, digest, read

def compare_pose(original,final):
    """Compare corresponding joint samples in local space, independent of vertex count."""
    def rotations(path):
        d,b,_=glb_read(path)
        a=next(v for v in d['animations'] if v['name']=='idle-loop')
        output={}
        for channel in a['channels']:
            target=channel['target']
            name=d['nodes'][target['node']]['name']
            if target['path']!='rotation' or name.split('.')[0] not in ('upper_arm','forearm','head','hand','chest'):
                continue
            sample=a['samplers'][channel['sampler']]
            output[name]=(arr(d,b,sample['input']).copy(),arr(d,b,sample['output']).astype(float))
        return output
    old,new=rotations(original),rotations(final)
    require(old.keys()==new.keys() and len(old)>=8,'Joint set '+final.name)
    change={}
    for name,(times,q) in new.items():
        prev_t,p=old[name]
        # Constant STEP channels on some old rigs are now fully articulated.
        # Compare on the new clock only if the two source samples agree.
        if len(prev_t)==2 and len(times)>2:
            require(np.allclose(p[0],p[1],atol=1.e-6) and
                    np.array_equal(times[[0,-1]],prev_t),final.name+' static channel '+name)
            p=np.broadcast_to(p[0],q.shape)
        else:
            require(np.array_equal(times,prev_t),final.name+' clock '+name)
        norm=np.linalg.norm(q,axis=1)*np.linalg.norm(p,axis=1)
        diff=2*np.rad2deg(np.arccos(np.clip(abs((q*p).sum(1))/norm,0.,1.)))
        change[name]=round(float(np.max(diff)),3)
    require(max(change.values())>.1 and change['head']>.01,'Missing pose change '+final.name)
    return change

def assess(args):
    folder,code,media=args
    model=folder/'rigged'/(code+'.glb')
    row=dict(rotation_delta_deg=compare_pose(ROOT/'rigged'/model.name,model))
    if media:
        path=folder/'clips'/(code+'.mp4')
        record=media
        require(digest(path)==record['clip'] and digest(model)==record['source'],code+' stale video')
        command=['ffprobe','-v','error','-select_streams','v:0','-count_frames','-threads','1',
                 '-show_entries','stream=width,height,duration,codec_name,nb_read_frames','-of','json',str(path)]
        process=subprocess.run(command,capture_output=True,check=True)
        require(not process.stderr,code+' decode failure')
        decoded=json.loads(process.stdout)['streams'][0]
        require(decoded['width']==800 and decoded['height']==480 and decoded['codec_name']=='h264'
                and int(decoded['nb_read_frames'])==record['frames']
                and abs(float(decoded['duration'])-record['duration'])<.01,code+' screen timing')
        row['frames']=record['frames']
    return code,row

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--media',action='store_true',help='Also decode every gallery clip')
    args=parser.parse_args()
    folder=args.folder
    counts=verify(folder)
    cast,old=read_cast()
    data=read(folder/'build.json')['models']
    require(set(data)==set(cast),'Roster')
    previous=set(read(LIVING/'evidence.json')['preserved_faces'])
    require(len(previous)==57 and previous=={k for k,m in data.items() if m['new_face']},'Face cohort')
    pattern=('stance','support','watch','turn','energy','left','right','lean_deg','chin_deg')
    directions={tuple(r[s] for s in pattern) for r in cast.values()}
    require(len(directions)==len({r['cue'] for r in cast.values()})==213,'Duplicate direction')
    for code,m in data.items():
        require(m['direction']==cast[code] and m['pose']['weight_side']==cast[code]['support']
                and m['pose']['cue']==cast[code]['cue'],code+' role')
        require(m['expression_tracks']>0 and m['prior']==old[code]['sha256']!=m['sha256']
                and m['acting']['min_bilateral_delta_mm']>0,code+' face')
    live=read(folder/'attention.json')
    require(not live['failures'] and live['actors'].keys()==cast.keys(),'Runtime test')
    runtime=live['counts']
    require(runtime['instances']==runtime['detaches']==426 and runtime['distinct_blink_pairs']==213
            and runtime['native_idle_checks']>0 and runtime['motion_samples']>0,'Attention coverage')
    video={}
    if args.media:
        video=read(folder/'clips/clips.json')
        require(video.keys()==cast.keys() and {p.stem for p in (folder/'clips').glob('*.mp4')}==set(cast),'Movies')
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        rows=dict(ex.map(assess,[(folder,k,video.get(k)) for k in sorted(cast)]))
    peak=[max(x['rotation_delta_deg'].values()) for x in rows.values()]
    counts.update(face_additions=len(previous),acting_directions=len(directions),
            min_peak_joint_change_deg=min(peak),median_peak_joint_change_deg=float(np.median(peak)),
            poses_by_support=dict(Counter(r['support'] for r in cast.values())),
            clips_decoded=len(video),frames_decoded=sum(r.get('frames',0) for r in rows.values()))
    report=dict(summary=counts,actors=rows,runtime=runtime,engine=read(folder/'godot.json')['counts'])
    (folder/'audit.json').write_text(json.dumps(report,indent=1)+'\n')
    print(json.dumps(counts))
if __name__=='__main__':main()
