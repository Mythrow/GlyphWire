"""Validate actual circular photo layer spacing across the review timeline."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from PIL import ImageChops
from glyphwire_renderer import Renderer
from glyphwire_renderer.module_contract import render_layer
from glyphwire_renderer.balanced_layout import headline_box, CONTENT_GAP

ROOT=Path(__file__).resolve().parents[1]


def init():
    global r,h,m,ref
    r=Renderer(ROOT/'stories/gw-technical-photo-review.json')
    h=r.S['heroes'][1];m=r.modules[h['module']]
    local,mode=r.timeline.hero_state(h,300)
    ref=render_layer(h,m,local,mode,'dark').crop((260,180,628,500))


def check(f):
    local,mode=r.timeline.hero_state(h,f)
    im=render_layer(h,m,local,mode,'dark');a=im.getchannel('A')
    assert im.size==(888,964)
    assert h['anchor'][1]-headline_box(r,f,f+1).bottom>=CONTENT_GAP
    for top,bottom in [(700,730),(795,835),(878,918),(955,964)]:
        assert a.crop((0,top,888,bottom)).getbbox() is None,(f,top)
    if mode=='steady':
        assert ImageChops.difference(im.crop((260,180,628,500)).convert('RGB'),ref.convert('RGB')).getbbox() is None
    if f in (180,359):
        assert a.getbbox() is None
    return f


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--start',type=int,required=True)
    p.add_argument('--stop',type=int,required=True)
    a=p.parse_args()
    assert 180<=a.start<a.stop<=360
    with ProcessPoolExecutor(max_workers=4,initializer=init) as pool:
        rows=list(pool.map(check,range(a.start,a.stop),chunksize=3))
    assert rows==list(range(a.start,a.stop))
    print(f'{len(rows)} layer frames passed ({a.start}–{a.stop-1})')
