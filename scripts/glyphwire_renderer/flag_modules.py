"""Ports of the editable circular flag hub and connection from src/shorts/heroArt.ts.

Registered native sizes preserve original geometry. All participants and relationship
states are explicit; no missing flags or inferred tensions. Global entry/exit is R11.
"""
import base64
import io
import math
import re
from functools import lru_cache
from PIL import Image
import cairosvg
from .primitives import ease, git_blob_sha
from .module_contract import Module

FLAG_BLOBS = {
    'US': 'dc307842dc00767d8c6cae9594b20bd3a2940bba',
    'CN': '9f895a4429c645d973da6e1b805d2587897b3fba',
    'JP': 'f3e72c223a766eb2f8fb278afb6a104b18eca989',
    'EU': 'cffe084cb06a3efd0455384108573f274d7a63c6',
}

def _flag(code):
    if not isinstance(code, str) or code not in FLAG_BLOBS:
        raise ValueError('flag requires a pinned supported code')

def validate_network(p):
    if set(p) != {'center', 'partners'}:
        raise ValueError('network requires center and partners')
    _flag(p['center'])
    partners = p['partners']
    if not isinstance(partners, list) or not 1 <= len(partners) <= 16:
        raise ValueError('network partner count')
    for code in partners:
        _flag(code)
    if len(set(partners)) != len(partners) or p['center'] in partners:
        raise ValueError('duplicate or self relationship')

def validate_connection(p):
    if set(p) != {'left', 'right', 'status'}:
        raise ValueError('connection requires left/right/status')
    _flag(p['left'])
    _flag(p['right'])
    if p['left'] == p['right'] or p['status'] not in ('neutral', 'cooperation', 'tension'):
        raise ValueError('connection relationship')

def point(cx, cy, r, a):
    return cx + r*math.cos(a), cy + r*math.sin(a)

def circle(x, y, r, fill, stroke='none', width=1, opacity=1):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" opacity="{opacity}"/>'

def line(x, y, ex, ey, color, width=2, opacity=1):
    return f'<line x1="{x}" y1="{y}" x2="{ex}" y2="{ey}" stroke="{color}" stroke-width="{width}" stroke-linecap="round" opacity="{opacity}"/>'

