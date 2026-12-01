"""GlyphWire browser-independent technical proof. Source-first demo, no previous exports used."""
import argparse, hashlib, io, json, math, pathlib, subprocess, xml.etree.ElementTree as ET
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
import cairosvg, numpy as np
from fontTools.ttLib import TTFont
from hero_sampling import hero_canvas, finish_hero

ROOT = pathlib.Path(__file__).resolve().parents[1]
T = json.loads((ROOT / 'brand/tokens.json').read_text())
C = T['palette']
R = T['typography']['roles']
S = json.loads((ROOT / 'stories/python-technical-demo.json').read_text())
W, H, FPS = (T['frame'][k] for k in ('width', 'height', 'fps'))
N = S['durationFrames']
M = S['motion']
assert (W, H, FPS) == (1080, 1920, 60)


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def git_blob_sha(b):
    return hashlib.sha1(f'blob {len(b)}\0'.encode() + b).hexdigest()


fonts = {}
for a in json.loads((ROOT / 'brand/fonts.json').read_text()):
    b = (ROOT / 'public' / a['file']).read_bytes()
    assert git_blob_sha(b) == a['gitBlob']
    tt = TTFont(io.BytesIO(b))
    assert tt['OS/2'].usWeightClass == a['weight']
    assert bool(tt['head'].macStyle & 2) == (a['style'] == 'italic')
    fonts[(a['family'], a['weight'], a['style'])] = (b, tt.getBestCmap())


@lru_cache(None)
def font(role):
    r = R[role]
    size = r['size'] + (6 if role == 'openingHeadline' else 0)
    b, cmap = fonts[(r['family'], r['weight'], r['style'])]
    return ImageFont.truetype(io.BytesIO(b), size, layout_engine=ImageFont.Layout.RAQM), cmap


@lru_cache(None)
def ease(v):
    x = max(0.0, min(1.0, v))
    lo, hi = 0.0, 1.0
    for _ in range(22):
        t = (lo + hi) / 2
        u = 1 - t
        if 3 * u * u * t * .2 + 3 * u * t * t * .2 + t * t * t < x:
            lo = t
        else:
            hi = t
    t = (lo + hi) / 2
    u = 1 - t
    return x if x in (0, 1) else 3 * u * u * t * .8 + 3 * u * t * t + t * t * t


def ink(theme):
    return C['text'] if theme == 'dark' else C['background']


def rgb(hex_color):
    h = hex_color.lstrip('#')
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


def rgba(hex_color, alpha):
    return (*rgb(hex_color), alpha)


def blend(a, b, t):
    aa = rgb(a); bb = rgb(b)
    return tuple(round(aa[i] * (1 - t) + bb[i] * t) for i in range(3))


FEAT = ['-liga', '-clig', '-calt']


@lru_cache(None)
def layout(role, spans):
    f, cmap = font(role)
    txt = ''.join(s[0] for s in spans)
    width = f.getlength(txt, features=FEAT)
    glyphs = []
    prefix = ''
    for text, accent in spans:
        for ch in text:
            assert ord(ch) in cmap, (role, ch)
            x = f.getlength(prefix + ch, features=FEAT) - f.getlength(ch, features=FEAT)
            prefix += ch
            l, t, r, b = f.getbbox(ch, anchor='ls', features=FEAT)
            mask = Image.new('L', (max(1, r - l), max(1, b - t)))
            ImageDraw.Draw(mask).text((-l, -t), ch, font=f, fill=255, anchor='ls', features=FEAT)
            glyphs.append((x, l, t, mask, accent))
    return width, glyphs


def text_color(key, theme):
    return ink(theme) if key == 'normal' else C[key]


