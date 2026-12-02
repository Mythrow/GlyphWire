"""Source-driven photograph and independent-thumbnail review, not a news release."""
import argparse
import json
from pathlib import Path
from PIL import ImageChops
from glyphwire_renderer import Renderer
from glyphwire_renderer.module_contract import render_layer
from glyphwire_renderer.thumbnail import render
from glyphwire_renderer.balanced_layout import CONTENT_GAP

ROOT=Path(__file__).resolve().parents[1]


def read(name):
    return json.loads((ROOT/'stories'/name).read_text())


def thumbnails(photo):
    candidates=[]
    numerical=read('gw-technical-numerical-review.json')
    weather=read('gw-technical-weather-review.json')
    for story,hero,title,label in [
        (photo,photo['heroes'][0],'Archive photography','DESIGN REVIEW'),
        (photo,photo['heroes'][1],'Circular image layout','DESIGN REVIEW'),
        (numerical,numerical['heroes'][0],'Numerical graphics','DESIGN REVIEW'),
        (numerical,numerical['heroes'][1],'Comparison graphics','DESIGN REVIEW'),
        (numerical,numerical['heroes'][2],'Trend graphics','DESIGN REVIEW'),
        (weather,weather['heroes'][0],'Weather graphics','DESIGN REVIEW'),
    ]:
        candidates.append({'id':'GW-Thumbnail-Review-'+hero['module'],
            'category':'DESIGN','headline':[[[title,'normal']]],
            'theme':'dark','background':'B',
            'hero':{'module':hero['module'],'params':hero['params']},
            'label':[[label,'normal']]})
    return candidates


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    s=read('gw-technical-photo-review.json')
    r=Renderer(s);control=Renderer({**s,'heroes':[]})
    for h in r.S['heroes']:
        m=r.modules[h['module']]
        assert render_layer(h,m,0,'enter','dark').getbbox() is None
        assert render_layer(h,m,18,'exit','dark').getbbox() is None
        b=render_layer(h,m,60,'steady','dark')
        assert b.size==m.size and b.mode=='RGBA'
        assert b.tobytes()==render_layer(h,m,60,'steady','dark').tobytes()
        later=render_layer(h,m,90,'steady','dark')
        if m.continuous:
            assert b.tobytes()!=later.tobytes()
            assert b.crop((260,180,628,500)).tobytes()==later.crop((260,180,628,500)).tobytes()
        else:
            assert b.tobytes()==later.tobytes()
        x,y=h['anchor'];w,height=m.size
        for f in (h['start']+21,h['start']+42,h['start']+120,h['start']+170):
            im=r.frame(f)
            assert im.size==(1080,1920) and im.mode=='RGB'
            d=ImageChops.difference(im,control.frame(f)).getbbox()
            assert d and x<=d[0]<d[2]<=x+w and y<=d[1]<d[3]<=y+height
            im.save(a.out/f"{h['module']}-{f:03d}.png")
        print(h['module'], 'native layer and 4 protected-region frames passed',flush=True)
    for config in thumbnails(s):
        im,regions=render(config)
        assert im.size==(1080,1920) and im.mode=='RGB'
        assert regions['hero'].top-regions['headline'].bottom>=CONTENT_GAP
        assert regions['label'].top-regions['hero'].bottom>=CONTENT_GAP
        assert regions['hero'].left+regions['hero'].right==1080
        name=config['hero']['module']
        im.save(a.out/f'thumbnail-{name}.png')
        (a.out/f'thumbnail-{name}.json').write_text(json.dumps(config,indent=2)+'\n')
        print(name,'thumbnail geometry passed',flush=True)


if __name__=='__main__':main()
