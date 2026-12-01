"""Subpixel sampling of editable Pillow hero geometry, not exported pixels."""
from PIL import Image, ImageDraw


class ScaledDraw:
    def __init__(self, image, scale):
        self.draw = ImageDraw.Draw(image, 'RGBA')
        self.s = scale

    def points(self, xy):
        # Coordinates describe original pixel centres, including float motion.
        s = self.s
        def centre(v):
            return (v + 0.5) * s - 0.5
        if isinstance(xy[0], (tuple, list)):
            return [(centre(x), centre(y)) for x, y in xy]
        return tuple(centre(v) for v in xy)

    def box(self, xy):
        # Preserve the inclusive Pillow bounding-box convention at native scale.
        x0, y0, x1, y1 = xy
        s = self.s
        return (x0*s, y0*s, (x1+1)*s-1, (y1+1)*s-1)

    def arc(self, xy, start, end, fill=None, width=1):
        self.draw.arc(self.box(xy), start, end, fill=fill, width=width*self.s)

    def ellipse(self, xy, fill=None, outline=None, width=1):
        self.draw.ellipse(self.box(xy), fill=fill, outline=outline, width=width*self.s)

    def line(self, xy, fill=None, width=1, joint=None):
        self.draw.line(self.points(xy), fill=fill, width=width*self.s, joint=joint)

    def polygon(self, xy, fill=None, outline=None, width=1):
        self.draw.polygon(self.points(xy), fill=fill, outline=outline, width=width*self.s)

    def rounded_rectangle(self, xy, radius=0, fill=None, outline=None, width=1):
        self.draw.rounded_rectangle(self.box(xy), radius=radius*self.s, fill=fill,
                                    outline=outline, width=width*self.s)

    def rectangle(self, xy, fill=None, outline=None, width=1):
        self.draw.rectangle(self.box(xy), fill=fill, outline=outline, width=width*self.s)


def hero_canvas(sample):
    if sample not in (1, 4):
        raise ValueError('supported sampling factors: 1, 4')
    im = Image.new('RGBA', (780*sample, 680*sample), (0,0,0,0))
    return im, ImageDraw.Draw(im, 'RGBA') if sample == 1 else ScaledDraw(im, sample)


def finish_hero(im, sample):
    # BOX is a coverage average, avoiding ringing. Pillow RGBA resize internally
    # uses premultiplied alpha for non-nearest filters; transparent RGB cannot bleed.
    return im if sample == 1 else im.resize((780,680), Image.Resampling.BOX)
