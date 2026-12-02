"""Tariff reference instrument geometry, with explicit non-factual/data modes.

No invented radar detections or oscillating reported rates. Source geometry:
src/shorts/heroArt.ts. SVG primitives and genuine independent font masks.
"""
import math
import re
from decimal import Decimal
from PIL import Image
from .flag_modules import circle, line, point
from .module_contract import Module
from .primitives import rgb


def arc(cx, cy, r, start, end, color, width, opacity=1):
    if end <= start:
        return ''
    x, y = point(cx, cy, r, start)
    ex, ey = point(cx, cy, r, end)
    large = int(end-start > math.pi)
    return (f'<path d="M {x} {y} A {r} {r} 0 {large} 1 {ex} {ey}" '
            f'fill="none" stroke="{color}" stroke-width="{width}" '
            f'stroke-linecap="round" opacity="{opacity}"/>')


def validate_radar(p):
    if p != {'mode': 'illustrative'}:
        raise ValueError('radar is an illustrative schematic; no invented detections')


def numeric(text):
    if not isinstance(text, str) or len(text)>12 or not re.fullmatch(r'-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?', text):
        raise ValueError('dial numbers must be explicit finite decimal strings')
    return Decimal(text)


def dial_values(p):
    if set(p) != {'minimum', 'maximum', 'value', 'unit', 'scope', 'source', 'mode'}:
        raise ValueError('dial requires explicit bounds, value, unit, scope, source and mode')
    low, high, value = (numeric(p[k]) for k in ('minimum','maximum','value'))
    if not low < high or not low <= value <= high:
        raise ValueError('dial value outside explicit range')
    if p['mode'] not in ('technical-example', 'reported-data'):
        raise ValueError('dial mode')
    if any(not isinstance(p[k],str) or not p[k].strip() for k in ('unit','scope','source')):
        raise ValueError('dial unit/scope/source required')
    if p['mode']=='reported-data' and not p['source'].startswith('https://'):
        raise ValueError('reported-data dial requires an explicit source URL')
    return low, high, value


