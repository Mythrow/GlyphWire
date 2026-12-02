"""Source-parameterized numerical heroes. No inferred or fabricated observations."""
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from functools import lru_cache
import re
from urllib.parse import urlsplit
from PIL import Image
from .flag_modules import circle, line
from .calendar_modules import rect
from .module_contract import Module
from .primitives import ease, rgb

COMMON = {'mode', 'source', 'scope', 'unit', 'period'}


def decimal_value(s):
    if not isinstance(s, str) or len(s)>14 or not re.fullmatch(r'-?(?:0|[1-9][0-9]*)(?:\.[0-9]{1,4})?', s):
        raise ValueError('explicit decimal string required (up to four decimal places)')
    v=Decimal(s)
    if v.is_zero() and v.is_signed():
        raise ValueError('negative zero is ambiguous')
    return v


def display(v):
    return format(v, ',f')


def common(p, extra):
    if set(p)!=COMMON|set(extra) or p['mode'] not in ('technical-example','reported-data'):
        raise ValueError('numerical module schema/mode')
    for key in ('source','scope','unit','period'):
        if not isinstance(p[key],str) or not p[key].strip() or '\n' in p[key]:
            raise ValueError(f'numerical {key} required')
    if p['mode']=='reported-data':
        u=urlsplit(p['source'])
        if u.scheme!='https' or not u.hostname or u.username or u.password:
            raise ValueError('reported data requires HTTPS source URL')


def counter_value(value, progress):
    """Presentation interpolation, not intermediate reported observations."""
    if progress<=0:
        return value.copy_abs()*0
    if progress>=1:
        return value
    v=(value*Decimal(str(progress))).quantize(Decimal(1).scaleb(value.as_tuple().exponent),rounding=ROUND_HALF_UP)
    return abs(v) if v.is_zero() else v


def bar_data(p):
    common(p,{'maximum','items'})
    maximum=decimal_value(p['maximum'])
    if maximum<=0 or not isinstance(p['items'],list) or not 2<=len(p['items'])<=4:
        raise ValueError('bars require positive maximum and 2–4 items')
    rows=[]
    for item in p['items']:
        if not isinstance(item,dict) or set(item)!={'label','value'} or not isinstance(item['label'],str) or not item['label'].strip():
            raise ValueError('bar item label/value')
        v=decimal_value(item['value'])
        if not 0<=v<=maximum:
            raise ValueError('bars require a zero baseline and values within maximum')
        rows.append((item['label'],v))
    if len({label for label,_ in rows})!=len(rows):
        raise ValueError('duplicate comparison labels')
    return maximum,rows


def trend_data(p):
    common(p,{'minimum','maximum','points'})
    lo,hi=decimal_value(p['minimum']),decimal_value(p['maximum'])
    if lo>=hi or not isinstance(p['points'],list) or not 2<=len(p['points'])<=6:
        raise ValueError('trend requires ordered bounds and 2–6 observations')
    points=[]
    for item in p['points']:
        if not isinstance(item,dict) or set(item)!={'date','value'} or not isinstance(item['date'],str) or not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}',item['date']):
            raise ValueError('trend requires exact ISO observation dates')
        d=date.fromisoformat(item['date']);v=decimal_value(item['value'])
        if not lo<=v<=hi or (points and d<=points[-1][0]):
            raise ValueError('trend value outside bounds or non-increasing dates')
        points.append((d,v))
    if p['period']!=f'{points[0][0].isoformat()} to {points[-1][0].isoformat()}':
        raise ValueError('trend period must match the observation endpoints')
    return lo,hi,points


def trend_xy(lo,hi,points):
    days=(points[-1][0]-points[0][0]).days
    return [(180+590*(d-points[0][0]).days/days,578-360*float((v-lo)/(hi-lo))) for d,v in points]


