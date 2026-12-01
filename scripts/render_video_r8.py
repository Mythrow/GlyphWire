"""R8: preserve R7B composition; supersample only editable hero geometry."""
import argparse, hashlib, json, pathlib, subprocess, os
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageChops
import numpy as np
import python_motion_demo as demo
import render_video_r7_b as r7

SAMPLE = 4
HERO = (150,650,930,1330)
OUTSIDE = [(0,0,1080,650),(0,650,150,1330),(930,650,1080,1330),(0,1330,1080,1920)]
VF = 'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709'


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def generate(args):
    f, seq, reference = args
    im = r7.render_frame(f, hero_sample=SAMPLE)
    assert im.mode == 'RGB' and im.size == (demo.W,demo.H)
    dest = seq / f'{f:06}.png'
    im.save(dest, compress_level=1)
    # Historical PNGs are read only after current source rendering, for regression QA.
    old = Image.open(reference / dest.name).convert('RGB') if reference else r7.render_frame(f)
    for box in OUTSIDE:
        assert ImageChops.difference(im.crop(box),old.crop(box)).getbbox() is None, (f,box)
    hero_diff = ImageChops.difference(im.crop(HERO),old.crop(HERO))
    centre = np.asarray(im)[1819,96:984]
    count = int(np.all(centre == demo.rgb(demo.C['primary']),axis=1).sum())
    return f, hero_diff.getbbox() is not None, count


def run():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', type=pathlib.Path, required=True)
    ap.add_argument('--source-commit', required=True)
    ap.add_argument('--reference', type=pathlib.Path, help='Optional previous lossless sequence, QA only')
    ap.add_argument('--workers', type=int, default=4)
    a = ap.parse_args()
    out = a.out.resolve(); out.parent.mkdir(parents=True, exist_ok=True)
    seq = out.parent/'lossless'; seq.mkdir(exist_ok=False)
    reference = a.reference.resolve() if a.reference else None
    if reference:
        assert all((reference/f'{f:06}.png').is_file() for f in range(demo.N))
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        results = list(pool.map(generate, ((f,seq,reference) for f in range(demo.N)),chunksize=6))
    assert [r[0] for r in results] == list(range(demo.N))
    counts = [r[2] for r in results]
    assert counts == sorted(counts) and counts[-1] == 888
    ts, te = demo.M['themeStart'], demo.S['beats'][2]['start']
    assert all(not results[f][1] for f in range(ts,te))
    q = {'sourceCommit':a.source_commit,'samplingFactor':SAMPLE,'frameCount':demo.N,
         'outsideHeroExactFrames':len(results),'outsideHeroRegionComparisons':4*len(results),
         'heroChangedFrames':sum(r[1] for r in results),'themeWipeExactFrames':te-ts,
         'progressContinuity':'passed','referenceType':'historical QA only' if reference else 'fresh R7B source renders',
         'sourceHashes':{p:sha(demo.ROOT/p) for p in ['scripts/hero_sampling.py','scripts/render_video_r8.py','scripts/python_motion_demo.py','scripts/render_video_r7_b.py','scripts/background_review_r7.py','stories/python-technical-demo.json','brand/tokens.json','brand/fonts.json']}}
    # Save source evidence before codec execution, so interrupted encoding can be resumed from PNGs.
    (out.parent/'source-qa.json').write_text(json.dumps(q,indent=2)+'\n')
    print('Source frame QA complete',flush=True)
    cmd = ['ffmpeg','-v','error','-y','-framerate','60','-i',str(seq/'%06d.png'),'-vf',VF,
           '-an','-c:v','libx264','-profile:v','high','-preset','fast','-crf','14','-pix_fmt','yuv420p',
           '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv',
           '-x264-params','colorprim=bt709:transfer=bt709:colormatrix=bt709','-movflags','+faststart','-threads','4',str(out)]
    subprocess.run(cmd,check=True)
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(out),'-f','null','-'],check=True)
    probe = json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(out)]))
    v=probe['streams'][0]
    assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_read_frames']))==(1080,1920,'60/1',demo.N)
    assert v['color_space']==v['color_transfer']==v['color_primaries']=='bt709' and v['color_range']=='tv' and v['profile']=='High' and len(probe['streams'])==1
    assert abs(float(probe['format']['duration'])-demo.N/60)<0.001
    stat=out.parent/'psnr.log'
    subprocess.run(['ffmpeg','-v','error','-framerate','60','-i',str(seq/'%06d.png'),'-i',str(out),'-filter_complex',f'[0:v]{VF}[r];[1:v][r]psnr=stats_file={stat}','-an','-f','null','-'],check=True)
    values=[float(line.split('psnr_avg:')[1].split()[0]) for line in stat.read_text().splitlines()]
    assert len(values)==demo.N and min(values)>=32
    q.update({'minimumPSNRdB':min(values),'outputSha256':sha(out),'probe':probe,'command':cmd,'visualReview':'pending'})
    out.with_suffix('.qa.json').write_text(json.dumps(q,indent=2)+'\n')
    print(json.dumps({k:v for k,v in q.items() if k not in ('probe','command')},indent=2),flush=True)

if __name__=='__main__':
    run()
