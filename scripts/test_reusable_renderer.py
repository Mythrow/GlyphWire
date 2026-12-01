"""Offline smoke tests: separate stories, rejection paths and deterministic frames."""
import copy, json, unittest
from pathlib import Path
from PIL import ImageChops
from glyphwire_renderer import Renderer

ROOT=Path(__file__).resolve().parents[1]
STORY=ROOT/'stories/python-technical-demo-r11.json'

class RendererTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=json.loads(STORY.read_text())
        cls.r=Renderer(cls.base)

    def test_state(self):
        t=self.r.timeline
        self.assertEqual(t.state(0).hero['id'],'network')
        self.assertEqual(t.state(300).hero['id'],'network')
        self.assertIsNone(t.state(654).hero)
        self.assertIsNotNone(t.state(677).transition)
        self.assertEqual(t.state(678).hero['id'],'date')
        self.assertEqual(t.hero_state(t.state(899).hero,899),(18,'exit'))
        for f in range(self.r.N):
            s=t.state(f)
            self.assertFalse(s.transition and s.hero)

    def test_independent_story(self):
        s=copy.deepcopy(self.base)
        s.update(id='non-news-smoke',durationFrames=240,category='DESIGN',headline=[[['Test','normal']]],shrinkAt=60,
            beats=[{'start':0,'theme':'dark','background':'A','texts':[{'role':'bottomText','spans':[['Sample','normal']],'start':30,'end':240,'baseline':1460}]}],
            heroes=[{'id':'x','module':'circuit','start':0,'enterEnd':54,'exitStart':222,'end':240,'exitOffset':0,'anchor':[150,650]}],transitions=[])
        other=Renderer(s)
        a=self.r.frame(120)
        b=other.frame(120)
        self.assertEqual(b.size,(1080,1920))
        self.assertIsNotNone(ImageChops.difference(a,b).getbbox())
        self.assertIsNone(ImageChops.difference(a,self.r.frame(120)).getbbox())

    def test_invalid(self):
        for alter in ('unknown','overlap','bounds','transition','glyph'):
            s=copy.deepcopy(self.base)
            if alter=='unknown': s['heroes'][0]['module']='unimplemented'
            elif alter=='overlap': s['heroes'][1]['start']=600
            elif alter=='bounds': s['beats'][0]['texts'][0]['baseline']=1900
            elif alter=='transition': s['transitions'][0]['start']=640
            else: s['headline']=[[['\U0010ffff','normal']]]
            with self.subTest(alter=alter):
                with self.assertRaises((ValueError,AssertionError)):
                    Renderer(s)

    def test_all_backgrounds(self):
        for style in 'ABCD':
            for theme in ('dark','light'):
                with self.subTest(style=style,theme=theme):
                    a=self.r.background(theme,style,480)
                    b=self.r.background(theme,style,540)
                    self.assertEqual(a.size,(1080,1920))
                    self.assertIsNotNone(ImageChops.difference(a,b).getbbox())

if __name__=='__main__':
    unittest.main()
