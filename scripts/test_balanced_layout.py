"""Layout tests with actual approved fonts and module dimensions."""
import json
import unittest
from pathlib import Path
from glyphwire_renderer import Renderer
from glyphwire_renderer.balanced_layout import HEADLINE_ORIGIN, CONTENT_GAP, HEADER_GAP, blocks, headline_box
from glyphwire_renderer.thumbnail import plan
from test_belgium_modules import fixture

ROOT=Path(__file__).resolve().parents[1]


class BalancedTests(unittest.TestCase):
    def test_all_frames_geometry(self):
        for s in (ROOT/'stories/python-technical-demo-r11.json',fixture()):
            r=Renderer(s)
            self.assertEqual(r.headline_y,HEADLINE_ORIGIN)
            for f in range(r.N):
                head=headline_box(r,f,f+1)
                self.assertGreaterEqual(head.top-216,HEADER_GAP)
                active=[b for b in blocks(r) if b.start<=f<b.end]
                for b in active:
                    self.assertGreaterEqual(b.box.top-head.bottom,CONTENT_GAP)
                    if b.hero:self.assertEqual(b.box.left+b.box.right,1080)
                for a,b in zip(active,active[1:]):
                    self.assertGreaterEqual(b.box.top-a.box.bottom,CONTENT_GAP)

    def test_long_title_and_persistent_module(self):
        s=fixture();s['headline']=[[['Belgium data','normal']],[['centre modules','primary']]]
        r=Renderer(s)
        self.assertGreater(r.S['heroes'][0]['anchor'][1],525)
        self.assertIs(r.timeline.state(299).hero,r.timeline.state(300).hero)
        self.assertEqual(r.S['headline'],s['headline'])
        self.assertEqual([(h['start'],h['end']) for h in r.S['heroes']],[(h['start'],h['end']) for h in s['heroes']])

    def test_impossible_space_rejected(self):
        s=fixture();s['headline']=[[['Belgium data','normal']],[['centre modules','primary']]]
        s['beats'][0]['texts']=[{'role':'bottomText','spans':[['Long support line','normal']],
                               'start':0,'end':180,'baseline':1530},
                              {'role':'quoteAttribution','spans':[['Attribution','normal']],
                               'start':0,'end':180,'baseline':1650}]
        with self.assertRaisesRegex(ValueError,'cannot fit balanced layout'):
            Renderer(s)

    def test_thumbnail_shared_clearance(self):
        c=json.loads((ROOT/'stories/gw-template-belgium-thumbnail-review.json').read_text())
        r,h,z=plan(c)
        self.assertEqual(r.headline_y,HEADLINE_ORIGIN)
        self.assertGreaterEqual(z['hero'].top-z['headline'].bottom,CONTENT_GAP)
        self.assertGreaterEqual(z['label'].top-z['hero'].bottom,CONTENT_GAP)
        self.assertEqual(z['hero'].left+z['hero'].right,1080)
        self.assertEqual(z['hero'].right-z['hero'].left,888)


if __name__=='__main__':
    unittest.main()
