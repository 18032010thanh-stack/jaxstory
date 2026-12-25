"""Draw just the requested contact frames, with no mix or master export."""
from pathlib import Path
import sys, time, json, importlib, os
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
root=Path('../studio')
r=json.loads((root/'build.json').read_text())
# A fixed historical regression fixture is the only non-production preview.
if not (os.getenv('GITHUB_JOB')=='library' and os.getenv('GITHUB_WORKFLOW')=='Jax Studio library checks'
        and r['mode']=='preview' and r['spec']=='ep03v2' and r['shots']==['subscribe_loading'] and r['release'] is False):
    import pipeline
    if r['mode']!='preview':raise ValueError('A preview request is required')
    os.chdir('..')
    try:pipeline.authorize(r)
    finally:os.chdir('jax_donut')
from PIL import Image,ImageDraw
spec=json.loads((root/'episodes'/(r['spec']+'.scenes.json')).read_text())
from stage import select_cast
select_cast(spec.get('cast_profile'))
m=importlib.import_module(spec['renderer'])
m.setup(1080)
m.portrait_icons()
from prevention import tap_frames, measure_tap
brief_path=root/'templates'/(r['spec']+'.brief.json')
taps=tap_frames(json.loads(brief_path.read_text())) if brief_path.exists() else {}
measurements={}
poses={}
items=[]
for key,scene in spec['scenes'].items():
    if r['shots'] and key not in r['shots']:continue
    a,b=scene['frames']
    for f in sorted({a,(a+b)//2,b-1}|{x for x in spec.get('contacts',[]) if a<=x<b}):
        items.append((key,f))
start=time.monotonic()
sheet=Image.new('RGB',(270*min(6,len(items)),480*((len(items)+5)//6)))
from episodes.framing import framed
def render_preview(m,spec,name,f):
    scene=spec["scenes"][name]
    opts={k:v for k,v in scene.items() if k not in ("frames","set","overlay")}
    if "heading" in scene.get("overlay",{}):m.title=m.heading(scene["overlay"]["heading"])
    with framed(spec["episode"],opts) as params:
        return m.finish(m.frame(f,**params),f)
for i,(name,f) in enumerate(items):
    im=render_preview(m,spec,name,f)
    if hasattr(m,'performance'):
        poses[str(f)]=m.performance()
    if f in taps:
        if not callable(getattr(m,'phone_tap',None)):
            raise ValueError('Implement renderer.phone_tap(frame) using the current layout and fingertip pose')
        measurements[str(f)]=measure_tap(m.phone_tap(f))
    thumb=Image.fromarray(im).resize((270,480),Image.Resampling.LANCZOS)
    ImageDraw.Draw(thumb).text((6,6),str(f),font=m.font(18),fill='white',stroke_width=2,stroke_fill='black')
    sheet.paste(thumb,((i%6)*270,(i//6)*480))
sheet.save('../out/review-1.jpg',quality=93)
info=dict(mode='preview',performance=poses,phone_taps=measurements,episode=r['spec'],rendered=len(items),picture_s=round(time.monotonic()-start,2),review_frames=[f for _,f in items])
Path('../out/timing.json').write_text(json.dumps(info))
print('BUILD_METRICS '+json.dumps(info))
