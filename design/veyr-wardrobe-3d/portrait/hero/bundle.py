"""Pack by faction. Verify every extracted byte against a passing audit and the manifest."""
from pathlib import Path
import argparse, json, hashlib, zipfile

def sha(buf):
    return hashlib.sha256(buf).hexdigest()

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('models',type=Path)
    parser.add_argument('audit',type=Path)
    parser.add_argument('dest',type=Path)
    parser.add_argument('--bindings',type=Path,default=Path(__file__).resolve().parents[2]/'materials'/'bindings')
    args=parser.parse_args()
    args.dest.mkdir(exist_ok=True,parents=True)
    metadata=(args.models/'portrait.json').read_bytes()
    audit=json.loads(args.audit.read_text())
    if audit['manifest_sha256']!=sha(metadata) or audit['failed'] or audit['models']!=213:
        raise ValueError('Missing complete passing audit')
    manifest=json.loads(metadata)
    records={m['code']:m for m in manifest['models']}
    roster={}
    for path in sorted(args.bindings.glob('close-*.json')):
        roster.update(json.loads(path.read_text())['assets'])
    if len(records)!=213 or len(manifest['models'])!=213 or set(records)!=set(roster):
        raise ValueError('Non-unique or missing plates')
    archive_index={}
    for faction in sorted(set(r['faction'] for r in roster.values())):
        subset=[m for k,m in records.items() if roster[k]['faction']==faction]
        dst=args.dest/('Veyr-'+faction.replace(' ','-')+'-Portraits.zip')
        info="""VEYR   /   PORTRAITS
%s   ·   %d animated characters

Open each GLB with a glTF 2.0 viewer, Blender or Godot. Every character
includes the original five clips. Choose idle-loop for a standing inspection.
The GLBs contain their textures. Dynamic weather and wind require separate
Godot scripts in the wardrobe portrait directory of the design branch.
The subset manifest gives SHA-256 digests, triangle costs and source IDs.
This optional close inspection set has higher geometry and memory costs.
Keep the regular gameplay rigs for crowds. Review at target resolution
and in motion before use. These are development assets.

Source project  Jtensetti/breating-in-the-open
Branch          design/veyr-kit-1.5.1
Source revision eb533c30c5f2c917e50523ef5131e59754091f85
Atlas           design/veyr-wardrobe/catalog.json
Tools           design/veyr-wardrobe-3d/portrait/
"""%(faction,len(subset))
        with zipfile.ZipFile(dst,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=3) as z:
            z.writestr('README.txt',info)
            z.writestr('portrait.json',json.dumps(dict(manifest,models=subset),indent=1)+'\n')
            for r in subset:
                name=r['code']+'.glb'
                data=(args.models/name).read_bytes()
                if sha(data)!=r['sha256'] or r['source_sha256']!=roster[r['code']]['sha256']:
                    raise ValueError(name)
                z.writestr(name,data)
        with zipfile.ZipFile(dst,'r') as z:
            packed=json.loads(z.read('portrait.json'))['models']
            if packed!=subset or len(z.namelist())!=len(subset)+2:raise ValueError('Archive manifest')
            for r in packed:
                if sha(z.read(r['code']+'.glb'))!=r['sha256']:raise ValueError(r['code'])
        archive_index[dst.name]=dict(models=len(subset),bytes=dst.stat().st_size,sha256=sha(dst.read_bytes()))
        print(dst.name,len(subset),dst.stat().st_size,flush=True)
    (args.dest/'bundles.json').write_text(json.dumps(archive_index,indent=2)+'\n')

if __name__=='__main__':main()
