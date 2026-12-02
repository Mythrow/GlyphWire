"""Native PNG rendering, optional verified mixed audio, full codec QA."""
import argparse, hashlib, json, subprocess, sys, platform
from importlib.metadata import version
from PIL import features
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from .renderer import Renderer

VF='scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709'
def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def init(story):
    global engine
    engine=Renderer(story)
def worker(job):
    f,dest=job
    im=engine.frame(f)
    assert im.mode=='RGB' and im.size==(1080,1920)
    im.save(dest/f'{f:06}.png',compress_level=1)
    return f

def encode(seq,out,n,audio=None):
    cmd=['ffmpeg','-v','error','-y','-framerate','60','-i',str(seq/'%06d.png')]
    if audio:
        cmd+=['-i',str(audio),'-map','0:v:0','-map','1:a:0','-c:a','aac','-b:a','320k']
    else:
        cmd+=['-an']
    cmd+=['-vf',VF,'-c:v','libx264','-profile:v','high','-preset','fast','-crf','14','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv','-x264-params','colorprim=bt709:transfer=bt709:colormatrix=bt709','-movflags','+faststart','-threads','4',str(out)]
    subprocess.run(cmd,check=True)
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(out),'-f','null','-'],check=True)
    probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(out)]))
    v=probe['streams'][0]
    assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_read_frames']))==(1080,1920,'60/1',n)
    assert v['color_space']==v['color_transfer']==v['color_primaries']=='bt709' and v['color_range']=='tv' and v['profile']=='High'
    assert len(probe['streams'])==(2 if audio else 1)
    assert abs(float(v['duration'])-n/60)<.001
    stat=out.parent/'psnr.log'
    subprocess.run(['ffmpeg','-v','error','-framerate','60','-i',str(seq/'%06d.png'),'-i',str(out),'-filter_complex',f'[0:v]{VF}[r];[1:v][r]psnr=stats_file={stat}','-an','-f','null','-'],check=True)
    vals=[float(l.split('psnr_avg:')[1].split()[0]) for l in stat.read_text().splitlines()]
    assert len(vals)==n and min(vals)>=32
    return {'command':cmd,'probe':probe,'minimumPSNRdB':min(vals),'outputSha256':sha(out)}

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--story',type=Path,required=True)
    p.add_argument('--source-commit',required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--workers',type=int,default=4)
    p.add_argument('--frame',type=int,help='Render a native PNG only')
    p.add_argument('--audio',type=Path,help='Previously verified mixed WAV')
    p.add_argument('--audio-sha256',help='Required identity of verified mixed WAV')
    a=p.parse_args()
    r=Renderer(a.story)
    out=a.out.resolve()
    out.parent.mkdir(parents=True,exist_ok=True)
    if a.frame is not None:
        assert out.suffix.lower()=='.png' and not a.audio
        r.frame(a.frame).save(out)
        return
    assert out.suffix.lower()=='.mp4'
    if a.audio:
        assert a.audio_sha256 and sha(a.audio)==a.audio_sha256
        import wave
        with wave.open(str(a.audio),'rb') as w:
            assert abs(w.getnframes()/w.getframerate()-r.N/60)<=1/60, 'mixed WAV duration'
    seq=out.parent/'lossless';seq.mkdir(exist_ok=False)
    with ProcessPoolExecutor(max_workers=a.workers,initializer=init,initargs=(a.story,)) as pool:
        assert list(pool.map(worker,((f,seq) for f in range(r.N)),chunksize=4))==list(range(r.N))
    q={'sourceCommit':a.source_commit,'storySha256':sha(a.story),'frameCount':r.N,'audioSha256':sha(a.audio) if a.audio else None,
       'sourceHashes':{str(x.relative_to(r.ROOT)):sha(x) for x in sorted((r.ROOT/'scripts/glyphwire_renderer').glob('*.py'))},
       'visualReview':'pending','publicationApproved':False,
       'runtime':{'python':platform.python_version(),'platform':platform.platform(),'pillow':version('Pillow'),'cairosvg':version('CairoSVG'),'numpy':version('numpy'),'fonttools':version('fonttools'),'raqm':features.version('raqm'),'freetype':features.version('freetype2'),'ffmpeg':subprocess.check_output(['ffmpeg','-version'],text=True).splitlines()[0]},
       'assetHashes':{str(x.relative_to(r.ROOT)):sha(x) for x in [r.ROOT/'brand/tokens.json',r.ROOT/'brand/fonts.json',r.ROOT/'brand/logo/glyphwire-mark-transparent.svg',r.ROOT/'config/motion-r11.json',r.ROOT/'scripts/hero_sampling.py',*(r.ROOT/'public'/f['file'] for f in json.loads((r.ROOT/'brand/fonts.json').read_text()))]}}
    for h in r.S['heroes']:
        for rel in r.modules[h['module']].assets:
            q['assetHashes'][rel]=sha(r.ROOT/rel)
    q.update(encode(seq,out,r.N,a.audio))
    out.with_suffix('.qa.json').write_text(json.dumps(q,indent=2)+'\n')
if __name__=='__main__':
    main()
