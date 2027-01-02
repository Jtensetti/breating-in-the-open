"""Record a reviewed export and check the same bytes in Python and Godot.

Usage: python3 production/register_rig.py 712 722 ...
A record establishes a rigged candidate. The signed-off stages are separate.
"""
from pathlib import Path
import json
import os
import shutil
import subprocess
import sys
import tempfile

from run import ROOT, HERE, PLATE, read, digest
from validate_rig import check


def record(ids):
    if not ids or len(ids) != len(set(ids)) or not set(ids) <= set(PLATE):
        raise SystemExit('Specify unique plate IDs from the wardrobe')
    reports = {}
    with tempfile.TemporaryDirectory() as tmp:
        for code in ids:
            source = ROOT/'rigged'/(code+'.glb')
            target = Path(tmp)/source.name
            shutil.copyfile(source, target)
            result = check(target)
            if result['errors']:
                raise ValueError((code, result['errors']))
            result.pop('file')
            if code == 'V108':
                images = [ROOT/'rigged/evidence/V108'/f for f in ('V108-poses.png', 'contacts.json')]
                if not read(images[1]).get('pose_sheet'):
                    raise ValueError('Missing re-import review for V108')
            else:
                images = [HERE/'poses'/(code+ext) for ext in ('.png','.json')]
                if set(read(images[1])) != set(result['clips']):
                    raise ValueError('Pose coverage does not match the export for '+code)
            if code in ('V115','V315','V415'):
                tables = HERE/'poses/tables.json'
                test = read(tables)[code]
                if test['action'] not in result['clips'] or any(test['intersections'].values()):
                    raise ValueError('Check the furniture clearances for '+code)
                images.append(tables)
                if code == 'V315':
                    images.append(HERE/'poses/V315-candle.png')
            evidence = {str(f.relative_to(ROOT)):digest(f) for f in images}
            evidence[str(source.relative_to(ROOT))] = digest(target)
            reports[code] = dict(validator=result, sha256=evidence)
        smoke = subprocess.run([os.environ.get('GODOT','godot'),'--headless','--script',
                                str(ROOT/'rig_smoke.gd'),'--',tmp], capture_output=True, text=True)
        print(smoke.stdout)
        if smoke.returncode or f'Checked {len(ids)} files. Failures: 0' not in smoke.stdout:
            raise RuntimeError(smoke.stderr)
        for code, report in reports.items():
            line, = [l for l in smoke.stdout.splitlines() if l.startswith(code+'.glb  ')]
            if digest(ROOT/'rigged'/(code+'.glb')) != report['sha256']['rigged/'+code+'.glb']:
                raise ValueError('Export changed during tests for '+code)
            report['godot'] = line
    output = HERE/'rigs'
    output.mkdir(exist_ok=True)
    for code, report in reports.items():
        (output/(code+'.json')).write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')


if __name__ == '__main__':
    record(sys.argv[1:])
