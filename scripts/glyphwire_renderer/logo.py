"""Original transparent Signal G path drawing and continuous R11 wave."""
import io, math
import xml.etree.ElementTree as ET
from functools import lru_cache
from PIL import Image
import cairosvg
from .primitives import ease
ARC_DATA = ((81.24,27.29,96.41,46.02,39),(85.05,21.42,102.94,43.52,46),(88.87,15.55,109.48,41.01,53))
LENGTHS = tuple(2*r*math.asin(math.hypot(x2-x1,y2-y1)/(2*r)) for x1,y1,x2,y2,r in ARC_DATA)

class SignalLogo:
    @lru_cache(maxsize=128)
    def animated_logo(self, frame):
        el=ET.fromstring(self.LOGO_BYTES)
        paths=list(el.find('{*}g'))
        assert len(paths)==4
        p=ease((frame+1)/self.M['logoDuration'])
        if p<1:
            paths[0].set('stroke-dasharray','169 169')
            paths[0].set('stroke-dashoffset',str(169*(1-p)))
        el.find('{*}circle').set('opacity',str(p))
        for i,(v,length) in enumerate(zip(paths[1:],LENGTHS)):
            original=float(v.get('opacity','1'))
            if frame<self.M['logoDuration']:
                # Three non-overlapping 200ms path draws within original 900ms logo intro.
                a=ease((frame+1-(self.M['logoSignalStart']+self.M['logoSignalDraw']*i))/self.M['logoSignalDraw'])
                if a<=0:
                    v.set('opacity','0')
                elif a<1:
                    v.set('stroke-dasharray',f'{length} {length}')
                    v.set('stroke-dashoffset',str(length*(1-a)))
            else:
                # Continuous outward travelling emphasis. Keep each arc visible.
                t=(frame-self.M['logoDuration'])/self.M['logoSignalCycle']
                ramp=ease((frame-self.M['logoDuration'])/self.M['logoSignalRamp'])
                wave=(1+math.cos(2*math.pi*(t-i/3)))/2
                v.set('opacity',str(original*(1-ramp*.48*(1-wave))))
        return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=ET.tostring(el),output_width=120,output_height=120))).convert('RGBA')
