"""Validate non-news technical templates through the shared renderer and thumbnail path."""
import json
from pathlib import Path
from glyphwire_renderer import Renderer
from glyphwire_renderer.balanced_layout import blocks, headline_box, CONTENT_GAP, HEADER_GAP
from glyphwire_renderer.thumbnail import plan

ROOT=Path(__file__).resolve().parents[1]
IDS={'GW-Template-Tariffs','GW-Template-Belgium-Data-Centre'}


def read(path):
    return json.loads(path.read_text())


def path_inside(root,rel):
    p=Path(rel)
    if p.is_absolute() or '..' in p.parts or p.parts[0]!='stories' or p.suffix!='.json':
        raise ValueError('template source must be a story JSON path')
    result=(root/p).resolve()
    if not result.is_relative_to((root/'stories').resolve()):
        raise ValueError('template path escape')
    return result


def validate(root=ROOT):
    templates=read(root/'content/templates.json')
    registry=read(root/'content/registry.json')
    items=templates['items']
    if templates['schemaVersion']!=1 or len(items)!=2 or {x['id'] for x in items}!=IDS:
        raise ValueError('technical template identity')
    if any(x['id'] in IDS or x['id'].startswith('GW-Template-') for x in registry['items']):
        raise ValueError('technical templates cannot be official news')
    results=[]
    for item in items:
        q=item['currentQualification']
        if q['publicationEligible'] is not False:
            raise ValueError('template cannot be publication eligible')
        if any(v is not None and v is not False for v in item['legacyRecord']['publication'].values()):
            raise ValueError('template contains release metadata')
        s=read(path_inside(root,item['currentStoryPath']))
        if s['id']!=item['id'] or not s['adaptiveText']:
            raise ValueError('template story identity/adaptive layout')
        r=Renderer(s,root=root)
        layout=blocks(r)
        for f in range(r.N):
            head=headline_box(r,f,f+1)
            assert head.top-216>=HEADER_GAP
            active=[x for x in layout if x.start<=f<x.end]
            for x in active:
                assert x.box.top-head.bottom>=CONTENT_GAP
            for a,b in zip(active,active[1:]):
                assert b.box.top-a.box.bottom>=CONTENT_GAP
        config=read(path_inside(root,item['currentThumbnailPath']))
        if config['id']!=item['id']+'-thumbnail-review':
            raise ValueError('thumbnail identity')
        _,hero,regions=plan(config)
        assert regions['hero'].top-regions['headline'].bottom>=CONTENT_GAP
        assert regions['label'].top-regions['hero'].bottom>=CONTENT_GAP
        assert regions['hero'].left+regions['hero'].right==1080
        if item['id']=='GW-Template-Tariffs':
            assert s['category']=='TRADE'
            assert s['beats'][2]['texts'][0]['spans'][0][0]=='IF THE TARIFF IS 35%'
            assert s['heroes'][2]['params']['scope']=='Hypothetical tariff'
            assert s['heroes'][2]['params']['mode']=='technical-example'
            assert s['heroes'][3]['params']['status']=='neutral'
        else:
            assert r.timeline.state(899).hero is r.timeline.state(900).hero
            assert s['heroes'][-1]['params']['precision']=='month'
        results.append({'id':item['id'],'geometryFrames':r.N,'thumbnail':True,
                        'provisionalTiming':True,'publicationEligible':False})
    return results


if __name__=='__main__':
    print(json.dumps(validate(),indent=2))
