"""Offline, non-news technical proof; run from any cwd. No prior export inputs."""
import argparse, hashlib, io, json, math, pathlib, subprocess, xml.etree.ElementTree as ET
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, features
import cairosvg, numpy as np
from fontTools.ttLib import TTFont
ROOT = pathlib.Path(__file__).resolve().parents[1]
T = json.loads((ROOT/'brand/tokens.json').read_text()); C = T['palette']; R = T['typography']['roles']
S = json.loads((ROOT/'stories/python-technical-demo.json').read_text()); W,H,FPS = (T['frame'][k] for k in ('width','height','fps')); N=S['durationFrames']; M=S['motion']
assert (W,H,FPS)==(1080,1920,60)
def sha(b): return hashlib.sha256(b).hexdigest()
def blob(b): return hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
fonts={}
for a in json.loads((ROOT/'brand/fonts.json').read_text()):
    b=(ROOT/'public'/a['file']).read_bytes(); assert blob(b)==a['gitBlob']; tt=TTFont(io.BytesIO(b)); assert tt['OS/2'].usWeightClass==a['weight'] and bool(tt['head'].macStyle&2)==(a['style']=='italic')
    fonts[(a['family'],a['weight'],a['style'])]=(b,tt.getBestCmap())
@lru_cache(None)
def font(role):
    r=R[role]; b,cmap=fonts[(r['family'],r['weight'],r['style'])]; return ImageFont.truetype(io.BytesIO(b),r['size'],layout_engine=ImageFont.Layout.RAQM),cmap
@lru_cache(None)
def ease(v):
    x=max(0,min(1,v)); lo=0.;hi=1.
    for _ in range(22):
        t=(lo+hi)/2;u=1-t
        if 3*u*u*t*.2+3*u*t*t*.2+t*t*t<x:lo=t
        else:hi=t
    return x if x in (0,1) else 3*u*u*t*.8+3*u*t*t+t*t*t

def ink(theme):return C['text'] if theme=='dark' else C['background']
def col(key,theme):return ink(theme) if key=='normal' else C[key]
FEAT=['-liga','-clig','-calt']
@lru_cache(None)
def layout(role,spans):
    f,cmap=font(role); txt=''.join(s[0] for s in spans); width=f.getlength(txt,features=FEAT); glyphs=[]; prefix=''
    for text,accent in spans:
        for ch in text:
            assert ord(ch) in cmap,(role,ch)
            x=f.getlength(prefix+ch,features=FEAT)-f.getlength(ch,features=FEAT);prefix+=ch
            l,t,r,b=f.getbbox(ch,anchor='ls',features=FEAT)
            mask=Image.new('L',(max(1,r-l),max(1,b-t)));ImageDraw.Draw(mask).text((-l,-t),ch,font=f,fill=255,anchor='ls',features=FEAT)
            glyphs.append((x,l,t,mask,accent))
    return width,glyphs

def text(layer,role,spans,f,start,base,theme,end=None,left=False,idx=0):
    width,gs=layout(role,tuple(tuple(s) for s in spans)); origin=96 if left else W/2-width/2
    for j,(x,l,t,mask,accent) in enumerate(gs):
        i=idx+j; stagger=M['glyphStagger']; duration=M['glyphDuration']; a=ease((f-start-i*stagger)/duration); z=1 if end is None else 1-ease((f-(end-duration-i*stagger))/duration); opacity=a*z
        if opacity<=0 or not mask.getbbox():continue
        pos=(round(origin+x+l),round(base+t+18*(1-a)-18*(1-z))); box=(pos[0],pos[1],pos[0]+mask.width,pos[1]+mask.height)
        assert 95<=box[0] and box[2]<=985 and 0<=box[1] and box[3]<=1720,(f,role,box)
        m=mask if opacity==1 else mask.point(lambda q:round(q*opacity))
        if layer.mode=='RGBA':
            glyph=Image.new('RGBA',m.size,col(accent,theme));glyph.putalpha(m);layer.alpha_composite(glyph,pos)
        else:layer.paste(col(accent,theme),pos,m)
    return len(gs)

