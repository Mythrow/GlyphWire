"""GlyphWire YouTube banner R1: editable native landscape brand composition."""
import argparse, hashlib, io, json
from pathlib import Path
import PIL, cairosvg
from PIL import Image, ImageDraw, ImageFont, features
from fontTools.ttLib import TTFont

ROOT=Path(__file__).resolve().parents[1]
W,H=2560,1440
SAFE=(510,509,2050,931)  # conservative scaled YouTube all-device safe area
def blob(b):
    return hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
def font(family,size):
    a=next(x for x in json.loads((ROOT/'brand/fonts.json').read_text()) if x['family']==family and x['style']=='normal' and x['weight']==(600 if family=='Space Grotesk' else 500))
    b=(ROOT/'public'/a['file']).read_bytes()
    assert blob(b)==a['gitBlob']
    with TTFont(io.BytesIO(b)) as t:
        assert t['OS/2'].usWeightClass==a['weight']
        assert not t['head'].macStyle & 2
        assert all(ord(c) in t.getBestCmap() for c in 'GlyphWireNews in Motion')
    return ImageFont.truetype(io.BytesIO(b),size,layout_engine=ImageFont.Layout.RAQM)

def render():
    c=json.loads((ROOT/'brand/tokens.json').read_text())['palette']
    mark=(ROOT/'brand/logo/glyphwire-mark-transparent.svg').read_bytes()
    assert blob(mark)=='c14e8c210f832051a852ec24f565d67735c662b1'
    # Landscape interpretation of approved editorial ribbons. No factual data or maps.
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
    bg=Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode()))).convert('RGB')
    layer=Image.new('RGBA',(W,H))
    d=ImageDraw.Draw(layer)
    logo=Image.open(io.BytesIO(cairosvg.svg2png(bytestring=mark,output_width=310,output_height=310))).convert('RGBA')
    logo=logo.crop(logo.getbbox())
    title=font('Space Grotesk',160)
    tagline=font('Montserrat',48)
    name='GlyphWire'; line='News in Motion'  # proposal awaiting owner review
    def inkbox(text,f): return d.textbbox((0,0),text,font=f)
    a=inkbox(name,title); b=inkbox(line,tagline)
    tw=a[2]-a[0]; th=a[3]-a[1]; bh=b[3]-b[1]
    gap=64; linegap=26
    groupw=logo.width+gap+max(tw,b[2]-b[0])
    x=(W-groupw)//2
    y=(H-logo.height)//2
    layer.alpha_composite(logo,(x,y))
    tx=x+logo.width+gap
    ty=(H-(th+linegap+bh))//2
    d.text((tx-a[0],ty-a[1]),name,font=title,fill=c['text'])
    d.text((tx-b[0],ty+th+linegap-b[1]),line,font=tagline,fill=c['primary'])
    box=layer.getbbox()
    assert box and box[0]>=SAFE[0]+48 and box[1]>=SAFE[1]+32 and box[2]<=SAFE[2]-48 and box[3]<=SAFE[3]-32,box
    bg.paste(layer,(0,0),layer)
    return bg,box

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    a.out.parent.mkdir(parents=True,exist_ok=True)
    im,box=render()
    im.save(a.out,optimize=True)
    assert a.out.stat().st_size<6_000_000
    with Image.open(a.out) as verify:
        verify.load()
        assert verify.size==(W,H) and verify.mode=='RGB'
    print(json.dumps({'dimensions':[W,H],'safeArea':SAFE,'identityInkBounds':box,'bytes':a.out.stat().st_size,'sha256':hashlib.sha256(a.out.read_bytes()).hexdigest(),'pillow':PIL.__version__,'cairosvg':cairosvg.__version__,'raqm':features.version('raqm')},indent=2))
if __name__=='__main__':
    main()
