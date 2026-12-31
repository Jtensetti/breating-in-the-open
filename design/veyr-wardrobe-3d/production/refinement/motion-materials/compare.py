"""Summarize fresh binding and playback checks against Motion 03's per-actor probe."""
import argparse
import hashlib
import json
from pathlib import Path


def main():
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path)
    parser.add_argument('--motion', type=Path, default=Path('portrait/motion'))
    args = parser.parse_args()
    out = args.out
    build = json.loads((out / 'build.json').read_text())
    baseline = json.loads((args.motion / 'godot.json').read_text())
    replay = json.loads((out / 'playback.json').read_text())
    weather = json.loads((out / 'bindings.json').read_text())
    assert replay['ok'] and baseline['ok'] and not replay['failures'] and not weather['errors']
    assert baseline['engine'] == replay['engine'] == weather['engine']
    assert build['actors'].keys() == replay['actors'].keys() == weather['models'].keys()
    assert len(build['actors']) == 42
    actors = {}
    for code, row in build['actors'].items():
        digest = hashlib.sha256((out / 'rigged' / (code + '.glb')).read_bytes()).hexdigest()
        assert digest == row['output_sha256']
        check = replay['actors'][code]
        assert check == baseline['actors'][code] and len(check['clips']) == 10, code
        assert weather['models'][code]['families'] == row['families']
        actors[code] = dict(motion=row['motion_sha256'], output=digest, sections=row['sections'],
                            bindings=weather['models'][code], clips=len(check['clips']))
    summary = dict(engine=replay['engine'], packed=build['totals'], playback=replay['counts'],
                   playback_equal_to_source=len(actors), materials=weather['counts'],
                   material_checks=weather['checks'], cache=weather['cache'], actors=actors)
    (out / 'evidence.json').write_text(json.dumps(summary, indent=2, sort_keys=True) + '\n')
    print(f'{len(actors)} matching performances, {weather["checks"]} material checks')


if __name__ == '__main__':
    main()
