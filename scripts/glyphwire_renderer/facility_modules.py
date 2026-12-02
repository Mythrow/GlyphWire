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
        a=lambda n,d=16:ease((elapsed-n)/d)
        layers=[]
        def group(parts,opacity,transform='translate(0 0)'):
            layers.append(f'<g opacity="{opacity}" transform="{transform}">'+''.join(parts)+'</g>')
        group([poly('104,1094 687,1325 980,1142 398,918',c['muted'],opacity=.48),poly('104,1094 687,1325 687,1343 104,1112',ink,opacity=.35),poly('687,1325 980,1142 980,1160 687,1343',ink,opacity=.45)],a(0))
        # Restore source-style progressive path drawing; all pipes lie on
        # the corrected grounded floor projection rather than floating.
        def trace(coords,color,width,k,opacity=1):
            points=[floor_point(*q) for q in coords]
            length=sum(math.dist(x,y) for x,y in zip(points,points[1:]))
            return f'<path d="{floor_path(coords)}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="{length*k} {length+1}" opacity="{opacity}"/>'
        q1=[(12,8),(552,8),(552,210),(485,210)]
        q2=[(12,23),(535,23),(535,176),(485,176)]
        group([trace(q1,ink,19,a(5,20),.45),trace(q1,c['secondary'],13,a(5,20)),
               trace(q2,c['secondary'],10,a(9,20))],1)
        seams=[path(floor_path([(u,31),(u,278)]),ink,1,.27) for u in range(60,550,72)]
        seams.extend(path(floor_path([(22,v),(565,v)]),ink,1,.26) for v in (52,130,208,270))
        group(seams,a(2))

        objects=[]
        for i in range(9):
            row,col=divmod(i,3); x,y=floor_point(30+144*col,180-78*row)
            parts=[poly('0,0 96,37 143,9 47,-28',c['border']),poly('0,0 96,37 96,190 0,153',c['panel']),poly('96,37 143,9 143,162 96,190',c['background']),path('M8 17L87 47V176L8 146Z',c['muted'],2,.5)]
            # Top seams, cabinet side ventilation, door frame and handles.
            parts.extend([path('M16 -1L91 28L129 5',c['muted'],1.5,.38),
                          path('M101 44L138 22V153L101 175Z',c['muted'],1.4,.3),
                          path('M88 60V146',c['secondary'],2,.55),
                          path('M12 148L81 175',c['muted'],2,.45)])
            for v in range(5):
                parts.append(path(f'M104 {60+v*16}L135 {42+v*16}',c['muted'],2,.30))
            for j in range(7):
                dy=24+j*17
                # Neutral schematic may pulse; halted status must not imply live construction.
                pulse=.55+.45*(.5+.5*math.sin((elapsed-i*3-j*2)/12)) if params['status']=='neutral' else .55
                parts.extend([path(f'M12 {dy}L82 {dy+27}',c['muted'],6,.38),path(f'M21 {dy+3}L32 {dy+7}',c['secondary'],4,pulse),circle(71,dy+22,2.6,c['primary'])])
            k=a(8+i*2,16)
            # Grow upward from the grounded rack foot rather than fading
            # the completed cabinet at a fixed location.
            objects.append((y,parts,k,f'translate({x:.2f} {y:.2f}) scale(1 {max(.001,k):.5f}) translate(0 -153)'))
        for i in range(2):
            parts=[poly('0,0 100,39 151,8 51,-31',c['muted']),poly('0,0 100,39 100,175 0,136',c['text'],c['border']),poly('100,39 151,8 151,144 100,175',c['muted'],c['border']),f'<ellipse cx="75" cy="4" rx="31" ry="14" fill="{c["panel"]}"/>']
            parts.extend(path(f'M12 {26+j*13}L89 {56+j*13}',c['border'],4,.8) for j in range(7));parts.append(path('M126 58V132',c['secondary'],6))
            # Retain the two cooling units; add static fan grille and side
            # panel detail without implying an operating halted facility.
            parts.extend([f'<ellipse cx="75" cy="4" rx="25" ry="10" fill="none" stroke="{c["muted"]}" stroke-width="1.6"/>',
                          f'<ellipse cx="75" cy="4" rx="15" ry="6" fill="none" stroke="{c["muted"]}" stroke-width="1.5"/>',
                          path('M46 4H104 M75 -9V17',c['muted'],2,.8),
                          path('M112 46L140 29V136L112 153Z',c['border'],1.6,.65),
                          path('M12 120L86 149',c['border'],2,.65)])
            x,y=floor_point(435,180-130*i);k=a(22+i*3,16)
            objects.append((y,parts,k,f'translate({x:.2f} {y:.2f}) scale(1 {max(.001,k):.5f}) translate(0 -136)'))
        for _,parts,opacity,transform in sorted(objects,key=lambda q:q[0]):
            group(parts,opacity,transform)
        # Motion after assembly is editorial framing, not fictional work
        # or coolant flow. An exterior signal follows the platform fascia.
        t=(elapsed%120)/120
        pos=40+490*t
        front=[floor_point(pos,0),floor_point(min(583,pos+48),0)]
        group([line(front[0][0],front[0][1]+9,front[1][0],front[1][1]+9,c['secondary'],4,.82)],a(26))
        if params['status']=='halted':
            pulse=.5+.5*math.sin(elapsed*math.tau/90)
            group([circle(880,740,44,c['background'] if theme=='dark' else c['text'],c['alert'],8),
                   line(856,740,904,740,c['alert'],8),
                   f'<path d="M836 702 A58 58 0 0 1 924 702 M924 778 A58 58 0 0 1 836 778" fill="none" stroke="{c["secondary"]}" stroke-width="3" opacity="{.38+.42*pulse}"/>'],a(29,13))
        scale=.95+.05*p
        im=self.svg_layer(size,[f'<g transform="translate(-96 -650) translate(540 995) scale({scale}) translate(-540 -995)">'+''.join(layers)+'</g>'],p,sample)
        self.instrument_label('secondaryLabel','ILLUSTRATIVE FACILITY',(444,755),(16,730,872,780),layer=im,opacity=p,theme=theme)
        return im

    def facility_registry(self):
        return {'belgium-facility':Module(self.hero_belgium_facility,(888,800),validate_facility,continuous=True)}
