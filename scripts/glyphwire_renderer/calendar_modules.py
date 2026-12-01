"""Factual Gregorian calendar: explicit month/day precision, no invented hearing date."""
import calendar
from datetime import date
import re
from .module_contract import Module
from .primitives import ease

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
        layers=[rect(28,25,724,590,c['text'],c['border'],3,24),rect(28,25,724,105,c['secondary'],'none',1,24),rect(28,100,724,30,c['secondary'])]
        labels=[('topicSubtext',f'{MONTHS[d.month-1]} {d.year}',(390,80),(42,37,738,123),1)]
        for i,name in enumerate(('MO','TU','WE','TH','FR','SA','SU')):
            x=120+i*90;labels.append(('secondaryLabel',name,(x,160),(x-43,137,x+43,183),1))
        for row,week in enumerate(weeks):
            for col,day in enumerate(week):
                if not day: continue
                x=120+col*90;y=218+row*64;lit=highlight==day
                a=ease((elapsed-8-day)/18)
                layers.append(rect(x-36,y-26,72,52,c['primary'] if lit else c['muted'],c['alert'] if lit else 'none',3,7,a))
                labels.append(('secondaryLabel',str(day),(x,y),(x-34,y-24,x+34,y+24),a))
        im=self.svg_layer(size,layers,p,sample)
        for role,text,center,limit,alpha in labels:
            self.instrument_label(role,text,center,limit,layer=im,opacity=p*alpha,theme='light')
        caption='TECHNICAL EXAMPLE' if params['mode']=='technical-example' else 'MONTH ONLY' if highlight is None else 'REPORTED DATE'
        self.instrument_label('secondaryLabel',caption,(390,645),(20,622,760,670),layer=im,opacity=p,theme=theme)
        return im

    def calendar_registry(self):
        return {'dated-calendar':Module(self.hero_dated_calendar,(780,680),calendar_data,continuous=True)}
