"""Focused offline module contract tests; not a visual or end-to-end certification."""
import unittest
from pathlib import Path
from PIL import Image, ImageChops
from glyphwire_renderer.module_contract import Module, validate_layer, render_layer
from glyphwire_renderer.flag_modules import FlagModules, validate_network, validate_connection
from glyphwire_renderer.primitives import git_blob_sha
import json

ROOT=Path(__file__).resolve().parents[1]
class Harness(FlagModules):
    ROOT=ROOT
    C=json.loads((ROOT/'brand/tokens.json').read_text())['palette']
    M=json.loads((ROOT/'config/motion-r11.json').read_text())

class ContractTests(unittest.TestCase):
    def test_reference_geometry(self):
        m=Module(lambda local,mode,**kw:Image.new('RGBA',(780,680)))
        h={'anchor':[150,650]}
        self.assertEqual(render_layer(h,m,0,'enter','dark').size,(780,680))
        for change in ({'size':[820,820]},{'params':{'x':1}},{'anchor':[0,650]}):
            with self.assertRaises(ValueError):
                validate_layer({**h,**change},m)

    def test_parameter_rejection(self):
        for p in ({'center':'US','partners':['JP',None]},{'center':'US','partners':['JP','JP']},{'center':'US','partners':['US']},{'center':'XX','partners':['JP']}):
            with self.assertRaises(ValueError):
                validate_network(p)
        with self.assertRaises(ValueError):
            validate_connection({'left':'US','right':'CN','status':'unknown'})

    def test_native_module_frames(self):
        engine=Harness()
        cases=[('partner-network',{'center':'US','partners':['JP','EU','CN']},[130,610]),
               ('flag-connection',{'left':'US','right':'CN','status':'neutral'},[130,810])]
        for name,params,anchor in cases:
            m=engine.flag_registry()[name]
            h={'anchor':anchor,'size':list(m.size),'params':params,
               'start':0,'enterEnd':42,'exitStart':162,'end':180,'exitOffset':1}
            a=render_layer(h,m,0,'enter','dark')
            b=render_layer(h,m,60,'steady','dark')
            c=render_layer(h,m,75,'steady','dark')
            d=render_layer(h,m,18,'exit','dark')
            self.assertIsNone(a.getbbox())
            self.assertIsNone(d.getbbox())
            self.assertIsNotNone(b.getbbox())
            self.assertIsNotNone(ImageChops.difference(b,c).convert('RGB').getbbox())
            self.assertEqual(b.tobytes(),render_layer(h,m,60,'steady','dark').tobytes())
            with self.assertRaises(ValueError):
                validate_layer({**h,'anchor':[0,610]},m)

if __name__=='__main__':
    unittest.main()