class InstrumentModules:
    def instrument_label(self, role, text, center, limit, *, layer=None, opacity=1, theme='dark'):
        width, glyphs = self.layout(role, ((text,'normal'),))
        boxes = []
        # Use actual font mask dimensions and a centered baseline at the
        # optical ink center; retain genuine approved role sizes.
        top = min(g[2] for g in glyphs if g[3].getbbox())
        bottom = max(g[2]+g[3].height for g in glyphs if g[3].getbbox())
        base = center[1]-(top+bottom)/2
        origin = center[0]-width/2
        for x,l,t,mask,_ in glyphs:
            if not mask.getbbox():
                continue
            px,py = round(origin+x+l),round(base+t)
            box=(px,py,px+mask.width,py+mask.height)
            if not (limit[0]<=box[0]<box[2]<=limit[2] and limit[1]<=box[1]<box[3]<=limit[3]):
                raise ValueError(f'instrument label does not fit: {text}')
            boxes.append(box)
            if layer is not None:
                glyph=Image.new('RGBA',mask.size,(*rgb(self.ink(theme)),255))
                glyph.putalpha(mask if opacity==1 else mask.point(lambda q: round(q*opacity)))
                layer.alpha_composite(glyph,(px,py))
        if not boxes:
            raise ValueError('instrument label has no ink')

    def animated_local_label(self,role,text,center,limit,*,layer,elapsed,start,opacity=1,theme='dark'):
        """R11 character entrance for independent native-module labels.

        Stable glyph origins and semantic colour; the caller reserves the
        full 14px entrance travel in its collision/edge envelope.
        """
        from .primitives import ease
        width, glyphs = self.layout(role, ((text,'normal'),))
        top=min(g[2] for g in glyphs if g[3].getbbox())
        bottom=max(g[2]+g[3].height for g in glyphs if g[3].getbbox())
        origin=center[0]-width/2; base=center[1]-(top+bottom)/2
        for i,(x,l,t,mask,_) in enumerate(glyphs):
            if not mask.getbbox():
                continue
            a=ease((elapsed-start-i*self.M['glyphStagger'])/self.M['glyphInDuration'])
            px=round(origin+x+l);py=round(base+t+14*(1-a))
            if not (limit[0]<=px and px+mask.width<=limit[2] and limit[1]<=py and py+mask.height<=limit[3]):
                raise ValueError(f'animated local label outside envelope: {text}')
            if a*opacity>0:
                g=Image.new('RGBA',mask.size,(*rgb(self.ink(theme)),255))
                g.putalpha(mask.point(lambda q:round(q*a*opacity)))
                layer.alpha_composite(g,(px,py))

    def dial_labels(self, p):
        labels = [
            ('secondaryLabel', p['minimum'], (116,600), (10,571,235,630)),
            ('secondaryLabel', p['maximum'], (704,600), (585,571,810,630)),
            ('topicSubtext', p['value']+' '+p['unit'], (410,660), (70,620,750,705)),
            ('secondaryLabel', p['scope'], (410,733), (24,709,796,757)),
        ]
        if p['mode']=='technical-example':
            labels.append(('secondaryLabel','TECHNICAL EXAMPLE',(410,785),(24,761,796,811)))
        return labels

    def validate_dial(self, p):
        dial_values(p)
        for role, text, center, limit in self.dial_labels(p):
            self.instrument_label(role,text,center,limit)

    def hero_radar(self, local, mode, *, sample, size, params, theme, elapsed):
        validate_radar(params)
        c=self.C; p=self.phase(local,mode)
        cx=cy=410; rr=340
        # Reference geometry and a continuously advancing schematic scan. No
        # target markers: such marks would suggest observations not supplied.
        sweep=math.radians(elapsed*1.5-90)
        layers=[circle(cx,cy,rr+14,'none',c['border'],2)]
        for i,r in enumerate((105,195,275,340)):
            k=p if mode=='enter' else 1
            layers.append(arc(cx,cy,r,-math.pi/2,-math.pi/2+math.tau*.9995*k,c['primary'],5 if i==3 else 3,.43))
        for i in range(48):
            a=i*math.pi/24
            x,y=point(cx,cy,rr+5,a); ex,ey=point(cx,cy,rr+(23 if i%4==0 else 12),a)
            layers.append(line(x,y,ex,ey,c['muted'],2 if i%4==0 else 1,.48))
        layers.extend((line(cx-rr,cy,cx+rr,cy,c['secondary'],1,.17),line(cx,cy-rr,cx,cy+rr,c['secondary'],1,.17)))
        for i in range(1,17):
            x,y=point(cx,cy,rr,sweep-i*.035)
            layers.append(line(cx,cy,x,y,c['primary'],4,.13*(1-i/17)))
        x,y=point(cx,cy,rr,sweep)
        layers.extend((line(cx,cy,x,y,c['primary'],4),circle(x,y,5,c['primary']),circle(cx,cy,10,c['primary'])))
        im=self.svg_layer(size,layers,p,sample)
        self.instrument_label('secondaryLabel','ILLUSTRATIVE',(410,797),(24,778,796,818),layer=im,opacity=p,theme=theme)
        return im

    def hero_rate_dial(self, local, mode, *, sample, size, params, theme, elapsed):
        low,high,value=dial_values(params)
        c=self.C; p=self.phase(local,mode)
        cx,cy,r=410,535,300
        fraction=float((value-low)/(high-low))
        k=p if mode=='enter' else 1
        theta=math.pi+math.pi*fraction*k
        layers=[arc(cx,cy,r,math.pi,math.pi+math.pi*k,c['border'],30),
                arc(cx,cy,r+29,math.pi,math.pi+math.pi*k,c['secondary'],2,.35)]
        for i in range(21):
            a=math.pi+i*math.pi/20
            x,y=point(cx,cy,r-24,a); ex,ey=point(cx,cy,r-(54 if i%5==0 else 39),a)
            layers.append(line(x,y,ex,ey,c['muted'],4 if i%5==0 else 2,.65))
        layers.append(arc(cx,cy,r,math.pi,theta,c['primary'],12,.9))
        x,y=point(cx,cy,r-65,theta)
        # A stable reported value, not the historical sinusoidal false rate.
        layers.extend((line(cx,cy,x,y,c['primary'],8),circle(x,y,8,c['primary']),
                       circle(cx,cy,27,c['panel'],c['secondary'],2),
                       circle(cx,cy,12,c['primary']),
                       circle(cx,cy,34+3*math.sin(elapsed/12),'none',c['secondary'],2,.25)))
        im=self.svg_layer(size,layers,p,sample)
        for role,text,center,limit in self.dial_labels(params):
            self.instrument_label(role,text,center,limit,layer=im,opacity=p,theme=theme)
        return im

    def instrument_registry(self):
        return {'radar':Module(self.hero_radar,(820,820),validate_radar,continuous=True),
                'rate-dial':Module(self.hero_rate_dial,(820,820),self.validate_dial,continuous=True)}
