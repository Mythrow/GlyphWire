"""R4 fluid Neon Rail review; original R3 production renderer and data fixture."""
import argparse
import copy
import json
from pathlib import Path
from PIL import ImageChops
from glyphwire_renderer import Renderer
from glyphwire_renderer.module_contract import Module, render_layer
from glyphwire_renderer.numerical_modules import bar_data, display
from glyphwire_renderer.flag_modules import line
from glyphwire_renderer.calendar_modules import rect

ROOT = Path(__file__).resolve().parents[1]
NAME = 'A-neon-fluid'


def bar_width(value, maximum, progress):
    return 816 * float(value / maximum) * progress


class FluidReview(Renderer):
    def hero_registry(self):
        return {**super().hero_registry(), NAME: Module(
            self.fluid_bars, (888, 800), self.validate_bars, entry_frames=42)}

    def fluid_bars(self, local, mode, *, sample, size, params, theme):
        maximum, rows = bar_data(params)
        opacity = self.phase(local, mode)
        progress = opacity if mode == 'enter' else 1
        color = self.C['secondary'] if theme == 'dark' else self.ink(theme)
        shapes = [f'<defs><linearGradient id="fluid" x1="0" y1="0" x2="0" y2="1">'
                  f'<stop offset="0" stop-color="{color}" stop-opacity="1"/>'
                  f'<stop offset="1" stop-color="{color}" stop-opacity=".78"/>'
                  '</linearGradient></defs>']
        labels = []
        for j, (name, value) in enumerate(rows):
            y = 148 + j * 144
            cy = y + 83
            labels.append(('topic', name, (30, y, 610, y+44), 'left'))
            if mode != 'enter':
                labels.append(('topicSubtext', display(value), (640, y-8, 858, y+48), 'right'))
            shapes.extend([
                rect(36, cy-26, 816, 52, color, 'none', 1, 26, .09),
                rect(36, cy-26, 816, 52, 'none', color, 1, 26, .38)])
            width = bar_width(value, maximum, progress)
            if width > 0:
                # A single continuous colored body: no terminal marker, no
                # extension past the exact proportional data endpoint.
                shapes.append(rect(36, cy-22, width, 44, 'url(#fluid)',
                                   'none', 1, min(22, width/2)))
            for n in range(1, 20):
                x = 36 + 816*n/20
                shapes.append(line(x, cy+31, x, cy+36, color, 1, .42))
        y = 146 + len(rows)*144 - 9
        labels.extend([('secondaryLabel', '0', (30, y, 200, y+42), 'left'),
                       ('secondaryLabel', display(maximum), (650, y, 858, y+42), 'right')])
        im = self.svg_layer(size, shapes, opacity, sample)
        self.numeric_context(params, im, opacity, theme)
        for role, txt, box, align in labels:
            self.numeric_label(role, txt, box, align=align, layer=im, opacity=opacity, theme=theme)
        self.example_label(params, im, opacity, theme, size[1])
        return im


def story():
    s = json.loads((ROOT/'stories/gw-technical-numerical-review.json').read_text())
    h = copy.deepcopy(s['heroes'][1])
    h.update(id=NAME, module=NAME, start=0, enterEnd=42, exitStart=162, end=180, exitOffset=1)
    s.update(id='GW-Design-Review-'+NAME, durationFrames=180, shrinkAt=0,
             headline=[[['Comparison graphics','normal']]], beats=[s['beats'][0]], heroes=[h])
    return s


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out', type=Path, required=True)
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    s = story()
    r = FluidReview(s)
    base = Renderer({**s, 'heroes': []})
    hero = r.S['heroes'][0]
    x, y = hero['anchor']
    module = r.modules[NAME]
    w, h = module.size
    maximum, rows = bar_data(hero['params'])
    for _, value in rows:
        widths = [bar_width(value, maximum, r.phase(f, 'enter')) for f in range(43)]
        assert widths[0] == 0 and widths[-1] == 816*float(value/maximum)
        assert widths == sorted(widths)
    assert render_layer(hero,module,0,'enter','dark').getbbox() is None
    assert render_layer(hero,module,18,'exit','dark').getbbox() is None
    for f in (21, 42, 120, 170):
        im = r.frame(f)
        assert im.size == (1080,1920) and im.mode == 'RGB'
        d = ImageChops.difference(im,base.frame(f)).getbbox()
        assert d and x <= d[0] < d[2] <= x+w and y <= d[1] < d[3] <= y+h
        im.save(args.out/f'fluid-neon-{f:03d}.png')
    print('Four native sample checks, transparent endpoints, and monotonic exact bar widths passed')


if __name__ == '__main__':
    main()
