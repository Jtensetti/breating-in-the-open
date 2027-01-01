"""Merge the existing hash-bound V106 chain patch into the local wing guard.
The source baseline is consumed unchanged and is not copied at its public path."""
from pathlib import Path
import json,sys

EXPECTED='cc26a23eaff10f9eb0844c7f64937ca78ebc4167e4d2ecd94a5c796c8f267db6'
BASELINE_HASH='02eade3c7c1c9bec14366791bd4504e649fd31bddb62921301b511c5ab941e72'

def main():
    points_path,patch_path,target=map(Path,sys.argv[1:4])
    document=json.loads(points_path.read_text())
    patch=json.loads(patch_path.read_text())
    assert document['id']=='V106' and document['sha']==EXPECTED
    assert patch['id']=='V106' and patch['sha256']==EXPECTED
    assert patch['chain']==['fan4.L']
    points=patch['points']; triangles=[]
    for index,row in enumerate(patch['pairs']):
        assert len(row)==6 and all(0<=i<len(points) for i in row)
        a=row[:3]; b=row[3:]
        section=patch['sections'][0]
        triangles.append({'source_pair':index,'source_sections':section[:2],
            'triangles_a':[{'vertices':[points[i] for i in a]}],
            'triangles_b':[{'vertices':[points[i] for i in b]}]})
    document['patches']=triangles
    document['existing_baseline']={'path':'response/live/chain-patches/V106.json (existing branch baseline; consumed, not overwritten)','sha256':BASELINE_HASH,'chain':patch['chain'],'pair_count':len(patch['pairs']),'point_rows':len(points)}
    target.write_text(json.dumps(document,indent=2)+'\n')
    print(f"Merged {len(document['probes'])} point probes and {len(triangles)} exact baseline triangle pairs")

if __name__=='__main__': main()
