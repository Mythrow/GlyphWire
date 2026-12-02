"""Pinned Natural Earth Belgium map port from src/news/BelgiumArt.tsx."""
import json
import math
from functools import lru_cache
from PIL import Image, ImageChops
from .flag_modules import circle
from .module_contract import Module
from .primitives import ease, git_blob_sha

GEO='assets/belgium/geography.json'
PROV='assets/belgium/provenance.json'
ORIGIN=(4.4446,50.4108)


def project(lon,lat,z):
    return (540+(lon-ORIGIN[0])*128*math.cos(math.radians(ORIGIN[1]))*z,
            515-(lat-ORIGIN[1])*128*z)


class GeographyModules:
    @lru_cache(maxsize=4)
    def belgium_paths(self):
        raw=(self.ROOT/GEO).read_bytes()
        if git_blob_sha(raw)!='24c845ca485e7b9d48a07bf411384fd080f18ee1' or git_blob_sha((self.ROOT/PROV).read_bytes())!='6fcc5352a68d90a5cc735558656c72d60a4d3f49':
            raise ValueError('geography identity mismatch')
        geo=json.loads(raw)['countries']
        if set(geo)!={'FRA','GBR','DEU','NLD','LUX','BEL'}:
            raise ValueError('geography country set')
        return {code: ''.join(''.join(('M' if i==0 else 'L')+f'{x:.2f} {y:.2f}' for i,(x,y) in enumerate(project(*q,1) for q in ring))+'Z' for polygon in polys for ring in polygon) for code,polys in geo.items()}

    def validate_belgium_map(self,p):
        if set(p)!={'region','location','cameraFrames'} or p['region']!='BEL' or p['location']!='Charleroi':
            raise ValueError('map requires pinned Belgium region and city-centre marker')
        if type(p['cameraFrames']) is not int or p['cameraFrames']<42:
            raise ValueError('map cameraFrames must be at least the entry duration')
        self.belgium_paths()

    def map_country_labels(self,z):
        bx,by=project(4.3517,50.8503,z)
        used=[(510,475,574,554),(550,525,984,663),(bx-94,by-54,bx+94,by+26)]
        labels=[]
        for name,lon,lat in [('FRANCE',2.8,49.47),('NETHERLANDS',5.25,51.62),('GERMANY',6.95,50.82),('UK',.1,51.65)]:
            x,y=project(lon,lat,z)
            w,_=self.layout('secondaryLabel',((name,'normal'),))
            box=(x-w/2-8,y-24,x+w/2+8,y+38)
            if box[0]<96 or box[2]>984 or box[1]<190 or box[3]>850 or any(max(box[0],b[0])<min(box[2],b[2]) and max(box[1],b[1])<min(box[3],b[3]) for b in used):
                continue
            labels.append((name,(x,y),box));used.append(box)
        return labels

    @lru_cache(maxsize=8)
    def map_reveal_schedule(self,camera_frames):
        """Restart the local reveal only when a label re-enters view."""
        rows=[];previous={}
        for f in range(camera_frames+1):
            z=1+1.15*ease(f/camera_frames)
            current={name:previous.get(name,max(36,f)) for name,_,_ in self.map_country_labels(z)}
            rows.append(current);previous=current
        return rows

    def hero_belgium_map(self,local,mode,*,sample,size,params,theme,elapsed):
        p=self.phase(local,mode); c=self.C; ink=self.ink(theme)
        z=1+1.15*ease(elapsed/params['cameraFrames'])
        shapes=[]
        for code,d in self.belgium_paths().items():
            focus=code=='BEL'
            shapes.append(f'<path d="{d}" fill-rule="evenodd" fill="{c["primary"] if focus else c["muted"]}" fill-opacity="{1 if focus else .56}" stroke="{ink}" stroke-opacity="{1 if focus else .22}" stroke-width="{(1.7 if focus else 1)/z}"/>')
        im=self.svg_layer(size,[f'<g transform="translate(540 515) scale({z}) translate(-540 -515)">'+''.join(shapes)+'</g>'],p,sample)
        # Preserve the soft vertical edge, without fading local text and markers.
        fade=Image.new('L',(1,size[1]))
        fade.putdata([round(255*min(1,y/182,(size[1]-1-y)/173)) for y in range(size[1])])
        im.putalpha(ImageChops.multiply(im.getchannel('A'),fade.resize(size)))
        a=ease((elapsed-36)/32); bx,by=project(4.3517,50.8503,z)
        pulse=.5+.5*math.sin(elapsed*math.tau/90)
        points=[(552,527),(630,610),(790,610)]
        length=sum(math.dist(x,y) for x,y in zip(points,points[1:]))
        marks=[circle(bx,by,5,c['background'],c['text'],1),
               circle(540,515,17+9*a,'none',c['alert'],3),
               circle(540,515,33+8*pulse,'none',c['alert'],2,.35+.20*(1-pulse)),
               circle(540,515,7,c['alert'],ink,1.5),
               f'<path d="M552 527 L630 610 H790" fill="none" stroke="{ink}" stroke-width="3" stroke-dasharray="{length*a} {length+1}"/>']
        im.alpha_composite(self.svg_layer(size,marks,a*p,sample))
        self.animated_local_label('secondaryLabel','Charleroi',(884,625),(794,602,984,663),layer=im,elapsed=elapsed,start=44,opacity=p,theme=theme)
        self.animated_local_label('secondaryLabel','Brussels',(bx,by-28),(bx-90,by-50,bx+90,by+6),layer=im,elapsed=elapsed,start=40,opacity=p,theme='light')
        starts=self.map_reveal_schedule(params['cameraFrames'])[min(elapsed,params['cameraFrames'])]
        for name,center,box in self.map_country_labels(z):
            self.animated_local_label('secondaryLabel',name,center,box,layer=im,elapsed=elapsed,start=starts[name],opacity=.72*p,theme=theme)
        return im

    def geography_registry(self):
        return {'belgium-map':Module(self.hero_belgium_map,(1080,960),self.validate_belgium_map,full_width=True,assets=(GEO,PROV),continuous=True)}
