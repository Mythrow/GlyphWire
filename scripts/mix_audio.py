"""Mix the approved source bed and hash-bound narration speech intervals."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
def probe(path):
    return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",str(path)],text=True).strip())

def sha256(path):
    with open(path,"rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def load_intervals(path, voice, duration):
    data=json.loads(path.read_text())
    if data.get("audio_sha256") != sha256(voice):
        raise ValueError("speech intervals do not match narration SHA-256")
    rows=data.get("intervals")
    if not isinstance(rows,list) or not rows:
        raise ValueError("explicit speech intervals required")
    merged=[]
    previous=0.0
    for row in rows:
        a,b=float(row["start"]),float(row["end"])
        if not (math.isfinite(a) and math.isfinite(b) and 0<=previous<=a<b<=duration+0.001):
            raise ValueError("unordered or out-of-range speech intervals")
        previous=b
        # Merge brief word gaps to prevent audible gain pumping.
        if merged and a-merged[-1][1] <= 0.23:
            merged[-1]=(merged[-1][0],b)
        else:
            merged.append((a,b))
    return merged

def envelope(intervals, music, duck, attack=0.08, release=0.15):
    if not (math.isfinite(music) and math.isfinite(duck) and 0<duck<=music<=1 and attack>0 and release>0):
        raise ValueError("invalid music gain or ramp")
    terms=[]
    for a,b in intervals:
        # Attack starts before speech, release follows it. Clamp at zero.
        terms.append(f"max(0,min(1,min((t-{a-attack:.9f})/{attack:.9f},({b+release:.9f}-t)/{release:.9f})))")
    # Adjacent ramp overlap must not exceed the approved duck depth.
    strength="min(1,"+"+".join(terms)+")" if terms else "0"
    return f"{music:.12f}-({music-duck:.12f})*{strength}"

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--voice",type=Path,required=True)
    p.add_argument("--speech-intervals",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--duration",type=float,required=True)
    p.add_argument("--loop-end",type=float,required=True,help="verified end of last full bar")
    p.add_argument("--voice-gain",type=float)
    p.add_argument("--music-gain",type=float)
    args=p.parse_args()
    cfg=json.loads((ROOT/"config/audio.json").read_text())["music"]
    bed=ROOT/cfg["path"]
    voice_gain=cfg["voiceGain"] if args.voice_gain is None else args.voice_gain
    music_gain=cfg["musicGain"] if args.music_gain is None else args.music_gain
    duck_gain=music_gain*10**(-cfg["duckDepthDb"]/20)
    bar=60/cfg["bpm"]*cfg["beatsPerBar"]
    if not all(map(math.isfinite,[args.duration,args.loop_end,voice_gain,music_gain])):p.error("finite values required")
    if not 15<=args.duration<=60 or not bar<args.loop_end<=probe(bed):p.error("invalid duration or loop endpoint")
    if not 0<voice_gain<=4 or not 0<music_gain<=1:p.error("invalid gain")
    vd=probe(args.voice)
    if vd>args.duration+0.01:p.error("narration exceeds video duration")
    if args.out.suffix.lower()!=".wav" or args.out.resolve()==args.voice.resolve():p.error("choose distinct WAV output")
    try: intervals=load_intervals(args.speech_intervals,args.voice,vd)
    except (ValueError,KeyError,TypeError) as e:p.error(str(e))
    gain=envelope(intervals,music_gain,duck_gain)
    args.out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as directory:
        loop=Path(directory)/"bar.wav"
        subprocess.run(["ffmpeg","-v","error","-y","-i",str(bed),"-af",f"atrim=start={args.loop_end-bar}:end={args.loop_end},asetpts=PTS-STARTPTS","-ar","48000","-ac","2","-c:a","pcm_f32le",str(loop)],check=True)
        filt=(f"[0:a]atrim=end={args.loop_end},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo[intro];"
              f"[1:a]atrim=duration={args.duration},asetpts=PTS-STARTPTS[loop];"
              f"[intro][loop]concat=n=2:v=0:a=1,atrim=duration={args.duration},asetpts=PTS-STARTPTS,volume='{gain}':eval=frame[bed];"
              f"[2:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={voice_gain},apad[voice];"
              f"[bed][voice]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95:level=false:latency=true[out]")
        subprocess.run(["ffmpeg","-v","error","-y","-i",str(bed),"-stream_loop","-1","-i",str(loop),"-i",str(args.voice),"-filter_complex",filt,"-map","[out]","-t",str(args.duration),"-ar","48000","-c:a","pcm_s16le",str(args.out)],check=True)
    report={"voice_sha256":sha256(args.voice),"bed_sha256":sha256(bed),"speech_intervals_sha256":sha256(args.speech_intervals),"output_sha256":sha256(args.out),"duration_seconds":probe(args.out),"voice_gain":voice_gain,"music_gain":music_gain,"ducked_music_gain":duck_gain,"duck_depth_db":cfg["duckDepthDb"],"attack_seconds":0.08,"release_seconds":0.15,"loop_end_seconds":args.loop_end,"speech_intervals":intervals,"qa":"candidate; verify rights, audible loop, clipping and loudness"}
    args.out.with_suffix(".qa.json").write_text(json.dumps(report,indent=2)+"\n")
    print("Candidate mix created. Verify listening QA and rights before release.")
if __name__=="__main__":
    main()