class NumericalModules:
    def numeric_label(self,role,text,box,*,size=None,align='center',layer=None,opacity=1,theme='dark',accent='normal'):
        w,gs=self.layout(role,((text,accent),),size)
        visible=[g for g in gs if g[3].getbbox()]
        if not visible:
            raise ValueError('empty numerical label')
        left=min(x+l for x,l,t,m,c in visible);right=max(x+l+m.width for x,l,t,m,c in visible)
        top=min(t for x,l,t,m,c in visible);bottom=max(t+m.height for x,l,t,m,c in visible)
        L,T,R,B=box
        origin={'left':L-left,'right':R-right,'center':(L+R-left-right)/2}[align]
        base=(T+B-top-bottom)/2
        for x,l,t,m,c in visible:
            px,py=round(origin+x+l),round(base+t)
            if not (L<=px and px+m.width<=R and T<=py and py+m.height<=B):
                raise ValueError(f'numerical label does not fit: {text}')
            if layer is not None and opacity>0:
                glyph=Image.new('RGBA',m.size,(*rgb(self.text_color(c,theme)),255))
                glyph.putalpha(m if opacity==1 else m.point(lambda q:round(q*opacity)))
                layer.alpha_composite(glyph,(px,py))

    def numeric_context(self,p,layer=None,opacity=1,theme='dark'):
        self.numeric_label('topic',p['scope'],(20,12,868,62),layer=layer,opacity=opacity,theme=theme)
        self.numeric_label('secondaryLabel',p['unit']+'  /  '+p['period'],(20,68,868,116),layer=layer,opacity=opacity,theme=theme)

    def example_label(self,p,layer,opacity,theme,height):
        if p['mode']=='technical-example':
            self.numeric_label('secondaryLabel','TECHNICAL EXAMPLE',(20,height-50,868,height-8),layer=layer,opacity=opacity,theme=theme)

    @lru_cache(maxsize=128)
    def counter_size(self,raw):
        v=decimal_value(raw)
        # Measure every possible displayed entry frame. The font size is fixed
        # for the entire track, even when digit count changes.
        strings={display(counter_value(v,ease(f/self.M['heroInDuration']))) for f in range(self.M['heroInDuration']+1)}
        for size in range(176,71,-4):
            try:
                for s in strings:self.numeric_label('keyFigure',s,(20,190,868,430),size=size)
                return size
            except ValueError:
                continue
        raise ValueError('key figure cannot fit at review size minimum')

    def validate_counter(self,p):
        common(p,{'value'});decimal_value(p['value']);self.counter_size(p['value'])
        self.numeric_context(p)

    def hero_key_figure(self,local,mode,*,sample,size,params,theme):
        p=self.phase(local,mode);k=p if mode=='enter' else 1
        value=counter_value(decimal_value(params['value']),k)
        im=Image.new('RGBA',size)
        self.numeric_context(params,im,p,theme)
        self.numeric_label('keyFigure',display(value),(20,190,868,430),size=self.counter_size(params['value']),layer=im,opacity=p,theme=theme,accent='primary' if theme=='dark' else 'normal')
        self.example_label(params,im,p,theme,size[1])
        return im

    def validate_bars(self,p):
        maximum, rows = bar_data(p)
        self.numeric_context(p)
        pitch = 132 if len(rows) == 4 else 144
        for j, (name, value) in enumerate(rows):
            y = 148 + j * pitch
            self.numeric_label('topic', name, (30, y, 610, y+44), align='left')
            self.numeric_label('topicSubtext', display(value), (640, y-8, 858, y+48), align='right')
        y = 146 + len(rows)*pitch - 9
        self.numeric_label('secondaryLabel', '0', (30, y, 200, y+42), align='left')
        self.numeric_label('secondaryLabel', display(maximum), (650, y, 858, y+42), align='right')

    def hero_comparison_bars(self, local, mode, *, sample, size, params, theme):
        maximum, rows = bar_data(params)
        opacity = self.phase(local, mode)
        progress = opacity if mode == 'enter' else 1
        color = self.C['secondary'] if theme == 'dark' else self.ink(theme)
        shapes = [f'<defs><linearGradient id="fluid" x1="0" y1="0" x2="0" y2="1">'
                  f'<stop offset="0" stop-color="{color}" stop-opacity="1"/>'
                  f'<stop offset="1" stop-color="{color}" stop-opacity=".78"/>'
                  '</linearGradient></defs>']
        pitch = 132 if len(rows) == 4 else 144
        labels = []
        for j, (name, value) in enumerate(rows):
            y = 148 + j * pitch
            cy = y + 83
            labels.append(('topic', name, (30, y, 610, y+44), 'left'))
            if mode != 'enter':
                labels.append(('topicSubtext', display(value), (640, y-8, 858, y+48), 'right'))
            shapes.extend([
                rect(36, cy-26, 816, 52, color, 'none', 1, 26, .09),
                rect(36, cy-26, 816, 52, 'none', color, 1, 26, .38)])
            width = 816 * float(value / maximum) * progress
            if width > 0:
                # A single continuous colored body: no terminal marker, no
                # extension past the exact proportional data endpoint.
                shapes.append(rect(36, cy-22, width, 44, 'url(#fluid)',
                                   'none', 1, min(22, width/2)))
            for n in range(1, 20):
                x = 36 + 816*n/20
                shapes.append(line(x, cy+31, x, cy+36, color, 1, .42))
        y = 146 + len(rows)*pitch - 9
        labels.extend([('secondaryLabel', '0', (30, y, 200, y+42), 'left'),
                       ('secondaryLabel', display(maximum), (650, y, 858, y+42), 'right')])
        im = self.svg_layer(size, shapes, opacity, sample)
        self.numeric_context(params, im, opacity, theme)
        for role, txt, box, align in labels:
            self.numeric_label(role, txt, box, align=align, layer=im, opacity=opacity, theme=theme)
        self.example_label(params, im, opacity, theme, size[1])
        return im


    def trend_labels(self,p,layer=None,opacity=1,theme='dark',reveal=True):
        lo,hi,points=trend_data(p);self.numeric_context(p,layer,opacity,theme)
        for i,v in enumerate((hi,(lo+hi)/2,lo)):
            y=218+i*180
            self.numeric_label('secondaryLabel',display(v.normalize()),(8,y-23,160,y+23),align='right',layer=layer,opacity=opacity,theme=theme)
        self.numeric_label('topic','Latest: '+display(points[-1][1]),(20,132,868,190),layer=layer if reveal else None,opacity=opacity,theme=theme)
        for d,box,align in ((points[0][0],(180,601,470,647),'left'),(points[-1][0],(480,601,770,647),'right')):
            self.numeric_label('secondaryLabel',d.isoformat(),box,align=align,layer=layer,opacity=opacity,theme=theme)

    def validate_trend(self,p):
        self.trend_labels(p)

    def hero_trend_line(self,local,mode,*,sample,size,params,theme):
        lo,hi,pts=trend_data(params)
        xy=trend_xy(lo,hi,pts)
        a=self.phase(local,mode); k=a if mode=='enter' else 1
        c=self.C; ink=self.ink(theme)
        cyan=c['secondary'] if theme=='dark' else ink
        lime=c['primary'] if theme=='dark' else ink
        cutoff=180+590*k
        partial=[xy[0]]
        for (x,y),(X,Y) in zip(xy,xy[1:]):
            if cutoff>x:
                z=min(1,(cutoff-x)/(X-x))
                partial.append((x+(X-x)*z,y+(Y-y)*z))
        s=[]
        # subtle grid + stronger green primary aesthetic
        for n in range(5):
            y=218+n*90
            s.append(line(180,y,770,y,ink,1,.14 if n%2 else .24))
        for n in range(7):
            x=180+590*n/6
            s.append(line(x,218,x,578,cyan,1,.08))
        s.append(line(180,218,180,578,ink,2,.55))
        for x,_ in xy:
            s.append(line(x,578,x,590,ink,2,.55))
        if len(partial)>1:
            path=' '.join(f'{x:.3f},{y:.3f}' for x,y in partial)
            # green holographic area fill, cyan stays secondary accent
            s.append(f'<defs><linearGradient id="area" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{lime}" stop-opacity=".30"/><stop offset="1" stop-color="{lime}" stop-opacity=".03"/></linearGradient></defs>')
            s.append(f'<polygon points="180,578 {path} {partial[-1][0]},578" fill="url(#area)"/>')
            s.append(f'<polyline points="{path}" fill="none" stroke="{lime}" stroke-width="18" stroke-opacity=".08" stroke-linejoin="round" stroke-linecap="round"/>')
            s.append(f'<polyline points="{path}" fill="none" stroke="{lime}" stroke-width="6" stroke-linejoin="round" stroke-linecap="round"/>')
        # near-glowing solid dots, not hollow
        for j,((x,y),(dt,v)) in enumerate(zip(xy,pts)):
            if x>cutoff:
                continue
            s.extend([
                circle(x,y,13,lime,'none',1,.18),
                circle(x,y,9,lime,'none',1,.30),
                circle(x,y,5,lime,'none',1,1),
            ])
            if j==len(xy)-1:
                s.extend([
                    circle(x,y,24,'none',lime,2,.55),
                    circle(x,y,16,'none',cyan,2,.35),
                ])
        im=self.svg_layer(size,s,a,sample)
        self.trend_labels(params,im,a,theme,reveal=mode!='enter')
        self.example_label(params,im,a,theme,size[1])
        return im

    def numerical_registry(self):
        entry=self.M['heroInDuration']
        return {'key-figure':Module(self.hero_key_figure,(888,520),self.validate_counter,entry_frames=entry),
                'comparison-bars':Module(self.hero_comparison_bars,(888,800),self.validate_bars,entry_frames=entry),
                'trend-line':Module(self.hero_trend_line,(888,730),self.validate_trend,entry_frames=entry)}
