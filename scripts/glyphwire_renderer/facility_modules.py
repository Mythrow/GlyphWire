"""Editable isometric facility port from src/news/BelgiumArt.tsx; not site evidence."""
import math
from .flag_modules import circle, line
from .module_contract import Module
from .primitives import ease


def validate_facility(p):
    if set(p)!={'mode','status'} or p['mode']!='illustrative' or p['status'] not in ('neutral','halted'):
        raise ValueError('facility must be illustrative with explicit status')


def poly(points,fill,stroke=None,opacity=1):
    return f'<polygon points="{points}" fill="{fill}" stroke="{stroke or fill}" stroke-width="1.5" stroke-linejoin="round" opacity="{opacity}"/>'


def floor_point(u,v):
    """Project horizontal floor distances along the retained platform axes."""
    return 104+u+v,1094+231*u/583-176*v/294


def floor_path(points):
    return " ".join(("M" if i==0 else "L")+f"{x:.2f} {y:.2f}" for i,(x,y) in enumerate(floor_point(*q) for q in points))


def path(d,color,width,opacity=1):
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round" opacity="{opacity}"/>'


class FacilityModules:
    def hero_belgium_facility(self,local,mode,*,sample,size,params,theme,elapsed):
        p=self.phase(local,mode); c=self.C; ink=self.ink(theme)
        a=lambda n:ease((elapsed-n)/30)
        layers=[]
        def group(parts,opacity,transform='translate(0 0)'):
            layers.append(f'<g opacity="{opacity}" transform="{transform}">'+''.join(parts)+'</g>')
        group([poly('104,1094 687,1325 980,1142 398,918',c['muted'],opacity=.48),poly('104,1094 687,1325 687,1343 104,1112',ink,opacity=.35),poly('687,1325 980,1142 980,1160 687,1343',ink,opacity=.45)],a(0))
        pipe1=floor_path([(12,8),(552,8),(552,210),(485,210)])
        pipe2=floor_path([(12,23),(535,23),(535,176),(485,176)])
        group([path(pipe1,ink,19,.45),path(pipe1,c['secondary'],13,a(10)),path(pipe2,c['secondary'],10,a(20))],a(8))
        objects=[]
        for i in range(9):
            row,col=divmod(i,3); x,y=floor_point(30+144*col,180-78*row)
            parts=[poly('0,0 96,37 143,9 47,-28',c['border']),poly('0,0 96,37 96,190 0,153',c['panel']),poly('96,37 143,9 143,162 96,190',c['background']),path('M8 17L87 47V176L8 146Z',c['muted'],2,.5)]
            for j in range(7):
                dy=24+j*17
                # Neutral schematic may pulse; halted status must not imply live construction.
                pulse=.55+.45*(.5+.5*math.sin((elapsed-i*3-j*2)/12)) if params['status']=='neutral' else .55
                parts.extend([path(f'M12 {dy}L82 {dy+27}',c['muted'],6,.38),path(f'M21 {dy+3}L32 {dy+7}',c['secondary'],4,pulse),circle(71,dy+22,2.6,c['primary'])])
            objects.append((y,parts,a(14+i*4),f'translate({x:.2f} {y-153:.2f})'))
        for i in range(2):
            parts=[poly('0,0 100,39 151,8 51,-31',c['muted']),poly('0,0 100,39 100,175 0,136',c['text'],c['border']),poly('100,39 151,8 151,144 100,175',c['muted'],c['border']),f'<ellipse cx="75" cy="4" rx="31" ry="14" fill="{c["panel"]}"/>']
            parts.extend(path(f'M12 {26+j*13}L89 {56+j*13}',c['border'],4,.8) for j in range(7));parts.append(path('M126 58V132',c['secondary'],6))
            x,y=floor_point(435,180-130*i)
            objects.append((y,parts,a(58+i*6),f'translate({x:.2f} {y-136:.2f})'))
        for _,parts,opacity,transform in sorted(objects,key=lambda q:q[0]):
            group(parts,opacity,transform)
        if params['status']=='halted':
            group([circle(880,740,44,c['background'] if theme=='dark' else c['text'],c['alert'],8),line(856,740,904,740,c['alert'],8)],a(70))
        im=self.svg_layer(size,['<g transform="translate(-96 -650)">'+''.join(layers)+'</g>'],p,sample)
        self.instrument_label('secondaryLabel','ILLUSTRATIVE FACILITY',(444,755),(16,730,872,780),layer=im,opacity=p,theme=theme)
        return im

    def facility_registry(self):
        return {'belgium-facility':Module(self.hero_belgium_facility,(888,800),validate_facility,continuous=True)}
