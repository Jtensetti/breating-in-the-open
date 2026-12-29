"""Pack a native ward survey and the field atlas reader into one offline file."""
import argparse
import base64
import json
import math
from pathlib import Path
import struct


def validate(row):
    name = row['name']
    if len(row['heights']) != 241 * 241:
        raise ValueError(f"{name} has an incomplete height field")
    if len(row['lots']) != 7 or len(row['load']) != 4 or row['hall'] != row['lots'][0]['name']:
        raise ValueError(f"{name} has incomplete ground plans")
    people = [a for a in row['actors'] if a['kind'] == 'person']
    yard = [a for a in row['actors'] if a['site'] == 'yard']
    if not any(a['kind'] == 'enemy' for a in row['actors']):
        raise ValueError(f"{name} has no outcrop patrol")
    if (len(people) != 4 or any(not a['saying'] for a in people)
            or sum(a['kind'] == 'person' and a['saying'] == row['saying'] for a in yard) != 1
            or sum(a['kind'] == 'mount' and a['name'] == row['mount'] for a in yard) != 2):
        raise ValueError(f"{name} has lost a voice or a local mount")
    run, levels, times = row['water'], row['levels'], row['elapsed']
    if not row['river']:
        if run or levels or times or row['bridge'] or row['bridgePoly']:
            raise ValueError(f"{name} has an orphaned crossing")
        return
    if (len(run) < 3 or len(run) != len(levels) or not row['source'] or not row['mouth']
            or not row['bridge'] or not row['bridgePoly']
            or not any(math.dist(row['bridge'], p) < 0.01 for p in run)
            or levels[0] <= 0 or levels[-1] != 0 or any(a < b for a, b in zip(levels, levels[1:]))
            or len(times) != 8 * (len(run) - 1) + 1 or times[0] != 0
            or any(a >= b for a, b in zip(times, times[1:]))):
        raise ValueError(f"{name} has an incomplete downstream profile")


def build(wards):
    if [row['i'] for row in wards] != list(range(12)):
        raise ValueError("Expected the twelve wards in survey order")
    wards = [dict(row) for row in wards]
    for row in wards:
        validate(row)
        samples = row.pop('heights')
        # Centimetres relative to the minimum. Keep the two-metre sample
        # spacing even for the magnified views of the cargo and doorways.
        row['base'] = min(samples)
        encoded = struct.pack('<58081H', *(h - row['base'] for h in samples))
        row['relief'] = base64.b64encode(encoded).decode('ascii')
    source = Path(__file__).with_name('ward_reader.html').read_text(encoding='utf-8')
    for row in wards:
        if (' ' + row['sayingKey'] + ': [') not in source:
            raise ValueError(f"Missing field note for {row['name']}")
    data = json.dumps(wards, ensure_ascii=False, allow_nan=False, separators=(',', ':'))
    return source.replace('/*SURVEY*/[]', data.replace('<', r'\u003c'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('survey', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if args.output.suffix.lower() != '.html' or args.output.resolve() == Path(__file__).with_name('ward_reader.html').resolve():
        parser.error('Choose a separate .html output')
    atlas = build(json.loads(args.survey.read_text(encoding='utf-8')))
    args.output.write_text(atlas, encoding='utf-8')


if __name__ == '__main__':
    main()
