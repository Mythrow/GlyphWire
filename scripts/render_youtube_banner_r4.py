import argparse, hashlib, io, json
from pathlib import Path
import PIL, cairosvg
from PIL import Image, ImageDraw, ImageFont, features
from fontTools.ttLib import TTFont

ROOT=Path(__file__).resolve().parents[1]
W,H=2560,1440
SAFE=(510,509,2050,931)


def blob(b):
    return hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()


def font(family,size,weight=None,style='normal'):
    fonts=json.loads((ROOT/'brand/fonts.json').read_text())
    if weight is None:
        weight=600 if family=='Space Grotesk' else 500
    a=next(x for x in fonts if x['family']==family and x['style']==style and x['weight']==weight)
    b=(ROOT/'public'/a['file']).read_bytes()
    assert blob(b)==a['gitBlob']
    with TTFont(io.BytesIO(b)) as t:
        assert t['OS/2'].usWeightClass==a['weight']
        assert bool(t['head'].macStyle & 2) == (style=='italic')
        assert all(ord(c) in t.getBestCmap() for c in 'GlyphWireThe World in Motion')
    return ImageFont.truetype(io.BytesIO(b),size,layout_engine=ImageFont.Layout.RAQM)


def build_background(c):
    svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
    <rect width="{W}" height="{H}" fill="{c['background']}"/>
    <path d="M0 0H1050L705 200 380 310 0 420Z" fill="{c['panel']}"/>
    <path d="M2560 1440H1510L1855 1240 2180 1130 2560 1020Z" fill="{c['panel']}"/>
    <path d="M0 154H630L920 0M2560 1286H1930L1640 1440" fill="none" stroke="{c['secondary']}" stroke-width="2" opacity=".22"/>
    <path d="M0 195H578L865 0M2560 1245H1982L1695 1440" fill="none" stroke="{c['primary']}" stroke-width="2" opacity=".16"/>
    <g fill="none" stroke="{c['border']}" stroke-width="2" opacity=".8">
    <path d="M0 510H330L440 400H1020M2560 930H2230L2120 1040H1540"/>
    <path d="M0 930H330L440 1040H1020M2560 510H2230L2120 400H1540"/>
    <path d="M0 630H300L395 535M2560 810H2260L2165 905"/>
    <path d="M0 810H300L395 905M2560 630H2260L2165 535"/>
    </g>
    <g fill="none" stroke="{c['secondary']}" stroke-width="3" stroke-linecap="round" opacity=".38">
    <path d="M65 720H310L400 630H465"/><path d="M2095 810H2160L2250 720H2495"/>
    </g>
    <g fill="{c['primary']}" opacity=".6"><circle cx="465" cy="630" r="5"/><circle cx="2095" cy="810" r="5"/></g>
    <g fill="{c['border']}">
    <rect x="90" y="674" width="85" height="5" rx="2"/><rect x="90" y="688" width="130" height="5" rx="2"/>
    <rect x="2340" y="747" width="130" height="5" rx="2"/><rect x="2385" y="761" width="85" height="5" rx="2"/>
    </g>
    <path d="M530 509H730M1830 931H2030" stroke="{c['border']}" stroke-width="2" fill="none"/>
    </svg>'''
    return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode()))).convert('RGB')


def draw_modern_divider(d, cx, y, w, c):
    # central main line
    main_w=int(w*0.72)
    x0=int(cx-main_w/2)
    x1=int(cx+main_w/2)
    d.rounded_rectangle((x0,y,x1,y+4), radius=2, fill=c['primary'])
    # cyan accent ticks outside
    tick_gap=28
    tick_len=52
    left_tick_end=x0-tick_gap
    right_tick_start=x1+tick_gap
    d.rounded_rectangle((left_tick_end-tick_len,y+1,left_tick_end,y+3), radius=1, fill=c['secondary'])
    d.rounded_rectangle((right_tick_start,y+1,right_tick_start+tick_len,y+3), radius=1, fill=c['secondary'])
    # angled chevrons near ends for more modern look
    stroke=(56,189,248,220)
    lw=3
    d.line((x0-14,y+2,x0-6,y-4), fill=stroke, width=lw)
    d.line((x0-14,y+2,x0-6,y+8), fill=stroke, width=lw)
    d.line((x1+14,y+2,x1+6,y-4), fill=stroke, width=lw)
    d.line((x1+14,y+2,x1+6,y+8), fill=stroke, width=lw)
    # small center node
    d.ellipse((cx-4,y-1,cx+4,y+7), fill=c['background'])
    d.ellipse((cx-2,y+1,cx+2,y+5), fill=c['secondary'])


def render():
    c=json.loads((ROOT/'brand/tokens.json').read_text())['palette']
    mark=(ROOT/'brand/logo/glyphwire-mark-transparent.svg').read_bytes()
    assert blob(mark)=='c14e8c210f832051a852ec24f565d67735c662b1'
    bg=build_background(c)
    layer=Image.new('RGBA',(W,H),(0,0,0,0))
    d=ImageDraw.Draw(layer)

    logo=Image.open(io.BytesIO(cairosvg.svg2png(bytestring=mark,output_width=270,output_height=270))).convert('RGBA')
    logo=logo.crop(logo.getbbox())
    title=font('Space Grotesk',152,600)
    tagline=font('Montserrat',36,500)

    name='GlyphWire'
    line='The World in Motion'

    a=d.textbbox((0,0),name,font=title)
    b=d.textbbox((0,0),line,font=tagline)
    title_w=a[2]-a[0]; title_h=a[3]-a[1]
    tag_w=b[2]-b[0]; tag_h=b[3]-b[1]

    gap=44
    divider_gap_top=24
    divider_gap_bottom=18
    line_w=max(int(tag_w*1.28), title_w-70)
    top_h=max(logo.height,title_h)
    group_w=logo.width+gap+title_w
    group_h=top_h + divider_gap_top + 10 + divider_gap_bottom + tag_h

    x=(W-group_w)//2
    y=(H-group_h)//2 - 10

    # optical center of brand name line
    title_center_y = y + top_h/2 - 2
    logo_x = x
    logo_y = int(title_center_y - logo.height/2)
    layer.alpha_composite(logo,(logo_x,logo_y))

    tx=x+logo.width+gap
    ty=int(title_center_y - title_h/2)
    d.text((tx-a[0],ty-a[1]),name,font=title,fill=c['text'])

    name_center = tx + title_w/2
    divider_y = y + top_h + divider_gap_top
    draw_modern_divider(d, name_center, divider_y, line_w, c)
    tag_y = divider_y + 10 + divider_gap_bottom
    d.text((name_center - tag_w/2 - b[0], tag_y - b[1]), line, font=tagline, fill=c['text'])

    box=layer.getbbox()
    assert box and box[0]>=SAFE[0]+32 and box[1]>=SAFE[1]+20 and box[2]<=SAFE[2]-32 and box[3]<=SAFE[3]-20, box
    bg.paste(layer,(0,0),layer)
    return bg, box


def draw_safe_overlay(im):
    preview=im.copy().convert('RGBA')
    ov=Image.new('RGBA',(W,H),(0,0,0,0))
    d=ImageDraw.Draw(ov)
    d.rectangle((0,0,W-1,H-1), outline=(255,255,255,90), width=4)
    d.rectangle(SAFE, outline=(56,189,248,220), width=6)
    preview.alpha_composite(ov)
    return preview.convert('RGB')


def make_device_review(im, out_path):
    # Preserve the aspect ratio of every crop; only QA board, not upload art.
    devices=[('TV',2560,1440),('Desktop',2560,422),('Tablet',1856,422),('Mobile',1540,422)]
    c=json.loads((ROOT/'brand/tokens.json').read_text())['palette']
    f=font('Montserrat',24,500)
    crops=[]
    for label,w,h in devices:
        left=(W-w)//2; top=(H-h)//2
        crop=im.crop((left,top,left+w,top+h))
        crop=crop.resize((1000,round(1000*h/w)),Image.Resampling.LANCZOS)
        crops.append((label,crop))
    board=Image.new('RGB',(1064,sum(72+im.height for _,im in crops)+32),c['background'])
    d=ImageDraw.Draw(board); y=16
    for label,crop in crops:
        d.text((32,y),label,font=f,fill=c['text'])
        board.paste(crop,(32,y+38)); y+=72+crop.height
    board.save(out_path,optimize=True)


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--out', type=Path, required=True)
    args=p.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    im,box=render()
    im.save(args.out,optimize=True)
    safe=args.out.with_name(args.out.stem+'-Safe-Area.png')
    device=args.out.with_name(args.out.stem+'-Device-Review.png')
    draw_safe_overlay(im).save(safe,optimize=True)
    make_device_review(im, device)
    print(json.dumps({'dimensions':[W,H],'safeArea':SAFE,'identityInkBounds':box,'bytes':args.out.stat().st_size,'sha256':hashlib.sha256(args.out.read_bytes()).hexdigest(),'files':[str(args.out), str(safe), str(device)]}, indent=2))

if __name__=='__main__':
    main()
