"""R11 recovery: modify only R9 text entry and original SVG signal arcs."""
import argparse, hashlib, io, json, math, pathlib, subprocess
import xml.etree.ElementTree as ET
from functools import lru_cache
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageChops
import cairosvg
import python_motion_demo as demo
import render_video_r7_b as r7

MOTION = {'glyphInDuration':12.0,'glyphStagger':1.8}
R9_MOTION = {'glyphInDuration':30.0,'glyphStagger':1.8}
LOGO_BOX = (864,96,984,216)
# Original SVG paths: circular arcs, original endpoints and radii.
ARC_DATA = ((81.24,27.29,96.41,46.02,39),(85.05,21.42,102.94,43.52,46),(88.87,15.55,109.48,41.01,53))
LENGTHS = tuple(2*r*math.asin(math.hypot(x2-x1,y2-y1)/(2*r)) for x1,y1,x2,y2,r in ARC_DATA)
PROTECTED = [(0,580,1080,1400),(0,1720,1080,1920),(0,0,95,1920),(985,0,1080,1920),(0,0,1080,90)]
OUTSIDE_LOGO = [(0,0,1080,96),(0,96,864,216),(984,96,1080,216),(0,216,1080,1920)]
VF = 'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709'

@lru_cache(maxsize=128)
def animated_logo(frame):
    el=ET.fromstring(demo.LOGO_BYTES)
    paths=list(el.find('{*}g'))
    assert len(paths)==4
    p=demo.ease((frame+1)/demo.M['logoDuration'])
    if p<1:
        paths[0].set('stroke-dasharray','169 169')
        paths[0].set('stroke-dashoffset',str(169*(1-p)))
    el.find('{*}circle').set('opacity',str(p))
    for i,(v,length) in enumerate(zip(paths[1:],LENGTHS)):
        original=float(v.get('opacity','1'))
        if frame<54:
            # Three non-overlapping 200ms path draws within original 900ms logo intro.
            a=demo.ease((frame+1-(18+12*i))/12)
            if a<=0:
                v.set('opacity','0')
            elif a<1:
                v.set('stroke-dasharray',f'{length} {length}')
                v.set('stroke-dashoffset',str(length*(1-a)))
        else:
            # Continuous outward travelling emphasis. Keep each arc visible.
            t=(frame-54)/90
            ramp=demo.ease((frame-54)/18)
            wave=(1+math.cos(2*math.pi*(t-i/3)))/2
            v.set('opacity',str(original*(1-ramp*.48*(1-wave))))
    return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=ET.tostring(el),output_width=120,output_height=120))).convert('RGBA')

def render_frame(f, *, variant=True, new_text=True):
    old={k:demo.M[k] for k in MOTION}
    old_logo=demo.logo_intro
    try:
        demo.M.update(MOTION if new_text else R9_MOTION)
        if variant:
            # R7B normally clamps logo time after the intro. Use the real global
            # frame through the unchanged composition, including both wipe layers.
            demo.logo_intro=lambda ignored: animated_logo(f)
        return r7.render_frame(f,hero_sample=4)
    finally:
        demo.logo_intro=old_logo
        demo.M.update(old)

def generate(args):
    f,seq=args
    # Render independent source layers once per frame; memoization is scoped to
    # this call and shares identical geometry only for the independent QA renders.
    old_bg=r7.bg.background
    old_circuit,old_calendar=demo.hero_circuit,demo.hero_calendar
    @lru_cache(None)
    def bg(*a): return old_bg(*a)
    @lru_cache(None)
    def circuit(*a,**kw): return old_circuit(*a,**kw)
    @lru_cache(None)
    def calendar(*a,**kw): return old_calendar(*a,**kw)
    # Background is freshly generated for each comparison because composition
    # mutates its returned image; cached layers must be copied before use.
    r7.bg.background=lambda *a:bg(*a).copy()
    demo.hero_circuit=circuit
    demo.hero_calendar=calendar
    try:
        im=render_frame(f)
        same_text=render_frame(f,variant=False)
        old=render_frame(f,variant=False,new_text=False)
        assert im.size==(1080,1920) and im.mode=='RGB'
        for box in OUTSIDE_LOGO:
            assert ImageChops.difference(im.crop(box),same_text.crop(box)).getbbox() is None,(f,box,'logo leakage')
        for box in PROTECTED:
            assert ImageChops.difference(im.crop(box),old.crop(box)).getbbox() is None,(f,box,'design regression')
        if f in (120,180,285,480,600,800,850) or 654<=f<678:
            for box in OUTSIDE_LOGO:
                assert ImageChops.difference(im.crop(box),old.crop(box)).getbbox() is None,(f,box,'settled regression')
        im.save(seq/f'{f:06}.png',compress_level=1)
        return f
    finally:
        r7.bg.background=old_bg
        demo.hero_circuit, demo.hero_calendar=old_circuit,old_calendar

def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()

def run():
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=pathlib.Path,required=True)
    p.add_argument('--source-commit',required=True)
    p.add_argument('--workers',type=int,default=4)
    a=p.parse_args()
    out=a.out.resolve()
    out.parent.mkdir(parents=True,exist_ok=True)
    seq=out.parent/'lossless'
    seq.mkdir(exist_ok=False)
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        rows=list(pool.map(generate,((f,seq) for f in range(demo.N)),chunksize=4))
    assert rows==list(range(demo.N))
    q={'sourceCommit':a.source_commit,'motionFrames':MOTION,'frameCount':demo.N,'protectedRegionChecks':demo.N*len(PROTECTED),'outsideLogoChecks':demo.N*len(OUTSIDE_LOGO),'settledAndWipeChecks':31*len(OUTSIDE_LOGO),'reference':'fresh source renders only','logo':'original SVG, sequential draws and 90-frame travelling pulse'}
    (out.parent/'source-qa.json').write_text(json.dumps(q,indent=2)+'\n')
    print('Source QA passed',flush=True)
    cmd=['ffmpeg','-v','error','-y','-framerate','60','-i',str(seq/'%06d.png'),'-vf',VF,'-an','-c:v','libx264','-profile:v','high','-preset','fast','-crf','14','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv','-x264-params','colorprim=bt709:transfer=bt709:colormatrix=bt709','-movflags','+faststart','-threads','4',str(out)]
    subprocess.run(cmd,check=True)
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(out),'-f','null','-'],check=True)
    probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(out)]))
    v=probe['streams'][0]
    assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_read_frames']))==(1080,1920,'60/1',demo.N)
    assert v['color_space']==v['color_transfer']==v['color_primaries']=='bt709' and v['color_range']=='tv' and v['profile']=='High' and len(probe['streams'])==1
    assert abs(float(probe['format']['duration'])-demo.N/60)<.001
    stat=out.parent/'psnr.log'
    subprocess.run(['ffmpeg','-v','error','-framerate','60','-i',str(seq/'%06d.png'),'-i',str(out),'-filter_complex',f'[0:v]{VF}[r];[1:v][r]psnr=stats_file={stat}','-an','-f','null','-'],check=True)
    vals=[float(l.split('psnr_avg:')[1].split()[0]) for l in stat.read_text().splitlines()]
    assert len(vals)==demo.N and min(vals)>=32
    q.update({'minimumPSNRdB':min(vals),'outputSha256':sha(out),'probe':probe,'command':cmd,'visualReview':'pending'})
    out.with_suffix('.qa.json').write_text(json.dumps(q,indent=2)+'\n')
    print(json.dumps({k:v for k,v in q.items() if k not in ('probe','command')},indent=2),flush=True)

if __name__=='__main__':
    run()
