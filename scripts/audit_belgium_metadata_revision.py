"""Verify R4 metadata-only changes against R3 lossless frames (QA only)."""
import argparse
import hashlib
import json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageChops, ImageDraw
from glyphwire_renderer import Renderer
from glyphwire_renderer.primitives import rgb

ROOT=Path(__file__).resolve().parents[1]

def init(current, reference, manifest):
    global new,old,prior,r,lime
    new,old=Path(current),Path(reference)
    prior={row[0]:row[1] for row in json.loads(Path(manifest).read_text())['rows']}
    r=Renderer(ROOT/'stories/gw-template-belgium-data-centre.json')
    lime=rgb(r.C['primary'])

def check(f):
    name=f'{f:06}.png'
    ref=old/name; cur=new/name
    assert hashlib.sha256(ref.read_bytes()).hexdigest()==prior[f],f
    sha=hashlib.sha256(cur.read_bytes()).hexdigest()
    with Image.open(cur) as a,Image.open(ref) as b:
        a.load(); b.load()
        assert a.mode==b.mode=='RGB' and a.size==b.size==(1080,1920),f
        diff=ImageChops.difference(a,b)
        original=diff.getbbox()
        # Header category text only; logo and background remain protected.
        draw=ImageDraw.Draw(diff)
        draw.rectangle((95,125,650,196),fill=(0,0,0))
        h=r.timeline.state(f).hero
        if h and h['id'] in ('facility','calendar'):
            x,y=h['anchor']
            region=(16,730,872,780) if h['id']=='facility' else (20,622,760,678)
            l,t,rr,bb=region
            draw.rectangle((x+l,y+t,x+rr,y+bb),fill=(0,0,0))
        assert diff.getbbox() is None,(f,diff.getbbox())
        row=list(a.crop((96,1819,984,1820)).getdata())
        assert sum(c==lime for c in row)==round(888*f/(r.N-1)),f
        return [f,sha,list(original) if original else None]

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('current','reference','manifest','out'):
        p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--start',type=int,default=0)
    p.add_argument('--stop',type=int,default=1500)
    a=p.parse_args()
    assert 0<=a.start<a.stop<=1500
    with ProcessPoolExecutor(max_workers=2,initializer=init,initargs=(a.current,a.reference,a.manifest)) as pool:
        rows=list(pool.map(check,range(a.start,a.stop),chunksize=8))
    assert [x[0] for x in rows]==list(range(a.start,a.stop))
    a.out.write_text(json.dumps({'rows':rows},indent=2)+'\n')
    print(f'{len(rows)} verified metadata-only RGB changes and progress checks')
