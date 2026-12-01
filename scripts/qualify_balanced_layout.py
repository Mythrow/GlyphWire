"""Compare fresh prior/current source renders, preserving unrelated pixels."""
import argparse
import hashlib
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from PIL import ImageChops, ImageDraw
from glyphwire_renderer import Renderer
from glyphwire_renderer.balanced_layout import blocks, headline_box

ROOT=Path(__file__).resolve().parents[1]
STORY=ROOT/'stories/python-technical-demo-r11.json'


def init():
    global previous,current,changed
    previous=Renderer(STORY,reference_248_layout=True)
    current=Renderer(STORY)
    a={b.name:b for b in blocks(previous)}
    b={b.name:b for b in blocks(current)}
    assert a.keys()==b.keys()
    changed=[]
    for name,x in a.items():
        y=b[name]
        assert (x.start,x.end)==(y.start,y.end)
        if x.box!=y.box:
            changed.append((x,y))


def check(f):
    a,b=previous.frame(f),current.frame(f)
    assert a.size==b.size==(1080,1920) and a.mode==b.mode=='RGB'
    diff=ImageChops.difference(a,b)
    d=ImageDraw.Draw(diff)
    def clear(q):
        d.rectangle((q.left,q.top,q.right-1,q.bottom-1),fill=(0,0,0))
    clear(headline_box(previous,f,f+1));clear(headline_box(current,f,f+1))
    for x,y in changed:
        if x.start<=f<x.end:
            clear(x.box);clear(y.box)
    assert diff.getbbox() is None,(f,diff.getbbox())
    return [f,hashlib.sha256(a.tobytes()).hexdigest(),hashlib.sha256(b.tobytes()).hexdigest()]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--baseline',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--workers',type=int,default=4)
    p.add_argument('--start',type=int,default=0)
    p.add_argument('--stop',type=int,default=900)
    a=p.parse_args()
    raw=a.baseline.read_bytes();base=json.loads(raw)
    expected={row[0]:row[2] for row in base['rows']}
    assert sorted(expected)==list(range(900)) and 0<=a.start<a.stop<=900
    rows=[]
    with ProcessPoolExecutor(max_workers=a.workers,initializer=init) as pool:
        for row in pool.map(check,range(a.start,a.stop),chunksize=3):
            assert row[1]==expected[row[0]],('prior reference hash',row[0])
            rows.append(row)
    assert [row[0] for row in rows]==list(range(a.start,a.stop))
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps({'baselineSha256':hashlib.sha256(raw).hexdigest(),'rows':rows},indent=2)+'\n')
    print(f'Passed {len(rows)} frame comparisons ({a.start}–{a.stop-1})',flush=True)


if __name__=='__main__':
    main()
