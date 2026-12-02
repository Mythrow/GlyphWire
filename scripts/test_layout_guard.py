"""Geometry unit tests; no claims about fonts, pixels, or full renderer QA."""
import importlib.util
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from PIL import Image

# Load the standalone geometry gate, without importing the full renderer.
path = Path(__file__).parent / 'glyphwire_renderer/layout_guard.py'
spec = importlib.util.spec_from_file_location('layout_guard', path)
guard = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = guard
spec.loader.exec_module(guard)
Box, Reserved = guard.Box, guard.Reserved


def glyph(width=32, height=42):
    return (0, -2, -34, Image.new('L', (width, height), 255), 'normal')


def fixture():
    def layout(role, spans):
        if role == 'openingHeadline':
            return 600, [(0, 0, -70, Image.new('L', (600, 80), 255), 'normal')]
        if role == 'header':
            return 240, [(0, 0, -24, Image.new('L', (240, 28), 255), 'normal')]
        return 300, [glyph(300)]
    s = dict(category='DEMO', headline=[[['Technical', 'normal']], [['Reference', 'primary']]],
             shrinkAt=156, beats=[dict(texts=[dict(role='topic', spans=[['Topic', 'normal']],
                 baseline=525, start=234, end=300), dict(role='bottomText',
                 spans=[['Support', 'normal']], baseline=1460, start=20, end=300)])],
             heroes=[dict(id='example', module='circuit', anchor=[150, 650], start=0, end=300)])
    return SimpleNamespace(S=s, N=900, M={'shrinkDuration': 78}, layout=layout,
                           modules={'circuit': SimpleNamespace(size=(780, 680))})


class LayoutGuardTests(unittest.TestCase):
    def test_time_and_edges(self):
        a = Reserved('a', 0, 10, Box(0, 0, 10, 10))
        self.assertFalse(a.conflicts(Reserved('touch', 0, 10, Box(10, 0, 20, 10))))
        self.assertFalse(a.conflicts(Reserved('later', 10, 20, a.box)))
        self.assertTrue(a.conflicts(Reserved('overlap', 9, 20, Box(9, 0, 20, 10))))

    def test_glyph_travel_and_overhang(self):
        self.assertEqual(guard.text_envelope(32, [glyph()], 500), Box(522, 448, 554, 522))
        self.assertEqual(guard.text_envelope(32, [glyph()], 500, exits=False), Box(522, 466, 554, 522))

    def test_no_ink(self):
        with self.assertRaisesRegex(ValueError, 'no visible glyphs'):
            guard.text_envelope(20, [(0, 0, 0, Image.new('L', (20, 1)), 'normal')], 100)

    def test_separated_layout(self):
        self.assertEqual(len(guard.preflight_layout(fixture())), 8)

    def test_shift_rejects_old_clearance(self):
        r = fixture()
        r.S['beats'][0]['texts'][0]['start'] = 222
        r.headline_y = guard.R11_HEADLINE_TOP
        guard.preflight_layout(r)
        r.headline_y = guard.HEADLINE_TOP
        with self.assertRaisesRegex(ValueError, 'opening/shrinking headline / beat 1 text 1'):
            guard.preflight_layout(r)

    def test_shift_reserves_same_regions_except_headline(self):
        r = fixture()
        r.headline_y = guard.R11_HEADLINE_TOP
        before = guard.preflight_layout(r)
        r.headline_y = guard.HEADLINE_TOP
        after = guard.preflight_layout(r)
        for a,b in zip(before, after, strict=True):
            self.assertEqual((a.name,a.start,a.end),(b.name,b.start,b.end))
            if 'headline' in a.name:
                self.assertEqual(b.box,Box(a.box.left,a.box.top+28,a.box.right,a.box.bottom+28))
            else:
                self.assertEqual(a,b)

    def test_hero_collision(self):
        r = fixture()
        r.S['beats'][0]['texts'][0]['baseline'] = 800
        with self.assertRaisesRegex(ValueError, 'layout collision: .*hero example'):
            guard.preflight_layout(r)

    def test_text_collision(self):
        r = fixture()
        r.S['beats'][0]['texts'][1]['baseline'] = 545
        with self.assertRaisesRegex(ValueError, 'layout collision: .*text'):
            guard.preflight_layout(r)

    def test_header_overflow(self):
        r = fixture()
        original = r.layout
        r.layout = lambda role, spans: ((800, [glyph(800)]) if role == 'header' else original(role, spans))
        with self.assertRaisesRegex(ValueError, 'header: reserved ink outside safe region'):
            guard.preflight_layout(r)

    def test_headline_overflow(self):
        r = fixture()
        original = r.layout
        r.layout = lambda role, spans: ((1000, [glyph(1000)]) if role == 'openingHeadline' else original(role, spans))
        with self.assertRaisesRegex(ValueError, 'headline line 1: reserved ink outside safe region'):
            guard.preflight_layout(r)

    def test_support_overflow(self):
        r = fixture()
        r.S['beats'][0]['texts'][1]['baseline'] = 1710
        with self.assertRaisesRegex(ValueError, 'reserved ink outside safe region'):
            guard.preflight_layout(r)


if __name__ == '__main__':
    unittest.main()
