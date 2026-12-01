"""Approved 4x sampled hero geometry and extensible hero registry."""
import math
from .primitives import rgb, blend, ease, draw_small_g, draw_path_partial, polyline_point
from hero_sampling import hero_canvas, finish_hero
from .module_contract import Module
from .flag_modules import FlagModules
from .instrument_modules import InstrumentModules
from .geography_modules import GeographyModules
from .facility_modules import FacilityModules
from .calendar_modules import CalendarModules
from .numerical_modules import NumericalModules
from .weather_modules import WeatherModules
from .photo_modules import PhotoModules

class Graphics(FlagModules, InstrumentModules, GeographyModules, FacilityModules, CalendarModules, NumericalModules, WeatherModules, PhotoModules):
    def hero_circuit(self, local, mode='steady', *, sample=4):
        n = rgb(self.C['text'])
        bg = rgb(self.C['background'])
        lime = rgb(self.C['primary']); cyan = rgb(self.C['secondary']); coral = rgb(self.C['alert']); muted = blend(self.C['background'], self.C['muted'], 0.75)
        im, d = hero_canvas(sample)
        center = (390, 340)

        if mode == 'enter':
            p = ease(local / self.M['heroInDuration'])
        elif mode == 'exit':
            p = 1 - ease(local / self.M['heroOutDuration'])
        else:
            p = 1.0

        # background glyph halo (subtle, anchored)
        for idx, rr in enumerate((214, 178, 142)):
            alpha = round((30 - idx * 6) * p)
            d.arc((center[0]-rr, center[1]-rr, center[0]+rr, center[1]+rr), 0, 360, fill=(*muted, alpha), width=2)
        for ang in range(0, 360, 45):
            r = 252
            x = center[0] + r * math.cos(math.radians(ang))
            y = center[1] + r * math.sin(math.radians(ang))
            draw_small_g(d, x, y, 18, muted, round(18 * p))

        connectors = [
            ([(390,340),(265,340),(265,133),(112,133)], lime),
            ([(390,340),(515,340),(515,133),(668,133)], cyan),
            ([(390,340),(265,340),(265,547),(112,547)], cyan),
            ([(390,340),(515,340),(515,547),(668,547)], coral),
        ]

        for i, (pts, colr) in enumerate(connectors):
            if mode == 'enter':
                pp = ease((local - i * 6) / (self.M['heroInDuration'] * 0.78))
            elif mode == 'exit':
                pp = 1 - ease((local - i * 2) / (self.M['heroOutDuration'] * 0.78))
            else:
                pp = 1.0
            draw_path_partial(d, pts, colr, 6, max(0.0, min(1.0, pp)), round(255 * p))
            if pp > 0.98:
                ex, ey = pts[-1]
                d.ellipse((ex-43, ey-43, ex+43, ey+43), outline=(*colr, round(255*p)), width=5, fill=(*bg, 0))
                d.ellipse((ex-11, ey-11, ex+11, ey+11), fill=(*colr, round(235*p)))
            if mode != 'exit':
                for k in range(3):
                    tt = (local * 0.009 + i * 0.19 + k * 0.28) % 1.0
                    if pp > tt:
                        x, y = polyline_point(pts, tt)
                        d.ellipse((x-4, y-4, x+4, y+4), fill=(*colr, round(160 * p)))

        # central chip
        poly = [(390,231),(484,285),(484,395),(390,449),(296,395),(296,285)]
        for off in range(3):
            rr = 98 + off * 20
            d.arc((390-rr,340-rr,390+rr,340+rr), 0, 360, fill=(*muted, round((18-off*4)*p)), width=2)
        d.polygon(poly, fill=(*bg, 255), outline=(*lime, round(255 * p)))
        d.line(poly + [poly[0]], fill=(*lime, round(255 * p)), width=6, joint='curve')
        pulse = 0.5 + 0.5 * math.sin(local / 10.0)
        d.ellipse((390-54, 340-54, 390+54, 340+54), fill=(*lime, round((20 + 12 * pulse) * p)))
        d.line((342,340,376,374,440,302), fill=(*lime, round(255 * p)), width=12, joint='curve')
        if mode == 'exit':
            im.putalpha(im.getchannel('A').point(lambda q: round(q*p)))
        return finish_hero(im, sample)


    def hero_calendar(self, local, mode='steady', *, sample=4):
        n = rgb(self.C['background'])
        bg = rgb(self.C['text'])
        cyan = rgb(self.C['secondary']); lime = rgb(self.C['primary']); muted = blend(self.C['text'], self.C['muted'], 0.42)
        im, d = hero_canvas(sample)
        if mode == 'enter':
            p = ease(local / self.M['heroInDuration'])
        elif mode == 'exit':
            p = 1 - ease(local / self.M['heroOutDuration'])
        else:
            p = 1.0
        panel = (70, 54, 710, 622)
        d.rounded_rectangle(panel, radius=27, fill=(*bg, 255), outline=(*n, round(210 * p)), width=5)
        d.rounded_rectangle((70,54,710,159), radius=27, fill=(*cyan, round(220 * p)))
        d.rectangle((70,120,710,159), fill=(*cyan, round(220 * p)))
        d.rounded_rectangle((190,30,214,100), radius=12, fill=(*n, round(180 * p)))
        d.rounded_rectangle((566,30,590,100), radius=12, fill=(*n, round(180 * p)))
        sweep_col = 0 if mode == 'exit' else min(6, local // 18)
        idx = 0
        for row in range(5):
            for col in range(7):
                x = 105 + col * 83
                y = 194 + row * 79
                cell_on = idx <= sweep_col + row * 7 or mode == 'steady'
                alpha = round((120 if cell_on else 52) * p)
                fill = lime if ((local // 20 + idx) % 11 == 0 and mode != 'exit') else muted
                d.rounded_rectangle((x, y, x+63, y+54), radius=7, fill=(*fill, alpha))
                idx += 1
        xshine = 90 + (local * 6) % 820
        d.rectangle((xshine, 170, xshine + 26, 602), fill=(*blend(self.C['text'], self.C['secondary'], 0.16), 30 if mode != 'exit' else 0))
        for i in range(8):
            draw_small_g(d, 120 + i * 80, 650, 16, blend(self.C['text'], self.C['secondary'], 0.16), round(18 * p))
        if mode in ('enter', 'exit'):
            im.putalpha(im.getchannel('A').point(lambda q: round(q*p)))
        return finish_hero(im, sample)

    def hero_registry(self):
        # Register new independent editable modules here; unsupported names fail.
        return {'circuit': Module(self.hero_circuit), 'calendar': Module(self.hero_calendar), **self.flag_registry(), **self.instrument_registry(), **self.geography_registry(), **self.facility_registry(), **self.calendar_registry(), **self.numerical_registry(), **self.weather_registry(), **self.photo_registry()}
