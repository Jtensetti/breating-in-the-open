"""Merge the eleven memory-bounded 821 audit partitions and enforce acceptance."""
from pathlib import Path
import json,sys

def main():
    args=sys.argv[1:]; dst=Path(args[-1]); src=[Path(p) for p in args[:-1]]
    assert len(src)==11
    docs=[json.loads(p.read_text()) for p in src]
    first=docs[0]
    assert sorted(i for d in docs for i in d['partial_moving_indices'])==list(range(11))
    for d in docs:
        for k in ('id','scenario','sha256','hz','poses','clip_frames','flags','backoffs','unsafe_base'):
            assert d[k]==first[k],k
    out={k:v for k,v in first.items() if k not in ('moving_sections','pairs','pair_pose_count','partial_moving_indices')}
    out['moving_sections']={};out['pairs']={};out['pair_pose_count']=0
    for d in docs:
        overlap=set(out['pairs'])&set(d['pairs']);assert not overlap,overlap
        out['moving_sections'].update(d['moving_sections']);out['pairs'].update(d['pairs']);out['pair_pose_count']+=d['pair_pose_count']
    assert len(out['moving_sections'])==11 and len(out['pairs'])==308 and out['pair_pose_count']==308*out['poses']
    introduced={k:v['introduced'] for k,v in out['pairs'].items() if v['introduced']}
    if out['scenario'] not in ('unguarded','point-only'):
        assert not out['unsafe_base'] and not introduced
        if out['scenario']!='still':assert all(v['over_0_1mm']>0 for v in out['moving_sections'].values())
    dst.write_text(json.dumps(out,indent=2)+'\n')
    print('MERGED',out['scenario'],out['poses'],'poses',out['pair_pose_count'],'pair-poses','introduced',introduced)
if __name__=='__main__':main()
