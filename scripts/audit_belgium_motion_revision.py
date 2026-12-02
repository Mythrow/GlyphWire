"""Audit complete lossless Belgium R3 source frames against R2 for QA only.

Neither R2 frames nor decoded video are render inputs. The old source PNGs
are an independent reference for protected-region regression checks.
"""
import argparse
import hashlib
import json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageChops
from glyphwire_renderer import Renderer
from glyphwire_renderer.primitives import rgb

ROOT=Path(__file__).resolve().parents[1]


def init(story,current,reference):
    global r,new,old,lime
    r=Renderer(story)
    new,old=Path(current),Path(reference)
    lime=rgb(r.C['primary'])


def check(f):
    name=f'{f:06}.png'
    raw=(new/name).read_bytes()
    with Image.open(new/name) as a,Image.open(old/name) as b:
        a.load();b.load()
        assert a.mode==b.mode=='RGB' and a.size==b.size==(1080,1920),f
        h=r.timeline.state(f).hero
        d=ImageChops.difference(a,b).getbbox()
        if d:
            x,y=h['anchor'];w,height=r.modules[h['module']].size
            assert x<=d[0]<d[2]<=x+w and y<=d[1]<d[3]<=y+height,(f,d)
        row=list(a.crop((96,1819,984,1820)).getdata())
        assert sum(c==lime for c in row)==round(888*f/(r.N-1)),f
        return [f,hashlib.sha256(raw).hexdigest(),list(d) if d else None]


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--story',type=Path,default=ROOT/'stories/gw-template-belgium-data-centre.json')
    p.add_argument('--current',type=Path,required=True)
    p.add_argument('--reference',type=Path,required=True)
    p.add_argument('--start',type=int,default=0)
    p.add_argument('--stop',type=int,default=1500)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--workers',type=int,default=2)
    a=p.parse_args()
    assert 0<=a.start<a.stop<=1500
    with ProcessPoolExecutor(max_workers=a.workers,initializer=init,initargs=(a.story,a.current,a.reference)) as pool:
        rows=list(pool.map(check,range(a.start,a.stop),chunksize=8))
    assert [x[0] for x in rows]==list(range(a.start,a.stop))
    a.out.write_text(json.dumps({'rows':rows},indent=2)+'\n')
    print(f'{len(rows)} native RGB/progress/protected-region checks passed')
