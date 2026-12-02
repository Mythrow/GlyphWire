"""Full-renderer integration checks. Requires exact approved source assets.

Run offline with the pinned fonts and flags present. These selected-frame
checks complement, never replace, qualify_renderer.py and full video QA.
"""
import copy
import json
import unittest
from pathlib import Path
from PIL import ImageChops
from glyphwire_renderer import Renderer

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / 'stories/python-technical-demo-r11.json'


def fixture():
    # Explicitly non-news data: no claim about real international relations.
    return {
        'schemaVersion': 1, 'id': 'technical-module-integration',
        'durationFrames': 360, 'category': 'DESIGN',
        'headline': [[['Module test', 'normal']]], 'shrinkAt': 60,
        'beats': [
            {'start': 0, 'theme': 'dark', 'background': 'B',
             'texts': [{'role': 'bottomText', 'spans': [['Technical example', 'normal']],
                        'start': 30, 'end': 180, 'baseline': 1520}]},
            {'start': 180, 'theme': 'dark', 'background': 'B',
             'texts': [{'role': 'bottomText', 'spans': [['Technical example', 'normal']],
                        'start': 210, 'end': 360, 'baseline': 1520}]}
        ],
        'heroes': [
            {'id': 'network', 'module': 'partner-network', 'start': 0, 'enterEnd': 42,
             'exitStart': 162, 'end': 180, 'exitOffset': 0, 'anchor': [130, 600],
             'params': {'center': 'US', 'partners': ['JP', 'EU', 'CN']}},
            {'id': 'connection', 'module': 'flag-connection', 'start': 180,
             'enterEnd': 222, 'exitStart': 342, 'end': 360, 'exitOffset': 1,
             'anchor': [130, 810], 'params': {'left': 'US', 'right': 'CN', 'status': 'neutral'}}
        ],
        'transitions': []
    }


class RendererIntegration(unittest.TestCase):
    def test_reference_layout_gate(self):
        r = Renderer(REFERENCE)
        self.assertEqual(r.N, 900)
        self.assertTrue(r.layout_regions)

    def test_reject_hero_text_collision(self):
        s = fixture()
        s['beats'][0]['texts'][0]['baseline'] = 900
        with self.assertRaisesRegex(ValueError, 'layout collision'):
            Renderer(s)

    def test_module_frames_protect_other_layers(self):
        s = fixture()
        r = Renderer(s)
        without = copy.deepcopy(s)
        without['heroes'] = []
        control = Renderer(without)
        for f in (0, 42, 60, 162, 179, 180, 222, 240, 342, 359):
            with self.subTest(frame=f):
                h = r.timeline.state(f).hero
                x, y = h['anchor']
                w, height = r.modules[h['module']].size
                actual, base = r.frame(f), control.frame(f)
                self.assertEqual(actual.size, (1080, 1920))
                diff = ImageChops.difference(actual.convert('RGB'), base.convert('RGB'))
                box = diff.getbbox()
                if f in (42, 60, 222, 240):
                    self.assertIsNotNone(box)
                if box:
                    self.assertTrue(x <= box[0] < box[2] <= x + w)
                    self.assertTrue(y <= box[1] < box[3] <= y + height)
                if f in (60, 240):
                    self.assertEqual(actual.tobytes(), r.frame(f).tobytes())


if __name__ == '__main__':
    unittest.main()
