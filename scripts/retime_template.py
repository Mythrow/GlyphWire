"""Derive template scene and cue timing from verified final narration words.

Preserve the existing editable graphic content, anchors, and R11 motion lengths.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path


def retime(story_path,timing_path,out):
    raw=story_path.read_bytes();s=json.loads(raw);t=json.loads(timing_path.read_text())
    assert hashlib.sha256(raw).hexdigest()==t['story_sha256'] and s['id']==t['story_key'] and t['fps']==60
    old=[b['start'] for b in s['beats']]+[s['durationFrames']]
    new=t['scene_start_frames']+[t['duration_frames']]
    assert len(old)==len(new)==5 and not s['transitions']
    boundary=dict(zip(old,new));s['durationFrames']=new[-1]
    def lead(i,token):
        sid=f'scene-{i+1:02d}'
        w=next(w for w in t['global_words'] if w['scene_id']==sid and w['word']==token)
        return max(new[i],math.floor(w['start']*60)-12)
    belgium=s['id']=='GW-Template-Belgium-Data-Centre'
    assert belgium or s['id']=='GW-Template-Tariffs'
    # 200ms visual lead allows text to begin arriving before the spoken phrase.
    targets=[['near'],['water'],['“We','“We'],['January']] if belgium else [['cost'],['monitor'],["that's"],['higher']]
    for i,b in enumerate(s['beats']):
        b['start']=new[i];j=0
        for c in b['texts']:
            c['end']=new[i+1]
            if c['role']=='topic':c['start']=new[i]
            else:
                c['start']=lead(i,targets[i][j])+(10 if c['role']=='quoteAttribution' else 0);j+=1
            assert c['start']<c['end']
    for h in s['heroes']:
        enter=h['enterEnd']-h['start'];exit=h['end']-h['exitStart']
        h['start']=boundary[h['start']];h['end']=boundary[h['end']]
        h['enterEnd']=h['start']+enter;h['exitStart']=h['end']-exit
        assert h['enterEnd']<=h['exitStart']
        if h['module']=='belgium-map':
            h['params']['cameraFrames']=min(h['params']['cameraFrames'],h['exitStart']-h['start'])
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(s,indent=2,ensure_ascii=False)+'\n')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('story','timing','out'):p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args();retime(a.story,a.timing,a.out)
