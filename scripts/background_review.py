"""Source-rendered background candidates; no exported media inputs."""
import argparse
import hashlib
import io
import json
import math
from pathlib import Path
from PIL import Image
import cairosvg
import numpy as np
import python_motion_demo as demo

STYLES = {
    'A': 'Contour currents',
    'B': 'Signal arcs',
    'C': 'Diagonal traces',
    'D': 'Layered facets',
}

def background(theme, style, frame):
    """Independent full-frame vector layer, deterministic at every frame."""
    w, h = demo.W, demo.H
    bg = demo.C['background'] if theme == 'dark' else demo.C['text']
    t = frame / demo.FPS
    light = theme == 'light'
    def tint(key, amount):
        c = demo.blend(bg, demo.C[key], amount * (0.65 if light else 1))
        return '#%02x%02x%02x' % c
    def path(d, key, amount, width=2):
        return f'<path d="{d}" fill="none" stroke="{tint(key, amount)}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>'
    def poly(points, key, amount):
        return f'<polygon points="{points}" fill="{tint(key, amount)}"/>'
    b = [f'<rect width="{w}" height="{h}" fill="{bg}"/>']
    if style == 'A':
        # Quiet full-width contour currents with gently changing curvature.
        for j in range(-1, 16):
            y = j * 145
            pts = [(x, y + 42*math.sin(x/230+j*.43+t*.18)
                    + 16*math.sin(x/105+j*.20)) for x in range(-30,w+61,30)]
            d = 'M' + ' L'.join(f'{x:.2f} {y:.2f}' for x,y in pts)
            b.append(path(d, 'secondary' if j%4==0 else 'muted', .10 if j%4==0 else .055, 2.5))
    elif style == 'B':
        # Oversized open signal-arc fragments: not repeated logo marks.
        for cx,cy,start,end,key in [(-110,180,-48,87,'secondary'),(1190,1760,132,267,'primary')]:
            for i in range(5):
                r=230+i*105+10*math.sin(t*.35+i*.20)
                a=math.radians(start+3*i); z=math.radians(end-3*i)
                x,y=cx+r*math.cos(a),cy+r*math.sin(a)
                xx,yy=cx+r*math.cos(z),cy+r*math.sin(z)
                b.append(path(f'M{x:.2f} {y:.2f} A{r:.2f} {r:.2f} 0 0 1 {xx:.2f} {yy:.2f}',key,.12-i*.012,2.5))
        b.append(poly('0,0 450,0 0,490','secondary',.025))
        b.append(poly('1080,1400 1080,1920 575,1920','primary',.025))
    elif style == 'C':
        # Short, coherent diagonal traces anchored to opposing corners.
        for i in range(5):
            q=i*90+14*math.sin(t*.25+i*.18)
            b.append(path(f'M-90 {360+q:.2f} L{105+q*.45:.2f} {360+q:.2f} Q{144+q*.45:.2f} {360+q:.2f} {171+q*.45:.2f} {325+q:.2f} L{530+q*.45:.2f} -100','secondary',.105-i*.012,2.5))
            b.append(path(f'M1170 {1540-q:.2f} L{975-q*.45:.2f} {1540-q:.2f} Q{936-q*.45:.2f} {1540-q:.2f} {909-q*.45:.2f} {1575-q:.2f} L{550-q*.45:.2f} 2020','primary',.09-i*.010,2.5))
        b.append(poly('0,0 460,0 0,510','secondary',.026))
        b.append(poly('1080,1430 1080,1920 630,1920','primary',.022))
    elif style == 'D':
        # Broad, flat tonal geometry with restrained edge detail.
        q=18*math.sin(t*.22)
        b.append(poly(f'0,0 680,0 0,{600+q:.2f}','secondary',.028))
        b.append(poly(f'0,0 390,0 0,{395+q:.2f}','secondary',.030))
        b.append(poly(f'1080,{1220-q:.2f} 1080,1920 345,1920','primary',.023))
        b.append(poly(f'1080,{1500-q:.2f} 1080,1920 650,1920','primary',.030))
        b.append(path(f'M0 {640+q:.2f} L720 0','secondary',.10,2.5))
        b.append(path(f'M1080 {1180-q:.2f} L305 1920','primary',.075,2.5))
    else:
        raise ValueError(style)
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'+''.join(b)+'</svg>'
    return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode()))).convert('RGB')

def render_variant(frame, style):
    """Use the unchanged R5 renderer; replace only the background provider.
    Invalidate the settled chrome cache so the vector layer tracks every frame.
    This entry point can also render subsequent animated frame sequences.
    """
    if not 0 <= frame < demo.N or style not in STYLES:
        raise ValueError((frame,style))
    original=demo.background
    demo.settled_chrome.cache_clear()
    try:
        demo.background=lambda theme, old_style, ignored: background(theme, style, frame)
        return demo.render_frame(frame)
    finally:
        demo.background=original
        demo.settled_chrome.cache_clear()

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--frame',type=int,default=480)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--source-commit',required=True)
    a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=True)
    demo.settled_chrome.cache_clear()
    ref=np.asarray(demo.render_frame(a.frame))
    # Exact solid-colour foreground cores, not antialiased/translucent edges.
    mask=np.zeros(ref.shape[:2],dtype=bool)
    for key in ('primary','secondary','alert','text','muted'):
        mask |= np.all(ref==np.array(demo.rgb(demo.C[key])),axis=2)
    results=[]
    for style,name in STYLES.items():
        im=render_variant(a.frame,style)
        assert im.size==(1080,1920) and im.mode=='RGB'
        arr=np.asarray(im)
        assert np.array_equal(arr[mask],ref[mask]),style
        assert np.array_equal(arr,np.asarray(render_variant(a.frame,style))),style
        assert not np.array_equal(np.asarray(background('dark',style,a.frame)),np.asarray(background('dark',style,a.frame+60)))
        dest=a.out/f'background-{style}.png'
        im.save(dest)
        results.append({'option':style,'name':name,'file':dest.name,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest()})
    (a.out/'qa.json').write_text(json.dumps({'sourceCommit':a.source_commit,'frame':a.frame,'seconds':a.frame/demo.FPS,'size':[1080,1920],'foregroundCorePixelsComparedPerOption':int(mask.sum()),'determinism':'passed','backgroundTimeVariation':'passed','options':results},indent=2)+'\n')

if __name__=='__main__':
    main()
