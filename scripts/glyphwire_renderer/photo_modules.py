"""Offline original-photo layers; no generated replacement, network or retouch."""
import hashlib
import io
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlsplit
from PIL import Image, ImageCms, ImageDraw, ImageOps
from .module_contract import Module
from .flag_modules import circle
from .numerical_modules import decimal_value

REQUIRED={'mode','asset','sha256','source','rights','credit','creditInFrame','subject','context','focus'}


def photo_spec(p):
    if set(p)!=REQUIRED or p['mode'] not in ('technical-example','editorial'):
        raise ValueError('photo schema/mode')
    for k in ('asset','sha256','source','rights','credit','subject','context'):
        if not isinstance(p[k],str) or not p[k].strip():
            raise ValueError(f'photo {k} required')
    if p['context'] not in ('ARCHIVE PHOTO','EDITORIAL PHOTO','ILLUSTRATIVE PHOTO','TECHNICAL TEST'):
        raise ValueError('photo context')
    if (p['mode']=='technical-example') != (p['context']=='TECHNICAL TEST'):
        raise ValueError('technical photo fixture must be labelled')
    if p['mode']=='editorial':
        u=urlsplit(p['source'])
        if u.scheme!='https' or not u.hostname or u.username or u.password:
            raise ValueError('photo HTTPS source required')
    if type(p['creditInFrame']) is not bool:
        raise ValueError('photo creditInFrame boolean')
    asset=Path(p['asset'])
    if asset.is_absolute() or asset.parts[:2]!=('assets','editorial') or '..' in asset.parts or asset.suffix.lower() not in ('.png','.jpg','.jpeg'):
        raise ValueError('photo asset must be inside assets/editorial')
    if len(p['sha256'])!=64 or any(c not in '0123456789abcdef' for c in p['sha256']):
        raise ValueError('photo SHA-256 required')
    if not isinstance(p['focus'],list) or len(p['focus'])!=2:
        raise ValueError('photo crop focus')
    focus=tuple(decimal_value(v) for v in p['focus'])
    if any(not 0<=v<=1 for v in focus):
        raise ValueError('photo focus outside image')
    return asset,tuple(float(v) for v in focus)


def photo_crop(im,size,focus):
    w,h=im.size;W,H=size
    # Exact aspect ratio crop from the original, never enlarge low-resolution assets.
    from math import gcd
    g=gcd(W,H);uw,uh=W//g,H//g
    scale=min(w//uw,h//uh)
    cw,ch=uw*scale,uh*scale
    if cw<W or ch<H:
        raise ValueError('photo resolution too low for native crop')
    x=min(w-cw,max(0,round(focus[0]*w-cw/2)))
    y=min(h-ch,max(0,round(focus[1]*h-ch/2)))
    return im.crop((x,y,x+cw,y+ch)).resize(size,Image.Resampling.LANCZOS)


class PhotoModules:
    @lru_cache(maxsize=8)
    def original_photo(self,asset,sha):
        root=(self.ROOT/'assets/editorial').resolve()
        path=(self.ROOT/asset).resolve()
        if not path.is_relative_to(root) or not path.is_file():
            raise ValueError('original photo asset unavailable')
        raw=path.read_bytes()
        if hashlib.sha256(raw).hexdigest()!=sha:
            raise ValueError('photo hash mismatch')
        with Image.open(io.BytesIO(raw)) as im:
            if im.format not in ('JPEG','PNG') or getattr(im,'n_frames',1)!=1:
                raise ValueError('photo format')
            profile=im.info.get('icc_profile')
            im=ImageOps.exif_transpose(im)
            if profile:
                im=ImageCms.profileToProfile(im,io.BytesIO(profile),ImageCms.createProfile('sRGB'),outputMode='RGB')
            else:
                im=im.convert('RGB')
            return im.copy()

    @lru_cache(maxsize=16)
    def prepared_photo(self,asset,sha,focus,portrait):
        im=self.original_photo(asset,sha)
        return photo_crop(im,(640,640) if portrait else (840,600),focus)

    def photo_labels(self,p,layer=None,opacity=1,theme='dark'):
        self.numeric_label('topicSubtext',p['subject'],(20,680,868,745),layer=layer,opacity=opacity,theme=theme)
        self.numeric_label('secondaryLabel',p['context'],(20,752,868,795),layer=layer,opacity=opacity,theme=theme)
        if p['creditInFrame']:
            self.numeric_label('secondaryLabel',p['credit'],(20,803,868,850),layer=layer,opacity=opacity,theme=theme)

    def validate_photo(self,p,portrait):
        asset,focus=photo_spec(p)
        self.prepared_photo(str(asset),p['sha256'],focus,portrait)
        self.photo_labels(p)

    def photo_art(self,local,mode,*,sample,size,params,theme,portrait):
        asset,focus=photo_spec(params)
        im=self.prepared_photo(str(asset),params['sha256'],focus,portrait).convert('RGBA')
        a=self.phase(local,mode);c=self.C
        layer=self.svg_layer(size,[circle(444,340,326,'none',c['secondary'] if theme=='dark' else self.ink(theme),2,.65)] if portrait else [],a,sample)
        if portrait:
            mask=Image.new('L',(640*sample,640*sample))
            ImageDraw.Draw(mask).ellipse((0,0,640*sample-1,640*sample-1),fill=255)
            mask=mask.resize((640,640),Image.Resampling.BOX)
        else:
            mask=Image.new('L',im.size,255)
        im.putalpha(mask.point(lambda q:round(q*a)))
        layer.alpha_composite(im,(124,20) if portrait else (24,40))
        self.photo_labels(params,layer,a,theme)
        return layer

    def hero_editorial_photo(self,local,mode,*,sample,size,params,theme):
        return self.photo_art(local,mode,sample=sample,size=size,params=params,theme=theme,portrait=False)

    def hero_portrait_photo(self,local,mode,*,sample,size,params,theme):
        return self.photo_art(local,mode,sample=sample,size=size,params=params,theme=theme,portrait=True)

    def photo_registry(self):
        return {'editorial-photo':Module(self.hero_editorial_photo,(888,860),lambda p:self.validate_photo(p,False),entry_frames=42),
                'portrait-photo':Module(self.hero_portrait_photo,(888,860),lambda p:self.validate_photo(p,True),entry_frames=42)}
