"""Weather illustration, not radar or live observations. Explicit valid time and source."""
from datetime import datetime
from functools import lru_cache
import math
from urllib.parse import urlsplit
from .module_contract import Module
from .numerical_modules import decimal_value, display
from .flag_modules import circle, line
from .primitives import ease

CONDITIONS = {'clear':'Clear', 'cloudy':'Cloudy', 'rain':'Rain', 'snow':'Snow', 'thunderstorm':'Thunderstorm'}


def weather_data(p):
    if set(p)!={'mode','source','location','kind','validTime','condition','temperature','unit'}:
        raise ValueError('weather schema')
    if p['mode'] not in ('technical-example','reported-data') or p['kind'] not in ('observation','forecast'):
        raise ValueError('weather mode/kind')
    if any(not isinstance(p[k],str) or not p[k].strip() for k in ('source','location','validTime')):
        raise ValueError('weather source, location and valid time required')
    if p['mode']=='reported-data':
        u=urlsplit(p['source'])
        if u.scheme!='https' or not u.hostname or u.username or u.password:
            raise ValueError('weather HTTPS source required')
    dt=datetime.fromisoformat(p['validTime'])
    if dt.tzinfo is None or dt.utcoffset() is None or dt.second or dt.microsecond or 'T' not in p['validTime']:
        raise ValueError('weather requires timezone-aware minute-precision valid time')
    if p['condition'] not in CONDITIONS or p['unit'] not in ('C','F'):
        raise ValueError('weather condition/unit')
    return dt,decimal_value(p['temperature'])


def cloud(x,y,scale,fill,stroke,width=2,opacity=1):
    d='M -156 48 C -218 48 -222 -52 -157 -62 C -165 -145 -27 -181 10 -100 C 78 -149 155 -98 145 -40 C 218 -44 222 48 157 48 Z'
    return (f'<g transform="translate({x} {y}) scale({scale})" opacity="{opacity}">'
            f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" stroke-linejoin="round"/></g>')


class WeatherModules:
    @lru_cache(maxsize=64)
    def weather_size(self,text):
        for size in range(140,71,-4):
            try:
                self.numeric_label('keyFigure',text,(20,515,868,661),size=size)
                return size
            except ValueError:
                pass
        raise ValueError('weather temperature cannot fit')

    def weather_labels(self,p,layer=None,opacity=1,theme='dark'):
        dt,temp=weather_data(p)
        off=dt.strftime('%z')
        stamp=dt.strftime('%Y-%m-%d %H:%M')+' UTC'+off[:3]+':'+off[3:]
        value=display(temp)+'°'+p['unit']
        self.numeric_label('topic',p['location'],(20,14,868,65),layer=layer,opacity=opacity,theme=theme)
        self.numeric_label('secondaryLabel',p['kind'].upper(),(20,70,868,112),layer=layer,opacity=opacity,theme=theme)
        self.numeric_label('secondaryLabel',stamp,(20,118,868,164),layer=layer,opacity=opacity,theme=theme)
        self.numeric_label('keyFigure',value,(20,515,868,661),size=self.weather_size(value),layer=layer,opacity=opacity,theme=theme,accent='primary' if theme=='dark' else 'normal')
        self.numeric_label('topicSubtext',CONDITIONS[p['condition']],(20,674,868,735),layer=layer,opacity=opacity,theme=theme)
        if p['mode']=='technical-example':
            self.numeric_label('secondaryLabel','TECHNICAL EXAMPLE',(20,750,868,792),layer=layer,opacity=opacity,theme=theme)

    def validate_weather(self,p):
        self.weather_labels(p)

    def weather_art(self,local,mode,*,sample,size,params,theme,elapsed,detailed):
        a=self.phase(local,mode)
        c=self.C;ink=self.ink(theme)
        accent=c['secondary'] if theme=='dark' else ink
        green=c['primary'] if theme=='dark' else ink
        cloud_fill=c['panel'] if theme=='dark' else c['text']
        condition=params['condition'];s=[]
        cx,cy=444,334
        if detailed:
            s.extend([circle(cx,cy,158,'none',accent,1,.24),circle(cx,cy,143,'none',accent,1,.14)])
            for n in range(32):
                angle=n*math.tau/32
                x,y=cx+158*math.cos(angle),cy+158*math.sin(angle)
                X,Y=cx+165*math.cos(angle),cy+165*math.sin(angle)
                s.append(line(x,y,X,Y,accent,2,.32))
        if condition=='clear':
            r=88 if detailed else 102
            s.append(circle(cx,cy,r,green,opacity=.16))
            s.append(circle(cx,cy,r-8,'none',green,4))
            for n in range(12 if detailed else 8):
                angle=n*math.tau/(12 if detailed else 8)
                x,y=cx+(r+17)*math.cos(angle),cy+(r+17)*math.sin(angle)
                X,Y=cx+(r+42)*math.cos(angle),cy+(r+42)*math.sin(angle)
                s.append(line(x,y,X,Y,green,5,.8))
        else:
            if detailed:
                shift=5*math.sin(elapsed/42)
                s.append(cloud(365+shift,308,.69,cloud_fill,ink,2,.64))
                s.append(cloud(535-shift,294,.69,cloud_fill,accent,3,.65))
                s.append(cloud(cx,345,.95,cloud_fill,ink,3))
                s.append(cloud(cx,345,.95,'none',accent,1,.65))
            else:
                s.append(cloud(cx,332,.99,cloud_fill,accent,5))
            if condition in ('rain','thunderstorm','snow'):
                for i in range(7 if detailed else 4):
                    x=286+i*(50 if detailed else 103)
                    y=397+((elapsed*(2.1 if condition!='snow' else .8)+i*19)%65)
                    fade=min(1,(y-397)/12,(480-y)/12)
                    if condition=='snow':
                        for angle in (0,math.pi/3,math.pi*2/3):
                            s.append(line(x-8*math.cos(angle),y-8*math.sin(angle),x+8*math.cos(angle),y+8*math.sin(angle),accent,2,fade))
                    else:
                        s.append(line(x,y,x-13,y+24,accent,4,fade))
                if condition=='thunderstorm':
                    s.append(f'<path d="M445 374 L415 430 H445 L422 484 L482 416 H450 L474 374 Z" fill="{green}"/>')
        im=self.svg_layer(size,s,a,sample)
        self.weather_labels(params,im,a,theme)
        return im

    def hero_weather_icon(self,local,mode,*,sample,size,params,theme,elapsed):
        return self.weather_art(local,mode,sample=sample,size=size,params=params,theme=theme,elapsed=elapsed,detailed=False)

    def hero_weather_atmospheric(self,local,mode,*,sample,size,params,theme,elapsed):
        return self.weather_art(local,mode,sample=sample,size=size,params=params,theme=theme,elapsed=elapsed,detailed=True)

    def weather_registry(self):
        return {'weather-icon':Module(self.hero_weather_icon,(888,800),self.validate_weather,continuous=True,entry_frames=42),
                'weather-atmospheric':Module(self.hero_weather_atmospheric,(888,800),self.validate_weather,continuous=True,entry_frames=42)}
