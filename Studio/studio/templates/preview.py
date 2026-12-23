"""Draw just the requested contact frames, with no mix or master export."""
from pathlib import Path
import sys, time, json, importlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from PIL import Image,ImageDraw
root=Path('../studio')
r=json.loads((root/'build.json').read_text())
spec=json.loads((root/'episodes'/(r['spec']+'.scenes.json')).read_text())
m=importlib.import_module(spec['renderer'])
m.setup(1080)
m.portrait_icons()
items=[]
for key,scene in spec['scenes'].items():
    if r['shots'] and key not in r['shots']:continue
    a,b=scene['frames']
    for f in sorted({a,(a+b)//2,b-1}|{x for x in spec.get('contacts',[]) if a<=x<b}):
        items.append((key,f))
start=time.monotonic()
sheet=Image.new('RGB',(270*min(6,len(items)),480*((len(items)+5)//6)))
from unittest.mock import patch
def render_preview(m,spec,name,f):
    scene=spec["scenes"][name]
    opts={k:v for k,v in scene.items() if k not in ("frames","set","overlay")}
    shift=opts.pop("target_shift",[0,0,0])
    zoom=opts.pop("zoom",1)
    src=importlib.import_module("episodes."+spec["episode"])
    camera=src.camera
    def adjusted(at,width,*args,**kwargs):
        return camera(tuple(x+d for x,d in zip(at,shift)),width/zoom,*args,**kwargs)
    if "heading" in scene.get("overlay",{}):m.title=m.heading(scene["overlay"]["heading"])
    with patch.object(src,"camera",adjusted):
        return m.finish(m.frame(f,**opts),f)
for i,(name,f) in enumerate(items):
    im=render_preview(m,spec,name,f)
    thumb=Image.fromarray(im).resize((270,480),Image.Resampling.LANCZOS)
    ImageDraw.Draw(thumb).text((6,6),str(f),font=m.font(18),fill='white',stroke_width=2,stroke_fill='black')
    sheet.paste(thumb,((i%6)*270,(i//6)*480))
sheet.save('../out/review-1.jpg',quality=93)
info=dict(mode='preview',episode=r['spec'],rendered=len(items),picture_s=round(time.monotonic()-start,2),review_frames=[f for _,f in items])
Path('../out/timing.json').write_text(json.dumps(info))
print('BUILD_METRICS '+json.dumps(info))
