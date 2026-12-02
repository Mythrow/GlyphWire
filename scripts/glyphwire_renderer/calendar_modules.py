"""Factual Gregorian calendar: explicit month/day precision, no invented hearing date."""
import calendar
import math
from datetime import date
import re
from .module_contract import Module
from .primitives import ease
from .flag_modules import line

MONTHS=('January','February','March','April','May','June','July','August','September','October','November','December')


def calendar_data(p):
    if set(p)!={'date','precision','source','mode'} or p['mode'] not in ('technical-example','reported-data'):
        raise ValueError('calendar requires date, precision, source and mode')
    if not isinstance(p['source'],str) or not p['source'].strip() or (p['mode']=='reported-data' and not p['source'].startswith('https://')):
        raise ValueError('calendar source required')
    pattern=r'[0-9]{4}-[0-9]{2}' if p['precision']=='month' else r'[0-9]{4}-[0-9]{2}-[0-9]{2}' if p['precision']=='day' else None
    if not pattern or not isinstance(p['date'],str) or not re.fullmatch(pattern,p['date']):
        raise ValueError('calendar date precision mismatch')
    d=date.fromisoformat(p['date']+('-01' if p['precision']=='month' else ''))
    weeks=calendar.Calendar(firstweekday=0).monthdayscalendar(d.year,d.month)
    return d,weeks,d.day if p['precision']=='day' else None


def rect(x,y,w,h,fill,stroke='none',width=1,r=0,opacity=1):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" opacity="{opacity}"/>'


class CalendarModules:
    def hero_dated_calendar(self,local,mode,*,sample,size,params,theme,elapsed):
        d,weeks,highlight=calendar_data(params);p=self.phase(local,mode);c=self.C
        # Construct the calendar: body and header reveal independently;
        # binding tabs and day cells assemble in a staggered sequence.
        plate=ease(elapsed/18)
        body_h=590*max(.001,plate)
        layers=[rect(28,25,724,body_h,c['text'],c['border'],3,min(24,body_h/2)),
                rect(28,25,724,105*ease(elapsed/14),c['secondary'],'none',1,12)]
        for x in (158,622):
            k=ease((elapsed-5)/14)
            layers.append(rect(x-11,9+22*(1-k),22,53*k,c['border'],c['muted'],1,11,k))
        labels=[('topicSubtext',f'{MONTHS[d.month-1]} {d.year}',(390,80),(42,37,738,137),6,1)]
        for i,name in enumerate(('MO','TU','WE','TH','FR','SA','SU')):
            x=120+i*90;labels.append(('secondaryLabel',name,(x,160),(x-43,137,x+43,197),14+i*.8,1))
        for row,week in enumerate(weeks):
            for col,day in enumerate(week):
                if not day:continue
                x=120+col*90;y=218+row*64;lit=highlight==day
                begin=14+row*3+col*.6
                a=ease((elapsed-begin)/14)
                if a>0:
                    layers.append(rect(x-36*a,y-26*a+8*(1-a),72*a,52*a,c['primary'] if lit else c['muted'],c['alert'] if lit else 'none',3,min(7,26*a),a))
                labels.append(('secondaryLabel',str(day),(x,y),(x-34,y-24,x+34,y+38),begin+10,1))
        # Decorative border signal only: no fictitious day selection or
        # changing calendar values. Motion continues throughout the hold.
        k=ease((elapsed-20)/16)
        t=(elapsed%120)/120
        for x in (12,768):
            layers.append(line(x,156,x,550,c['secondary'],2,.25*k))
            y=156+344*t
            layers.append(line(x,y,x,y+50,c['secondary'],4,.9*k))
            for yy in (156,254,352,450,550):
                layers.append(line(x-4,yy,x+4,yy,c['primary'],2,.48*k))
        im=self.svg_layer(size,layers,p,sample)
        for role,text,center,limit,begin,alpha in labels:
            self.animated_local_label(role,text,center,limit,layer=im,elapsed=elapsed,start=begin,opacity=p*alpha,theme='light')
        caption='TECHNICAL EXAMPLE' if params['mode']=='technical-example' else 'MONTH ONLY' if highlight is None else 'REPORTED DATE'
        self.animated_local_label('secondaryLabel',caption,(390,645),(20,622,760,678),layer=im,elapsed=elapsed,start=22,opacity=p,theme=theme)
        return im

    def calendar_registry(self):
        return {'dated-calendar':Module(self.hero_dated_calendar,(780,680),calendar_data,continuous=True)}