class FlagModules:
    @lru_cache(maxsize=8)
    def flag_uri(self, code):
        _flag(code)
        raw = (self.ROOT/'brand/flags'/f'{code.lower()}.svg').read_bytes()
        if git_blob_sha(raw) != FLAG_BLOBS[code]:
            raise ValueError('flag asset hash mismatch')
        # CairoSVG does not resolve CSS custom properties; use the asset's own fallback colours.
        normalized = re.sub(rb'var\(--flag-palette-[a-z-]+,\s*(#[0-9a-fA-F]{3,6})\)', rb'\1', raw)
        if b'var(' in normalized:
            raise ValueError('unsupported flag colour variable')
        return 'data:image/png;base64,'+base64.b64encode(cairosvg.svg2png(bytestring=normalized, output_width=1024, output_height=1024)).decode('ascii')

    def flag_svg(self, code, x, y, r, opacity):
        c = self.C
        return (f'<g opacity="{opacity}">'+circle(x,y,r+5,c['panel'],c['border'],2)
                +f'<image href="{self.flag_uri(code)}" x="{x-r}" y="{y-r}" width="{2*r}" height="{2*r}"/>'
                +circle(x,y,r+1,'none',c['muted'],1,.35)+'</g>')

    def flag_glyphs(self, x, y, r, axes, elapsed, theme, *, gap, opacity=1):
        """Exterior decorative signal arcs and ticks, never data or flag ink.

        Axes are chosen between relationship paths. All distances are local
        native pixels; the original circular flag and its border are unchanged.
        """
        c=self.C
        cyan=c['secondary'] if theme=='dark' else self.ink(theme)
        lime=c['primary'] if theme=='dark' else self.ink(theme)
        radius=r+gap
        small=r<60
        width=2 if small else 3
        shapes=[]
        for i,axis in enumerate(axes):
            a=math.radians(axis)
            pulse=.62+.18*math.sin(elapsed*math.tau/120+i*1.4)
            for j,(lo,hi) in enumerate(((-25,-10),(-6,12),(16,27))):
                sx,sy=point(x,y,radius,a+math.radians(lo))
                ex,ey=point(x,y,radius,a+math.radians(hi))
                color=lime if j==1 else cyan
                shapes.append(f'<path d="M{sx:.3f} {sy:.3f} A{radius:.3f} {radius:.3f} 0 0 1 {ex:.3f} {ey:.3f}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" opacity="{pulse:.4f}"/>')
            for offset in (-20,-10,0,10,20):
                angle=a+math.radians(offset)
                sx,sy=point(x,y,radius+5,angle)
                ex,ey=point(x,y,radius+(10 if offset==0 else 8),angle)
                shapes.append(line(sx,sy,ex,ey,cyan,1.5 if small else 2,.42))
            # Short right-angle terminal, separated from the arc and crop.
            sx,sy=point(x,y,radius+5,a+math.radians(33))
            ex,ey=point(x,y,radius+11,a+math.radians(33))
            tx,ty=ex-5*math.sin(a+math.radians(33)),ey+5*math.cos(a+math.radians(33))
            shapes.append(f'<path d="M{sx:.3f} {sy:.3f} L{ex:.3f} {ey:.3f} L{tx:.3f} {ty:.3f}" fill="none" stroke="{cyan}" stroke-width="{width-0.5}" stroke-linejoin="round" opacity="{pulse*.72:.4f}"/>')
        return f'<g opacity="{opacity}">'+''.join(shapes)+'</g>'

    def svg_layer(self, size, layers, opacity, sample):
        if sample != 4:
            raise ValueError('native modules require 4x source sampling')
        w,h=size
        svg=f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><g opacity="{opacity}">'+''.join(layers).replace(' href="',' xlink:href="')+'</g></svg>'
        im=Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(), output_width=w*sample, output_height=h*sample))).convert('RGBA')
        return im.resize(size, Image.Resampling.BOX)

    def phase(self, local, mode):
        return ease(local/self.M['heroInDuration']) if mode=='enter' else 1-ease(local/self.M['heroOutDuration']) if mode=='exit' else 1.0

    def hero_partner_network(self, local, mode, *, sample, size, params, theme, elapsed=0):
        validate_network(params)
        c=self.C
        p=self.phase(local,mode)
        cx=cy=410
        partners=params['partners']
        n=len(partners)
        ring=295
        layers=[circle(cx,cy,320,'none',c['border'],1,.8),
                circle(cx,cy,ring,'none',c['primary'],3,.58),
                circle(cx,cy,126,'none',c['primary'],2,.4),
                circle(cx,cy,115,'none',c['secondary'],1,.35)]
        for i,code in enumerate(partners):
            angle=-math.pi/2+i*2*math.pi/n
            x,y=point(cx,cy,ring,angle)
            sx,sy=point(cx,cy,112,angle)
            k=ease((local/self.M['heroInDuration']-i/n*.45)/.55) if mode=='enter' else 1
            layers.append(line(sx,sy,sx+(x-sx)*k,sy+(y-sy)*k,c['primary'],3,.75))
            if k>0:
                if mode!='exit':
                    pulse=(elapsed*.009+i/n)%1
                    layers.append(circle(sx+(x-sx)*pulse,sy+(y-sy)*pulse,3,c['secondary'],opacity=.65*k))
                r=48*(.7+.3*k)
                direction=math.degrees(angle)
                layers.append(self.flag_glyphs(x,y,r,(direction-90,direction+90),elapsed,theme,gap=12,opacity=k))
                layers.append(self.flag_svg(code,x,y,r,k))
        r=105*(.78+.22*p)
        axes=tuple(-90+360*(i+.5)/n for i in range(n))
        layers.append(self.flag_glyphs(cx,cy,r,axes,elapsed,theme,gap=34))
        layers.append(self.flag_svg(params['center'],cx,cy,r,1))
        return self.svg_layer(size,layers,p,sample)

    def hero_flag_connection(self, local, mode, *, sample, size, params, theme, elapsed=0):
        validate_connection(params)
        c=self.C
        p=self.phase(local,mode)
        col=c[{'neutral':'muted','cooperation':'primary','tension':'alert'}[params['status']]]
        cy=164
        sx,ex=254,566
        k=p if mode=='enter' else 1
        layers=[line(sx,cy,sx+(ex-sx)*k,cy,col,8),
                line(sx,cy-18,sx+(ex-sx)*k,cy-18,c['border'],2,.75),
                line(sx,cy+18,sx+(ex-sx)*k,cy+18,c['border'],2,.75)]
        if mode!='exit':
            q=(elapsed*.009)%1
            layers.append(circle(sx+(ex-sx)*q,cy,5,c['text'],opacity=.75*math.sin(math.pi*q)))
        for code,x in ((params['left'],131),(params['right'],689)):
            r=123*(.78+.22*k)
            layers.append(self.flag_glyphs(x,cy,r,(-90,90),elapsed,theme,gap=15))
            layers.append(self.flag_svg(code,x,cy,r,1))
        return self.svg_layer(size,layers,p,sample)

    def flag_registry(self):
        assets=tuple(f'brand/flags/{k.lower()}.svg' for k in FLAG_BLOBS)
        return {'partner-network':Module(self.hero_partner_network,(820,820),validate_network,assets=assets,continuous=True),
                'flag-connection':Module(self.hero_flag_connection,(820,328),validate_connection,assets=assets,continuous=True)}
