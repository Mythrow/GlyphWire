"""Source-rendered news-short background candidates; no exported media inputs."""
import argparse, hashlib, io, json, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import cairosvg
import numpy as np
import python_motion_demo as demo

STYLES = {
    'A': 'World contours',
    'B': 'Editorial ribbons',
    'C': 'Data pulse',
    'D': 'Broadcast panels',
}


def tint(bg_hex, key, amount, light=False):
    c = demo.blend(bg_hex, demo.C[key], amount * (0.65 if light else 1.0))
    return '#%02x%02x%02x' % c


def path(d, stroke, width=2, opacity=1.0):
    return f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round" opacity="{opacity:.4f}"/>'


def poly(points, fill, opacity=1.0):
    return f'<polygon points="{points}" fill="{fill}" opacity="{opacity:.4f}"/>'


def rect(x,y,w,h,fill,opacity=1.0,rx=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" opacity="{opacity:.4f}"/>'


def circle(cx,cy,r,fill,opacity=1.0):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" opacity="{opacity:.4f}"/>'


def background(theme, style, frame):
    w, h = demo.W, demo.H
    bg = demo.C['background'] if theme == 'dark' else demo.C['text']
    light = theme == 'light'
    t = frame / demo.FPS
    muted = tint(bg, 'muted', 0.09 if not light else 0.06, light)
    cyan = tint(bg, 'secondary', 0.14 if not light else 0.10, light)
    lime = tint(bg, 'primary', 0.12 if not light else 0.08, light)
    coral = tint(bg, 'alert', 0.10 if not light else 0.07, light)
    shapes = [f'<rect width="{w}" height="{h}" fill="{bg}"/>']

    if style == 'A':
        # World contours / geopolitics
        # soft corner geographic masses
        shapes += [
            poly(f'0,0 340,0 250,120 160,190 110,280 0,330', cyan, 0.18),
            poly(f'1080,1580 1080,1920 730,1920 790,1830 890,1740 980,1660', lime, 0.16),
        ]
        # latitude arcs
        for i,r in enumerate([420,520,620,720]):
            yoff = 0 + 8*math.sin(t*0.45+i)
            shapes.append(path(f'M{-120} {400+yoff+i*90:.1f} Q540 {300+yoff+i*82:.1f} 1200 {400+yoff+i*90:.1f}', muted if i%2 else cyan, 2.2, 0.9))
        # longitude curves
        for x in [150, 290, 430, 650, 810, 960]:
            drift = 10*math.sin(t*0.4 + x*0.01)
            shapes.append(path(f'M{x+drift:.1f} -80 Q{x-80+drift:.1f} 900 {x+drift:.1f} 2000', muted, 1.6, 0.85))
        # faint regional contour ribbons
        for y in [260, 980, 1650]:
            pts=[]
            for x in range(-20,w+41,40):
                yy = y + 18*math.sin(x/150 + t*0.6 + y*0.003) + 7*math.sin(x/62 + y*0.002)
                pts.append((x,yy))
            d='M'+' L'.join(f'{x:.1f} {yy:.1f}' for x,yy in pts)
            shapes.append(path(d, cyan if y==980 else muted, 2.0, 0.75))
        # news nodes
        for cx,cy,col in [(180,240,coral),(905,310,cyan),(185,1540,lime),(920,1665,coral)]:
            shapes += [circle(cx,cy,6,col,0.85), circle(cx,cy,18,col,0.18)]
            shapes.append(path(f'M{cx} {cy} L{cx+70 if cx<500 else cx-70} {cy+36}', col, 1.5, 0.7))

    elif style == 'B':
        # Editorial ribbons / breaking-news style
        shapes += [
            poly('0,0 520,0 410,92 280,144 0,188', cyan, 0.14),
            poly('1080,1735 1080,1920 600,1920 735,1848 880,1792', lime, 0.14),
            rect(0, 154, 420+8*math.sin(t*0.7), 2, cyan, 0.55),
            rect(660-6*math.sin(t*0.6), 1762, 420+6*math.sin(t*0.6), 2, lime, 0.55),
        ]
        # ticker-like lines and blocks aligned to edges only
        for i in range(6):
            y = 210 + i*44
            shapes.append(rect(0, y, 180 + (i%3)*40 + 8*math.sin(t*0.9+i), 8, muted if i%2 else cyan, 0.16, 4))
        for i in range(6):
            x = 1080 - (180 + (i%3)*42)
            y = 1550 + i*44
            shapes.append(rect(x, y, 180 + (i%3)*42 + 8*math.sin(t*0.8+i), 8, muted if i%2 else lime, 0.16, 4))
        # fine full-frame broadcast guides
        for y in [300, 510, 930, 1310, 1610]:
            shapes.append(path(f'M80 {y} L1000 {y}', muted, 1.2, 0.35))
        for x in [170, 910]:
            shapes.append(path(f'M{x} 120 L{x} 1800', muted, 1.2, 0.28))
        # corner brackets
        for ox,oy,col in [(86,206,cyan),(822,1544,lime)]:
            shapes.append(path(f'M{ox} {oy} L{ox+48} {oy} L{ox+48} {oy+48}', col, 2.2, 0.75))
            shapes.append(path(f'M{ox+172} {oy+104} L{ox+124} {oy+104} L{ox+124} {oy+56}', col, 2.2, 0.75))

    elif style == 'C':
        # Data / business pulse
        shapes += [
            poly('0,0 300,0 210,110 120,178 0,225', cyan, 0.10),
            poly('1080,1680 1080,1920 810,1920 900,1830 970,1760', coral, 0.10),
        ]
        # subtle grid
        for x in range(90, w, 150):
            shapes.append(path(f'M{x} 120 L{x} 1800', muted, 1.0, 0.18))
        for y in range(180, h, 170):
            shapes.append(path(f'M80 {y} L1000 {y}', muted, 1.0, 0.18))
        # chart fragments in corners
        pts1=[]
        for i,x in enumerate(range(85, 370, 35)):
            y = 300 - 18*i + 10*math.sin(t*0.8+i*0.8)
            pts1.append((x,y))
        shapes.append(path('M'+' L'.join(f'{x:.1f} {y:.1f}' for x,y in pts1), cyan, 2.6, 0.78))
        for x,hb in zip(range(88, 340, 42), [40,62,50,72,58,86]):
            shapes.append(rect(x, 338-hb, 20, hb, muted, 0.24, 3))
        pts2=[]
        for i,x in enumerate(range(770, 1020, 35)):
            y = 1600 + 12*i - 9*math.sin(t*0.75+i*0.65)
            pts2.append((x,y))
        shapes.append(path('M'+' L'.join(f'{x:.1f} {y:.1f}' for x,y in pts2), lime, 2.6, 0.78))
        for x,hb in zip(range(782, 1012, 36), [86,72,60,78,55,44,38]):
            shapes.append(rect(x, 1695-hb, 16, hb, muted, 0.22, 3))
        # soft dotted activity columns near edges
        for x in [126, 956]:
            for j in range(7):
                y = 520 + j*120
                shapes.append(circle(x, y, 3, cyan if x<500 else lime, 0.32))

    elif style == 'D':
        # Broadcast panels / editorial windows
        shapes += [
            poly('0,0 620,0 500,84 330,140 0,210', cyan, 0.10),
            poly('1080,1490 1080,1920 560,1920 700,1835 840,1720 980,1608', lime, 0.11),
            rect(54, 180, 258, 132, muted, 0.16, 10),
            rect(768, 1565, 258, 132, muted, 0.16, 10),
            rect(78, 207, 122, 10, cyan, 0.22, 4),
            rect(792, 1590, 122, 10, lime, 0.22, 4),
        ]
        # layered panel outlines
        for x,y,w0,h0,col in [(62,188,244,116,cyan),(774,1573,244,116,lime)]:
            shapes.append(path(f'M{x} {y} L{x+w0} {y} L{x+w0} {y+h0} L{x} {y+h0} Z', col, 1.6, 0.42))
            shapes.append(path(f'M{x+18} {y+16} L{x+w0-18} {y+16}', muted, 1.4, 0.38))
            shapes.append(path(f'M{x+18} {y+40} L{x+w0-52} {y+40}', muted, 1.4, 0.28))
            shapes.append(path(f'M{x+18} {y+64} L{x+w0-86} {y+64}', muted, 1.4, 0.22))
        # center-safe subtle lines sweeping from sides
        for i in range(5):
            yy = 400 + i*88 + 4*math.sin(t*0.7+i*0.4)
            shapes.append(path(f'M0 {yy} Q220 {yy-20} 390 {yy-6}', muted if i%2 else cyan, 1.8, 0.20))
            yy2 = 1180 + i*88 - 4*math.sin(t*0.7+i*0.4)
            shapes.append(path(f'M1080 {yy2} Q860 {yy2+20} 690 {yy2+6}', muted if i%2 else lime, 1.8, 0.20))
    else:
        raise ValueError(style)

    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">' + ''.join(shapes) + '</svg>'
    return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode()))).convert('RGB')