def text(layer, role, spans, f, start, base, theme, end=None, left=False, idx=0):
    width, gs = layout(role, tuple(tuple(s) for s in spans))
    origin = 96 if left else W / 2 - width / 2
    in_dur = M['glyphInDuration']
    out_dur = M['glyphOutDuration']
    stagger = M['glyphStagger']
    count = 0
    for j, (x, l, t, mask, accent) in enumerate(gs):
        i = idx + j
        a = ease((f - start - i * stagger) / in_dur)
        z = 1.0
        if end is not None:
            z = 1 - ease((f - (end - out_dur - i)) / out_dur)
        opacity = a * z
        if opacity <= 0 or not mask.getbbox():
            continue
        pos = (round(origin + x + l), round(base + t + 14 * (1 - a) - 18 * (1 - z)))
        box = (pos[0], pos[1], pos[0] + mask.width, pos[1] + mask.height)
        assert 95 <= box[0] and box[2] <= 985 and 0 <= box[1] and box[3] <= 1720, (f, role, box)
        m = mask if opacity == 1 else mask.point(lambda q: round(q * opacity))
        if layer.mode == 'RGBA':
            glyph = Image.new('RGBA', m.size, (*rgb(text_color(accent, theme)), 255))
            glyph.putalpha(m)
            layer.alpha_composite(glyph, pos)
        else:
            layer.paste(text_color(accent, theme), pos, m)
        count += 1
    return len(gs)


LOGO_BYTES = (ROOT / 'brand/logo/glyphwire-mark-transparent.svg').read_bytes()
assert git_blob_sha(LOGO_BYTES) == 'c14e8c210f832051a852ec24f565d67735c662b1'


@lru_cache(None)
def logo_mark(size, alpha=255):
    im = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=LOGO_BYTES, output_width=size, output_height=size))).convert('RGBA')
    if alpha != 255:
        im.putalpha(im.getchannel('A').point(lambda q: round(q * alpha / 255)))
    return im


@lru_cache(None)
def logo_intro(frame):
    p = ease((frame + 1) / M['logoDuration'])
    el = ET.fromstring(LOGO_BYTES)
    paths = list(el.find('{*}g'))
    paths[0].set('stroke-dasharray', '169 169')
    paths[0].set('stroke-dashoffset', str(169 * (1 - p)))
    if p == 1:
        paths[0].attrib.pop('stroke-dasharray')
        paths[0].attrib.pop('stroke-dashoffset')
    for v in paths[1:] + [el.find('{*}circle')]:
        v.set('opacity', str(float(v.get('opacity', '1')) * p))
    return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=ET.tostring(el), output_width=120, output_height=120))).convert('RGBA')


def draw_small_g(d, x, y, size, color, alpha):
    r = size / 2
    outer = int(r)
    inner = int(r * 0.62)
    gap = int(r * 0.18)
    bbox = (x - outer, y - outer, x + outer, y + outer)
    d.arc(bbox, start=20, end=330, fill=(*color, alpha), width=max(1, int(size * 0.12)))
    bx = x + inner * 0.3
    by = y + inner * 0.12
    d.line((bx, by, bx + size * 0.16, by), fill=(*color, alpha), width=max(1, int(size * 0.12)))
    d.line((bx + size * 0.16, by, bx + size * 0.16, by - size * 0.12), fill=(*color, alpha), width=max(1, int(size * 0.12)))


