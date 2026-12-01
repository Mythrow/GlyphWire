"""Fail-closed story schema and independent frame-index timeline."""
from bisect import bisect_right
from dataclasses import dataclass
import json

def require(condition, message):
    if not condition:
        raise ValueError(message)

def integer(x):
    return type(x) is int

def spans_ok(spans, palette):
    return isinstance(spans, list) and bool(spans) and all(
        isinstance(x, list) and len(x)==2 and isinstance(x[0], str) and x[0]
        and x[1] in ('normal', *palette) for x in spans)

@dataclass(frozen=True)
class FrameState:
    beat: dict
    hero: dict | None
    transition: dict | None

class Timeline:
    def __init__(self, story, palette, roles, backgrounds, modules, motion):
        self.story = story
        n=story['durationFrames']
        require(story['schemaVersion']==1 and integer(n) and n>1, 'schemaVersion/durationFrames')
        require(isinstance(story['id'], str) and bool(story['id']), 'story id')
        require(isinstance(story['category'], str) and bool(story['category']), 'category')
        require(1<=len(story['headline'])<=2 and all(spans_ok(x,palette) for x in story['headline']), 'headline')
        require(integer(story['shrinkAt']) and 0<=story['shrinkAt']<n, 'shrinkAt')
        self.beats=story['beats']
        self.starts=[b['start'] for b in self.beats]
        require(bool(self.starts) and self.starts[0]==0 and all(integer(x) and 0<=x<n for x in self.starts) and self.starts==sorted(set(self.starts)), 'beat starts')
        for i,b in enumerate(self.beats):
            require(b['theme'] in ('dark','light') and b['background'] in backgrounds, 'theme/background')
            end=self.starts[i+1] if i+1<len(self.starts) else n
            for c in b['texts']:
                require(c['role'] in roles and integer(roles[c['role']]['size']) and spans_ok(c['spans'],palette), 'text role/spans')
                require(all(integer(c[k]) for k in ('start','end','baseline')) and b['start']<=c['start']<c['end']<=end and 0<c['baseline']<1720, 'text timing/baseline')
        self.heroes=story['heroes']
        require(len({h['id'] for h in self.heroes})==len(self.heroes), 'duplicate hero id')
        last=0
        for h in self.heroes:
            require(h['module'] in modules, 'unknown hero module')
            require(all(integer(h[k]) for k in ('start','enterEnd','exitStart','end','exitOffset')), 'hero timing types')
            require(last<=h['start']<h['enterEnd']<=h['exitStart']<h['end']<=n, 'overlapping or invalid hero intervals')
            require(h['end']-h['exitStart']==motion['heroOutDuration'] and h['exitOffset'] in (0,1), 'hero exit timing')
            a=h['anchor']
            require(len(a)==2 and all(integer(x) for x in a) and 96<=a[0]<=204 and 480<=a[1]<=720, 'hero anchor')
            last=h['end']
        self.transitions=story['transitions']
        last=0
        for t in self.transitions:
            require(all(integer(t[k]) for k in ('start','end','fromBeat','toBeat')), 'transition types')
            i,j=t['fromBeat'],t['toBeat']
            require(0<=i<j<len(self.beats) and j==i+1, 'transition beats')
            require(last<=t['start']<t['end']==self.starts[j] and self.starts[i]<=t['start'], 'transition interval')
            require(t['start']>=story['shrinkAt']+motion['shrinkDuration'], 'transition after headline settles')
            require(not any(h['start']<t['end'] and h['end']>t['start'] for h in self.heroes), 'hero overlap during chrome wipe')
            require(all(c['end']<=t['start'] for c in self.beats[i]['texts']), 'outgoing text overlaps wipe')
            last=t['end']
        self.n=n

    def state(self, frame):
        require(integer(frame) and 0<=frame<self.n, 'frame outside timeline')
        return FrameState(self.beats[bisect_right(self.starts,frame)-1],
            next((h for h in self.heroes if h['start']<=frame<h['end']),None),
            next((t for t in self.transitions if t['start']<=frame<t['end']),None))

    @staticmethod
    def hero_state(h, frame):
        if frame<h['enterEnd']:
            return frame-h['start'], 'enter'
        if frame>=h['exitStart']:
            return frame-h['exitStart']+h['exitOffset'], 'exit'
        return frame-h['enterEnd'], 'steady'