def svg(body,w,h):return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg>'.encode()))).convert('RGBA')
LOGO=(ROOT/'brand/logo/glyphwire-mark-transparent.svg').read_bytes(); assert blob(LOGO)=='c14e8c210f832051a852ec24f565d67735c662b1'
@lru_cache(None)
def logo(f):
    p=ease((f+1)/M['logoDuration']); el=ET.fromstring(LOGO); paths=list(el.find('{*}g')); paths[0].set('stroke-dasharray','169 169');paths[0].set('stroke-dashoffset',str(169*(1-p)))
    if p==1:paths[0].attrib.pop('stroke-dasharray');paths[0].attrib.pop('stroke-dashoffset')
    for v in paths[1:]+[el.find('{*}circle')]:v.set('opacity',str(float(v.get('opacity','1'))*p))
    return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=ET.tostring(el),output_width=120,output_height=120))).convert('RGBA')

@lru_cache(maxsize=4)
def hero(frame,theme,kind):
    n=ink(theme); bg=C['background'] if theme=='dark' else C['text']; lime=C['primary']; cyan=C['secondary']; coral=C['alert']; muted=C['muted']; elapsed=frame
    a=ease((elapsed+1)/M['heroDuration']);out=1
    if kind=='circuit':
        b=f'<defs><radialGradient id="g"><stop stop-color="{cyan}" stop-opacity=".34"/><stop offset="1" stop-color="{cyan}" stop-opacity="0"/></radialGradient></defs><g opacity="{a*out}"><circle cx="390" cy="340" r="305" fill="url(#g)"/><circle cx="390" cy="340" r="222" fill="none" stroke="{muted}" stroke-opacity=".40" stroke-width="2"/><circle cx="390" cy="340" r="175" fill="none" stroke="{cyan}" stroke-opacity=".45" stroke-width="3"/>'
        for i,(x,y) in enumerate([(112,133),(668,133),(112,547),(668,547)]):
            p=ease((elapsed-i*10+1)/48);color=[lime,cyan,cyan,coral][i]; mid=265 if x<390 else 515
            b+=f'<path d="M390 340 L{mid} 340 L{mid} {y} L{x} {y}" fill="none" stroke="{color}" stroke-width="6" stroke-linejoin="round" stroke-linecap="round" stroke-dasharray="620 620" stroke-dashoffset="{620*(1-p)}"/><g opacity="{p}"><circle cx="{x}" cy="{y}" r="43" fill="{bg}" stroke="{color}" stroke-width="5"/><circle cx="{x}" cy="{y}" r="12" fill="{color}"/></g>'
        b+=f'<path d="M390 231 L484 285 L484 395 L390 449 L296 395 L296 285 Z" fill="{bg}" stroke="{lime}" stroke-width="6" stroke-linejoin="round"/><path d="M342 340 L376 374 L440 302" fill="none" stroke="{lime}" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/></g>'
    else:
        b=f'<g opacity="{a}"><rect x="70" y="54" width="640" height="568" rx="27" fill="{bg}" stroke="{n}" stroke-width="5"/><path d="M97 54H683Q710 54 710 81V159H70V81Q70 54 97 54Z" fill="{cyan}"/><rect x="190" y="30" width="24" height="70" rx="12" fill="{n}"/><rect x="566" y="30" width="24" height="70" rx="12" fill="{n}"/>'
        for i in range(35):
            p=ease((elapsed-i*3)/24);b+=f'<rect x="{105+i%7*83}" y="{194+i//7*79}" width="63" height="54" rx="7" fill="{muted}" opacity="{p*.7}"/>'
        b+='</g>'
    return svg(b,780,680)