def background(theme, style, f):
    bg = C['background'] if theme == 'dark' else C['text']
    im = Image.new('RGB', (W, H), bg)
    d = ImageDraw.Draw(im, 'RGBA')
    n = rgb(ink(theme))
    muted = blend(bg, C['muted'], 0.48 if theme == 'dark' else 0.20)
    cyan = blend(bg, C['secondary'], 0.60 if theme == 'dark' else 0.18)
    lime = blend(bg, C['primary'], 0.62 if theme == 'dark' else 0.20)
    coral = blend(bg, C['alert'], 0.55 if theme == 'dark' else 0.16)
    shift = f / FPS

    if style == 'glyph_grid':
        for x in range(110, W - 80, 155):
            d.line((x, 120, x, H - 120), fill=(*muted, 18), width=1)
        for y in range(210, H - 140, 180):
            d.line((80, y, W - 80, y), fill=(*muted, 12), width=1)
        i = 0
        for y in range(210, H - 150, 180):
            for x in range(150, W - 100, 155):
                a = 18 if (i % 3) else 26
                pulse = 8 * (0.5 + 0.5 * math.sin(shift * 2.4 + i * 0.55))
                draw_small_g(d, x, y, 28, n, round(a + pulse))
                i += 1
        sx = 85 + int((f * 2.2) % (W + 200))
        d.line((sx, 140, sx - 210, H - 160), fill=(*cyan, 36), width=2)
        d.line((sx - 60, 260, sx - 270, H - 40), fill=(*lime, 26), width=1)

    elif style == 'glyph_network':
        points = []
        for row in range(4):
            for col in range(4):
                x = 180 + col * 220
                y = 330 + row * 300
                points.append((x, y))
        for i, (x, y) in enumerate(points):
            if i % 4 != 3:
                x2, y2 = points[i + 1]
                d.line((x, y, x2, y2), fill=(*muted, 18), width=1)
            if i < 12:
                x2, y2 = points[i + 4]
                d.line((x, y, x2, y2), fill=(*muted, 14), width=1)
            accent = [n, cyan, lime, coral][i % 4]
            draw_small_g(d, x, y, 30, accent, 18 + round(10 * (0.5 + 0.5 * math.sin(shift * 2.0 + i * 0.5))))
        sweep = ease(((f % 36) / 36))
        band_x = 120 + sweep * 860
        d.rectangle((band_x - 8, 180, band_x + 8, H - 180), fill=(*cyan, 16))
        d.rectangle((band_x + 46, 240, band_x + 50, H - 240), fill=(*lime, 18))

    else:  # glyph_columns_light
        colc = blend(bg, C['secondary'], 0.18)
        colg = blend(bg, C['primary'], 0.22)
        for x in range(110, W - 80, 170):
            d.line((x, 120, x, H - 120), fill=(*colc, 30), width=1)
        for y in range(220, H - 120, 220):
            d.line((70, y, W - 70, y), fill=(*blend(bg, C['muted'], 0.26), 20), width=1)
        i = 0
        for x in range(150, W - 80, 170):
            for y in range(240, H - 140, 220):
                accent = colg if i % 2 == 0 else colc
                draw_small_g(d, x, y, 32, accent, 24 + round(10 * (0.5 + 0.5 * math.sin(shift * 2.1 + i))))
                i += 1
        sweep = 70 + int((f * 2.8) % (W + 220))
        d.line((sweep, 120, sweep, H - 120), fill=(*colg, 34), width=2)
        d.line((sweep + 28, 160, sweep + 28, H - 160), fill=(*colc, 26), width=1)
        for y in range(260, H - 220, 360):
            draw_small_g(d, 980, y, 44, colg, 18)

    return im


def polyline_point(points, t):
    t = max(0.0, min(0.999999, t))
    lengths = []
    total = 0.0
    for a, b in zip(points[:-1], points[1:]):
        ln = math.dist(a, b)
        lengths.append((a, b, ln))
        total += ln
    target = total * t
    acc = 0.0
    for a, b, ln in lengths:
        if acc + ln >= target:
            u = (target - acc) / max(ln, 1e-9)
            return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
        acc += ln
    return points[-1]


def draw_path_partial(d, points, color, width, progress, alpha=255):
    if progress <= 0:
        return
    if progress >= 1:
        d.line(points, fill=(*color, alpha), width=width, joint='curve')
        return
    segments = []
    total = 0.0
    for a, b in zip(points[:-1], points[1:]):
        ln = math.dist(a, b)
        segments.append((a, b, ln))
        total += ln
    target = total * progress
    acc = 0.0
    partial = [points[0]]
    for a, b, ln in segments:
        if acc + ln < target:
            partial.append(b)
            acc += ln
            continue
        u = (target - acc) / max(ln, 1e-9)
        partial.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u))
        break
    d.line(partial, fill=(*color, alpha), width=width, joint='curve')


