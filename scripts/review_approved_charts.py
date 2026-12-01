"""Reproduce the owner-approved numerical designs using the production registry."""
import argparse
import copy
import json
from pathlib import Path
from glyphwire_renderer import Renderer

ROOT=Path(__file__).resolve().parents[1]


def story_for(module):
    base=json.loads((ROOT/'stories/gw-technical-numerical-review.json').read_text())
    bar=module=='comparison-bars'
    hero=copy.deepcopy(base['heroes'][1 if bar else 2])
    hero.update(id=module,module=module,start=0,enterEnd=42,exitStart=162,end=180,exitOffset=1)
    base.update(id='GW-Approved-Chart-Review-'+module,durationFrames=180,shrinkAt=0,
                headline=[[['Comparison graphics' if bar else 'Trend graphics','normal']]],
                beats=[base['beats'][0]],heroes=[hero])
    return base


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    for name in ('comparison-bars','trend-line'):
        r=Renderer(story_for(name))
        for f in (21,42,120,170):
            r.frame(f).save(a.out/f'{name}-{f:03d}.png')


if __name__=='__main__':main()
