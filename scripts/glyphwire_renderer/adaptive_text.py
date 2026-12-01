"""Measured one/two-line fitting for opted-in stories; never rewrite words."""
from math import ceil
from .layout_guard import Box, text_envelope


def span_tuple(spans):
    return tuple(tuple(s) for s in spans)


def measure(r, role, spans, size=None):
    return r.layout(role, span_tuple(spans)) if size is None else r.layout(role, span_tuple(spans), size)


def candidates(spans):
    chars = [(ch, color) for text, color in spans for ch in text]
    def merged(items):
        out = []
        for ch, color in items:
            if out and out[-1][1] == color:
                out[-1][0] += ch
            else:
                out.append([ch, color])
        return out
    # Preserve original words and semantic colour assignments; only omit the
    # whitespace at the chosen line break. Never split an unbreakable word.
    for i, (ch, _) in enumerate(chars):
        if ch != ' ' or i == 0 or i == len(chars)-1 or chars[i-1][0] == ' ':
            continue
        j = i + 1
        while j < len(chars) and chars[j][0] == ' ':
            j += 1
        if j < len(chars):
            yield [merged(chars[:i]), merged(chars[j:])]


def fit(r, role, original, baseline, *, headline=False, allow_wrap=True):
    base_size = r.R[role]['size'] + (6 if headline else 0)
    minimum = ceil(32/.56) if headline else 32
    safe = Box(95, 0, 985, 260 if headline else 1720)

    def evaluate(lines, size):
        boxes, baselines, widths = [], [], []
        for line in lines:
            width, glyphs = measure(r, role, line, size)
            b = baseline if not baselines else (baseline + 108 if headline else
                boxes[-1].bottom - text_envelope(width, glyphs, 0).top + 8)
            box = text_envelope(width, glyphs, b, exits=not headline)
            if not box.inside(safe) or any(box.overlaps(other) for other in boxes):
                return None
            boxes.append(box)
            baselines.append(b)
            widths.append(width)
        return lines, baselines, size, max(widths)-min(widths)

    # Preserve provided lines and approved size whenever already valid.
    result = evaluate(original, base_size)
    if result is not None:
        return result[:3]
    joined = []
    for i, line in enumerate(original):
        if i:
            joined.append([' ', 'normal'])
        joined.extend(line)
    options = list(candidates(joined)) if allow_wrap else []
    for size in range(base_size, minimum-1, -1):
        result = evaluate(original, size)
        if result is not None:
            return result[:3]
        fits = [x for lines in options if (x := evaluate(lines, size)) is not None]
        if fits:
            return min(fits, key=lambda x: x[3])[:3]
    raise ValueError(f'{role}: cannot fit within approved size/line limits')


def prepare(r):
    s = r.S
    if type(s.get('adaptiveText', False)) is not bool:
        raise ValueError('adaptiveText must be boolean')
    if not s.get('adaptiveText', False):
        return
    lines, _, size = fit(r, 'openingHeadline', s['headline'], 90, headline=True)
    r.headline_size = size
    s['headline'] = lines
    for beat in s['beats']:
        prepared = []
        for cue in beat['texts']:
            role = cue['role']
            # Key figures and their bounds need a separate data-led module.
            # Keep headers/attribution as one line; all other existing roles
            # may use two independently editable measured lines.
            lines, baselines, size = fit(r, role, [cue['spans']], cue['baseline'],
                                          allow_wrap=role not in ('header', 'quoteAttribution', 'secondaryLabel'))
            offset = 0
            count = sum(len(text) for line in lines for text, _ in line)
            if (len(lines)>1 or size != r.R[role]['size']) and (
                    cue['start'] + (count-1)*r.M['glyphStagger'] + r.M['glyphInDuration'] >
                    cue['end'] - r.M['glyphOutDuration'] - (count-1)):
                raise ValueError(f'{role}: insufficient cue time for fitted text to settle')
            for line, baseline in zip(lines, baselines):
                prepared.append({**cue, 'spans': line, 'baseline': baseline,
                                 'fontSize': size, 'glyphOffset': offset})
                offset += sum(len(text) for text, _ in line)
        beat['texts'] = prepared
