"""R10 review: 200 ms character entrance and animated original signal logo."""
import argparse, hashlib, json, pathlib, subprocess, math
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageChops
import numpy as np
import python_motion_demo as demo
import render_video_r7_b as r7
import render_video_r8 as r8
import render_video_r9 as r9

MOTION = {'glyphInDuration': 200 * demo.FPS / 1000,
          'glyphStagger': 30 * demo.FPS / 1000}
# Keep the entire approved graphic region, bottom progress and side gutters exact.
PROTECTED = [(0,580,1080,1400),(0,1720,1080,1920),(0,0,95,1920),(985,0,1080,1920),(0,0,1080,90),(864,96,940,216),(940,147,984,216),(980,96,984,147)]

def logo_frame(f):
    """Animate original SVG paths; the G and dot preserve their R9 motion."""
    el = demo.ET.fromstring(demo.LOGO_BYTES)
    paths = list(el.find('{*}g'))
    p = demo.ease((f + 1) / demo.M['logoDuration'])
    if p < 1:
        paths[0].set('stroke-dasharray', '169 169')
        paths[0].set('stroke-dashoffset', str(169 * (1 - p)))
    dot = el.find('{*}circle')
    dot.set('opacity', str(p))
    # Exact radii and endpoint chords from the pinned original SVG.
    arcs = [(39,81.24,27.29,96.41,46.02),
            (46,85.05,21.42,102.94,43.52),
            (53,88.87,15.55,109.48,41.01)]
    for i, (node, (r,x0,y0,x1,y1)) in enumerate(zip(paths[1:], arcs)):
        alpha = float(node.get('opacity','1'))
        start = 18 + i*12
        a = demo.ease((f + 1 - start)/12)
        if a < 1:
            length = 2*r*math.asin(math.hypot(x1-x0,y1-y0)/(2*r))
            node.set('stroke-dasharray', f'{length:.9f} {length+8:.9f}')
            node.set('stroke-dashoffset', f'{length*(1-a):.9f}')
            node.set('opacity', str(alpha if a > 0 else 0))
        elif f >= 54:
            phase = (f-54-i*12) % 96
            wave = (1-math.cos(2*math.pi*phase/36))/2 if phase < 36 else 0
            blend = demo.ease((f-54)/12)
            node.set('opacity', str(alpha*(1-blend+blend*(0.45+0.55*wave))))
    return Image.open(demo.io.BytesIO(demo.cairosvg.svg2png(
        bytestring=demo.ET.tostring(el), output_width=120, output_height=120))).convert('RGBA')


def render_frame(f):
    old = {key:demo.M[key] for key in MOTION}
    old_logo = demo.logo_intro
    try:
        demo.logo_intro = lambda ignored: logo_frame(f)
        demo.M.update(MOTION)
        return r7.render_frame(f, hero_sample=r8.SAMPLE)
    finally:
        demo.logo_intro = old_logo
        demo.M.update(old)

def generate(args):
    f, seq, reference = args
    im = render_frame(f)
    assert im.mode == 'RGB' and im.size == (1080,1920)
    dest = seq / f'{f:06}.png'
    im.save(dest, compress_level=1)
    old = Image.open(reference / dest.name).convert('RGB') if reference else r9.render_frame(f)
    diff = ImageChops.difference(im,old)
    for box in PROTECTED:
        assert diff.crop(box).getbbox() is None, (f,box)
    # Exclude only the three signal arcs when checking text/settled states.
    diff.paste((0,0,0), (940,107,980,147))
    return f, diff.getbbox() is not None

def run():
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=pathlib.Path,required=True)
    p.add_argument('--source-commit',required=True)
    p.add_argument('--reference',type=pathlib.Path)
    p.add_argument('--workers',type=int,default=4)
    a=p.parse_args()
    out=a.out.resolve(); out.parent.mkdir(parents=True,exist_ok=True)
    seq=out.parent/'lossless'; seq.mkdir(exist_ok=False)
    ref=a.reference.resolve() if a.reference else None
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        rows=list(pool.map(generate,((f,seq,ref) for f in range(demo.N)),chunksize=6))
    assert [r[0] for r in rows]==list(range(demo.N))
    assert any(r[1] for r in rows)
    assert all(not rows[f][1] for f in range(demo.M['themeStart'],demo.S['beats'][2]['start']))
    for f in (120,180,285,480,600,800,850):
        assert not rows[f][1], f
    q={'sourceCommit':a.source_commit,'motionFrames':MOTION,'logo':{'arcStartFrames':[18,30,42],'arcDrawFrames':12,'pulsePeriodFrames':96,'pulseOffsetFrames':12,'pulseWidthFrames':36,'minimumRelativeOpacity':0.45},'frameCount':demo.N,
       'protectedRegionComparisons':len(rows)*len(PROTECTED),'changedFrames':sum(r[1] for r in rows),
       'reference':'R9 lossless QA only' if ref else 'fresh R9 source',
       'sourceHashes':{str(p.relative_to(demo.ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [pathlib.Path(__file__),*(demo.ROOT/'scripts'/name for name in ('python_motion_demo.py','render_video_r7_b.py','render_video_r8.py','render_video_r9.py','hero_sampling.py','background_review_r7.py')),demo.ROOT/'stories/python-technical-demo.json',demo.ROOT/'brand/tokens.json',demo.ROOT/'brand/fonts.json']}}
    (out.parent/'source-qa.json').write_text(json.dumps(q,indent=2)+'\n')
    print('Source QA passed',flush=True)
    cmd=['ffmpeg','-v','error','-y','-framerate','60','-i',str(seq/'%06d.png'),'-vf',r8.VF,'-an','-c:v','libx264','-profile:v','high','-preset','fast','-crf','14','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv','-x264-params','colorprim=bt709:transfer=bt709:colormatrix=bt709','-movflags','+faststart','-threads','4',str(out)]
    subprocess.run(cmd,check=True)
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(out),'-f','null','-'],check=True)
    probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(out)]))
    v=probe['streams'][0]
    assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_read_frames']))==(1080,1920,'60/1',demo.N)
    assert v['color_space']==v['color_transfer']==v['color_primaries']=='bt709' and v['color_range']=='tv' and v['profile']=='High' and len(probe['streams'])==1
    assert abs(float(probe['format']['duration'])-demo.N/60)<.001
    stat=out.parent/'psnr.log'
    subprocess.run(['ffmpeg','-v','error','-framerate','60','-i',str(seq/'%06d.png'),'-i',str(out),'-filter_complex',f'[0:v]{r8.VF}[r];[1:v][r]psnr=stats_file={stat}','-an','-f','null','-'],check=True)
    vals=[float(l.split('psnr_avg:')[1].split()[0]) for l in stat.read_text().splitlines()]
    assert len(vals)==demo.N and min(vals)>=32
    q.update({'minimumPSNRdB':min(vals),'outputSha256':r8.sha(out),'probe':probe,'command':cmd})
    out.with_suffix('.qa.json').write_text(json.dumps(q,indent=2)+'\n')
    print(json.dumps({k:v for k,v in q.items() if k not in ('probe','command')},indent=2),flush=True)

if __name__=='__main__':
    run()
