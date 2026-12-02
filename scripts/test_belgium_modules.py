"""Real-asset module and persistent-track qualification tests."""
import copy
import unittest
from PIL import ImageChops
from glyphwire_renderer import Renderer
from glyphwire_renderer.module_contract import render_layer
from glyphwire_renderer.calendar_modules import calendar_data
from glyphwire_renderer.facility_modules import validate_facility
from glyphwire_renderer.geography_modules import project

MONTH={'date':'2027-01','precision':'month','source':'Synthetic technical example','mode':'technical-example'}


def fixture():
    return {'schemaVersion':1,'id':'technical-belgium-module-test','durationFrames':600,
            'category':'DESIGN','headline':[[['Belgium modules','normal']]],'shrinkAt':90,'adaptiveText':True,
            'beats':[{'start':f,'theme':'dark','background':'B','texts':[]} for f in (0,180,300,420)],
            'heroes':[{'id':'location','module':'belgium-map','start':0,'enterEnd':42,'exitStart':162,'end':180,'exitOffset':0,'anchor':[0,480],
                       'params':{'region':'BEL','location':'Charleroi','cameraFrames':144}},
                      {'id':'facility','module':'belgium-facility','start':180,'enterEnd':222,'exitStart':402,'end':420,'exitOffset':0,'anchor':[96,650],
                       'params':{'mode':'illustrative','status':'halted'}},
                      {'id':'calendar','module':'dated-calendar','start':420,'enterEnd':462,'exitStart':582,'end':600,'exitOffset':1,'anchor':[150,650],
                       'params':copy.deepcopy(MONTH)}], 'transitions':[]}


class BelgiumTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r=Renderer(fixture())

    def test_map_hash_and_projection(self):
        self.assertEqual(set(self.r.belgium_paths()),{'BEL','FRA','GBR','DEU','NLD','LUX'})
        self.assertEqual(project(4.4446,50.4108,2.15),(540,515))
        x1,y1=project(4.3517,50.8503,1); x2,y2=project(4.3517,50.8503,2.15)
        self.assertLess(x2,x1);self.assertLess(y2,y1)
        with self.assertRaises(ValueError):self.r.validate_belgium_map({'region':'BEL','location':'Brussels','cameraFrames':144})

    def test_calendar_precision(self):
        _,weeks,day=calendar_data(MONTH)
        self.assertIsNone(day);self.assertEqual(weeks[0],[0,0,0,0,1,2,3]);self.assertEqual(sum(bool(x) for w in weeks for x in w),31)
        _,weeks,day=calendar_data({**MONTH,'date':'2024-02-29','precision':'day'})
        self.assertEqual(day,29);self.assertEqual(sum(bool(x) for w in weeks for x in w),29)
        for override in ({'date':'2027-02-29','precision':'day'},{'date':'2027-01-07'},{'date':'2027-13'},{'precision':'year'},{'mode':'reported-data'}):
            with self.assertRaises(ValueError):calendar_data({**MONTH,**override})

    def test_facility_continuity(self):
        a=self.r.timeline.state(299).hero;b=self.r.timeline.state(300).hero
        self.assertIs(a,b);self.assertEqual(a['id'],'facility')
        self.assertEqual(self.r.timeline.hero_state(a,299),(77,'steady'))
        self.assertEqual(self.r.timeline.hero_state(b,300),(78,'steady'))
        with self.assertRaises(ValueError):validate_facility({'mode':'actual','status':'halted'})

    def test_native_layers(self):
        for h in self.r.S['heroes']:
            m=self.r.modules[h['module']]
            a=render_layer(h,m,0,'enter','dark');b=render_layer(h,m,90,'steady','dark');d=render_layer(h,m,18,'exit','dark')
            self.assertEqual(b.size,m.size);self.assertEqual(b.mode,'RGBA');self.assertIsNone(a.getbbox());self.assertIsNone(d.getbbox());self.assertIsNotNone(b.getbbox())
            self.assertEqual(b.tobytes(),render_layer(h,m,90,'steady','dark').tobytes())
            # A deterministic frame is not a static hold: all three revised
            # modules retain independent visible foreground motion.
            self.assertNotEqual(b.tobytes(),render_layer(h,m,107,'steady','dark').tobytes())

    def test_full_composition(self):
        s=fixture();s['heroes']=[];control=Renderer(s)
        for f in (0,41,42,120,179,180,221,299,300,403,419,420,461,500,599):
            with self.subTest(f=f):
                actual=self.r.frame(f);base=control.frame(f);box=ImageChops.difference(actual,base).getbbox()
                self.assertEqual(actual.size,(1080,1920))
                h=self.r.timeline.state(f).hero;x,y=h['anchor'];w,height=self.r.modules[h['module']].size
                if f in (120,299,300,500):self.assertIsNotNone(box)
                if box:self.assertTrue(x<=box[0]<box[2]<=x+w and y<=box[1]<box[3]<=y+height)
        # The halted schematic must not restart at the beat boundary.
        # Only the newly approved decorative exterior signal may move.
        h=self.r.timeline.state(299).hero;m=self.r.modules[h['module']]
        a=render_layer(h,m,77,'steady','dark')
        b=render_layer(h,m,78,'steady','dark')
        self.assertNotEqual(a.tobytes(),b.tobytes())
        # Stable interior rack/cooling equipment, away from the status
        # arcs and platform fascia, must remain exactly unchanged.
        self.assertEqual(a.crop((90,160,735,430)).tobytes(),b.crop((90,160,735,430)).tobytes())


if __name__=='__main__':
    unittest.main()
