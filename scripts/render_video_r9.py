"""R9 review: change only R8 character entrance duration and stagger."""
import argparse, hashlib, json, pathlib, subprocess
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageChops
import numpy as np
import python_motion_demo as demo
import render_video_r7_b as r7
import render_video_r8 as r8

MOTION = {'glyphInDuration': 500 * demo.FPS / 1000,
          'glyphStagger': 30 * demo.FPS / 1000}
# Keep the entire approved graphic region, bottom progress and side gutters exact.
PROTECTED = [(0,580,1080,1400),(0,1720,1080,1920),(0,0,95,1920),(985,0,1080,1920),(0,0,1080,90)]

def render_frame(f):
    old = {key:demo.M[key] for key in MOTION}
    try:
        demo.M.update(MOTION)
        return r7.render_frame(f, hero_sample=r8.SAMPLE)
    finally:
        demo.M.update(old)

def generate(args):
    f, seq, reference = args
    im = render_frame(f)
    assert im.mode == 'RGB' and im.size == (1080,1920)
    dest = seq / f'{f:06}.png'
    im.save(dest, compress_level=1)
    old = Image.open(reference / dest.name).convert('RGB') if reference else r7.render_frame(f, hero_sample=r8.SAMPLE)
    diff = ImageChops.difference(im,old)
    for box in PROTECTED:
        assert diff.crop(box).getbbox() is None, (f,box)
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
    q={'sourceCommit':a.source_commit,'motionFrames':MOTION,'frameCount':demo.N,
       'protectedRegionComparisons':len(rows)*len(PROTECTED),'changedFrames':sum(r[1] for r in rows),
       'reference':'R8 lossless QA only' if ref else 'fresh R8 source',
       'sourceHashes':{str(p.relative_to(demo.ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [pathlib.Path(__file__),*(demo.ROOT/'scripts'/name for name in ('python_motion_demo.py','render_video_r7_b.py','render_video_r8.py','hero_sampling.py','background_review_r7.py')),demo.ROOT/'stories/python-technical-demo.json',demo.ROOT/'brand/tokens.json',demo.ROOT/'brand/fonts.json']}}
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
