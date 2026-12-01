"""Unapproved numerical design options; use the existing production renderer."""
import argparse
import copy
import json
from pathlib import Path
from PIL import Image
from glyphwire_renderer import Renderer
from glyphwire_renderer.module_contract import Module
from glyphwire_renderer.numerical_modules import bar_data, trend_data, trend_xy, display
from glyphwire_renderer.flag_modules import circle, line
from glyphwire_renderer.calendar_modules import rect

ROOT = Path(__file__).resolve().parents[1]
OPTIONS = ('A-neon-rail','B-segmented-scan','C-pillar-bars','D-precision-marker',
           '1-neon-path','2-holographic-area','3-node-timeline','4-signal-grid')


class ReviewRenderer(Renderer):
    def hero_registry(self):
        modules=super().hero_registry()
        for i,name in enumerate(OPTIONS):
            bar=i<4
            def draw(local,mode,*,sample,size,params,theme,i=i):
                return self.design(i,local,mode,sample,size,params,theme)
            modules[name]=Module(draw,(888,800 if bar else 730),
                                 self.validate_bars if bar else self.validate_trend,
                                 entry_frames=42)
        return modules

    def design(self,i,local,mode,sample,size,p,theme):
        a=self.phase(local,mode); k=a if mode=='enter' else 1
        c=self.C; ink=self.ink(theme)
        cyan=c['secondary'] if theme=='dark' else ink
        lime=c['primary'] if theme=='dark' else ink
        s=[]; labels=[]
        def label(role,t,box,align='center',accent='normal'):
            labels.append((role,t,box,align,accent))
        if i<4:
            maximum,rows=bar_data(p)
            if i==2:
                left,right,top,bottom=104,864,200,625
                for j in range(5):
                    y=bottom-(bottom-top)*j/4
                    s.append(line(left,y,right,y,ink,1,.22 if j else .8))
                    if j%2==0:
                        label('secondaryLabel',display((maximum*j/4).normalize()),(4,y-23,92,y+23),'right')
                span=(right-left)/len(rows)
                for j,(name,v) in enumerate(rows):
                    x=left+span*(j+.5); w=min(142,span*.58)
                    h=(bottom-top)*float(v/maximum)*k;y=bottom-h
                    s.append(rect(x-w/2,top,w,bottom-top,'none',cyan,1,0,.24))
                    if h:
                        s.extend([rect(x-w/2,y,w,h,cyan,opacity=.23),
                                  rect(x-w/2,y,w*.17,h,cyan,opacity=.8),
                                  rect(x+w*.33,y,w*.17,h,cyan,opacity=.43),
                                  line(x-w/2,y,x+w/2,y,lime,5)])
                        for n in range(1,8):
                            yy=bottom-n*48
                            if yy>y:s.append(line(x-w/2+18,yy,x+w/2-18,yy,cyan,1,.45))
                    if mode!='enter':
                        label('topicSubtext',display(v),(x-span/2,y-60,x+span/2,y-12))
                    label('secondaryLabel',name,(x-span/2+4,650,x+span/2-4,698))
            else:
                for j,(name,v) in enumerate(rows):
                    y=148+j*144; x0,x1=30,858
                    x=x0+(x1-x0)*float(v/maximum)*k
                    label('topic',name,(30,y,610,y+44),'left')
                    if mode!='enter':
                        label('topicSubtext',display(v),(640,y-8,858,y+48),'right')
                    yy=y+83
                    if i==0:
                        s.extend([rect(x0,yy-23,x1-x0,46,'none',cyan,1,6,.45),
                                  line(x0,yy,x1,yy,cyan,1,.28)])
                        if x>x0:
                            s.extend([rect(x0,yy-18,x-x0,36,cyan,opacity=.20),
                                      line(x0,yy,x,yy,cyan,15,.12),
                                      line(x0,yy,x,yy,cyan,5),
                                      line(x,yy-23,x,yy+23,lime,5),
                                      circle(x,yy,6,lime)])
                        for n in range(1,20):
                            xx=x0+(x1-x0)*n/20
                            s.append(line(xx,yy+29,xx,yy+34,cyan,1,.45))
                    elif i==1:
                        cell=(x1-x0)/20
                        for n in range(20):
                            xx=x0+n*cell
                            s.append(rect(xx,yy-19,cell-4,38,cyan,opacity=.10))
                            # Clip the final filled cell at the actual data endpoint.
                            fill=max(0,min(cell-4,x-xx))
                            if fill:
                                s.extend([rect(xx,yy-19,fill,38,cyan,opacity=.78),
                                          rect(xx,yy-19,fill,5,lime)])
                        s.append(line(x,yy-25,x,yy+25,lime,3))
                    else:
                        s.append(line(x0,yy,x1,yy,ink,2,.42))
                        for n in range(21):
                            xx=x0+(x1-x0)*n/20
                            s.append(line(xx,yy-5,xx,yy+(12 if n%5==0 else 6),ink,1,.35))
                        if x>x0:s.append(line(x0,yy,x,yy,cyan,5,.8))
                        s.extend([circle(x,yy,19,'none',cyan,2),
                                  f'<path d="M{x} {yy-12} L{x+12} {yy} L{x} {yy+12} L{x-12} {yy} Z" fill="{lime}"/>'])
                y=146+len(rows)*144-9
                label('secondaryLabel','0',(30,y,200,y+42),'left')
                label('secondaryLabel',display(maximum),(650,y,858,y+42),'right')
        else:
            lo,hi,pts=trend_data(p);xy=trend_xy(lo,hi,pts)
            cutoff=180+590*k
            partial=[xy[0]]
            for (x,y),(X,Y) in zip(xy,xy[1:]):
                if cutoff>x:
                    z=min(1,(cutoff-x)/(X-x));partial.append((x+(X-x)*z,y+(Y-y)*z))
            path=' '.join(f'{x:.3f},{y:.3f}' for x,y in partial)
            for n in range(5):
                y=218+n*90
                s.append(line(180,y,770,y,ink,1,.17 if n%2 else .32))
            s.append(line(180,218,180,578,ink,2,.55))
            for x,y in xy:
                s.append(line(x,578,x,590,ink,2,.55))
            if i==5 and len(partial)>1:
                s.append(f'<defs><linearGradient id="area" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{cyan}" stop-opacity=".42"/><stop offset="1" stop-color="{cyan}" stop-opacity=".035"/></linearGradient></defs>')
                s.append(f'<polygon points="180,578 {path} {partial[-1][0]},578" fill="url(#area)"/>')
            if i==7:
                for n in range(13):
                    x=180+590*n/12
                    s.append(line(x,218,x,578,cyan,1,.17))
                for x,y in xy:
                    s.append(f'<path d="M{x-6} {y} H{x+6} M{x} {y-6} V{y+6}" stroke="{cyan}" stroke-width="1" opacity=".5"/>')
                s.append(line(cutoff,218,cutoff,578,cyan,2,.42))
            if len(partial)>1:
                if i==4:
                    s.append(f'<polyline points="{path}" fill="none" stroke="{lime}" stroke-width="24" stroke-opacity=".10" stroke-linejoin="round" stroke-linecap="round"/>')
                    s.append(f'<polyline points="{path}" fill="none" stroke="{lime}" stroke-width="12" stroke-opacity=".22" stroke-linejoin="round" stroke-linecap="round"/>')
                s.append(f'<polyline points="{path}" fill="none" stroke="{lime if i in (4,6) else cyan}" stroke-width="{5 if i==6 else 6}" stroke-linejoin="round" stroke-linecap="round"/>')
            for j,((x,y),(dt,v)) in enumerate(zip(xy,pts)):
                if x>cutoff:continue
                s.append(circle(x,y,11 if i==6 else 7,c['background'],lime,3))
                if i==6 and mode!='enter':
                    label('topic',display(v),(x-48,y-63,x+48,y-22))
                if j==len(xy)-1:
                    s.extend([circle(x,y,20,'none',lime,2,.65),circle(x,y,5,lime)])
                    if i==7:
                        s.append(f'<path d="M{x-26} {y-12} V{y-26} H{x-12} M{x+12} {y-26} H{x+26} V{y-12} M{x-26} {y+12} V{y+26} H{x-12} M{x+12} {y+26} H{x+26} V{y+12}" fill="none" stroke="{lime}" stroke-width="2"/>')
        im=self.svg_layer(size,s,a,sample)
        if i<4:self.numeric_context(p,im,a,theme)
        else:self.trend_labels(p,im,a,theme,reveal=mode!='enter')
        for role,t,box,align,accent in labels:
            self.numeric_label(role,t,box,align=align,layer=im,opacity=a,theme=theme,accent=accent)
        self.example_label(p,im,a,theme,size[1])
        return im


def story_for(name):
    base=json.loads((ROOT/'stories/gw-technical-numerical-review.json').read_text())
    bar=name in OPTIONS[:4]
    h=copy.deepcopy(base['heroes'][1 if bar else 2])
    h.update(id=name,module=name,start=0,enterEnd=42,exitStart=162,end=180,exitOffset=1)
    base.update(id='GW-Design-Review-'+name,durationFrames=180,shrinkAt=0,
                headline=[[['Comparison graphics' if bar else 'Trend graphics','normal']]],
                beats=[base['beats'][0]],heroes=[h])
    return base


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args();args.out.mkdir(parents=True,exist_ok=True)
    for name in OPTIONS:
        r=ReviewRenderer(story_for(name))
        for f in (21,120,170):
            im=r.frame(f)
            assert im.size==(1080,1920) and im.mode=='RGB'
            im.save(args.out/(name+f'-{f:03d}.png'))
        print(name,flush=True)


if __name__=='__main__':
    main()
