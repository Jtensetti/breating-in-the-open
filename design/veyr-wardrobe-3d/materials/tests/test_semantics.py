"""Run after generating the library with python tests/test_semantics.py."""
import json
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from wardrobe_semantics import EXTRA_SPECS, refine


class MaterialSemantics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.assets = {}
        for file in sorted((HERE / 'bindings').glob('close*.json')):
            for code, asset in json.loads(file.read_text())['assets'].items():
                if code in cls.assets:
                    raise ValueError(f'Duplicate plate {code}')
                cls.assets[code] = asset

    def test_inventory(self):
        self.assertEqual(len(self.assets), 213)
        for family, spec in EXTRA_SPECS.items():
            self.assertEqual(len(spec), 14, family)
            self.assertTrue((HERE / 'maps' / (spec[0] + '.png')).is_file(), family)
            self.assertTrue(all(0 <= v <= 1 for v in spec[1:12]), family)
            self.assertGreater(spec[-1], 0, family)

    def test_examples(self):
        for code, name, family, policy in [
            ('721', 'Red brush with ivory tip', 'fur_fox', 'semantic'),
            ('V307', 'Left bare treadle paw', 'fur_fox', 'semantic'),
            ('V425', 'Left ermine tips', 'fur_trim', 'semantic'),
            ('V117', 'Left inner leaves', 'foliage', 'semantic'),
            ('V117', 'Right forks', 'wood', 'semantic'),
            ('V116', 'Right pauldron 1', 'ceramic', 'semantic'),
            ('V101', 'Left hand', 'hard_shell', 'semantic'),
            ('V101', 'Right hand', 'skin', 'semantic'),
            ('V121', 'Right palm', 'skin', 'semantic'),
            ('V121', 'Left palm', 'metal', 'standard-metal'),
            ('841', 'Offset front and chest', 'silk', 'semantic'),
            ('711', 'Seat and fly', 'linen', 'source-reviewed'),
            ('V110', 'Twin inspection lenses', 'composite', 'mixed-review'),
        ]:
            with self.subTest(code=code, name=name):
                rows = self.assets[code]['meshes'][name]
                self.assertIn((family, policy), [(r[1], r[3]) for r in rows])

    def test_no_forced_fallbacks(self):
        for code, asset in self.assets.items():
            for name, rows in asset['meshes'].items():
                for source, family, tiles, status in rows:
                    if source == 'Hardware':
                        self.assertEqual(family, 'metal', (code, name))
                    elif source != 'Dyed surfaces':
                        self.assertEqual(status, 'preserve-authored', (code, name))
                    if status in ('unresolved-review', 'mixed-review', 'review-emissive-intent'):
                        self.assertEqual(tiles, 0, (code, name))
                        self.assertIn(family, ('composite', 'neutral'))

    def test_unknown_names_and_protected_slots(self):
        for source, name, family, policy in [
            ('Hardware', 'Left hand', 'metal', 'standard-metal'),
            ('Refractive', 'Left hand', 'glass', 'preserve-authored'),
            ('Dyed surfaces', 'Unknown ivory shirt fragment', 'neutral', 'unresolved-review'),
            ('Dyed surfaces', 'Left hand', 'composite', 'mixed-review'),
        ]:
            self.assertEqual(refine('V101', name, {'name': source}, 'Elves', family, policy),
                             (family, policy))


if __name__ == '__main__':
    unittest.main()
