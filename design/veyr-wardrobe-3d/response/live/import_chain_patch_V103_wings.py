"""Merge the existing hash-bound V103 chain patch into the local wing guard.
The source baseline is consumed unchanged and is not copied at its public path."""
from pathlib import Path
import json,sys

EXPECTED='c42ef678bf8945ee9477df6daefd12bd4381d641927e46a3124307420ee69ec0'
BASELINE_HASH='1df497d1ce5e0f217e9b64841f421f2bdbf1224e19b8728a96905aabb1e98eb5'

def main():
    points_path,patch_path,target=map(Path,sys.argv[1:4])
    document=json.loads(points_path.read_text())
    patch=json.loads(patch_path.read_text())
    assert document['id']=='V103' and document['sha']==EXPECTED
    assert patch['id']=='V103' and patch['sha256']==EXPECTED
    assert patch['chain']==['fore_root.L','fore_mid.L','fore_tip.L']
    points=patch['points']; triangles=[]
    for index,row in enumerate(patch['pairs']):
        assert len(row)==6 and all(0<=i<len(points) for i in row)
        a=row[:3]; b=row[3:]
        section=patch['sections'][index]
        triangles.append({'source_pair':index,'source_sections':section[:2],
            'triangles_a':[{'vertices':[points[i] for i in a]}],
            'triangles_b':[{'vertices':[points[i] for i in b]}]})
    document['patches']=triangles
    document['existing_baseline']={'path':'response/live/chain-patches/V103.json (existing branch baseline; consumed, not overwritten)','sha256':BASELINE_HASH,'chain':patch['chain'],'pair_count':len(patch['pairs']),'point_rows':len(points)}
    target.write_text(json.dumps(document,indent=2)+'\n')
    print(f"Merged {len(document['probes'])} point probes and {len(triangles)} exact baseline triangle pair")

if __name__=='__main__': main()
