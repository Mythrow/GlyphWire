"""Compare reusable composition against the frozen R11 renderer for all frames."""
import argparse, hashlib, json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from PIL import ImageChops
import render_video_r11 as reference
from glyphwire_renderer import Renderer

def init(story):
    global engine
    engine=Renderer(story, reference_r11_layout=True)
def check(f):
    actual=engine.frame(f)
    expected=reference.render_frame(f)
    assert ImageChops.difference(actual,expected).getbbox() is None, f
    return f, hashlib.sha256(actual.tobytes()).hexdigest()
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--story',type=Path,default=Path('stories/python-technical-demo-r11.json'))
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--workers',type=int,default=4)
    a=p.parse_args()
    r=Renderer(a.story, reference_r11_layout=True)
    with ProcessPoolExecutor(max_workers=a.workers,initializer=init,initargs=(a.story,)) as pool:
        rows=list(pool.map(check,range(r.N),chunksize=4))
    assert [f for f,h in rows]==list(range(r.N))
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps({'exactRGBFrames':len(rows),'frameHashes':rows},indent=2)+'\n')
if __name__=='__main__':
    main()