def hero_circuit(local, mode='steady', *, sample=1):
    n = rgb(C['text'])
    bg = rgb(C['background'])
    lime = rgb(C['primary']); cyan = rgb(C['secondary']); coral = rgb(C['alert']); muted = blend(C['background'], C['muted'], 0.75)
    im, d = hero_canvas(sample)
    center = (390, 340)

    if mode == 'enter':
        p = ease(local / M['heroInDuration'])
    elif mode == 'exit':
        p = 1 - ease(local / M['heroOutDuration'])
    else:
        p = 1.0

    # background glyph halo (subtle, anchored)
    for idx, rr in enumerate((214, 178, 142)):
        alpha = round((30 - idx * 6) * p)
        d.arc((center[0]-rr, center[1]-rr, center[0]+rr, center[1]+rr), 0, 360, fill=(*muted, alpha), width=2)
    for ang in range(0, 360, 45):
        r = 252
        x = center[0] + r * math.cos(math.radians(ang))
        y = center[1] + r * math.sin(math.radians(ang))
        draw_small_g(d, x, y, 18, muted, round(18 * p))

    connectors = [
        ([(390,340),(265,340),(265,133),(112,133)], lime),
        ([(390,340),(515,340),(515,133),(668,133)], cyan),
        ([(390,340),(265,340),(265,547),(112,547)], cyan),
        ([(390,340),(515,340),(515,547),(668,547)], coral),
    ]

    for i, (pts, colr) in enumerate(connectors):
        if mode == 'enter':
            pp = ease((local - i * 6) / (M['heroInDuration'] * 0.78))
        elif mode == 'exit':
            pp = 1 - ease((local - i * 2) / (M['heroOutDuration'] * 0.78))
        else:
            pp = 1.0
        draw_path_partial(d, pts, colr, 6, max(0.0, min(1.0, pp)), round(255 * p))
        if pp > 0.98:
            ex, ey = pts[-1]
            d.ellipse((ex-43, ey-43, ex+43, ey+43), outline=(*colr, round(255*p)), width=5, fill=(*bg, 0))
            d.ellipse((ex-11, ey-11, ex+11, ey+11), fill=(*colr, round(235*p)))
        if mode != 'exit':
            for k in range(3):
                tt = (local * 0.009 + i * 0.19 + k * 0.28) % 1.0
                if pp > tt:
                    x, y = polyline_point(pts, tt)
                    d.ellipse((x-4, y-4, x+4, y+4), fill=(*colr, round(160 * p)))

    # central chip
    poly = [(390,231),(484,285),(484,395),(390,449),(296,395),(296,285)]
    for off in range(3):
        rr = 98 + off * 20
        d.arc((390-rr,340-rr,390+rr,340+rr), 0, 360, fill=(*muted, round((18-off*4)*p)), width=2)
    d.polygon(poly, fill=(*bg, 255), outline=(*lime, round(255 * p)))
    d.line(poly + [poly[0]], fill=(*lime, round(255 * p)), width=6, joint='curve')
    pulse = 0.5 + 0.5 * math.sin(local / 10.0)
    d.ellipse((390-54, 340-54, 390+54, 340+54), fill=(*lime, round((20 + 12 * pulse) * p)))
    d.line((342,340,376,374,440,302), fill=(*lime, round(255 * p)), width=12, joint='curve')
    if mode == 'exit':
        im.putalpha(im.getchannel('A').point(lambda q: round(q*p)))
    return finish_hero(im, sample)


