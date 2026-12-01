"""Verify the global headline shift against the prior source composition.

Old and new images are generated afresh from editable source. The prior
verified RGB hashes establish the identity of the historical comparison.
No exported images are used for rendering.
"""
import argparse
import hashlib
import json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from PIL import ImageChops
from glyphwire_renderer import Renderer
from glyphwire_renderer.layout_guard import HEADLINE_TOP, R11_HEADLINE_TOP, union

ROOT = Path(__file__).resolve().parents[1]
STORY = ROOT / 'stories/python-technical-demo-r11.json'


def init(story):
    global previous, current
    previous = Renderer(story, reference_r11_layout=True)
    current = Renderer(story, reference_248_layout=True)
    assert current.headline_y - previous.headline_y == 28
    assert current.headline_y == HEADLINE_TOP and previous.headline_y == R11_HEADLINE_TOP
    assert previous.S == current.S
    for old, new in zip(previous.layout_regions, current.layout_regions, strict=True):
        assert (old.name, old.start, old.end) == (new.name, new.start, new.end)
        if 'headline' in old.name:
            assert (old.box.left, old.box.right) == (new.box.left, new.box.right)
            assert (new.box.top-old.box.top, new.box.bottom-old.box.bottom) == (28,28)
        else:
            assert old.box == new.box


def check(f):
    a, b = previous.frame(f), current.frame(f)
    assert a.mode == b.mode == 'RGB' and a.size == b.size == (1080,1920)
    old_hash = hashlib.sha256(a.tobytes()).hexdigest()
    new_hash = hashlib.sha256(b.tobytes()).hexdigest()
    allowed = union([r.box for renderer in (previous,current) for r in renderer.layout_regions
                     if 'headline' in r.name and r.start <= f < r.end])
    delta = ImageChops.difference(a,b).getbbox()
    if delta:
        x,y,X,Y = delta
        assert allowed.left <= x < X <= allowed.right and allowed.top <= y < Y <= allowed.bottom, (f,delta,allowed)
    return [f,old_hash,new_hash,delta]


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--baseline',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--start',type=int,default=0)
    p.add_argument('--stop',type=int,default=900)
    p.add_argument('--workers',type=int,default=4)
    a=p.parse_args()
    baseline=json.loads(a.baseline.read_text())
    expected=dict(baseline['frameHashes'])
    assert sorted(expected)==list(range(900))
    assert 0<=a.start<a.stop<=900
    with ProcessPoolExecutor(max_workers=a.workers,initializer=init,initargs=(STORY,)) as pool:
        rows=list(pool.map(check,range(a.start,a.stop),chunksize=3))
    assert [row[0] for row in rows]==list(range(a.start,a.stop))
    assert all(row[1]==expected[row[0]] for row in rows), 'historical source hash mismatch'
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps({'baselineSha256':hashlib.sha256(a.baseline.read_bytes()).hexdigest(),
        'anchorBefore':R11_HEADLINE_TOP,'anchorAfter':HEADLINE_TOP,'rows':rows},indent=2)+'\n')


if __name__=='__main__':
    main()
