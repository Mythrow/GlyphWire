"""Independent native thumbnail composition using the shared layout and modules."""
import argparse
import json
from pathlib import Path
from .renderer import Renderer
from .balanced_layout import CONTENT_GAP, headline_box
from .layout_guard import Box, text_envelope
from .module_contract import render_layer


def plan(config):
    if set(config)!={'id','category','headline','theme','background','hero','label'}:
        raise ValueError('thumbnail schema')
    s={'schemaVersion':1,'id':config['id'],'durationFrames':600,'category':config['category'],
       'headline':config['headline'],'shrinkAt':599,'adaptiveText':True,
       'beats':[{'start':0,'theme':config['theme'],'background':config['background'],'texts':[]}],
       'heroes':[],'transitions':[]}
    r=Renderer(s)
    f=240  # all headline glyphs settled; no persistent-headline shrink
    head=headline_box(r,f,f+1)
    label=config['label']
    w,gs=r.layout('topicSubtext',tuple(tuple(s) for s in label))
    label_box=text_envelope(w,gs,1660,exits=False)
    if not label_box.inside(Box(95,0,985,1720)):
        raise ValueError('thumbnail label outside safe region')
    module=r.modules[config['hero']['module']]
    width,height=module.size
    top=head.bottom+CONTENT_GAP
    bottom=label_box.top-CONTENT_GAP
    if height>bottom-top:
        raise ValueError('thumbnail hero does not fit without reducing native labels')
    y=top+(bottom-top-height)//2
    x=(1080-width)//2
    h={'id':'thumbnail-hero','module':config['hero']['module'],'params':config['hero'].get('params',{}),
       'anchor':[x,y],'start':0,'enterEnd':42,'exitStart':582,'end':600,'exitOffset':1}
    from .module_contract import validate_layer
    validate_layer(h,module)
    return r,h,{'headline':head,'hero':Box(x,y,x+width,y+height),'label':label_box}


def render(config):
    r,h,regions=plan(config)
    theme=config['theme']
    im=r.chrome(240,r.S['beats'][0])
    hero=render_layer(h,r.modules[h['module']],198,'steady',theme)
    im.paste(hero,tuple(h['anchor']),hero)
    r.text(im,'topicSubtext',config['label'],240,0,1660,theme)
    return im,regions


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--config',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    im,regions=render(json.loads(a.config.read_text()))
    a.out.parent.mkdir(parents=True,exist_ok=True)
    im.save(a.out)
    print(regions)


if __name__=='__main__':
    main()
