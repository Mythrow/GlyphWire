"""Native independent hero layers. Reference modules keep exact R11 geometry."""
from dataclasses import dataclass
from typing import Callable
from .layout_guard import HERO_BOTTOM

@dataclass(frozen=True)
class Module:
    draw: Callable
    size: tuple[int, int] = (780, 680)
    validate: Callable | None = None
    full_width: bool = False
    assets: tuple[str, ...] = ()
    continuous: bool = False
    entry_frames: int | None = None

def validate_layer(hero, module):
    anchor = hero['anchor']
    size = hero.get('size', list(module.size))
    if not isinstance(anchor, list) or len(anchor) != 2 or not all(type(v) is int for v in anchor):
        raise ValueError('hero anchor')
    if not isinstance(size, list) or len(size) != 2 or not all(type(v) is int and v > 0 for v in size):
        raise ValueError('hero size')
    x, y = anchor
    w, h = size
    if module.entry_frames is not None and hero['enterEnd']-hero['start'] != module.entry_frames:
        raise ValueError('module requires its declared entry duration')
    params = hero.get('params', {})
    if not isinstance(params, dict):
        raise ValueError('hero params')
    if module.validate is None:
        if tuple(size) != module.size or params or not (96 <= x <= 204 and 480 <= y <= 720):
            raise ValueError('reference hero geometry or parameters')
    else:
        margin = 0 if module.full_width else 96
        if not (margin <= x and x + w <= 1080 - margin and 430 <= y and y + h <= HERO_BOTTOM):
            raise ValueError('hero outside permitted graphic region')
        if tuple(size) != module.size:
            raise ValueError('module requires its declared native dimensions')
        module.validate(params)
    return tuple(size)

def render_layer(hero, module, local, mode, theme):
    size = validate_layer(hero, module)
    if module.validate is None:
        layer = module.draw(local, mode, sample=4)
    else:
        extra = {}
        if module.continuous:
            elapsed = local if mode == 'enter' else (hero['enterEnd']-hero['start']+local if mode == 'steady' else hero['exitStart']-hero['start']+local-hero['exitOffset'])
            extra['elapsed'] = elapsed
        layer = module.draw(local, mode, sample=4, size=size, params=hero.get('params', {}), theme=theme, **extra)
    if layer.mode != 'RGBA' or layer.size != size:
        raise ValueError('module output does not match declared native layer')
    return layer
