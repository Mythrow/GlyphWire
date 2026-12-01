"""Render the technical demo using approved R7 background option B (Editorial ribbons).
Programmatic source render only; no exported media inputs.
"""
import argparse, hashlib, json, pathlib, subprocess
from PIL import Image
import background_review_r7 as bg
import python_motion_demo as demo

STYLE = 'B'
STYLE_NAME = bg.STYLES[STYLE]


def settled_dynamic(theme, frame):
    """Fixed headline/header layout with frame-varying background."""
    base = bg.background(theme, STYLE, frame)
    mark = demo.logo_intro(demo.M['logoDuration'])
    base.paste(mark, (864, 96), mark)
    _, gs = demo.layout('header', ((demo.S['category'], 'normal'),))
    top = min(v[2] for v in gs)
    bottom = max(v[2] + v[3].height for v in gs)
    demo.text(base, 'header', [(demo.S['category'], 'normal')], frame, 0, 156 - (top + bottom) / 2, theme, left=True)
    lay = Image.new('RGBA', (demo.W, 260), (0,0,0,0))
    idx = 0
    for li, line in enumerate(demo.S['headline']):
        idx += demo.text(lay, 'openingHeadline', line, frame, 0, 90 + li * 108, theme, idx=idx)
    scale = 1 - .44
    size = (round(demo.W * scale), round(260 * scale))
    lay = lay.resize(size, Image.Resampling.LANCZOS)
    base.paste(lay, ((demo.W - size[0]) // 2, 220), lay)
    return base


def compose_intro(frame, theme):
    original_bg = demo.background
    try:
        demo.background = lambda th, st, f: bg.background(th, STYLE, f)
        return demo.compose_chrome(frame, theme)
    finally:
        demo.background = original_bg


def render_frame(frame, *, hero_sample=1):
    beat = max((b for b in demo.S['beats'] if b['start'] <= frame), key=lambda b: b['start'])
    i = demo.S['beats'].index(beat)
    end = demo.S['beats'][i + 1]['start'] if i + 1 < len(demo.S['beats']) else demo.N
    theme = beat['theme']
    ts = demo.M['themeStart']
    te = demo.S['beats'][2]['start']

    # fast transition between beat 2 and beat 3 with dynamic backgrounds
    if ts <= frame < te:
        p = demo.ease((frame - ts) / max(1, te - ts - 1))
        edge = -24 + (demo.W + 48) * p
        import numpy as np
        mask = Image.fromarray(np.clip((edge - np.arange(demo.W) + 24) / 48 * 255, 0, 255).astype('uint8')[None,:]).resize((demo.W,demo.H))
        left = settled_dynamic('light', frame)
        right = settled_dynamic('dark', frame)
        return demo.progress(Image.composite(left, right, mask), frame)

    settled = demo.S['shrinkAt'] + demo.M['shrinkDuration'] + 6
    im = settled_dynamic(theme, frame) if frame >= settled else compose_intro(frame, theme)

    text_end = ts if i == 1 else end
    st = demo.M['firstTopicStart'] if i == 0 else beat['start']
    demo.text(im, 'topic', [(beat['topic'], 'secondary' if i == 0 else 'normal')], frame, st, 525, theme, text_end)
    if 'quote' in beat:
        demo.text(im, 'directQuote', [(beat['quote'], 'normal')], frame, beat['start'] + 16, 1460, theme, text_end)
        demo.text(im, 'quoteAttribution', [(beat['attribution'], 'normal')], frame, beat['start'] + 24, 1575, theme, text_end)
    else:
        demo.text(im, 'bottomText', [(beat['bottom'], 'normal')], frame, beat['start'] + 20, 1460, theme, text_end)

    if beat['hero'] == 'circuit':
        if frame < demo.M['circuitEnterEnd']:
            hero = demo.hero_circuit(frame, 'enter', sample=hero_sample)
        elif frame >= demo.M['circuitExitStart']:
            hero = demo.hero_circuit(frame - demo.M['circuitExitStart'], 'exit', sample=hero_sample)
        else:
            hero = demo.hero_circuit(frame - demo.M['circuitEnterEnd'], 'steady', sample=hero_sample)
    else:
        local = frame - beat['start']
        if local < demo.M['heroInDuration']:
            hero = demo.hero_calendar(local, 'enter', sample=hero_sample)
        elif end - frame <= demo.M['heroOutDuration']:
            hero = demo.hero_calendar(demo.M['heroOutDuration'] - (end - frame) + 1, 'exit', sample=hero_sample)
        else:
            hero = demo.hero_calendar(local - demo.M['heroInDuration'], 'steady', sample=hero_sample)
    im.paste(hero, (150, 650), hero)
    return demo.progress(im, frame)


def sha256_file(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def run():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', type=pathlib.Path, required=True)
    ap.add_argument('--source-commit', required=True)
    args = ap.parse_args()
    out = args.out.resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    seq = out.parent / 'lossless'
    if seq.exists():
        for f in seq.glob('*.png'):
            f.unlink()
    else:
        seq.mkdir(parents=True)
    for f in range(demo.N):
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
    q = {
        'sourceCommit': args.source_commit,
        'backgroundStyle': STYLE,
        'backgroundName': STYLE_NAME,
        'frameCount': demo.N,
        'outputSha256': sha256_file(out),
        'probe': probe,
    }
    out.with_suffix('.qa.json').write_text(json.dumps(q, indent=2)+'\n')
    print(json.dumps({k:v for k,v in q.items() if k!='probe'}, indent=2))

if __name__ == '__main__':
    run()
