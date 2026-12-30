"""Merge freshly measured Blender assets without rebuilding earlier batches."""
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
PLATES = json.loads((ROOT/'production'/'plates.json').read_text(encoding='utf-8'))
PLATE = {p['id']:p for p in PLATES}
if len(PLATE)!=213 or len(PLATES)!=len(PLATE):
    raise ValueError('Expected the 213 distinct IDs of the wardrobe atlas')


def record(code):
    p=PLATE[code]
    data=json.loads((ROOT.parent/'work'/f'{code}.json').read_text(encoding='utf-8'))
    if data['code']!=code or data['title']!=p['title']:
        raise ValueError('Wrong Blender build for '+code)
    module=code.lower() if code[0].isalpha() else 'm'+code
    result=dict(**data,people=p['people'],faction=p['faction'],region=p['region'],
                reference='../veyr-wardrobe/'+p['page'],
                blender=f'blend/{code}.blend',glb=f'glb/{code}.glb',
                views=f'renders/{code}.png',source=f'src/{module}.py')
    for key in ('blender','glb','views','source'):
        if not (ROOT/result[key]).is_file():
            raise FileNotFoundError(result[key])
    return result


def update(codes):
    path=ROOT/'catalog.json'
    rows=json.loads(path.read_text(encoding='utf-8')) if path.exists() else []
    by_id={r['code']:r for r in rows}
    if len(by_id)!=len(rows) or not set(by_id)<=set(PLATE):
        raise ValueError('Unknown or repeated ID in existing catalogue')
    for code in codes:
        by_id[code]=record(code)
    path.write_text(json.dumps(list(by_id.values()),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    codes=sys.argv[1:] or [c for c in PLATE if (ROOT.parent/'work'/f'{c}.json').is_file() and (ROOT/'blend'/f'{c}.blend').is_file()]
    if not codes:raise SystemExit('Specify at least one newly built plate')
    update(codes)
