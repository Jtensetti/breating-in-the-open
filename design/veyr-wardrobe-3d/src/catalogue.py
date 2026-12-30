"""Refresh the machine-readable design catalogue after building all eight studies."""
from pathlib import Path
import json

root = Path(__file__).resolve().parents[1]
cast = [
    ('V108','Bearfolk','Skeld Watch','Skeld'),
    ('V110','Knytlings','Skeld Watch','Skeld'),
    ('V207','Foxfolk','Stormkin','Tavara'),
    ('V214','Birdfolk','Stormkin','Tavara'),
    ('V303','Wingfolk','Hearthbound','Kharoven'),
    ('V304','Shadowfolk','Hearthbound','Kharoven'),
    ('142','Elves','Merefolk','Merrowen'),
    ('V405','Hornfolk','Merefolk','Merrowen'),
]

records = []
for code,people,faction,place in cast:
    data = json.loads((root.parent/'work'/f'{code}.json').read_text(encoding='utf-8'))
    assert data['code'] == code
    module = code.lower() if code.startswith('V') else 'm'+code
    records.append(dict(**data,people=people,faction=faction,region=place,
                        reference=f'../veyr-wardrobe/plates/{code}.md',
                        blender=f'blend/{code}.blend',glb=f'glb/{code}.glb',
                        views=f'renders/{code}.png',source=f'src/{module}.py'))
(root/'catalog.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
