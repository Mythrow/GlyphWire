"""Authentic font loading and R11 glyph layout, semantic colour and motion."""
import io, json
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
from .primitives import git_blob_sha, rgb, ease
FEAT = ['-liga', '-clig', '-calt']

class Typography:
    def load_fonts(self):
        self.fonts = {}
        for a in json.loads((self.ROOT / 'brand/fonts.json').read_text()):
            b = (self.ROOT / 'public' / a['file']).read_bytes()
            assert git_blob_sha(b) == a['gitBlob'], a['file']
            with TTFont(io.BytesIO(b)) as tt:
                assert tt['OS/2'].usWeightClass == a['weight']
                assert bool(tt['head'].macStyle & 2) == (a['style'] == 'italic')
                self.fonts[(a['family'], a['weight'], a['style'])] = (b, tt.getBestCmap())
    def ink(self, theme):
        return self.C['text'] if theme == 'dark' else self.C['background']

    @lru_cache(maxsize=256)
    def font(self, role, size=None):
        r = self.R[role]
        if size is None:
            size = r['size'] + (6 if role == 'openingHeadline' else 0)
        b, cmap = self.fonts[(r['family'], r['weight'], r['style'])]
        return ImageFont.truetype(io.BytesIO(b), size, layout_engine=ImageFont.Layout.RAQM), cmap
    @lru_cache(maxsize=256)
    def layout(self, role, spans, size=None):
        f, cmap = self.font(role, size)
        txt = ''.join(s[0] for s in spans)
        width = f.getlength(txt, features=FEAT)
        glyphs = []
        prefix = ''
        for text, accent in spans:
            for ch in text:
                assert ord(ch) in cmap, (role, ch)
                x = f.getlength(prefix + ch, features=FEAT) - f.getlength(ch, features=FEAT)
                prefix += ch
                l, t, r, b = f.getbbox(ch, anchor='ls', features=FEAT)
                mask = Image.new('L', (max(1, r - l), max(1, b - t)))
                ImageDraw.Draw(mask).text((-l, -t), ch, font=f, fill=255, anchor='ls', features=FEAT)
                glyphs.append((x, l, t, mask, accent))
        return width, glyphs


    def text_color(self, key, theme):
        return self.ink(theme) if key == 'normal' else self.C[key]


    def text(self, layer, role, spans, f, start, base, theme, end=None, left=False, idx=0, size=None):
        width, gs = self.layout(role, tuple(tuple(s) for s in spans), size)
        origin = 96 if left else self.W / 2 - width / 2
        in_dur = self.M['glyphInDuration']
        out_dur = self.M['glyphOutDuration']
        stagger = self.M['glyphStagger']
        count = 0
        for j, (x, l, t, mask, accent) in enumerate(gs):
            i = idx + j
            a = ease((f - start - i * stagger) / in_dur)
            z = 1.0
            if end is not None:
                z = 1 - ease((f - (end - out_dur - i)) / out_dur)
            opacity = a * z
            if opacity <= 0 or not mask.getbbox():
                continue
            pos = (round(origin + x + l), round(base + t + 14 * (1 - a) - 18 * (1 - z)))
            box = (pos[0], pos[1], pos[0] + mask.width, pos[1] + mask.height)
            assert 95 <= box[0] and box[2] <= 985 and 0 <= box[1] and box[3] <= min(1720, layer.height), (f, role, box)
            m = mask if opacity == 1 else mask.point(lambda q: round(q * opacity))
            if layer.mode == 'RGBA':
                glyph = Image.new('RGBA', m.size, (*rgb(self.text_color(accent, theme)), 255))
                glyph.putalpha(m)
                layer.alpha_composite(glyph, pos)
            else:
                layer.paste(self.text_color(accent, theme), pos, m)
            count += 1
        return len(gs)
