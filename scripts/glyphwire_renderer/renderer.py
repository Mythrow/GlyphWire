"""Story-driven R11 composition with isolated per-story state."""
import json
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np
from .primitives import git_blob_sha, ease
from .typography import Typography
from .logo import SignalLogo
from .backgrounds import Backgrounds, STYLES
from .graphics import Graphics
from .timeline import Timeline
from .module_contract import render_layer
from .layout_guard import HEADLINE_TOP, R11_HEADLINE_TOP, preflight_layout
from .adaptive_text import prepare
from .balanced_layout import HEADLINE_ORIGIN, arrange

class Renderer(Typography, SignalLogo, Backgrounds, Graphics):
    def __init__(self, story, root=None, *, reference_r11_layout=False, reference_248_layout=False):
        # Historical qualification only; the production entry point always uses the current anchor.
        if reference_r11_layout and reference_248_layout:
            raise ValueError("choose one historical layout")
        historical = reference_r11_layout or reference_248_layout
        self.headline_y = R11_HEADLINE_TOP if reference_r11_layout else HEADLINE_TOP if historical else HEADLINE_ORIGIN
        self.historical_header=historical
        self.ROOT=Path(root or Path(__file__).resolve().parents[2])
        tokens=json.loads((self.ROOT/'brand/tokens.json').read_text())
        self.C=tokens['palette']
        self.R=tokens['typography']['roles']
        self.W,self.H,self.FPS=(tokens['frame'][k] for k in ('width','height','fps'))
        assert (self.W,self.H,self.FPS)==(1080,1920,60)
        self.M=json.loads((self.ROOT/'config/motion-r11.json').read_text())
        assert self.M['fps']==self.FPS
        self.S=json.loads(Path(story).read_text()) if isinstance(story,(str,Path)) else json.loads(json.dumps(story))
        self.N=self.S['durationFrames']
        self.LOGO_BYTES=(self.ROOT/'brand/logo/glyphwire-mark-transparent.svg').read_bytes()
        assert git_blob_sha(self.LOGO_BYTES)=='c14e8c210f832051a852ec24f565d67735c662b1'
        self.load_fonts()
        assert len(self.fonts)==5
        self.modules=self.hero_registry()
        self.timeline=Timeline(self.S,self.C,self.R,STYLES,self.modules,self.M)
        self.headline_size = None
        if any(k in c for b in self.S['beats'] for c in b['texts'] for k in ('fontSize', 'glyphOffset')):
            raise ValueError('reserved internal text fields')
        prepare(self)
        # Preflight actual glyph coverage before any frame generation.
        self.layout('header',((self.S['category'],'normal'),))
        for line in self.S['headline']:
            self.layout('openingHeadline',tuple(tuple(x) for x in line),self.headline_size)
        for beat in self.S['beats']:
            for c in beat['texts']:
                self.layout(c['role'],tuple(tuple(x) for x in c['spans']),c.get('fontSize'))
        self.layout_regions = preflight_layout(self) if historical else arrange(self)
        if not historical:
            self.timeline=Timeline(self.S,self.C,self.R,STYLES,self.modules,self.M)

    def chrome(self, frame, beat):
        theme=beat['theme']
        im=self.background(theme,beat['background'],frame)
        mark=self.animated_logo(frame)
        im.paste(mark,(864,96),mark)
        _,gs=self.layout('header',((self.S['category'],'normal'),))
        top=min(v[2] for v in gs)
        bottom=max(v[2]+v[3].height for v in gs)
        accent='normal' if self.historical_header else self.R['header']['themeAccent'][theme]
        self.text(im,'header',[(self.S['category'],accent)],frame,0,156-(top+bottom)/2,theme,left=True)
        lay=Image.new('RGBA',(self.W,260),(0,0,0,0))
        idx=0
        for li,line in enumerate(self.S['headline']):
            idx+=self.text(lay,'openingHeadline',line,frame,0,90+li*108,theme,idx=idx,size=self.headline_size)
        scale=1-.44*ease((frame-self.S['shrinkAt'])/self.M['shrinkDuration'])
        size=(round(self.W*scale),round(260*scale))
        lay=lay.resize(size,Image.Resampling.LANCZOS)
        im.paste(lay,((self.W-size[0])//2,self.headline_y),lay)
        return im

    def progress(self, im, frame):
        d=ImageDraw.Draw(im)
        d.rounded_rectangle((96,1816,983,1823),radius=4,fill=self.C['muted'])
        w=round(888*frame/(self.N-1))
        if w:
            d.rounded_rectangle((96,1816,95+w,1823),radius=min(4,max(1,w//2)),fill=self.C['primary'])
        return im

    def frame(self, frame):
        state=self.timeline.state(frame)
        if state.transition:
            t=state.transition
            p=ease((frame-t['start'])/max(1,t['end']-t['start']-1))
            edge=-24+(self.W+48)*p
            mask=Image.fromarray(np.clip((edge-np.arange(self.W)+24)/48*255,0,255).astype('uint8')[None,:]).resize((self.W,self.H))
            left=self.chrome(frame,self.S['beats'][t['toBeat']])
            right=self.chrome(frame,self.S['beats'][t['fromBeat']])
            return self.progress(Image.composite(left,right,mask),frame)
        b=state.beat
        im=self.chrome(frame,b)
        for c in b['texts']:
            self.text(im,c['role'],c['spans'],frame,c['start'],c['baseline'],b['theme'],c['end'],idx=c.get('glyphOffset',0),size=c.get('fontSize'))
        if state.hero:
            h=state.hero
            local,mode=self.timeline.hero_state(h,frame)
            hero=render_layer(h,self.modules[h['module']],local,mode,b['theme'])
            im.paste(hero,tuple(h['anchor']),hero)
        return self.progress(im,frame)
