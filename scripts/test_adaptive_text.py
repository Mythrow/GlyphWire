"""Real pinned-font adaptive layout tests; no substitute fonts or raster inputs."""
import copy
import json
import unittest
from pathlib import Path
from glyphwire_renderer import Renderer
from glyphwire_renderer.adaptive_text import candidates
from PIL import ImageChops

ROOT = Path(__file__).resolve().parents[1]


def story():
    return {'schemaVersion': 1, 'id': 'technical-adaptive-test', 'durationFrames': 360,
            'category': 'DESIGN', 'headline': [[['Measured typography', 'normal']]],
            'shrinkAt': 180, 'adaptiveText': True,
            'beats': [{'start': 0, 'theme': 'dark', 'background': 'B', 'texts': [
                {'role': 'bottomText', 'spans': [['Source-driven typography ', 'normal'],
                  ['preserves semantic colours', 'primary']], 'start': 60, 'end': 360, 'baseline': 1400}]}],
            'heroes': [], 'transitions': []}


class AdaptiveTests(unittest.TestCase):
    def test_preserve_short_reference(self):
        s = json.loads((ROOT/'stories/python-technical-demo-r11.json').read_text())
        # Only the reference headline is fitted; keep exact original timing of other cues.
        s['beats'] = [{**b, 'texts': []} for b in s['beats']]
        a = Renderer(s)
        b = Renderer({**s, 'adaptiveText': True})
        self.assertEqual(b.headline_size, 86)
        self.assertEqual(a.S['headline'], b.S['headline'])
        self.assertIsNone(ImageChops.difference(a.frame(240), b.frame(240)).getbbox())

    def test_wrap_preserves_words_colors_and_motion(self):
        s = story()
        r = Renderer(s)
        self.assertEqual(len(r.S['headline']), 2)
        self.assertEqual(r.headline_size, 86)
        cues = r.S['beats'][0]['texts']
        self.assertEqual(len(cues), 2)
        self.assertEqual([c['fontSize'] for c in cues], [48, 48])
        self.assertEqual(cues[1]['glyphOffset'], sum(len(t) for t,_ in cues[0]['spans']))
        before = ' '.join(''.join(t for t,_ in c['spans']) for c in cues)
        self.assertEqual(before, ''.join(t for t,_ in s['beats'][0]['texts'][0]['spans']))
        self.assertEqual(' '.join(t.strip() for c in cues for t,col in c['spans'] if col=='primary'), 'preserves semantic colours')
        self.assertEqual(r.frame(240).size,(1080,1920))

    def test_unbreakable_and_timing_fail_closed(self):
        s = story(); s['headline'] = [[['W'*30, 'normal']]]
        with self.assertRaisesRegex(ValueError,'cannot fit'):
            Renderer(s)
        s = story(); s['beats'][0]['texts'][0]['end'] = 100
        with self.assertRaisesRegex(ValueError,'insufficient cue time'):
            Renderer(s)

    def test_reserved_fields(self):
        s = story(); s['beats'][0]['texts'][0]['fontSize'] = 20
        with self.assertRaisesRegex(ValueError,'reserved internal'):
            Renderer(s)

    def test_wrap_across_color_boundary(self):
        self.assertEqual(list(candidates([['Alpha ', 'normal'], ['Beta','primary']])),
                         [[[['Alpha','normal']],[['Beta','primary']]]])


if __name__ == '__main__':
    unittest.main()
