"""Native media module tests. Geometric raster fixtures are not editorial photographs."""
import copy
import hashlib
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from PIL import Image, ImageChops
from glyphwire_renderer import Renderer
from glyphwire_renderer.module_contract import render_layer
from glyphwire_renderer.weather_modules import weather_data, CONDITIONS
from glyphwire_renderer.photo_modules import photo_crop, photo_spec

ROOT=Path(__file__).resolve().parents[1]
STORY=ROOT/'stories/gw-technical-weather-review.json'


class MediaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s=json.loads(STORY.read_text())
        cls.r=Renderer(cls.s)

    def test_weather_rejects_missing_or_naive_metadata(self):
        p=self.s['heroes'][0]['params']
        for o in ({'validTime':'2026-12-01T15:30'},{'condition':'unknown'},
                  {'mode':'reported-data'},{'temperature':'NaN'},{'unit':'K'}):
            with self.assertRaises(ValueError):weather_data({**p,**o})

    def test_weather_native_and_motion(self):
        for h in self.r.S['heroes']:
            m=self.r.modules[h['module']]
            for condition in CONDITIONS:
                hh={**h,'params':{**h['params'],'condition':condition}}
                b=render_layer(hh,m,72,'steady','dark')
                self.assertEqual(b.size,(888,800));self.assertIsNotNone(b.getbbox())
            a=render_layer(h,m,0,'enter','dark')
            b=render_layer(h,m,60,'steady','dark')
            c=render_layer(h,m,73,'steady','dark')
            z=render_layer(h,m,18,'exit','dark')
            self.assertIsNone(a.getbbox());self.assertIsNone(z.getbbox())
            self.assertNotEqual(b.tobytes(),c.tobytes())
            self.assertEqual(b.tobytes(),render_layer(h,m,60,'steady','dark').tobytes())

    def test_weather_protected_regions(self):
        base=Renderer({**self.s,'heroes':[]})
        for f in (21,42,120,170,201,222,300,350):
            b=ImageChops.difference(self.r.frame(f),base.frame(f)).getbbox()
            h=self.r.timeline.state(f).hero;x,y=h['anchor']
            self.assertTrue(b and x<=b[0]<b[2]<=x+888 and y<=b[1]<b[3]<=y+800)

    def test_photo_crop_no_upscale(self):
        with self.assertRaises(ValueError):
            photo_crop(Image.new('RGB',(600,400)),(840,600),(.5,.5))
        self.assertEqual(photo_crop(Image.new('RGB',(1200,1000)),(840,600),(.5,.5)).size,(840,600))

    def test_photo_integrity_and_mask(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            for folder in ('brand','config','public'):
                shutil.copytree(ROOT/folder,root/folder)
            asset=root/'assets/editorial/test.png';asset.parent.mkdir(parents=True)
            Image.new('RGB',(1200,1000),(180,40,80)).save(asset)
            p={'mode':'technical-example','asset':'assets/editorial/test.png',
               'sha256':hashlib.sha256(asset.read_bytes()).hexdigest(),
               'source':'Synthetic fixture','rights':'Technical raster only',
               'credit':'Test fixture','creditInFrame':True,'subject':'Crop test',
               'context':'TECHNICAL TEST','focus':['0.5','0.5']}
            with self.assertRaises(ValueError):photo_spec({**p,'asset':'assets/editorial/../test.png'})
            for name in ('editorial-photo','portrait-photo'):
                s=copy.deepcopy(self.s);h=s['heroes'][0]
                h.update(module=name,params=p);s['heroes']=[h];s['beats']=s['beats'][:1];s['durationFrames']=180
                r=Renderer(s,root=root);h=r.S['heroes'][0];m=r.modules[name]
                b=render_layer(h,m,60,'steady','dark')
                self.assertEqual(b.size,(888,964) if name=='portrait-photo' else (888,860));self.assertEqual(b.getpixel((444,340)),(180,40,80,255))
                if name=='portrait-photo':self.assertEqual(b.getpixel((124,20))[3],0)
                self.assertIsNone(render_layer(h,m,0,'enter','dark').getbbox())
                self.assertIsNone(render_layer(h,m,18,'exit','dark').getbbox())
                s['heroes'][0]['params']={**p,'sha256':'0'*64}
                with self.assertRaisesRegex(ValueError,'hash mismatch'):Renderer(s,root=root)


if __name__=='__main__':unittest.main()
