"""Validate owner-approved template handoff and prepare a private, no-loop mix.

No synthesis, re-alignment, time stretching, source video, or publication.
Run with the pinned canonical script/story and original approved bed.
"""
import argparse
import hashlib
import io
import json
import math
from pathlib import Path
import subprocess
import wave
import zipfile
from array import array
from mix_audio import envelope, load_intervals, probe, sha256

ROOT=Path(__file__).resolve().parents[1]
RATE=24000
FPS=60


def digest(b):
    return hashlib.sha256(b).hexdigest()


def save(p,d):
    p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')


def prepare(archive,canonical,story_path,out):
    out.mkdir(parents=True,exist_ok=False)
    script_bytes=canonical.read_bytes()
    script=json.loads(script_bytes)
    story=json.loads(story_path.read_text())
    assert script['story_key']==story['id'] and script['fps']==FPS
    ids=[s['scene_id'] for s in script['scenes']]
    assert ids==[f'scene-{i:02d}' for i in range(1,5)]
    cfg=json.loads((ROOT/'config/audio.json').read_text())
    with zipfile.ZipFile(archive) as z:
        names=z.namelist()
        assert len(names)==len(set(names)) and z.testzip() is None
        required={'QA-notes.txt','alignment-qa.log','script.json','durations.json','generation.json','transcript-qa.jsonl'}|{f'{d}/{i}.{ext}' for i in ids for d,ext in [('audio','wav'),('alignment','json')]}
        assert set(names)==required|{'checksums.sha256'}
        rows=[line.split('  ',1) for line in z.read('checksums.sha256').decode().splitlines()]
        assert len(rows)==len(required) and {n for _,n in rows}==required
        assert all(digest(z.read(n))==h for h,n in rows)
        assert z.read('script.json')==script_bytes
        gen=json.loads(z.read('generation.json'));dur=json.loads(z.read('durations.json'))
        qa=[json.loads(x) for x in z.read('transcript-qa.jsonl').decode().splitlines()]
        settings=gen['settings']
        assert 'Kokoro-82M' in settings['engine'] and settings['voice']==cfg['voice']['voice'] and settings['language']=='American English (a)' and settings['speed']==cfg['voice']['speed']
        assert gen['script_sha256']==digest(script_bytes) and dur['sample_rate_hz']==RATE and dur['added_gap_seconds']==0
        assert [[x['scene_id'] for x in seq] for seq in [gen['scenes'],dur['scenes'],qa]]==[ids]*3
        data=[]; report=[]; words=[]; offset=0
        for s,g,d,q in zip(script['scenes'],gen['scenes'],dur['scenes'],qa):
            i=s['scene_id'];b=z.read(f'audio/{i}.wav');h=digest(b)
            with wave.open(io.BytesIO(b),'rb') as w:
                assert (w.getnchannels(),w.getsampwidth(),w.getframerate(),w.getcomptype())==(1,2,RATE,'NONE')
                n=w.getnframes();pcm=w.readframes(n)
                assert len(pcm)==n*2
            vals=array('h');vals.frombytes(pcm);peak=max(abs(x) for x in vals)
            assert 0<peak<32767
            sec=n/RATE
            assert n==d['sample_count']==g['sample_count'] and abs(sec-d['duration_seconds'])<1e-9 and abs(sec-g['duration_seconds'])<1e-9
            a=json.loads(z.read(f'alignment/{i}.json'))
            assert a['source']=='final-audio-acoustic-alignment' and a['scene_id']==i and a['transcript']==s['text'] and a['audio_sha256']==h==g['audio_sha256']==q['audio_sha256'] and q['canonical_transcript']==s['text'] and abs(a['duration_seconds']-sec)<1e-9
            assert [v['word'] for v in a['words']]==s['text'].split()
            # An owner-approved proper-name ASR spelling review is not an ASR pass.
            assert q['status']=='pass' and q['differences']==[] or (script['story_key']=='GW-Template-Belgium-Data-Centre' and i=='scene-01' and q['status']=='review' and q['differences']==[{'type':'replace','expected':['charleroi'],'recognized':['charler','wah']}])
            previous=0
            for v in a['words']:
                l,r=v['start'],v['end'];assert math.isfinite(l) and math.isfinite(r) and 0<=previous<=l<r<=sec
                previous=r;words.append({'scene_id':i,'word':v['word'],'start':round(offset/RATE+l,9),'end':round(offset/RATE+r,9)})
            report.append({'scene_id':i,'sha256':h,'samples':n,'duration_seconds':sec,'start_sample':offset,'first_word_seconds':a['words'][0]['start'],'last_word_end_seconds':a['words'][-1]['end'],'words':len(a['words']),'peak_dbfs':20*math.log10(peak/32768),'asr_status':q['status']})
            data.append(pcm);offset+=n
        assert abs(offset/RATE-dur['total_duration_seconds'])<1e-9
    frames=math.ceil(offset/(RATE//FPS));padding=frames*(RATE//FPS)-offset
    voice=out/'voice.wav'
    with wave.open(str(voice),'wb') as w:
        w.setparams((1,2,RATE,0,'NONE','not compressed'));w.writeframes(b''.join(data)+b'\0\0'*padding)
    speech=out/'speech.json';save(speech,{'audio_sha256':sha256(voice),'intervals':[{'start':x['start'],'end':x['end']} for x in words]})
    duration=frames/FPS
    # Keep canonical animation lengths. Proposed new beat starts correspond
    # to the approved clip starts rounded to the nearest native frame.
    starts=[round(x['start_sample']/(RATE//FPS)) for x in report]+[frames]
    assert all(b-a>=60 for a,b in zip(starts,starts[1:]))
    timing={'story_key':story['id'],'story_sha256':sha256(story_path),'fps':FPS,'duration_frames':frames,'duration_seconds':duration,'scene_start_frames':starts[:-1],'scene_end_frames':starts[1:],'narration_samples':offset,'final_padding_samples':padding,'global_words':words,'scene_audio':report,'status':'audio-verified; visual cues require source preflight and review'}
    save(out/'timing.json',timing)
    # Source bed is longer than both previews. Never guess a loop endpoint.
    m=cfg['music'];bed=ROOT/m['path'];bed_duration=probe(bed)
    assert sha256(bed)=='05c565218da099469b173b772a5f2823f39fafd2f3517faaa6b80284d06fe28c' and bed_duration>=duration
    intervals=load_intervals(speech,voice,duration)
    gain=envelope(intervals,m['musicGain'],m['duckedMusicGain'])
    fade=min(.4,duration)
    filt=(f"[0:a]atrim=duration={duration:.9f},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,volume='{gain}':eval=frame,afade=t=out:st={duration-fade:.9f}:d={fade}[bed];"
          f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={m['voiceGain']},apad[voice];"
          "[bed][voice]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95:level=false:latency=true[out]")
    mix=out/'mix.wav'
    command=['ffmpeg','-v','error','-y','-i',str(bed),'-i',str(voice),'-filter_complex',filt,'-map','[out]','-t',f'{duration:.9f}','-ar','48000','-c:a','pcm_s16le',str(mix)]
    subprocess.run(command,check=True)
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(mix),'-f','null','-'],check=True)
    with wave.open(str(mix),'rb') as w:
        assert (w.getnchannels(),w.getsampwidth(),w.getframerate())==(2,2,48000)
        mix_n=w.getnframes();pcm=w.readframes(mix_n)
    vals=array('h');vals.frombytes(pcm);peak=max(abs(x) for x in vals)
    assert abs(mix_n/48000-duration)<=1/FPS and 0<peak<32767
    result={'story_key':story['id'],'archive_sha256':sha256(archive),'script_sha256':digest(script_bytes),'voice_settings':settings,'all_payload_checksums_verified':True,'scenes':report,'word_count':len(words),'narration_seconds':offset/RATE,'voice_sha256':sha256(voice),'speech_sha256':sha256(speech),'timing_sha256':sha256(out/'timing.json'),'bed_sha256':sha256(bed),'bed_duration_seconds':bed_duration,'loop_used':False,'music_rights_status':m['rightsStatus'],'voice_gain_db':m['voiceGainDb'],'music_gain_db':m['musicGainDb'],'ducked_music_gain_db':m['duckedMusicGainDb'],'music_end_fade_seconds':fade,'mix_sha256':sha256(mix),'mix_duration_seconds':mix_n/48000,'mix_peak_dbfs':20*math.log10(peak/32768),'mix_samples_per_channel':mix_n,'command':command,'status':'private candidate; owner mix listening review pending; no publication'}
    save(out/'qa.json',result)
    print(json.dumps({k:v for k,v in result.items() if k not in ('command','voice_settings','scenes')},indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('archive','canonical','story','out'):
        p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args();prepare(a.archive,a.canonical,a.story,a.out)
