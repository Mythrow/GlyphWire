"""Exact approved motion, colour and geometry helpers."""
import hashlib, math
from functools import lru_cache

def git_blob_sha(b):
    return hashlib.sha1(f'blob {len(b)}\0'.encode() + b).hexdigest()
@lru_cache(None)
def ease(v):
    x = max(0.0, min(1.0, v))
    lo, hi = 0.0, 1.0
    for _ in range(22):
        t = (lo + hi) / 2
        u = 1 - t
        if 3 * u * u * t * .2 + 3 * u * t * t * .2 + t * t * t < x:
            lo = t
        else:
            hi = t
    t = (lo + hi) / 2
    u = 1 - t
    return x if x in (0, 1) else 3 * u * u * t * .8 + 3 * u * t * t + t * t * t
def rgb(hex_color):
    h = hex_color.lstrip('#')
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


def rgba(hex_color, alpha):
    return (*rgb(hex_color), alpha)


def blend(a, b, t):
    aa = rgb(a); bb = rgb(b)
    return tuple(round(aa[i] * (1 - t) + bb[i] * t) for i in range(3))

def draw_small_g(d, x, y, size, color, alpha):
    r = size / 2
    outer = int(r)
    inner = int(r * 0.62)
    gap = int(r * 0.18)
    bbox = (x - outer, y - outer, x + outer, y + outer)
    d.arc(bbox, start=20, end=330, fill=(*color, alpha), width=max(1, int(size * 0.12)))
    bx = x + inner * 0.3
    by = y + inner * 0.12
    d.line((bx, by, bx + size * 0.16, by), fill=(*color, alpha), width=max(1, int(size * 0.12)))
    d.line((bx + size * 0.16, by, bx + size * 0.16, by - size * 0.12), fill=(*color, alpha), width=max(1, int(size * 0.12)))
def polyline_point(points, t):
    t = max(0.0, min(0.999999, t))
    lengths = []
    total = 0.0
    for a, b in zip(points[:-1], points[1:]):
        ln = math.dist(a, b)
        lengths.append((a, b, ln))
        total += ln
    target = total * t
    acc = 0.0
    for a, b, ln in lengths:
        if acc + ln >= target:
            u = (target - acc) / max(ln, 1e-9)
            return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
        acc += ln
    return points[-1]


def draw_path_partial(d, points, color, width, progress, alpha=255):
    if progress <= 0:
        return
    if progress >= 1:
        d.line(points, fill=(*color, alpha), width=width, joint='curve')
        return
    segments = []
    total = 0.0
    for a, b in zip(points[:-1], points[1:]):
        ln = math.dist(a, b)
        segments.append((a, b, ln))
        total += ln
    target = total * progress
    acc = 0.0
    partial = [points[0]]
    for a, b, ln in segments:
        if acc + ln < target:
            partial.append(b)
            acc += ln
            continue
        u = (target - acc) / max(ln, 1e-9)
        partial.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u))
        break
    d.line(partial, fill=(*color, alpha), width=width, joint='curve')
