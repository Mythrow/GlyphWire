"""Numeric module contract, genuine typography and composition checks."""
import copy
import json
import unittest
from decimal import Decimal
from pathlib import Path
from PIL import ImageChops
from glyphwire_renderer import Renderer
from glyphwire_renderer.numerical_modules import decimal_value,counter_value,bar_data,trend_data,trend_xy,display
from glyphwire_renderer.module_contract import render_layer
from glyphwire_renderer.balanced_layout import blocks,headline_box,CONTENT_GAP

ROOT=Path(__file__).resolve().parents[1]
STORY=ROOT/'stories/gw-technical-numerical-review.json'

class NumericalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s=json.loads(STORY.read_text());cls.r=Renderer(cls.s)

    def test_exact_counter(self):
        for raw in ('125.60','-12.50','0.0000','1000000'):
            v=decimal_value(raw);vals=[counter_value(v,i/42) for i in range(43)]
            self.assertEqual(vals[-1],v);self.assertEqual(display(vals[-1]),display(v))
            self.assertEqual(vals,sorted(vals,reverse=v<0));self.assertEqual(vals[0],0)
        for v in (True,1,'NaN','Infinity','1e2','-0.0','1.12345'):
            with self.assertRaises(ValueError):decimal_value(v)

    def test_comparison_bounds(self):
        p=self.s['heroes'][1]['params'];maximum,rows=bar_data(p)
        self.assertEqual([v/maximum for _,v in rows],[Decimal('.8'),Decimal('.55'),Decimal('.35')])
        for override in ({'maximum':'79'},{'items':[{'label':'A','value':'-1'},{'label':'B','value':'2'}]}, {'items':[{'label':'A','value':'1'},{'label':'A','value':'2'}]},{'mode':'reported-data'}):
            with self.assertRaises(ValueError):bar_data({**p,**override})

    def test_trend_real_date_spacing(self):
        p=self.s['heroes'][2]['params'];lo,hi,points=trend_data(p);xy=trend_xy(lo,hi,points)
        self.assertAlmostEqual((xy[1][0]-xy[0][0])/(xy[-1][0]-xy[0][0]),19/90)
        for override in ({'points':list(reversed(p['points']))},{'period':'2026'},{'minimum':'23'},{'maximum':'81'}):
            with self.assertRaises(ValueError):trend_data({**p,**override})

    def test_fail_closed_fit_and_timing(self):
        s=copy.deepcopy(self.s);s['heroes'][0]['params']['scope']='W'*100
        with self.assertRaisesRegex(ValueError,'does not fit'):Renderer(s)
        s=copy.deepcopy(self.s);s['heroes'][0]['enterEnd']=41
        with self.assertRaisesRegex(ValueError,'entry duration'):Renderer(s)

    def test_geometry_all_indices(self):
        r=self.r;b=blocks(r)
        for f in range(r.N):
            h=headline_box(r,f,f+1)
            for q in b:
                if q.start<=f<q.end:self.assertGreaterEqual(q.box.top-h.bottom,CONTENT_GAP)

    def test_layers_native_and_deterministic(self):
        for h in self.r.S['heroes']:
            m=self.r.modules[h['module']]
            for theme in ('dark','light'):
                a=render_layer(h,m,0,'enter',theme);b=render_layer(h,m,60,'steady',theme);c=render_layer(h,m,18,'exit',theme)
                self.assertEqual(b.size,m.size);self.assertIsNone(a.getbbox());self.assertIsNone(c.getbbox());self.assertIsNotNone(b.getbbox())
                self.assertEqual(b.tobytes(),render_layer(h,m,90,'steady',theme).tobytes())

    def test_full_composition(self):
        s=copy.deepcopy(self.s);s['heroes']=[];base=Renderer(s)
        for f in (0,21,42,120,179,180,201,222,300,359,360,381,402,480,539):
            im=self.r.frame(f);d=ImageChops.difference(im,base.frame(f)).getbbox()
            h=self.r.timeline.state(f).hero;x,y=h['anchor'];w,height=self.r.modules[h['module']].size
            if f in (42,120,222,300,402,480):self.assertIsNotNone(d)
            if d:self.assertTrue(x<=d[0]<d[2]<=x+w and y<=d[1]<d[3]<=y+height)

if __name__=='__main__':unittest.main()
