"""Resolve vertical spacing once per story, not independently per frame.

Use measured animated ink envelopes, preserve authored timing and graphic sizes,
and keep a persistent hero at the same position across editorial beats.
"""
from dataclasses import dataclass
from .layout_guard import (Box, Reserved, union, text_envelope, preflight_layout,
                           HEADLINE_ORIGIN, CONTENT_GAP, HEADER_GAP, HERO_BOTTOM)
from .primitives import ease


def headline_box(r, start, end):
    local = union([text_envelope(*r.layout('openingHeadline', tuple(tuple(s) for s in line), r.headline_size),
                                 90+108*i, exits=False) for i,line in enumerate(r.S['headline'])])
    def at(frame):
        scale=1-.44*ease((frame-r.S['shrinkAt'])/r.M['shrinkDuration'])
        w,h=round(1080*scale),round(260*scale)
        # Resize uses rounded output dimensions, not the nominal scalar.
        from math import floor,ceil
        x=(1080-w)//2
        return Box(x+floor(local.left*w/1080)-4,r.headline_y+floor(local.top*h/260)-4,
                   x+ceil(local.right*w/1080)+4,r.headline_y+ceil(local.bottom*h/260)+4)
    return union([at(start),at(end-1)])


@dataclass
class Block:
    name: str
    start: int
    end: int
    box: Box
    cues: list
    hero: dict | None = None

    def simultaneous(self, other):
        return max(self.start,other.start)<min(self.end,other.end)


def blocks(r):
    out=[]
    for i,beat in enumerate(r.S['beats']):
        for j,c in enumerate(beat['texts']):
            box=text_envelope(*r.layout(c['role'],tuple(tuple(s) for s in c['spans']),c.get('fontSize')),c['baseline'])
            if c.get('glyphOffset',0)>0:
                prev=out[-1]
                if not prev.cues or (prev.start,prev.end,prev.cues[-1]['role'])!=(c['start'],c['end'],c['role']):
                    raise ValueError('invalid wrapped text group')
                prev.box=union([prev.box,box]);prev.cues.append(c)
            else:
                out.append(Block(f'beat {i+1} text {j+1}',c['start'],c['end'],box,[c]))
    for h in r.S['heroes']:
        w,height=r.modules[h['module']].size
        x,y=h['anchor']
        out.append(Block('hero '+h['id'],h['start'],h['end'],Box(x,y,x+w,y+height),[],h))
    return sorted(out,key=lambda b:(b.box.top,b.box.bottom,b.start,b.name))


def arrange(r):
    # Authored independent collisions are errors, not an invitation to silently
    # reorder a scene. Wrapped lines remain a single block for spacing.
    preflight_layout(r,include_headline=False)
    planned=[]
    for b in blocks(r):
        head=headline_box(r,b.start,b.end)
        if head.top < 216+HEADER_GAP:
            raise ValueError('headline/header clearance')
        needed=max([head.bottom+CONTENT_GAP]+[p.box.bottom+CONTENT_GAP for p in planned if b.simultaneous(p)])
        dy=max(0,needed-b.box.top)
        dx=0 if b.hero is None else (1080-(b.box.right-b.box.left))//2-b.box.left
        box=Box(b.box.left+dx,b.box.top+dy,b.box.right+dx,b.box.bottom+dy)
        if box.bottom>(HERO_BOTTOM if b.hero is not None else 1720):
            raise ValueError(f'{b.name}: cannot fit balanced layout; revise composition')
        if b.hero is not None:
            b.hero['anchor']=[box.left,box.top]
        else:
            for cue in b.cues:
                cue['baseline']+=dy
        b.box=box;planned.append(b)
    # Verify final geometry and all overlapping time intervals. No framewise
    # repositioning, no font or module scaling, and no timeline modification.
    regions=preflight_layout(r,include_headline=False)
    boundaries=sorted({0,r.N,r.S['shrinkAt'],min(r.N,r.S['shrinkAt']+r.M['shrinkDuration']),
                       *(v for b in planned for v in (b.start,b.end))})
    for start,end in zip(boundaries,boundaries[1:]):
        head=headline_box(r,start,end)
        if head.top<216+HEADER_GAP:
            raise ValueError('headline/header clearance')
        regions+=(Reserved('headline',start,end,head),)
        for b in planned:
            if b.start<end and start<b.end and b.box.top-head.bottom<CONTENT_GAP:
                raise ValueError(f'{b.name}: headline clearance')
    for i,a in enumerate(planned):
        for b in planned[i+1:]:
            if a.simultaneous(b) and b.box.top-a.box.bottom<CONTENT_GAP:
                raise ValueError(f'{a.name}/{b.name}: content clearance')
    return regions