def hero_calendar(local, mode='steady', *, sample=1):
    n = rgb(C['background'])
    bg = rgb(C['text'])
    cyan = rgb(C['secondary']); lime = rgb(C['primary']); muted = blend(C['text'], C['muted'], 0.42)
    im, d = hero_canvas(sample)
    if mode == 'enter':
        p = ease(local / M['heroInDuration'])
    elif mode == 'exit':
        p = 1 - ease(local / M['heroOutDuration'])
    else:
        p = 1.0
    panel = (70, 54, 710, 622)
    d.rounded_rectangle(panel, radius=27, fill=(*bg, 255), outline=(*n, round(210 * p)), width=5)
    d.rounded_rectangle((70,54,710,159), radius=27, fill=(*cyan, round(220 * p)))
    d.rectangle((70,120,710,159), fill=(*cyan, round(220 * p)))
    d.rounded_rectangle((190,30,214,100), radius=12, fill=(*n, round(180 * p)))
    d.rounded_rectangle((566,30,590,100), radius=12, fill=(*n, round(180 * p)))
    sweep_col = 0 if mode == 'exit' else min(6, local // 18)
    idx = 0
    for row in range(5):
        for col in range(7):
            x = 105 + col * 83
            y = 194 + row * 79
            cell_on = idx <= sweep_col + row * 7 or mode == 'steady'
            alpha = round((120 if cell_on else 52) * p)
            fill = lime if ((local // 20 + idx) % 11 == 0 and mode != 'exit') else muted
            d.rounded_rectangle((x, y, x+63, y+54), radius=7, fill=(*fill, alpha))
            idx += 1
    xshine = 90 + (local * 6) % 820
    d.rectangle((xshine, 170, xshine + 26, 602), fill=(*blend(C['text'], C['secondary'], 0.16), 30 if mode != 'exit' else 0))
    for i in range(8):
        draw_small_g(d, 120 + i * 80, 650, 16, blend(C['text'], C['secondary'], 0.16), round(18 * p))
    if mode in ('enter', 'exit'):
        im.putalpha(im.getchannel('A').point(lambda q: round(q*p)))
    return finish_hero(im, sample)


def scene_style(frame):
    if frame < S['beats'][1]['start']:
        return 'glyph_grid'
    if frame < S['beats'][2]['start']:
        return 'glyph_network'
    return 'glyph_columns_light'


def compose_chrome(frame, theme):
    im = background(theme, scene_style(frame), frame)
    mark = logo_intro(min(frame, M['logoDuration']))
    im.paste(mark, (864, 96), mark)
    _, gs = layout('header', ((S['category'], 'normal'),))
    top = min(v[2] for v in gs)
    bottom = max(v[2] + v[3].height for v in gs)
    text(im, 'header', [(S['category'], 'normal')], frame, 0, 156 - (top + bottom) / 2, theme, left=True)
    lay = Image.new('RGBA', (W, 260), (0,0,0,0))
    idx = 0
    for li, line in enumerate(S['headline']):
        idx += text(lay, 'openingHeadline', line, frame, 0, 90 + li * 108, theme, idx=idx)
    scale = 1 - .44 * ease((frame - S['shrinkAt']) / M['shrinkDuration'])
    size = (round(W * scale), round(260 * scale))
    lay = lay.resize(size, Image.Resampling.LANCZOS)
    im.paste(lay, ((W - size[0]) // 2, 220), lay)
    return im


@lru_cache(maxsize=6)
def settled_chrome(theme, style):
    # memoized settled title/header state for scene bodies
    frame = S['shrinkAt'] + M['shrinkDuration'] + 4
    base = background(theme, style, frame)
    mark = logo_intro(M['logoDuration'])
    base.paste(mark, (864, 96), mark)
    _, gs = layout('header', ((S['category'], 'normal'),))
    top = min(v[2] for v in gs)
    bottom = max(v[2] + v[3].height for v in gs)
    text(base, 'header', [(S['category'], 'normal')], frame, 0, 156 - (top + bottom) / 2, theme, left=True)
    lay = Image.new('RGBA', (W, 260), (0,0,0,0))
    idx = 0
    for li, line in enumerate(S['headline']):
        idx += text(lay, 'openingHeadline', line, frame, 0, 90 + li * 108, theme, idx=idx)
    scale = 1 - .44
    size = (round(W * scale), round(260 * scale))
    lay = lay.resize(size, Image.Resampling.LANCZOS)
    base.paste(lay, ((W - size[0]) // 2, 220), lay)
    return base


def scene_body(frame):
    beat = max((b for b in S['beats'] if b['start'] <= frame), key=lambda b: b['start'])
    i = S['beats'].index(beat)
    end = S['beats'][i + 1]['start'] if i + 1 < len(S['beats']) else N
    theme = beat['theme']
    style = scene_style(frame)
    ts = M['themeStart']
    te = S['beats'][2]['start']

    # fast transition between beat 2 and beat 3
    if ts <= frame < te:
        p = ease((frame - ts) / max(1, te - ts - 1))
        edge = -24 + (W + 48) * p
        mask = Image.fromarray(np.clip((edge - np.arange(W) + 24) / 48 * 255, 0, 255).astype('uint8')[None,:]).resize((W,H))
        left = settled_chrome('light', 'glyph_columns_light')
        right = settled_chrome('dark', 'glyph_network')
        return progress(Image.composite(left, right, mask), frame)

    settled = S['shrinkAt'] + M['shrinkDuration'] + 6
    im = settled_chrome(theme, style).copy() if frame >= settled else compose_chrome(frame, theme)

    # body text
    text_end = ts if i == 1 else end
    st = M['firstTopicStart'] if i == 0 else beat['start']
    text(im, 'topic', [(beat['topic'], 'secondary' if i == 0 else 'normal')], frame, st, 525, theme, text_end)
    if 'quote' in beat:
        text(im, 'directQuote', [(beat['quote'], 'normal')], frame, beat['start'] + 16, 1460, theme, text_end)
        text(im, 'quoteAttribution', [(beat['attribution'], 'normal')], frame, beat['start'] + 24, 1575, theme, text_end)
    else:
        text(im, 'bottomText', [(beat['bottom'], 'normal')], frame, beat['start'] + 20, 1460, theme, text_end)

    # hero timing: fast in, long hold, fast out
    if beat['hero'] == 'circuit':
        if frame < M['circuitEnterEnd']:
            hero = hero_circuit(frame, 'enter')
        elif frame >= M['circuitExitStart']:
            hero = hero_circuit(frame - M['circuitExitStart'], 'exit')
        else:
            hero = hero_circuit(frame - M['circuitEnterEnd'], 'steady')
    else:
        local = frame - beat['start']
        if local < M['heroInDuration']:
            hero = hero_calendar(local, 'enter')
        elif end - frame <= M['heroOutDuration']:
            hero = hero_calendar(M['heroOutDuration'] - (end - frame) + 1, 'exit')
        else:
            hero = hero_calendar(local - M['heroInDuration'], 'steady')
    im.paste(hero, (150, 650), hero)

    return progress(im, frame)


def progress(im, frame):
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((96, 1816, 983, 1823), radius=4, fill=C['muted'])
    w = round(888 * frame / (N - 1))
    if w:
        d.rounded_rectangle((96, 1816, 95 + w, 1823), radius=min(4, max(1, w // 2)), fill=C['primary'])
    return im


def render_frame(frame):
    return scene_body(frame)


def run():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', type=pathlib.Path, required=True)
    ap.add_argument('--source-commit', required=True)
    args = ap.parse_args()
    out = args.out.resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    seq = out.parent / 'lossless'
    seq.mkdir(parents=True, exist_ok=False)
    for f in range(N):
        render_frame(f).save(seq / f'{f:06}.png', compress_level=1)
    vf = 'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709'
    cmd = [
        'ffmpeg','-v','error','-y','-framerate','60','-i',str(seq/'%06d.png'),'-vf',vf,
        '-an','-c:v','libx264','-profile:v','high','-preset','fast','-crf','14','-pix_fmt','yuv420p',
        '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv',
        '-x264-params','colorprim=bt709:transfer=bt709:colormatrix=bt709','-movflags','+faststart','-threads','4',str(out)
    ]
    subprocess.run(cmd, check=True)
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(out),'-f','null','-'], check=True)
    probe = json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(out)]))
    v = probe['streams'][0]
    assert (v['width'], v['height'], v['avg_frame_rate'], int(v['nb_read_frames'])) == (W, H, '60/1', N)
    assert v['color_space'] == v['color_transfer'] == v['color_primaries'] == 'bt709'
    assert v['color_range'] == 'tv' and v['profile'] == 'High' and len(probe['streams']) == 1
    stat = out.parent/'psnr.log'
    subprocess.run(['ffmpeg','-v','error','-framerate','60','-i',str(seq/'%06d.png'),'-i',str(out),'-filter_complex',f'[0:v]{vf}[r];[1:v][r]psnr=stats_file={stat}','-an','-f','null','-'],check=True)
    values=[float(line.split('psnr_avg:')[1].split()[0]) for line in stat.read_text().splitlines()]
    assert len(values)==N and min(values)>=32
    q = {
        'sourceCommit': args.source_commit,
        'sourceSha256': sha256_bytes(pathlib.Path(__file__).read_bytes()),
        'storySha256': sha256_bytes((ROOT / 'stories/python-technical-demo.json').read_bytes()),
        'fontBlobVerified': len(fonts),
        'frameCount': N,
        'minimumPSNRdB': min(values),
        'outputSha256': sha256_bytes(out.read_bytes()),
        'probe': probe,
        'command': cmd,
    }
    out.with_suffix('.qa.json').write_text(json.dumps(q, indent=2) + '\n')
    print(json.dumps({k: v for k, v in q.items() if k not in ('probe', 'command')}, indent=2))


if __name__ == '__main__':
    run()
