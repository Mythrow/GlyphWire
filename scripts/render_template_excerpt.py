"""Render an explicit contiguous native motion excerpt, not a full template video."""
import argparse
import json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from glyphwire_renderer import Renderer
from glyphwire_renderer.cli import init, encode, sha
from PIL import Image


def frame(job):
    index,dest,start=job
    from glyphwire_renderer import cli
    im=cli.engine.frame(index)
    assert im.size==(1080,1920) and im.mode=='RGB'
    im.save(dest/f'{index-start:06d}.png',compress_level=1)
    return index


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--story',type=Path,required=True)
    p.add_argument('--source-commit',required=True)
    p.add_argument('--start',type=int,required=True)
    p.add_argument('--stop',type=int,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--workers',type=int,default=4)
    a=p.parse_args();r=Renderer(a.story)
    assert 0<=a.start<a.stop<=r.N
    out=a.out.resolve();out.parent.mkdir(parents=True,exist_ok=True)
    seq=out.parent/'lossless';seq.mkdir(exist_ok=False)
    with ProcessPoolExecutor(max_workers=a.workers,initializer=init,initargs=(a.story,)) as pool:
        ids=list(pool.map(frame,((f,seq,a.start) for f in range(a.start,a.stop)),chunksize=3))
    assert ids==list(range(a.start,a.stop))
    result=encode(seq,out,len(ids))
    result.update({'sourceCommit':a.source_commit,'storySha256':sha(a.story),
                   'startFrame':a.start,'stopFrameExclusive':a.stop,
                   'sourceFrames':len(ids),'fullTemplate':False,
                   'audio':None,'publicationApproved':False,'visualReview':'pending'})
    out.with_suffix('.qa.json').write_text(json.dumps(result,indent=2)+'\n')
    print('Native motion excerpt:',len(ids),'frames',flush=True)


if __name__=='__main__':main()
