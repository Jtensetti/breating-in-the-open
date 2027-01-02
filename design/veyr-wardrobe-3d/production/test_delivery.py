"""Small regressions for the exported UV checks, independent of Blender."""
import unittest

from check_delivery import check_uv


class UvTests(unittest.TestCase):
    uv = [(0., 0.), (1., 0.), (0., 1.)]
    indices = [(0,), (1,), (2,)]

    def test_mirrored_island(self):
        check_uv('mirror', self.uv, self.indices[::-1])

    def test_collapsed(self):
        with self.assertRaisesRegex(ValueError, 'collapsed UV triangle 1'):
            check_uv('glove', self.uv, self.indices + [(1,), (1,), (2,)])

    def test_collinear(self):
        with self.assertRaisesRegex(ValueError, 'collapsed UV triangle'):
            check_uv('strap', [(0., 0.), (.5, .5), (1., 1.)], self.indices)

    def test_invalid_coordinates(self):
        for v in (float('nan'), float('inf'), -.001, 1.001):
            with self.subTest(v=v), self.assertRaisesRegex(ValueError, 'invalid UVs'):
                check_uv('trim', [(0., v)] + self.uv[1:], self.indices)

    def test_allow_float_roundoff(self):
        check_uv('seam', [(0., -1e-7)] + self.uv[1:], self.indices)
