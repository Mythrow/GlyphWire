"""Native source module tests; illustrative/test data only, not news claims."""
import copy
import unittest
from pathlib import Path
from PIL import ImageChops
from glyphwire_renderer import Renderer
from glyphwire_renderer.instrument_modules import dial_values, validate_radar
from glyphwire_renderer.module_contract import Module, render_layer

ROOT=Path(__file__).resolve().parents[1]
DIAL={'mode':'technical-example','minimum':'0','maximum':'100','value':'35',
      'unit':'%','scope':'Example rate','source':'Synthetic test only'}


def fixture():
    return {'schemaVersion':1,'id':'technical-instrument-test','durationFrames':360,
            'category':'DESIGN','headline':[[['Instrument modules','normal']]],'shrinkAt':60,
            'adaptiveText':True,
            'beats':[{'start':0,'theme':'dark','background':'B','texts':[]},
                     {'start':180,'theme':'dark','background':'B','texts':[]}],
            'heroes':[{'id':'radar','module':'radar','start':0,'enterEnd':42,'exitStart':162,
                       'end':180,'exitOffset':0,'anchor':[130,590],'params':{'mode':'illustrative'}},
                      {'id':'dial','module':'rate-dial','start':180,'enterEnd':222,'exitStart':342,
                       'end':360,'exitOffset':1,'anchor':[130,590],'params':copy.deepcopy(DIAL)}],
            'transitions':[]}


class InstrumentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r=Renderer(fixture())

    def test_reject_unsupported_claims_and_bounds(self):
        for p in ({}, {'mode':'illustrative','targets':[1]}, {'mode':'observed'}):
            with self.assertRaises(ValueError): validate_radar(p)
        for override in ({'value':'101'},{'value':'NaN'},{'value':True},{'maximum':'0'},
                         {'unit':''},{'scope':''},{'source':''},{'mode':'reported-data'}):
            with self.subTest(override=override):
                with self.assertRaises(ValueError): dial_values({**DIAL,**override})
        self.assertEqual(float(dial_values(DIAL)[2]),35)

    def test_label_fit_preflight(self):
        s=fixture();s['heroes'][1]['params']['scope']='W'*100
        with self.assertRaisesRegex(ValueError,'instrument label does not fit'):
            Renderer(s)

    def test_continuous_frame_contract(self):
        h=self.r.S['heroes'][1]; seen=[]
        from PIL import Image
        def draw(local, mode, **kw):
            seen.append(kw['elapsed']);return Image.new('RGBA',(820,820))
        module=Module(draw,(820,820),lambda p:None,continuous=True)
        for f in (180,221,222,341,342,359):
            local,mode=self.r.timeline.hero_state(h,f)
            render_layer(h,module,local,mode,'dark')
        self.assertEqual(seen,[0,41,42,161,162,179])

    def test_layers_and_continuous_activity(self):
        for h in self.r.S['heroes']:
            m=self.r.modules[h['module']]
            a=render_layer(h,m,0,'enter','dark')
            b=render_layer(h,m,60,'steady','dark')
            c=render_layer(h,m,75,'steady','dark')
            d=render_layer(h,m,18,'exit','dark')
            self.assertIsNone(a.getbbox());self.assertIsNone(d.getbbox())
            self.assertIsNotNone(b.getbbox());self.assertEqual(b.size,(820,820))
            self.assertIsNotNone(ImageChops.difference(b.convert('RGB'),c.convert('RGB')).getbbox())
            self.assertEqual(b.tobytes(),render_layer(h,m,60,'steady','dark').tobytes())

    def test_full_frame_protects_other_layers(self):
        s=fixture();s['heroes']=[];control=Renderer(s)
        for f in (0,41,42,120,162,179,180,221,222,300,342,359):
            with self.subTest(f=f):
                actual=self.r.frame(f);base=control.frame(f)
                box=ImageChops.difference(actual,base).getbbox()
                self.assertEqual(actual.size,(1080,1920))
                if f in (42,120,222,300): self.assertIsNotNone(box)
                if box: self.assertTrue(130<=box[0]<box[2]<=950 and 590<=box[1]<box[3]<=1410)


if __name__=='__main__':
    unittest.main()