def render_variant(frame, style):
    original = demo.background
    demo.settled_chrome.cache_clear()
    try:
        demo.background = lambda theme, old_style, ignored: background(theme, style, frame)
        return demo.render_frame(frame)
    finally:
        demo.background = original
        demo.settled_chrome.cache_clear()


def make_comparison_board(paths, labels, out):
    thumbs=[]
    for p in paths:
        im=Image.open(p).convert('RGB').resize((270,480), Image.Resampling.LANCZOS)
        thumbs.append(im)
    board = Image.new('RGB', (2*270+36, 2*480+76), demo.rgb(demo.C['background']))
    draw = ImageDraw.Draw(board)
    font = ImageFont.truetype(str(Path(demo.ROOT)/'public/fonts/Montserrat-Medium.ttf'), 22)
    positions=[(0,0),(1,0),(0,1),(1,1)]
    for idx,(cx,cy) in enumerate(positions):
        x = 12 + cx*(270+12)
        y = 12 + cy*(480+40)
        board.paste(thumbs[idx], (x,y))
        draw.rectangle((x, y+480, x+270, y+516), fill=demo.rgb(demo.C['text']))
        draw.text((x+12,y+486), labels[idx], font=font, fill=demo.rgb(demo.C['background']))
    board.save(out)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--frame', type=int, default=480)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--source-commit', required=True)
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    ref = np.asarray(demo.render_frame(a.frame))
    mask = np.zeros(ref.shape[:2], dtype=bool)
    for key in ('primary','secondary','alert','text','muted'):
        mask |= np.all(ref == np.array(demo.rgb(demo.C[key])), axis=2)
    results=[]
    files=[]
    labels=[]
    for style,name in STYLES.items():
        im = render_variant(a.frame, style)
        arr = np.asarray(im)
        assert np.array_equal(arr[mask], ref[mask]), style
        assert np.array_equal(arr, np.asarray(render_variant(a.frame, style))), style
        assert not np.array_equal(np.asarray(background('dark', style, a.frame)), np.asarray(background('dark', style, a.frame+60)))
        dest = a.out / f'background-{style}.png'
        im.save(dest)
        files.append(dest)
        labels.append(f'{style} · {name}')
        results.append({'option':style,'name':name,'file':dest.name,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest()})
    make_comparison_board(files, labels, a.out/'comparison-r7.png')
    (a.out/'qa.json').write_text(json.dumps({
        'sourceCommit':a.source_commit,
        'frame':a.frame,
        'seconds':a.frame/demo.FPS,
        'size':[1080,1920],
        'foregroundCorePixelsComparedPerOption':int(mask.sum()),
        'determinism':'passed',
        'backgroundTimeVariation':'passed',
        'options':results,
    }, indent=2)+'\n')

if __name__ == '__main__':
    main()
