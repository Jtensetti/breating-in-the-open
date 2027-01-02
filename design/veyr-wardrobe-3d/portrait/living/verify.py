"""Cross-check a complete close study against its source rigs and review evidence."""
from hashlib import sha256
from pathlib import Path
import argparse
import json
import re

HERE = Path(__file__).resolve().parent
WARDROBE = HERE.parents[1]
SKILLS = ('character-design', 'fur-grooming', 'facial-animation',
          'cloth-simulation', 'material-library', 'character-audit')


def require(ok, label):
    if not ok:
        raise ValueError(label)


def verify_guides(repo):
    for topic in SKILLS:
        name = 'veyr-'+topic
        path = Path('skills') / name / 'SKILL.md'
        canonical = (repo/'.agents'/path).read_bytes()
        require(canonical == (repo/'.claude'/path).read_bytes(), 'Skill mirror '+name)
        text = canonical.decode('utf-8')
        require(text.startswith('---\nname: '+name+'\ndescription: >-\n  Use '), name)
        require('\n---\n\n# ' in text and 'actors.py' in text, 'Missing instructions '+name)
        for script in re.findall(r'portrait/living/([a-z_]+\.(?:gd|py|md))', text):
            require((HERE/script).is_file(), 'Missing tool in '+name+' '+script)
    return len(SKILLS)


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def verify(folder):
    bindings = {}
    for p in (WARDROBE/'materials/bindings').glob('close-*.json'):
        values = read(p)['assets']
        require(not set(values).intersection(bindings), 'Duplicate source binding')
        bindings.update(values)
    ids = set(bindings)
    require(len(ids)==213 and len({v['people'] for v in bindings.values()})==8
            and len({v['faction'] for v in bindings.values()})==4, 'Source roster')
    build, check, feet, cloth, godot = (read(folder/(s+'.json'))
        for s in ('build','check','feet','cloth','godot'))
    views = read(folder/'views/views.json')
    contacts = {r['code']:r for r in feet['models']}
    for key, rows in (('build',build['models']), ('check',check['models']),
                      ('feet',contacts), ('cloth',cloth['models']), ('Godot',godot['actors']),
                      ('views',views), ('images',{f.stem for f in (folder/'views').glob('*.jpg')}),
                      ('rigs',{f.stem for f in (folder/'rigged').glob('*.glb')})):
        require(set(rows)==ids, key+' ID mismatch '+str(set(rows)^ids))
    require(feet['passed']==feet['total']==len(feet['models'])==213 and not feet['errors']
            and feet['limit_mm']==0.1 and feet['max_mm']<=0.1, 'Support motion')
    require(cloth['hz']==120 and not godot['failures'], 'Textiles or engine')
    expressions = 0
    for code in sorted(ids):
        row = build['models'][code]
        original = WARDROBE/'rigged'/(code+'.glb')
        model = folder/'rigged'/(code+'.glb')
        require(row['source']==bindings[code]['sha256']==digest(original)
                ==cloth['models'][code]['source_sha256'], code+' input')
        require(row['sha256']==views[code]['source']==digest(model)!=row['source']
                and row['bytes']==model.stat().st_size, code+' export')
        require(views[code]['sheet']==digest(folder/'views'/(code+'.jpg')), code+' image')
        require(row['triangles']<=18000 and row['pose']['changed_tracks']>0
                and contacts[code]['passed'] and contacts[code]['max_mm']<=0.1, code+' geometry')
        require(all(row[k]==v for k,v in check['models'][code].items()), code+' reinspection')
        require(all(cloth['models'][code][k]==v for k,v in row['cloth'].items()), code+' cloth')
        scene = godot['actors'][code]
        animated = row['expression_tracks']>0
        require(scene['bones']==row['bones'] and bool(scene['shapes'].get('Blink'))==animated,
                code+' rig')
        if animated:
            require(scene['blink_peak']>.99 and scene['gaze_peak']>.01
                    and scene['shapes']['LookLeft']==scene['shapes']['LookRight']>0, code+' acting')
            expressions += 1
    counts = godot['counts']
    require(counts['models']==213 and counts['clips']==1065 and counts['poses']==1065*25
            and counts['face_models']==expressions==counts['blink_models']
            and counts['reset_transitions']==expressions*8
            and counts['reset_tracks']==4*counts['idle_tracks'], 'Engine coverage')
    return dict(models=len(ids), paired_views=len(views), expression_models=expressions,
                clips=counts['clips'], reset_transitions=counts['reset_transitions'],
                max_contact_delta_mm=feet['max_mm'], cloth=cloth['counts'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path, nargs='?', help='Complete output directory')
    args = parser.parse_args()
    result = dict(mirrored_skills=verify_guides(HERE.parents[3]))
    if args.folder:
        result.update(verify(args.folder))
    print(json.dumps(result, indent=2))
