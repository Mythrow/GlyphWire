"""Conservative source-geometry preflight for the R11 composition.

No changes to rasterization, typography roles, or motion. Reject conflicting
reserved regions before generating frames; intentional overlays belong inside
one registered module rather than overlapping independent top-level layers.
"""
from dataclasses import dataclass
from math import ceil, floor

# Historical anchors are only for regression; current layout constants below.
HEADLINE_TOP = 248
R11_HEADLINE_TOP = 220
HEADLINE_ORIGIN = 360
CONTENT_GAP = 40
HEADER_GAP = 120
HERO_BOTTOM = 1660


@dataclass(frozen=True)
class Box:
    left: int
    top: int
    right: int
    bottom: int

    def overlaps(self, other):
        return (max(self.left, other.left) < min(self.right, other.right)
                and max(self.top, other.top) < min(self.bottom, other.bottom))

    def inside(self, other):
        return (other.left <= self.left < self.right <= other.right
                and other.top <= self.top < self.bottom <= other.bottom)


@dataclass(frozen=True)
class Reserved:
    name: str
    start: int
    end: int
    box: Box

    def conflicts(self, other):
        return (max(self.start, other.start) < min(self.end, other.end)
                and self.box.overlaps(other.box))


def text_envelope(width, glyphs, baseline, *, left=False, exits=True):
    """Use actual R11 mask extents and all reveal/exit travel, not advance alone."""
    origin = 96 if left else 540 - width / 2
    boxes = []
    for x, l, t, mask, _ in glyphs:
        if not mask.getbbox():
            continue
        px = round(origin + x + l)
        boxes.append(Box(px, floor(baseline + t - (18 if exits else 0)),
                         px + mask.width, ceil(baseline + t + 14) + mask.height))
    if not boxes:
        raise ValueError('layout contains no visible glyphs')
    return union(boxes)


def union(boxes):
    return Box(min(b.left for b in boxes), min(b.top for b in boxes),
               max(b.right for b in boxes), max(b.bottom for b in boxes))


def require_inside(name, box, allowed):
    if not box.inside(allowed):
        raise ValueError(f'{name}: reserved ink outside safe region: {box}')


def require_disjoint(regions):
    for i, a in enumerate(regions):
        for b in regions[i + 1:]:
            if a.conflicts(b):
                raise ValueError(f'layout collision: {a.name} / {b.name}')


def preflight_layout(renderer, *, include_headline=True):
    """Check the actual measured text and declared module rectangles.

    Envelopes are conservative across animation intervals; this is a geometry
    gate, not visual approval. Transparent hero margins may require a better
    module anchor, not a silent collision exemption.
    """
    r = renderer
    s = r.S
    regions = []
    header_width, gs = r.layout('header', ((s['category'], 'normal'),))
    top = min(v[2] for v in gs)
    bottom = max(v[2] + v[3].height for v in gs)
    header = text_envelope(header_width, gs, 156 - (top + bottom) / 2,
                           left=True, exits=False)
    require_inside('header', header, Box(95, 96, 864, 216))
    regions.append(Reserved('header', 0, r.N, header))
    regions.append(Reserved('logo', 0, r.N, Box(864, 96, 984, 216)))
    regions.append(Reserved('progress', 0, r.N, Box(96, 1816, 984, 1824)))

    headline_lines = []
    for i, spans in enumerate(s['headline']):
        args = ('openingHeadline', tuple(tuple(x) for x in spans))
        size = getattr(r, 'headline_size', None)
        width, glyphs = r.layout(*args) if size is None else r.layout(*args, size)
        box = text_envelope(width, glyphs, 90 + i * 108, exits=False)
        require_inside(f'headline line {i + 1}', box, Box(95, 0, 985, 260))
        headline_lines.append(box)
    require_disjoint([Reserved(f'headline line {i + 1}', 0, r.N, box)
                      for i, box in enumerate(headline_lines)])
    # During shrink reserve the original full-size ink; after shrink use the
    # settled 56% R11 layer. Include the Lanczos filter footprint conservatively.
    head = union(headline_lines)
    settle = min(r.N, s['shrinkAt'] + r.M['shrinkDuration'])
    scale = .56
    offset = (1080 - round(1080 * scale)) // 2
    y = getattr(r, 'headline_y', HEADLINE_TOP)
    opening = Box(head.left - 4, y + head.top - 4,
                  head.right + 4, y + head.bottom + 4)
    settled = Box(offset + floor(head.left * scale) - 4,
                  y + floor(head.top * scale) - 4,
                  offset + ceil(head.right * scale) + 4,
                  y + ceil(head.bottom * scale) + 4)
    if include_headline and settle > 0:
        regions.append(Reserved('opening/shrinking headline', 0, settle,
                                union([opening, settled])))
    if include_headline and settle < r.N:
        regions.append(Reserved('settled headline', settle, r.N, settled))

    for i, beat in enumerate(s['beats']):
        for j, cue in enumerate(beat['texts']):
            name = f'beat {i + 1} text {j + 1} ({cue["role"]})'
            args = (cue['role'], tuple(tuple(x) for x in cue['spans']))
            size = cue.get('fontSize')
            width, glyphs = r.layout(*args) if size is None else r.layout(*args, size)
            box = text_envelope(width, glyphs, cue['baseline'])
            require_inside(name, box, Box(95, 0, 985, 1720))
            regions.append(Reserved(name, cue['start'], cue['end'], box))
    for hero in s['heroes']:
        x, y = hero['anchor']
        w, h = hero.get('size', r.modules[hero['module']].size)
        regions.append(Reserved(f'hero {hero["id"]}', hero['start'], hero['end'],
                                Box(x, y, x + w, y + h)))
    require_disjoint(regions)
    return tuple(regions)
