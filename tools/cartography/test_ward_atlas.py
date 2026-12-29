"""Small malformed surveys must fail before an incorrect chart is written."""
import base64
import json
import struct
import unittest

from ward_atlas import build, validate


def district(i=0):
    return {
        'i': i, 'name': 'Test island', 'heights': [-320, 600] + [10] * (241 * 241 - 2),
        'hall': 'Test hall', 'lots': [{'name': 'Test hall'}] * 7, 'load': [[0, 0]] * 4,
        'saying': 'An old mark reads </script>', 'sayingKey': 'yard_peat',
        'mount': 'Gullump', 'actors': [
            {'kind': 'person', 'site': 'street', 'saying': 'Hello'} for _ in range(3)
        ] + [
            {'kind': 'person', 'site': 'yard', 'saying': 'An old mark reads </script>'},
            {'kind': 'mount', 'site': 'yard', 'name': 'Gullump'},
            {'kind': 'mount', 'site': 'yard', 'name': 'Gullump'},
            {'kind': 'enemy', 'site': 'outcrop'},
        ],
        'river': 'Stream', 'source': 'Spring', 'mouth': 'Sea',
        'water': [[0, 0], [1, 1], [1, 2]], 'bridge': [1, 1], 'bridgePoly': [[1, 1]] * 4,
        'levels': [10, 4, 0], 'elapsed': list(range(17)),
    }


class Plates(unittest.TestCase):
    def test_round_trip_negative_floor_and_dialogue(self):
        wards = [district(i) for i in range(12)]
        atlas = build(wards)
        self.assertEqual(atlas.count('</script>'), 1)
        data = atlas.split('const wards = ', 1)[1].split(';\n', 1)[0]
        first = json.loads(data)[0]
        self.assertEqual(first['saying'], wards[0]['saying'])
        raw = base64.b64decode(first['relief'])
        heights = [v + first['base'] for v, in struct.iter_unpack('<H', raw)]
        self.assertEqual(heights, wards[0]['heights'])

    def test_dry_ground(self):
        site = district()
        site.update(river='', water=[], levels=[], elapsed=[], bridge=None, bridgePoly=None)
        validate(site)
        site['bridge'] = [1, 1]
        with self.assertRaises(ValueError):
            validate(site)

    def test_broken_channel(self):
        for changes in ({'levels': [1, 2, 0]}, {'levels': [10, 1, 1]}, {'elapsed': [0] * 17},
                        {'elapsed': [0, 1]}, {'source': ''}, {'bridge': [5, 6]}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                validate({**district(), **changes})

    def test_incomplete_mapping(self):
        for changes in ({'actors': []}, {'heights': []}, {'lots': []}, {'mount': 'Skerrick'},
                        {'actors': district()['actors'][1:]}, {'load': []}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                validate({**district(), **changes})
        with self.assertRaises(ValueError):
            build([district(3)] * 12)