def chrome(f,theme):
    bg=C['background'] if theme=='dark' else C['text']; im=Image.new('RGB',(W,H),bg)
    mark=logo(min(f,M['logoDuration']));im.paste(mark,(864,96),mark)
    _,g=layout('header',((S['category'],'normal'),)); top=min(v[2] for v in g);bottom=max(v[2]+v[3].height for v in g);text(im,'header',[(S['category'],'normal')],f,0,156-(top+bottom)/2,theme,left=True)
    lay=Image.new('RGBA',(W,230)); j=0
    for li,line in enumerate(S['headline']):j+=text(lay,'openingHeadline',line,f,0,80+li*98,theme,idx=j)
    scale=1-.5*ease((f-S['shrinkAt'])/M['shrinkDuration']); size=(round(W*scale),round(230*scale));lay=lay.resize(size,Image.Resampling.LANCZOS);im.paste(lay,((W-size[0])//2,240),lay)
    return im

@lru_cache(maxsize=2)
def settled_chrome(theme):return chrome(S['shrinkAt']+M['shrinkDuration'],theme)

def frame(f):
    beat=max((b for b in S['beats'] if b['start']<=f),key=lambda b:b['start']); i=S['beats'].index(beat); end=S['beats'][i+1]['start'] if i+1<len(S['beats']) else None; theme=beat['theme']
    ts=M['themeStart']; te=S['beats'][2]['start']; es=M['heroExitStart']; settled=S['shrinkAt']+M['shrinkDuration']
    if ts<=f<te:
        # Directional, feathered theme transition. Text keeps its contrast on each side; no duplicate hero.
        p=ease((f-ts)/(te-ts-1)); edge=-12+(W+24)*p
        mask=Image.fromarray(np.clip((edge-np.arange(W)+12)/24*255,0,255).astype('uint8')[None,:]).resize((W,H))
        im=Image.composite(settled_chrome('light'),settled_chrome('dark'),mask)
    else:
        im=(settled_chrome(theme).copy() if f>=settled else chrome(f,theme))
        if beat['hero']=='circuit':
            hf=min(f,90) if f<es else round(90*(ts-f)/(ts-es))-1
        else:hf=min(f-te,130)
        h=hero(hf,theme,beat['hero']);im.paste(h,(150,650),h)
        st=M['firstTopicStart'] if i==0 else beat['start']; text_end=ts if i==1 else end
        text(im,'topic',[(beat['topic'],'secondary' if i==0 else 'normal')],f,st,525,theme,text_end)
        if 'quote' in beat:
            text(im,'directQuote',[(beat['quote'],'normal')],f,beat['start']+18,1460,theme,text_end);text(im,'quoteAttribution',[(beat['attribution'],'normal')],f,beat['start']+36,1575,theme,text_end)
        else:text(im,'bottomText',[(beat['bottom'],'normal')],f,beat['start']+30,1460,theme,text_end)
    d=ImageDraw.Draw(im);d.rounded_rectangle((96,1816,983,1823),radius=4,fill=C['muted']);w=round(888*f/(N-1));
    if w:d.rounded_rectangle((96,1816,95+w,1823),radius=min(4,w//2),fill=C['primary'])
    return im

def run():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=pathlib.Path,required=True);ap.add_argument('--source-commit',required=True);a=ap.parse_args();out=a.out.resolve();out.parent.mkdir(parents=True,exist_ok=True);seq=out.parent/'lossless';seq.mkdir(exist_ok=False)
    for f in range(N):frame(f).save(seq/f'{f:06}.png',compress_level=1)
    vf='scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709'; cmd=['ffmpeg','-v','error','-y','-framerate','60','-i',str(seq/'%06d.png'),'-vf',vf,'-an','-c:v','libx264','-profile:v','high','-preset','fast','-crf','14','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv','-x264-params','colorprim=bt709:transfer=bt709:colormatrix=bt709','-movflags','+faststart','-threads','4',str(out)];subprocess.run(cmd,check=True)
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(out),'-f','null','-'],check=True)
    probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(out)]));v=probe['streams'][0];assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_read_frames']))==(W,H,'60/1',N) and v['color_space']==v['color_transfer']==v['color_primaries']=='bt709' and v['color_range']=='tv' and v['profile']=='High' and len(probe['streams'])==1
    stat=out.parent/'psnr.log';subprocess.run(['ffmpeg','-v','error','-framerate','60','-i',str(seq/'%06d.png'),'-i',str(out),'-filter_complex',f'[0:v]{vf}[r];[1:v][r]psnr=stats_file={stat}','-an','-f','null','-'],check=True);values=[float(s.split('psnr_avg:')[1].split()[0]) for s in stat.read_text().splitlines()];assert len(values)==N and min(values)>=32
    q={'sourceCommit':a.source_commit,'sourceSha256':sha(pathlib.Path(__file__).read_bytes()),'storySha256':sha((ROOT/'stories/python-technical-demo.json').read_bytes()),'fontBlobVerified':len(fonts),'frameCount':N,'minimumPSNRdB':min(values),'outputSha256':sha(out.read_bytes()),'command':cmd,'probe':probe,'visualReview':'pending'};out.with_suffix('.qa.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items() if k not in ('probe','command')},indent=2))
if __name__=='__main__':run()
